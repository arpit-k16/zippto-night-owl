# Did free delivery pay for itself?

**Keep the standard fee while testing a smaller, targeted offer.** Free delivery lifted night orders per assigned user by 14.85%, but reduced contribution before store costs by ₹12.48 per assigned user. The conversion difference was uncertain, and the order gap narrowed over time.

The trial ran from 28 September to 22 November 2026. All 42,000 assigned customers stay in their original groups, including those with zero purchases. Night covers 00:00 to just before 04:00 IST. Only delivered orders count.

## Eight-week outcomes

| Night metric | Free delivery | Control | Difference | 95% CI for difference | p |
|---|---:|---:|---:|---:|---:|
| Orders per assigned user | 0.746706 | 0.650129 | +0.096577 | [+0.066960, +0.126193] | <0.001 |
| Conversion (%, gap in percentage points) | 21.53 | 21.18 | +0.35 | [-0.43, +1.14] | 0.377 |
| AOV (₹) | 475.54 | 474.54 | +0.99 | [-4.13, +6.22] | 0.710 |
| Fees per assigned user (₹) | 0.00 | 16.25 | -16.25 | [-16.75, -15.76] | <0.001 |
| Contribution before store costs per assigned user (₹) | 27.82 | 40.30 | -12.48 | [-14.16, -10.80] | <0.001 |
| Allocated contribution per assigned user (₹) | -24.58 | -5.41 | -19.17 | [-20.50, -17.84] | <0.001 |
| Allocated contribution per order (₹) | -32.91 | -8.31 | -24.60 | [-26.19, -22.98] | <0.001 |

4,542 free-delivery buyers placed 15,754 orders. 4,426 control buyers placed 13,589. That is 3.47 versus 3.07 orders per buyer. This conditional comparison is descriptive because buying is a post-assignment choice.

![Conversion by arm](../charts/conversion_comparison.png)

### Where the money went

Extra merchandise margin after rider and packaging costs generated ₹3.78 per assigned user. Lost delivery fees cost ₹16.25 per user. We calculate the net change before rounding. Use the difference to judge the offer while the same stores remain open. Longer-term retention and capacity changes are outside this estimate.

Allocated margin also charges ₹2,300 per enabled store-night, shared equally among its orders. All 896 nights had demand. Allocations reconcile to the [full night loss](../ANSWERS.md). The higher-volume arm absorbs more shared costs. Those estimates hold observed cost allocations fixed and should not be extrapolated to the cost of a full rollout.

![Financial comparisons](../charts/confidence_intervals.png)

## Did the effect last?

![Weekly order effect](../charts/weekly_lift.png)

| Week | Free orders/user | Control orders/user | Difference | 95% CI | p | Relative lift |
|---|---:|---:|---:|---:|---:|
| 1 | 0.10840 | 0.07937 | +0.02903 | [+0.02224, +0.03582] | <0.001 | +36.57% |
| 2 | 0.10034 | 0.07889 | +0.02145 | [+0.01491, +0.02799] | <0.001 | +27.19% |
| 3 | 0.09536 | 0.08511 | +0.01025 | [+0.00365, +0.01685] | 0.002 | +12.05% |
| 4 | 0.09044 | 0.07904 | +0.01140 | [+0.00511, +0.01769] | <0.001 | +14.42% |
| 5 | 0.08830 | 0.08014 | +0.00817 | [+0.00185, +0.01448] | 0.011 | +10.19% |
| 6 | 0.09167 | 0.08148 | +0.01019 | [+0.00381, +0.01657] | 0.002 | +12.51% |
| 7 | 0.08797 | 0.08186 | +0.00611 | [-0.00031, +0.01253] | 0.062 | +7.47% |
| 8 | 0.08423 | 0.08425 | -0.00002 | [-0.00632, +0.00627] | 0.994 | -0.03% |

The weekly gap changed by **-0.0119 orders per user** from weeks 1–4 to weeks 5–8 (95% CI [-0.0159, -0.0079], p <0.001). This compares each user’s late weekly average with their early average, then compares those changes between arms. The decline is consistent with novelty wearing off. Eight weeks cannot identify the cause or establish lasting habits.

## Assignment checks

Free delivery includes 21,098 customers and control includes 20,902. The exact 50/50 split test gives p = 0.341. The city mix chi-square test gives p = 0.492. All assignments date to launch. Each customer appears once.

| Baseline measure | Free delivery | Control | Standardized difference |
|---|---:|---:|---:|
| Tenure in days | 253.617 | 256.569 | -0.026 |
| Prior day orders | 3.408 | 3.414 | -0.002 |
| Prior day GMV (₹) | 1,961.779 | 1,972.911 | -0.006 |
| Bengaluru (%) | 34.387 | 34.059 | +0.007 |
| Gurugram (%) | 17.675 | 18.171 | -0.013 |
| Hyderabad (%) | 17.665 | 17.850 | -0.005 |
| Mumbai (%) | 30.273 | 29.921 | +0.008 |

The measured differences are small. Balance on observed measures cannot rule out hidden differences or interference through shared stores.

## Do night customers order more during the day?

The 8,968 night buyers and 33,032 other assigned customers placed almost the same number of daytime orders after launch. Both eight-week windows count orders from 04:00 to midnight IST, including zeros.

| Daytime orders per customer | Night buyers | No night purchase | Gap | 95% CI | p |
|---|---:|---:|---:|---:|---:|
| Before launch | 3.454 | 3.399 | +0.055 | [-0.016, +0.126] | 0.130 |
| Since launch | 3.439 | 3.437 | +0.002 | [-0.069, +0.073] | 0.960 |
| Change from baseline | -0.015 | 0.038 | -0.053 | [-0.114, +0.008] | 0.089 |

Comparing each customer with their own baseline accounts for differences in prior order frequency. Customers chose when to shop, so these cohort differences cannot establish whether night delivery displaced daytime demand.

### Did the randomized offer change daytime orders?

| Daytime orders per assignee | Free delivery | Control | Gap | 95% CI | p |
|---|---:|---:|---:|---:|---:|
| Since launch | 3.454 | 3.421 | +0.033 | [-0.026, +0.091] | 0.275 |
| Change from baseline | 0.046 | 0.007 | +0.039 | [-0.011, +0.089] | 0.125 |

The post-launch interval includes zero. The trial provides no clear evidence of daytime displacement from the fee waiver. Both arms had night access, so the effect of launching night service itself remains unknown.

## How to read the estimates

- Trial differences subtract control from free delivery. Lift divides the order-rate difference by the control rate. The weekly chart scales differences by 100.
- Conversion means at least one night delivery. Its pooled two-proportion z test uses an unpooled 95% interval. Other customer means use Welch tests and intervals.
- AOV and allocated margin per order divide group totals by group orders. Intervals use 4,000 customer bootstrap samples within arms (seed 20261222). We report percentile bounds and two-sided normal tests using bootstrap standard errors.
- The main volume comparison is orders per assigned user. All p-values are two-sided and unadjusted. Treat secondary and weekly comparisons as exploratory. Shared stores and riders could make customer outcomes dependent.
- [Experiment SQL](../sql/experiment.sql) · [Daytime SQL](../sql/customer_behavior.sql) · [Statistical methods](../analysis/estimates.py) · [Reproduction instructions](../README.md)
