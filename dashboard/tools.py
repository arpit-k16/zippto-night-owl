import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analysis.break_even import economics
from analysis.forecast import forecast
from .ask import answer
from .metrics import select
from .views import BLUE, MINT, money


def choose_city(tables):
    return st.selectbox("City", ["All", *sorted(tables["metrics"].city.unique())])


def demand(tables):
    st.title("Demand forecast")
    st.caption("Night deliveries · 23 Nov – 20 Dec 2026 · Four weeks beyond the sample")
    city = choose_city(tables)
    daily = tables["daily"]
    scores, predictions = forecast(daily, tables["metrics"])
    f = predictions[predictions.City == city]
    a, b, c = st.columns(3)
    a.metric("Projected orders", f"{f.Orders.sum():,.0f}", border=True)
    b.metric("Projected contribution", money(f.Margin.sum()), border=True)
    c.metric("Validation WAPE · all cities", f"{scores.iloc[0]['WAPE %']:.2f}%", border=True)
    past = select(daily, {"city": city}).groupby("date").orders.sum()
    past.index = pd.to_datetime(past.index)
    past = past.resample("W-MON", closed="left", label="left").sum()
    fig = go.Figure()
    fig.add_scatter(x=past.index, y=past, name="Observed", line_color=BLUE, mode="lines+markers")
    x = pd.to_datetime(f["Week starting"])
    fig.add_scatter(x=x, y=f.High, mode="lines", line_width=0, showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=x, y=f.Low, mode="lines", fill="tonexty", line_width=0,
                    fillcolor="rgba(65,220,179,.17)", name="Approx. 80% range", hoverinfo="skip")
    fig.add_scatter(x=x, y=f.Orders, mode="lines+markers", name="Forecast",
                    line=dict(color=MINT, dash="dash"))
    fig.update_layout(height=320, margin=dict(l=4, r=4, t=4, b=4), yaxis_title="Orders per week",
                      hovermode="x unified", legend_orientation="h")
    st.plotly_chart(fig, width="stretch")
    st.dataframe(f.drop(columns="City").round(1), hide_index=True)
    st.caption("Margins in ₹. The model repeats estimated weekday demand. Only four validation "
               "weeks inform these ranges. Promotions, holidays and changing demand may shift results.")
    with st.expander("Compare models"):
        st.dataframe(scores.round(2), hide_index=True)
        st.write("We refit before each validation week. Lower weighted absolute percentage error wins.")


def simulator(tables):
    st.title("Night break-even")
    st.caption("Eight-week scenario · Both experiment groups · 28 Sep – 22 Nov 2026")
    city = choose_city(tables)
    part = select(tables["metrics"], dict(city=city, band="Night"))
    a, b = st.columns([1, 1.3], border=True)
    with a:
        st.subheader("Change assumptions")
        volume = st.slider("Order volume change (%)", -50, 200, 0, 5)
        basket = st.slider("Basket change (₹)", -200, 200, 0, 10)
        fee = st.slider("Average fee change (₹)", -10, 40, 0)
        rider = st.slider("Rider cost change (₹)", -30, 30, 0)
        fixed = st.slider("Store cost change (%)", -60, 60, 0, 5)
    base = economics(part)
    result = economics(part, volume, basket, fee, rider, fixed)
    with b:
        st.subheader("Projected contribution")
        st.metric("Eight-week margin", money(result["cm"]), money(result["cm"] - base["cm"]))
        st.metric("Orders", f"{result['orders']:,}")
        st.metric("Contribution before store costs / order", money(result["unit"]))
        if result["threshold"] is None:
            st.warning("Extra volume cannot offset a nonpositive contribution per order.")
        else:
            st.metric("Break-even volume", f"{result['threshold']:,}")
            st.write(f"{result['gap']:,} more orders needed at the proposed volume.")
    st.caption("Basket changes earn 22% margin. Changes are independent. The model holds "
               "discounts, packaging, store footprint and capacity constant. It does not "
               "estimate how shoppers would react to a fee change.")


def chat(tables):
    st.title("Ask the data")
    st.caption("Local question matching · Defaults to all cities and night orders · No external AI service")
    st.write("Ask about a metric, city, W9–W16 or experiment group. "
             "Try a follow-up such as “And Mumbai?” after a metric question.")
    prompts = ["Which city has the lowest margin?", "Why is Hyderabad losing money?",
               "How many orders to break even?", "Did free delivery work?"]
    selected = None
    for col, prompt in zip(st.columns(2) * 2, prompts):
        if col.button(prompt, width="stretch"):
            selected = prompt
    if st.button("Clear chat", icon=":material/delete:"):
        st.session_state.pop("history", None)
        st.session_state.pop("context", None)
    history = st.session_state.setdefault("history", [])
    prompt = st.chat_input("Ask about orders, margins, repeat rate or forecasts") or selected
    if prompt:
        response, context = answer(prompt, tables, st.session_state.get("context"))
        st.session_state.context = context
        history.append((prompt, response))
        del history[:-15]
    for prompt, response in history:
        st.chat_message("user").text(prompt)
        st.chat_message("assistant").write(response)
