"""Build the Night Owl answer table from the unmodified v1.1 ZIP."""
import argparse
import csv
from html import escape
from io import TextIOWrapper
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
LAUNCH = "2026-09-28 00:00:00"


def sql(name):
    return (ROOT / "sql" / f"{name}.sql").read_text(encoding="utf-8")


def load(db, archive):
    db.executescript(sql("schema"))
    for filename, table in [
        ("orders", "raw_orders"),
        ("stores", "stores"),
        ("experiment_assignment", "assignments"),
        ("cost_rider_by_hour", "rider_hours"),
    ]:
        with TextIOWrapper(archive.open(filename + ".csv"), encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            expected = [r[1] for r in db.execute(f"PRAGMA table_info({table})")]
            if table == "rider_hours":
                expected = ["hour", "rider_cost_per_order"]
            if header != expected:
                raise ValueError(f"Unexpected columns in {filename}.csv")
            params = ",".join("?" for _ in header)
            db.executemany(f"INSERT INTO {table} VALUES ({params})", reader)
    costs = json.loads(archive.read("cost_sheet.json"))
    db.execute("INSERT INTO costs VALUES (?,?,?,?)", (
        LAUNCH, costs["gross_margin_on_goods"], costs["packaging_cost_per_order"],
        costs["night_store_cost_per_store_per_night_inr"],
    ))
    db.executescript(sql("clean"))


def validate(db):
    checks = {
        "unmapped stores or timestamps": """
            SELECT COUNT(*) FROM normalized WHERE city IS NULL OR placed_ist IS NULL""",
        "source/timezone disagreement": """
            SELECT COUNT(*) FROM raw_orders
            WHERE (source_system = 'legacy_pos') != (created_at LIKE '%Z')""",
        "invalid refund entries": """
            SELECT COUNT(*) FROM events WHERE status = 'REFUNDED'
            AND (order_id NOT LIKE '%-R' OR gmv >= 0)""",
        "unmatched refunds": """
            SELECT COUNT(*) FROM refunds LEFT JOIN delivered USING(order_id)
            WHERE delivered.order_id IS NULL""",
        "missing delivery times or costs": """
            SELECT COUNT(*) FROM launched WHERE on_time IS NULL OR rider_cost IS NULL OR revenue IS NULL""",
        "non-numeric delivery times": """
            SELECT COUNT(*) FROM events WHERE status = 'DELIVERED' AND is_test = 'False'
            AND (typeof(delivered_minutes) != 'real' OR typeof(promised_minutes) != 'integer')""",
        "unassigned buyers": """
            SELECT COUNT(*) FROM launched LEFT JOIN assignments USING(customer_id)
            WHERE experiment_group IS NULL""",
        "unaccounted night orders": """
            SELECT (SELECT COUNT(*) FROM launched WHERE band = 'Night')
                 - (SELECT SUM(orders) FROM store_nights)""",
        "missing store-nights": """
            SELECT (SELECT COUNT(*) FROM stores WHERE night_enabled = 'True') * 56
                 - (SELECT COUNT(*) FROM store_nights)""",
    }
    for label, query in checks.items():
        value = db.execute(query).fetchone()[0]
        if value != 0:
            raise ValueError(f"{label}: {value}")


def questions(db):
    parts = re.split(r"^-- Q(\d\d) \| (.+)$", sql("answers"), flags=re.M)
    if parts[1::3] != [f"{n:02}" for n in range(1, 13)]:
        raise ValueError("Expected Q01 to Q12 in order")
    for num, title, query in zip(parts[1::3], parts[2::3], parts[3::3]):
        yield num, title, query.strip(), db.execute(query).fetchall()


def format_answer(num, rows):
    def value(key, x):
        if key.endswith("_pct"):
            return f"{x:.2f}%"
        if key in {"net_gmv", "aov", "cm_per_order"}:
            return ("−" if x < 0 else "") + f"₹{abs(x):,.2f}"
        if key in {"control", "free_delivery"}:
            return f"{key.replace('_', ' ').capitalize()} {x:.6f}"
        if key == "rank":
            return f"{x}."
        return f"{x:,}" if isinstance(x, int) else escape(x)

    if num == "12":
        r = rows[0]
        return "<br>".join([value(k, r[k]) for k in ("free_delivery", "control")]
                           + [f"Lift {r['lift_pct']:+.2f}%"])
    return "<br>".join(" ".join(value(k, r[k]) for k in r.keys()) for r in rows)


def report(db):
    lines = [
        "# Zippto Night Owl · Answers",
        "",
        "Orders placed from 28 September through 22 November 2026, IST. "
        "Q1, Q10 and Q11 use all 16 weeks. Night runs from 00:00 up to 04:00, excluding 04:00.",
        "",
        "Expand **SQL** for the exact query. See [cleaning and cost calculations](sql/clean.sql) "
        "and [all 12 queries](sql/answers.sql).",
        "",
        "<table>",
        "<tr><th>#</th><th>Question</th><th>Answer</th><th>Query</th></tr>",
    ]
    for num, title, query, rows in questions(db):
        lines.extend([
            f"<tr><td>{int(num)}</td><td>{escape(title)}</td><td>{format_answer(num, rows)}</td>",
            "<td><details><summary>SQL</summary><pre><code>" + escape(query, quote=False)
            + "</code></pre></details></td></tr>",
        ])
    lines.extend([
        "</table>", "",
        "## Checks behind the answers", "",
        "| Measure | Count |", "|---|---:|",
    ])
    for label, count in db.execute(sql("audit")):
        lines.append(f"| {label} | {count:,} |")
    lines.extend([
        "", "## Contribution by city and time of day", "",
        "All values except order counts are in rupees. Costs are shown as positive amounts. "
        "Totals use unrounded values.", "",
        "| City | Band | Orders | Revenue after discounts and fees | Rider | Packaging | Store | Total margin | Margin/order |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for city, band, n, *values in db.execute(
        "SELECT *, cm / orders FROM economics ORDER BY city, band DESC"
    ):
        lines.append(f"| {city} | {band} | {n:,} | " + " | ".join(f"{v:,.2f}" for v in values) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zipfile", type=Path)
    parser.add_argument("--check", action="store_true", help="Compare with the committed report")
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as db, ZipFile(args.zipfile) as archive:
        db.row_factory = sqlite3.Row
        load(db, archive)
        validate(db)
        output = report(db)
    path = ROOT / "ANSWERS.md"
    if args.check:
        if path.read_text(encoding="utf-8") != output:
            raise SystemExit("Results differ from ANSWERS.md")
        print("All checks passed. All 12 results and supporting tables match ANSWERS.md.")
    else:
        path.write_text(output, encoding="utf-8")
        print("Checks passed. Wrote ANSWERS.md.")


if __name__ == "__main__":
    main()
