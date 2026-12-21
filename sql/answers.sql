-- Q01 | Delivered orders after cleaning, all 16 weeks
SELECT COUNT(*) AS orders FROM delivered;

-- Q02 | Net GMV by city, ranked (₹)
WITH totals AS (
    SELECT city, ROUND(SUM(gmv - refunded), 2) AS net_gmv
    FROM launched GROUP BY city
)
SELECT RANK() OVER (ORDER BY net_gmv DESC) AS rank, city, net_gmv
FROM totals ORDER BY rank, city;

-- Q03 | Night share of orders
SELECT ROUND(100.0 * AVG(band = 'Night'), 2) AS share_pct
FROM launched;

-- Q04 | Average order value (₹)
SELECT band, ROUND(AVG(gmv), 2) AS aov
FROM launched GROUP BY band ORDER BY band DESC;

-- Q05 | On-time delivery rate
SELECT band, ROUND(100.0 * AVG(on_time), 2) AS on_time_pct
FROM launched GROUP BY band ORDER BY band DESC;

-- Q06 | Contribution margin per order (₹)
SELECT band, ROUND(SUM(cm) / SUM(orders), 2) AS cm_per_order
FROM economics GROUP BY band ORDER BY band DESC;

-- Q07 | Lowest night contribution margin per order (₹)
SELECT city, ROUND(cm / orders, 2) AS cm_per_order
FROM economics WHERE band = 'Night' AND orders > 0
ORDER BY cm / orders ASC LIMIT 1;

-- Q08 | Night customers who ordered at least twice at night
WITH buyers AS (
    SELECT customer_id, COUNT(*) AS n
    FROM launched WHERE band = 'Night' GROUP BY customer_id
)
SELECT ROUND(100.0 * AVG(n >= 2), 2) AS repeat_pct FROM buyers;

-- Q09 | Refunded GMV as a share of gross GMV
SELECT band, ROUND(100.0 * SUM(refunded) / SUM(gmv), 2) AS refund_pct
FROM launched GROUP BY band ORDER BY band DESC;

-- Q10 | Duplicate rows removed, all raw statuses
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicates
FROM raw_orders;

-- Q11 | UTC timestamps, all raw rows
SELECT COUNT(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z';

-- Q12 | Night orders per assigned user and relative lift
WITH users AS (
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
FROM rates;
