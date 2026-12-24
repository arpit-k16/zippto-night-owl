"""Local question routing over precomputed metrics. Never executes user text."""
import re

from analysis.break_even import economics
from analysis.forecast import forecast
from .metrics import select, summary, rollup

HELP = ("Try asking about orders, GMV, average order value, margin, repeat rate, "
        "on-time delivery, refunds, night break-even, the forecast or the fee experiment.")


def answer(question, tables, previous=None):
    text = question.lower().replace("-", " ")
    facts = tables["metrics"]
    cities = [c for c in sorted(facts.city.unique()) if c.lower() in text]
    if len(cities) > 1:
        return "Choose one city or ask which city had the lowest margin.", None
    follow = text.startswith(("and ", "what about ", "how about ", "same "))
    old = previous if follow and previous else {}
    city = cities[0] if cities else old.get("city", "All")
    night = re.search(r"\b(night|nights|nighttime)\b", text)
    day = re.search(r"\b(day|daytime)\b", text)
    if night and day:
        return "Ask about one band at a time. Try ‘night AOV’ followed by ‘and daytime?’", None
    band = "Day" if day else "Night" if night else old.get("band", "Night")
    arm = ("Control" if "control" in text else "Free delivery" if "free delivery" in text
           else old.get("arm", "All"))
    match = re.search(r"\bw(?:eek)?\s*(\d+)\b", text)
    week = "W" + match[1] if match else old.get("week", "All")
    if week != "All" and week not in set(facts.week):
        return "Use dataset weeks W9 through W16. W9 is the first week of night delivery.", None
    scope = dict(city=city, band=band, arm=arm, week=week)
    segment = select(facts, scope)
    label = " · ".join([city if city != "All" else "All cities", band,
                        arm if arm != "All" else "Both groups", week if week != "All" else "W9–W16"])
    context = dict(scope)
    if "forecast" in text or "next four" in text:
        if day or week != "All" or arm != "All":
            return "Forecasts cover night orders for both groups over the next four weeks.", None
        _, rows = forecast(tables["daily"], facts)
        f = rows[rows.City == city]
        return (f"{city} · 23 Nov–20 Dec 2026 · {f.Orders.sum():,.0f} projected night orders "
                f"and ₹{f.Margin.sum():,.0f} estimated contribution. This assumes stable weekday "
                "demand and unchanged costs. See Demand forecast for uncertainty."), None
    if "break even" in text or "breakeven" in text:
        if band == "Day" or arm != "All":
            return "Break-even is available for night service across both experiment groups.", None
        result = economics(segment)
        return (f"{label} · {result['gap']:,} more orders to break even. "
                f"₹{result['fixed']:,.0f} store cost divided by ₹{result['unit']:.2f} per order "
                f"before store cost gives a target of {result['threshold']:,} orders, rounded up."), None
    if ("experiment" in text or "lift" in text or
            ("free delivery" in text and any(k in text for k in ["improve", "work", "worth", "effect"]))):
        return ("Full trial · 42,000 assigned users · Free delivery raised night orders per "
                "assignee by 14.85% but lowered contribution before store costs by ₹12.48 "
                "per assignee (95% loss interval ₹10.80–₹14.16). See Fee experiment."), None
    if "which city" in text or "cities" in text and ("worst" in text or "best" in text):
        by = rollup(select(facts, {**scope, "city": "All"}), "city")
        key = "Margin" if "total" in text else "Margin / order"
        if "order" in text and "most orders" in text:
            key = "Orders"
        top = any(k in text for k in ("best", "highest", "most orders", "most profitable"))
        ranked = by.sort_values(key, ascending=not top)
        return (f"{band} · {arm} · {week} · {key} " + ("(₹)" if key != "Orders" else "") +
                "\n\n" + " · ".join(f"{r.city} {r[key]:,.2f}" for _, r in ranked.iterrows())), None
    mapping = [
        ("Repeat rate", ("repeat", "returning")),
        ("On time", ("on time", "punctual")),
        ("AOV", ("aov", "basket", "average order")),
        ("Refund rate", ("refund",)),
        ("Net GMV", ("net gmv",)),
        ("GMV", ("gmv",)),
        ("Total margin", ("total margin", "total loss", "total contribution")),
        ("Margin / order", ("margin", "profit", "loss", "losing", "contribution")),
        ("Orders", ("orders", "deliveries", "volume")),
    ]
    metric = next((name for name, words in mapping if any(w in text for w in words)), old.get("metric"))
    if not metric:
        return HELP, None
    values = summary(facts, tables["buyers"], scope)
    values.update({"Net GMV": segment.gmv.sum() - segment.refunded.sum(),
                   "Refund rate": segment.refunded.sum() / segment.gmv.sum(),
                   "Total margin": segment.cm.sum()})
    number = values[metric]
    display = f"₹{number:,.2f}"
    if metric in ("Repeat rate", "On time", "Refund rate"):
        display = f"{number:.2%}"
    if metric == "Orders":
        display = f"{number:,}"
    result = f"{label} · {metric} **{display}** across {values['Orders']:,} delivered orders."
    if metric == "Margin / order":
        n = values["Orders"]
        result += (f" Contribution before store cost was ₹{(segment.cm.sum()+segment.fixed.sum())/n:.2f}"
                   f" and store cost was ₹{segment.fixed.sum()/n:.2f} per order.")
    context["metric"] = metric
    return result, context
