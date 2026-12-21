# Zippto Night Owl · Answers

Orders placed from 28 September through 22 November 2026, IST. Q1, Q10 and Q11 use all 16 weeks. Night runs from 00:00 up to 04:00, excluding 04:00.

Expand **SQL** for the exact query. See [cleaning and cost calculations](sql/clean.sql) and [all 12 queries](sql/answers.sql).

<table>
<tr><th>#</th><th>Question</th><th>Answer</th><th>Query</th></tr>
<tr><td>1</td><td>Delivered orders after cleaning, all 16 weeks</td><td>316,981</td>
<td><details><summary>SQL</summary><pre><code>SELECT COUNT(*) AS orders FROM delivered;</code></pre></details></td></tr>
<tr><td>2</td><td>Net GMV by city, ranked (₹)</td><td>1. Bengaluru ₹32,123,771.74<br>2. Mumbai ₹29,164,027.49<br>3. Gurugram ₹17,017,372.66<br>4. Hyderabad ₹16,815,852.52</td>
<td><details><summary>SQL</summary><pre><code>WITH totals AS (
    SELECT city, ROUND(SUM(gmv - refunded), 2) AS net_gmv
    FROM launched GROUP BY city
)
SELECT RANK() OVER (ORDER BY net_gmv DESC) AS rank, city, net_gmv
FROM totals ORDER BY rank, city;</code></pre></details></td></tr>
<tr><td>3</td><td>Night share of orders</td><td>16.89%</td>
<td><details><summary>SQL</summary><pre><code>SELECT ROUND(100.0 * AVG(band = 'Night'), 2) AS share_pct
FROM launched;</code></pre></details></td></tr>
<tr><td>4</td><td>Average order value (₹)</td><td>Night ₹475.08<br>Day ₹575.30</td>
<td><details><summary>SQL</summary><pre><code>SELECT band, ROUND(AVG(gmv), 2) AS aov
FROM launched GROUP BY band ORDER BY band DESC;</code></pre></details></td></tr>
<tr><td>5</td><td>On-time delivery rate</td><td>Night 80.31%<br>Day 66.58%</td>
<td><details><summary>SQL</summary><pre><code>SELECT band, ROUND(100.0 * AVG(on_time), 2) AS on_time_pct
FROM launched GROUP BY band ORDER BY band DESC;</code></pre></details></td></tr>
<tr><td>6</td><td>Contribution margin per order (₹)</td><td>Night −₹21.52<br>Day ₹97.17</td>
<td><details><summary>SQL</summary><pre><code>SELECT band, ROUND(SUM(cm) / SUM(orders), 2) AS cm_per_order
FROM economics GROUP BY band ORDER BY band DESC;</code></pre></details></td></tr>
<tr><td>7</td><td>Lowest night contribution margin per order (₹)</td><td>Hyderabad −₹52.14</td>
<td><details><summary>SQL</summary><pre><code>SELECT city, ROUND(cm / orders, 2) AS cm_per_order
FROM economics WHERE band = 'Night' AND orders &gt; 0
ORDER BY cm / orders ASC LIMIT 1;</code></pre></details></td></tr>
<tr><td>8</td><td>Night customers who ordered at least twice at night</td><td>85.72%</td>
<td><details><summary>SQL</summary><pre><code>WITH buyers AS (
    SELECT customer_id, COUNT(*) AS n
    FROM launched WHERE band = 'Night' GROUP BY customer_id
)
SELECT ROUND(100.0 * AVG(n &gt;= 2), 2) AS repeat_pct FROM buyers;</code></pre></details></td></tr>
<tr><td>9</td><td>Refunded GMV as a share of gross GMV</td><td>Night 2.72%<br>Day 1.81%</td>
<td><details><summary>SQL</summary><pre><code>SELECT band, ROUND(100.0 * SUM(refunded) / SUM(gmv), 2) AS refund_pct
FROM launched GROUP BY band ORDER BY band DESC;</code></pre></details></td></tr>
<tr><td>10</td><td>Duplicate rows removed, all raw statuses</td><td>3,702</td>
<td><details><summary>SQL</summary><pre><code>SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicates
FROM raw_orders;</code></pre></details></td></tr>
<tr><td>11</td><td>UTC timestamps, all raw rows</td><td>102,224</td>
<td><details><summary>SQL</summary><pre><code>SELECT COUNT(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z';</code></pre></details></td></tr>
<tr><td>12</td><td>Night orders per assigned user and relative lift</td><td>Free delivery 0.746706<br>Control 0.650129<br>Lift +14.85%</td>
<td><details><summary>SQL</summary><pre><code>WITH users AS (
    SELECT a.experiment_group, a.customer_id, COUNT(o.order_id) AS n
    FROM assignments a LEFT JOIN launched o
      ON o.customer_id = a.customer_id AND o.band = 'Night'
    GROUP BY a.experiment_group, a.customer_id
), rates AS (
    SELECT AVG(CASE WHEN experiment_group = 'free_delivery' THEN n END) AS f,
           AVG(CASE WHEN experiment_group = 'control' THEN n END) AS c
    FROM users
)
SELECT ROUND(f, 6) AS free_delivery, ROUND(c, 6) AS control,
       ROUND(100.0 * (f / c - 1), 2) AS lift_pct
FROM rates;</code></pre></details></td></tr>
</table>

## Checks behind the answers

| Measure | Count |
|---|---:|
| Raw rows | 340,249 |
| UTC rows converted to IST | 102,224 |
| Raw city labels corrected from store ID | 102,359 |
| Duplicate copies removed | 3,702 |
| Distinct events | 336,547 |
| Test events removed | 900 |
| Non-test events | 335,647 |
| Non-test cancellations excluded | 8,661 |
| Refund events linked to deliveries | 10,005 |
| Delivered orders, all weeks | 316,981 |
| Delivered orders since launch | 173,726 |
| Night orders | 29,343 |
| Day orders | 144,383 |
| Enabled store-nights charged | 896 |
| Store-nights with no orders | 0 |
| Night customers | 8,968 |
| Repeat night customers | 7,687 |
| Assigned users / control | 20,902 |
| Assigned users / free_delivery | 21,098 |
| Night orders / control | 13,589 |
| Night orders / free_delivery | 15,754 |

## Contribution by city and time of day

All values except order counts are in rupees. Costs are shown as positive amounts. Totals use unrounded values.

| City | Band | Orders | Revenue after discounts and fees | Rider | Packaging | Store | Total margin | Margin/order |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Bengaluru | Night | 10,070 | 1,151,934.28 | 584,060.00 | 70,490.00 | 515,200.00 | -17,815.72 | -1.77 |
| Bengaluru | Day | 48,679 | 6,756,590.36 | 1,694,742.00 | 340,753.00 | 0.00 | 4,721,095.36 | 96.98 |
| Gurugram | Night | 5,239 | 590,355.05 | 303,862.00 | 36,673.00 | 515,200.00 | -265,379.95 | -50.65 |
| Gurugram | Day | 25,770 | 3,593,260.12 | 897,068.00 | 180,390.00 | 0.00 | 2,515,802.12 | 97.63 |
| Hyderabad | Night | 5,061 | 580,268.83 | 293,538.00 | 35,427.00 | 515,200.00 | -263,896.17 | -52.14 |
| Hyderabad | Day | 25,581 | 3,554,118.01 | 890,202.00 | 179,067.00 | 0.00 | 2,484,849.01 | 97.14 |
| Mumbai | Night | 8,973 | 1,014,023.42 | 520,434.00 | 62,811.00 | 515,200.00 | -84,421.58 | -9.41 |
| Mumbai | Day | 44,353 | 6,163,296.26 | 1,544,258.00 | 310,471.00 | 0.00 | 4,308,567.26 | 97.14 |
