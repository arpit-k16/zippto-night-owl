"""Four weeks of night demand, using only published aggregates."""
import numpy as np
import pandas as pd

from dashboard.metrics import read, DIRECTORY

MODELS = {"Seasonal naive": 1.0, "Weekday smoothing": 0.5}


def predict(history, alpha):
    """Update Monday through Sunday levels separately, with no future observations."""
    level = history[0].copy().astype(float)
    for week in history[1:]:
        level += alpha * (week - level)
    return level


def forecast(daily, facts):
    frame = daily.pivot(index="date", columns="city", values="orders").sort_index()
    dates = pd.to_datetime(frame.index)
    if (len(frame) != 56 or frame.isna().any().any() or dates[0].weekday() != 0
            or not dates.equals(pd.date_range(dates[0], periods=56))):
        raise ValueError("Expected eight consecutive Monday–Sunday weeks for every city")
    history = frame.to_numpy().reshape(8, 7, -1)
    scores, residuals = [], {}
    for name, alpha in MODELS.items():
        errors = np.array([history[i] - predict(history[:i], alpha) for i in range(4, 8)])
        residuals[name] = errors.sum(axis=1)
        scores.append({"Model": name, "Daily MAE": np.abs(errors).mean(),
                       "WAPE %": 100 * np.abs(errors).sum() / history[4:].sum()})
    scores = pd.DataFrame(scores).sort_values("WAPE %", ignore_index=True)
    best = scores.iloc[0]["Model"]
    alpha = MODELS[best]
    expected = predict(history, alpha).sum(axis=0)
    fixed = daily.groupby("city").fixed.sum().reindex(frame.columns).to_numpy() / 8
    totals = facts[facts.band == "Night"].groupby("city").sum(numeric_only=True)
    unit = ((totals.cm + totals.fixed) / totals.orders).reindex(frame.columns).to_numpy()
    margin = expected * unit - fixed
    rows = []
    for index, city in enumerate([*frame.columns, "All"]):
        # Sum errors across cities before calculating national uncertainty.
        errors = residuals[best]
        if city == "All":
            errors = errors.sum(axis=1)
            orders, cm = expected.sum(), margin.sum()
        else:
            errors = errors[:, index]
            orders, cm = expected[index], margin[index]
        rmse = np.sqrt(np.mean(errors ** 2))
        for step in range(4):
            width = 1.28155 * rmse * np.sqrt(1 + step * alpha ** 2)
            start = dates[-1] + pd.Timedelta(days=1 + step * 7)
            rows.append((city, start.date().isoformat(), orders, max(0, orders - width),
                         orders + width, cm))
    return scores, pd.DataFrame(rows, columns=["City", "Week starting", "Orders", "Low", "High", "Margin"])


def report(scores, future):
    network = future[future.City == "All"]
    rows = [
        "# Four-week night demand forecast", "",
        f"The model projects **{network.Orders.sum():,.0f} deliveries** from 23 November to "
        f"20 December 2026. At the observed mix, estimated contribution is "
        f"**₹{network.Margin.sum():,.0f}**. Treat this as a planning baseline.", "",
        "| Model | Daily MAE per city | WAPE |", "|---|---:|---:|",
    ]
    for model, mae, wape in scores.itertuples(index=False, name=None):
        rows.append(f"| {model} | {mae:.2f} | {wape:.2f}% |")
    rows += [
        "", "We trained on the first four weeks and predicted the fifth, then advanced by one "
        "week until week eight. Each forecast used only earlier observations. MAE averages "
        "absolute daily errors. WAPE divides their sum by observed orders across all cities. "
        "The same four validation weeks select the model, so these scores may be optimistic.", "",
        f"**{scores.Model.iloc[0]}** had lower WAPE. Seasonal naive repeats the last week. "
        "Smoothing gives equal weight to the latest weekday observation and the prior estimate. "
        "Both repeat weekday levels across the four future weeks. We assume no trend, holidays, "
        "changes in store coverage or changes to the offer.", "",
        "| City | Monday | Orders | Approx. 80% range | Contribution (₹) |", "|---|---|---:|---:|---:|",
    ]
    for city, start, n, lo, hi, cm in future.itertuples(index=False, name=None):
        rows.append(f"| {city} | {start} | {n:,.0f} | {lo:,.0f}–{hi:,.0f} | {cm:,.0f} |")
    rows += [
        "", "Weekly prediction ranges use ±1.282 × weekly validation RMSE × "
        "√(1 + (horizon − 1) × smoothing weight²), with weight 1 for seasonal naive. "
        "This approximation assumes independent normal innovations. Only four weekly "
        "errors are available, so coverage is uncertain. Network errors are aggregated "
        "before computing the range.", "",
        "For each city, expected contribution equals projected orders times historical "
        "contribution per order before store costs, less one week of enabled store costs. "
        "Totals use unrounded forecasts. Recent fee-waiver effects faded, so the future "
        "mix and margin could differ. Refit after each new week.", "",
    ]
    return "\n".join(rows)


if __name__ == "__main__":
    output = DIRECTORY.parents[1] / "reports" / "forecast_results.md"
    output.write_text(report(*forecast(read("daily"), read("metrics"))), encoding="utf-8")
