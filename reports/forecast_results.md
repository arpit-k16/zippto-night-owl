# Four-week night demand forecast

The model projects **14,269 deliveries** from 23 November to 20 December 2026. At the observed mix, estimated contribution is **₹-335,492**. Treat this as a planning baseline.

| Model | Daily MAE per city | WAPE |
|---|---:|---:|
| Weekday smoothing | 9.77 | 7.67% |
| Seasonal naive | 11.46 | 8.99% |

We trained on the first four weeks and predicted the fifth, then advanced by one week until week eight. Each forecast used only earlier observations. MAE averages absolute daily errors. WAPE divides their sum by observed orders across all cities. The same four validation weeks select the model, so these scores may be optimistic.

**Weekday smoothing** had lower WAPE. Seasonal naive repeats the last week. Smoothing gives equal weight to the latest weekday observation and the prior estimate. Both repeat weekday levels across the four future weeks. We assume no trend, holidays, changes in store coverage or changes to the offer.

| City | Monday | Orders | Approx. 80% range | Contribution (₹) |
|---|---|---:|---:|---:|
| Bengaluru | 2026-11-23 | 1,214 | 1,159–1,269 | -4,451 |
| Bengaluru | 2026-11-30 | 1,214 | 1,152–1,275 | -4,451 |
| Bengaluru | 2026-12-07 | 1,214 | 1,146–1,281 | -4,451 |
| Bengaluru | 2026-12-14 | 1,214 | 1,141–1,287 | -4,451 |
| Gurugram | 2026-11-23 | 638 | 604–671 | -33,983 |
| Gurugram | 2026-11-30 | 638 | 600–675 | -33,983 |
| Gurugram | 2026-12-07 | 638 | 597–679 | -33,983 |
| Gurugram | 2026-12-14 | 638 | 594–682 | -33,983 |
| Hyderabad | 2026-11-23 | 605 | 575–635 | -34,358 |
| Hyderabad | 2026-11-30 | 605 | 572–638 | -34,358 |
| Hyderabad | 2026-12-07 | 605 | 569–641 | -34,358 |
| Hyderabad | 2026-12-14 | 605 | 566–644 | -34,358 |
| Mumbai | 2026-11-23 | 1,111 | 1,065–1,156 | -11,082 |
| Mumbai | 2026-11-30 | 1,111 | 1,059–1,162 | -11,082 |
| Mumbai | 2026-12-07 | 1,111 | 1,055–1,167 | -11,082 |
| Mumbai | 2026-12-14 | 1,111 | 1,050–1,171 | -11,082 |
| All | 2026-11-23 | 3,567 | 3,454–3,680 | -83,873 |
| All | 2026-11-30 | 3,567 | 3,441–3,693 | -83,873 |
| All | 2026-12-07 | 3,567 | 3,429–3,705 | -83,873 |
| All | 2026-12-14 | 3,567 | 3,418–3,717 | -83,873 |

Weekly prediction ranges use ±1.282 × weekly validation RMSE × √(1 + (horizon − 1) × smoothing weight²), with weight 1 for seasonal naive. This approximation assumes independent normal innovations. Only four weekly errors are available, so coverage is uncertain. Network errors are aggregated before computing the range.

For each city, expected contribution equals projected orders times historical contribution per order before store costs, less one week of enabled store costs. Totals use unrounded forecasts. Recent fee-waiver effects faded, so the future mix and margin could differ. Refit after each new week.
