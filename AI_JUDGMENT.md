# AI judgment notes

How AI is used in this submission, where it is deliberately not used, and the judgment calls a reader should be able to challenge.

## Where AI is used, and where it is not

| Area | Choice | Reason |
|---|---|---|
| Numbers | Computed by SQL and Python in this repository | A language model should not be the source of a financial figure |
| "Ask the data" | Local rule-based question matching, no external model or arbitrary SQL | Repeatable answers, no data leaves the app, nothing to inject |
| Forecast | Seasonal naive against weekday smoothing, chosen by rolling validation | Eight weeks of history cannot support a complex model |
| Recommendation | Arithmetic in `analysis/decision.py` with stated assumptions | The assumptions can be checked and changed |
| Submission documents | Claude (Anthropic) drafted the CFO memo, these notes, the scenario script and the PDF layout on 27 December 2026 | Figures come from repository code and saved reports |

## Judgment calls

| Tempting reading | What this work does instead | Evidence |
|---|---|---|
| "Free delivery worked: orders rose 14.85%." | Judges it on contribution, which fell ₹12.48 per assigned user | `reports/experiment_results.md` |
| Compare only customers who bought at night | Keeps all 42,000 assigned users, including zero-order users | `sql/experiment.sql`, Q12 |
| "85.72% repeat rate proves demand." | States it applies only to the 8,968 who tried night delivery | `ANSWERS.md`, Q8 |
| Report one eight-week average | Shows weekly lift falling to about zero | weekly table and chart |
| Treat more orders as more customers | Reports that conversion barely moved (+0.35 points, p = 0.377) | experiment outcomes |
| "Night sales are extra, or they cannibalise the day." | Says the data cannot establish either for the launch itself | daytime comparisons |
| Trust raw rows | Converts UTC to IST, fixes city labels from store ID, removes duplicates and tests, links refunds | `sql/clean.sql`, audit counts |
| Charge store cost only when orders exist | Charges every enabled store-night | `test_analysis.py` |
| Present the forecast as certain | Flags that the same four weeks select and score the model | `reports/forecast_results.md` |

## Checks

- Unit tests cover midnight and 4 a.m. boundaries, refunds, idle stores, zero-order users, filters, forecasting and break-even.
- `analyze.py --check` and `analysis.experiment_analysis --check` compare saved reports with a fresh run on the original archive.
- The dashboard export stops if city and band totals do not reconcile with SQL.
- For the final submission, the tests were rerun on a clean clone. The raw archive was not available for that pass, so archive-based `--check` commands were not rerun then.

## Limits

- Shared stores and riders may make customers' outcomes dependent, which the intervals ignore.
- p-values are not adjusted for multiple comparisons; weekly and secondary results are exploratory.
- City scenarios assume control-group behaviour at scale and an avoidable store cost. Assigned users by city are recovered from the rounded shares in the balance table.
