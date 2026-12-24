"""Create aggregate-only dashboard files from the original ZIP."""
import argparse
from itertools import combinations
import sqlite3
from zipfile import ZipFile

import pandas as pd

import analyze
from .metrics import DIRECTORY, FILTERS


def cohorts(orders):
    """Count distinct buyers at every supported filter level before discarding IDs."""
    for size in range(len(FILTERS) + 1):
        for keys in combinations(FILTERS, size):
            counts = orders.groupby([*keys, "customer_id"]).size().reset_index(name="orders")
            counts["repeat"] = counts.orders.ge(2).astype(int)
            counts["buyers"] = 1
            for name in set(FILTERS) - set(keys):
                counts[name] = "All"
            yield counts.groupby(FILTERS, as_index=False)[["buyers", "repeat"]].sum()


def extract(db):
    if db.execute("SELECT COUNT(*) FROM store_nights WHERE orders=0").fetchone()[0]:
        raise ValueError("Unallocated idle nights need a separate cost bucket for this export")
    db.execute("CREATE UNIQUE INDEX cost_key ON store_nights(store_id,order_date)")
    orders = pd.read_sql_query("""
        SELECT o.customer_id, o.city, o.band, o.store_id AS store, o.hour_ist AS hour,
               'W' || (9 + CAST((julianday(o.order_date)-julianday(c.launch_ist))/7 AS INTEGER)) AS week,
               CASE a.experiment_group WHEN 'control' THEN 'Control'
                    WHEN 'free_delivery' THEN 'Free delivery' END AS arm,
               1 AS orders, o.gmv, o.refunded, o.discount, o.delivery_fee AS fees,
               o.revenue, o.rider_cost AS rider, o.packaging, o.on_time,
               CASE WHEN o.band='Night' THEN s.store_cost/s.orders ELSE 0 END AS fixed
        FROM launched o CROSS JOIN costs c JOIN assignments a USING(customer_id)
        LEFT JOIN store_nights s USING(store_id,order_date)
    """, db)
    if orders.isna().any().any():
        raise ValueError("Missing cost, delivery or assignment")
    buyers = pd.concat(cohorts(orders), ignore_index=True)
    facts = (orders.drop(columns="customer_id")
             .groupby([*FILTERS, "store", "hour"], as_index=False).sum())
    facts["cm"] = facts.revenue - facts.rider - facts.packaging - facts.fixed
    for city, band, n, cm in db.execute("SELECT city, band, orders, cm FROM economics"):
        part = facts[(facts.city == city) & (facts.band == band)]
        if part.orders.sum() != n or abs(part.cm.sum() - cm) > .005:
            raise ValueError(f"Failed reconciliation for {city}, {band}")
    daily = pd.read_sql_query("""
        SELECT city, order_date AS date, SUM(orders) AS orders, SUM(store_cost) AS fixed
        FROM store_nights GROUP BY city, order_date ORDER BY order_date, city
    """, db)
    return {"metrics": facts, "buyers": buyers, "daily": daily,
            "audit": pd.read_sql_query(analyze.sql("audit"), db)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    args = parser.parse_args()
    with ZipFile(args.archive) as archive, sqlite3.connect(":memory:") as db:
        analyze.load(db, archive)
        analyze.validate(db)
        tables = extract(db)
    DIRECTORY.mkdir(exist_ok=True)
    for name, frame in tables.items():
        print(name, len(frame), list(frame.columns))
        frame.to_parquet(DIRECTORY / f"{name}.parquet", index=False)


if __name__ == "__main__":
    main()
