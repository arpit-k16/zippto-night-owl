# Zippto Night Owl

**Night delivery lost ₹21.52 per order** in its first eight weeks. Day orders contributed ₹97.17 each. All four cities lost money at night. Hyderabad had the largest loss per order at ₹52.14.

[Open the 12 answers and their SQL](ANSWERS.md) · [Cleaning logic](sql/clean.sql) · [Query file](sql/answers.sql) · [Audit counts](sql/audit.sql)

## What drove the loss?

The 29,343 night orders generated about ₹48.71 each after rider and packaging costs. Running 16 stores for 56 nights cost ₹2,060,800, or ₹70.23 per order. That left an overall night loss of about ₹631,513.

Free delivery users placed 0.746706 night orders per assigned user versus 0.650129 for control, a **14.85% lift**. This measures order volume. It does not establish whether waiving the fee improved contribution. The repeat rate of 85.72% applies only to the 8,968 customers who tried night delivery.

## Reproduce the results

Use Python 3.10+ with SQLite 3.25+ and the original Zippto Night Owl v1.1 archive. The script reads the ZIP directly and runs SQLite in memory. It requires no third-party packages. From the project directory in PowerShell, adjust the path if needed.

```powershell
$archive = "$HOME\Downloads\1797833337810-zippto_night_owl_v1.1.zip"
python analyze.py $archive
python analyze.py $archive --check
python -m unittest -v
```

The first command after setting the path regenerates `ANSWERS.md`. To verify an existing report without overwriting it, run the `--check` command first. The unit tests use synthetic records and run without the ZIP.

## Counting rules

- Convert UTC timestamps ending in `Z` to IST before filtering. Leave local timestamps unchanged. Launch was 28 September 2026 at midnight. Night includes 00:00:00 through 03:59:59.
- Use each store's city from `stores.csv`. Collapse identical events after normalization. A conflicting record for the same ID stops the build. The duplicate count includes refund, test and cancelled rows.
- Remove tests, exclude cancellations and link refunds by stripping the final `-R` from the refund ID. Use the original delivery's city, time and customer. Subtract the absolute refund amount for net GMV. Use gross GMV for AOV and the refund-rate denominator.
- Follow `cost_sheet.json` for revenue, using 22% × (GMV − discount) + delivery fee. Refunds affect Q2 and Q9. The sheet specifies no additional refund deduction in Q6 or Q7. Subtract the IST hourly rider cost, ₹7 packaging and ₹2,300 per enabled store-night. Aggregate fixed costs separately so an empty store-night still counts. All 896 store-nights had orders in this file.
- Count deliveries at the promised minute as on time. Use all 42,000 assigned users for the experiment, including those with zero night orders. Calculate lift from unrounded group means.

## Daily progress

| Date (IST) | Completed | Verification |
|---|---|---|
| 21 Dec 2026 | Profiled v1.1, cleaned orders, linked refunds, calculated city margins and answered all 12 questions in SQL. | Compared SQL results with an independent Python calculation and tested midnight, refunds, idle stores and zero-order users. |

Next analysis to consider is whether the night-order lift persists week by week and covers the delivery fees waived.
