# Zippto Night Owl

**[Live dashboard](https://zippto-night-owl-q54b.onrender.com)** · **[Final report (PDF)](reports/Zippto_Night_Owl_Final_Report.pdf)** · [CFO memo](reports/CFO_memo.pdf) · [AI judgment notes](AI_JUDGMENT.md)

The dashboard runs on a free host, so the first visit after a quiet spell can take about a minute.

**Night delivery lost ₹21.52 per order** in its first eight weeks. Day orders contributed ₹97.17 each. All four cities lost money at night. Hyderabad had the largest loss per order at ₹52.14.

[Open the 12 answers and their SQL](ANSWERS.md) · [Cleaning logic](sql/clean.sql) · [Query file](sql/answers.sql) · [Audit counts](sql/audit.sql)

## What drove the loss?

The 29,343 night orders generated about ₹48.71 each after rider and packaging costs. Running 16 stores for 56 nights cost ₹2,060,800, or ₹70.23 per order. That left an overall night loss of about ₹631,513.

## Did the free-delivery offer work?

The free-delivery group placed 0.746706 night orders per assigned user versus 0.650129 for control, a **14.85% lift**. Waiving the fee reduced contribution before fixed store costs by **₹12.48 per assigned user** over eight weeks (95% confidence interval for the loss, ₹10.80 to ₹14.16). The extra orders did not cover the lost fees.

![Weekly difference in night orders per 100 assigned users](charts/weekly_lift.png)

The lift declined from 36.6% in week one to nearly zero in week eight. The repeat rate of 85.72% applies only to the 8,968 customers who tried night delivery. They averaged 3.439 daytime orders after launch, compared with 3.437 among other assigned customers.

[Read the experiment and customer behaviour report](reports/experiment_results.md) · [Experiment SQL](sql/experiment.sql) · [Daytime comparisons](sql/customer_behavior.sql)

## Interactive dashboard

Run the Streamlit app with the bundled aggregates. The app requires no archive, credentials or customer IDs.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Performance opens on night deliveries. Choose a city, band, launch week (W9–W16) and experiment group, then select a store to inspect hourly results. Repeat rate counts buyers with two or more deliveries within the selected filters. The fee experiment uses the full assignment population. Data quality covers the original 16 weeks.

To rebuild the four aggregate Parquet tables, use `python -m dashboard.build $archive` after setting the path below. The export reconciles each city and band against SQL. It stops if a future dataset has idle store-nights that cannot be allocated to orders. Run `python -m unittest test_dashboard -v` for dashboard checks. Install both requirements files for the full test suite.

### Planning tools

- [Four-week forecast](reports/forecast_results.md) compares seasonal naive and weekday smoothing using rolling validation. Rebuild with `python -m analysis.forecast`. The estimates assume a stable weekly pattern.
- **Break-even** adjusts demand, basket value, delivery fees, rider cost and store costs independently. The baseline is the observed eight-week night business.
- **Ask the data** matches questions locally to supported metrics and calculations. Try “Why is Hyderabad losing money?” followed by “And Mumbai?” or “How many orders to break even?”. The chat has no external model or arbitrary SQL access. It defaults to night orders and supports dataset weeks W9–W16.

## Reproduce the results

Use Python 3.10+ with SQLite 3.25+ and the original Zippto Night Owl v1.1 archive. The script reads the ZIP directly and runs SQLite in memory. It requires no third-party packages. From the project directory in PowerShell, adjust the path if needed.

```powershell
$archive = "$HOME\Downloads\1797833337810-zippto_night_owl_v1.1.zip"
python analyze.py $archive
python analyze.py $archive --check
python -m unittest test_analysis -v
```

The first command after setting the path regenerates `ANSWERS.md`. To verify an existing report without overwriting it, run the `--check` command first. The unit tests use synthetic records and run without the ZIP.

### Experiment and daytime analysis

The separate experiment module uses NumPy, SciPy and Matplotlib. It checks the original 12 answers, then verifies weekly order totals and the allocation of store costs. Only aggregate results and charts are written to disk.

```powershell
python -m pip install -r requirements-analysis.txt
python -m unittest -v
python -m reports.build_pdf
python -m analysis.experiment_analysis $archive --check
python -m analysis.experiment_analysis $archive
```

The last command rebuilds the report and three charts. The preceding check compares the two Markdown reports against a fresh calculation without writing files.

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
| 22 Dec 2026 | Evaluated the fee waiver, checked group balance and weekly effects, and compared daytime demand across customer groups. | Reconciled 42,000 assignments and 29,343 night orders, checked allocated costs against total margin and ran eight tests. |
| 24 Dec 2026 | Completed the dashboard planned for 23 Dec. Added six KPIs, city and store detail, experiment results and an audit view. | Reconciled city margins and checked all 405 filter combinations. |
| 24 Dec 2026 | Added the four-week night forecast, break-even simulator and local data chat. | Backtested two models and tested scenario changes, city totals and follow-up questions. |
