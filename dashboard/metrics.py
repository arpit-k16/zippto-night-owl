from pathlib import Path

import pandas as pd

DIRECTORY = Path(__file__).resolve().parent / "aggregates"
FILTERS = ["city", "band", "week", "arm"]


def read(name):
    return pd.read_parquet(DIRECTORY / f"{name}.parquet")


def select(frame, scope, exact=False):
    for key, value in scope.items():
        if exact or value != "All":
            frame = frame[frame[key] == value]
    return frame


def summary(frame, buyers, scope):
    part = select(frame, scope)
    if part.empty:
        raise ValueError("No matching orders")
    row = select(buyers, scope, exact=True).squeeze(axis=0)
    n = part.orders.sum()
    return {"Orders": int(n), "GMV": part.gmv.sum(), "AOV": part.gmv.sum() / n,
            "Margin / order": part.cm.sum() / n, "Repeat rate": row["repeat"] / row.buyers,
            "On time": part.on_time.sum() / n}


def rollup(frame, key):
    out = frame.groupby(key, as_index=False).sum(numeric_only=True)
    out["AOV"] = out.gmv / out.orders
    out["Margin / order"] = out.cm / out.orders
    out["On time %"] = out.on_time * 100 / out.orders
    return out.rename(columns={"orders": "Orders", "gmv": "GMV", "cm": "Margin"})
