from datetime import date, timedelta

import plotly.graph_objects as go
import streamlit as st

from .metrics import FILTERS, select, summary, rollup

BLUE, MINT, CORAL = "#7DB7FF", "#41DCB3", "#FF8592"


def money(x):
    return f"{'−' if x < 0 else ''}₹{abs(x):,.2f}"


def week_label(value):
    if value == "All":
        return "All weeks"
    start = date(2026, 9, 28) + timedelta(weeks=int(value[1:]) - 9)
    return f"{value} · {start:%d %b}"


def chart(fig, height=270):
    fig.update_layout(height=height, margin=dict(l=5, r=14, t=12, b=6),
                      showlegend=False, hovermode=fig.layout.hovermode or "x unified")
    fig.update_yaxes(gridcolor="rgba(151,180,210,.14)", zerolinecolor="#617794")
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def filters():
    options = [
        ["All", "Bengaluru", "Gurugram", "Hyderabad", "Mumbai"],
        ["All", "Night", "Day"], ["All", *[f"W{i}" for i in range(9, 17)]],
        ["All", "Control", "Free delivery"],
    ]
    labels = ["City", "Hour band", "Week starting", "Experiment group"]
    scope = {}
    for col, key, label, values in zip(st.columns(4), FILTERS, labels, options):
        scope[key] = col.selectbox(label, values, index=int(key == "band"), key=key,
                                   format_func=week_label if key == "week" else str)
    return scope


def detail_table(rows, key):
    cols = [key, "Orders", "GMV", "AOV", "Margin", "Margin / order", "On time %"]
    st.dataframe(rows[cols].round(2), hide_index=True, width="stretch")


def performance(tables):
    st.title("Delivery performance")
    scope = filters()
    facts = tables["metrics"]
    part = select(facts, scope)
    kpis = summary(facts, tables["buyers"], scope)
    for col, (name, value) in zip(st.columns(6), kpis.items()):
        if name == "Orders":
            label = f"{value:,}"
        elif name == "GMV":
            label = f"₹{value / 100000:.2f}L" if value >= 100000 else money(value)
        elif name in ("Repeat rate", "On time"):
            label = f"{value:.2%}"
        else:
            label = money(value)
        col.metric(name, label, border=True, help=money(value) if name == "GMV" else None)

    left, right = st.columns([1.35, 1], border=True)
    with left:
        by = "week" if scope["week"] == "All" else "hour"
        st.subheader("Weekly demand" if by == "week" else "Demand by hour · IST")
        series = rollup(part, by)
        series = series.sort_values(by, key=lambda s: s.str[1:].astype(int)) if by == "week" else series
        chart(go.Figure(go.Scatter(x=series[by], y=series.Orders, mode="lines+markers",
                                  line=dict(color=BLUE, width=3), fill="tozeroy",
                                  fillcolor="rgba(125,183,255,.11)", name="Orders")))
    with right:
        by = "city" if scope["city"] == "All" else "store"
        st.subheader(f"Margin per order by {by} · ₹")
        groups = rollup(part, by).sort_values("Margin / order")
        values = groups["Margin / order"]
        fig = go.Figure(go.Bar(y=groups[by], x=values, orientation="h",
                              marker_color=[CORAL if v < 0 else MINT for v in values],
                              name="₹ / order", text=values.round(2), textposition="auto"))
        fig.update_layout(hovermode="y unified")
        fig.update_xaxes(zerolinecolor="#617794")
        chart(fig)

    st.subheader("Contribution breakdown")
    n = part.orders.sum()
    components = [("Revenue", part.revenue.sum()), ("Riders", -part.rider.sum()),
                  ("Packaging", -part.packaging.sum()), ("Stores", -part.fixed.sum()),
                  ("Contribution", part.cm.sum())]
    for col, (label, total) in zip(st.columns(5), components):
        col.metric(label, money(total / n), help=f"Total {money(total)}")
    st.caption("Per order · Revenue includes 22% of discounted GMV plus delivery fees. "
               "Store cost is split across each store-night’s orders. L means lakh (100,000).")
    st.subheader("Store and hour detail")
    a, b = st.columns(2)
    city = a.selectbox("Drill into city", sorted(part.city.unique()))
    city_rows = part[part.city == city]
    store = b.selectbox("Store", ["All", *sorted(city_rows.store.unique())])
    drill = select(city_rows, {"store": store})
    st.caption("These controls affect the detail table only. Monetary values are in rupees.")
    detail_table(rollup(drill, "hour"), "hour")
    with st.expander("Customer counts and definitions"):
        row = select(tables["buyers"], scope, exact=True).iloc[0]
        st.write(f"{row['repeat']:,} out of {row.buyers:,} buyers ordered at least twice "
                 "within the filters above. On-time includes deliveries at the promised minute.")
        st.write(f"Gross GMV {money(part.gmv.sum())} · Refunds {money(part.refunded.sum())} · "
                 f"Net GMV {money(part.gmv.sum() - part.refunded.sum())}")


def experiment(tables):
    st.title("Free delivery experiment")
    st.caption("All cities · All eight weeks · Night deliveries · Includes assigned users with zero orders")
    night = tables["metrics"].query("band == 'Night'")
    counts = tables["audit"].set_index("measure").n
    fig = go.Figure()
    for col, arm, color in zip(st.columns(2, border=True), ["Free delivery", "Control"], [MINT, BLUE]):
        assigned = counts["Assigned users / " + arm.lower().replace(" ", "_")]
        scope = dict(city="All", band="Night", week="All", arm=arm)
        buyers = select(tables["buyers"], scope, exact=True).buyers.iloc[0]
        part = select(night, scope)
        with col:
            st.subheader(arm)
            st.metric("Night orders / assignee", f"{part.orders.sum() / assigned:.4f}")
            st.write(f"{assigned:,} assigned · {buyers / assigned:.2%} conversion")
            st.caption("Contribution before store costs per assignee "
                       + money((part.cm.sum() + part.fixed.sum()) / assigned))
        series = part.groupby("week").orders.sum().reindex([f"W{i}" for i in range(9, 17)])
        fig.add_scatter(x=series.index, y=100 * series / assigned, name=arm, line_color=color)
    st.subheader("Night orders per 100 assigned users")
    fig.update_layout(height=300, hovermode="x unified", margin=dict(l=5, r=5, t=5, b=5))
    st.plotly_chart(fig, width="stretch")
    st.write("Free delivery raised order frequency by 14.85% but reduced contribution before "
             "store costs by ₹12.48 per assigned user. The order gap narrowed by week eight.")
    st.link_button("Read confidence intervals and customer analysis",
                   "https://github.com/arpit-k16/zippto-night-owl/blob/main/reports/experiment_results.md")


def audit(tables):
    st.title("Data quality")
    st.caption("All 16 weeks · 3 August – 22 November 2026")
    st.write("UTC timestamps move forward 330 minutes. Store IDs resolve city aliases. "
             "After normalization, identical events collapse before tests and cancellations "
             "are removed. Refunds follow the original order’s city and time.")
    st.dataframe(tables["audit"].rename(columns={"measure": "Check", "n": "Count"}),
                 hide_index=True, height=785, width="stretch")
