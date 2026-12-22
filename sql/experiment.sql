-- Run after clean.sql and loading customers.csv. One row per assigned user.
CREATE UNIQUE INDEX store_day ON store_nights(store_id, order_date);
CREATE TABLE night_orders AS
SELECT o.customer_id, o.gmv, o.delivery_fee,
       o.revenue - o.rider_cost - o.packaging AS variable_cm,
       o.revenue - o.rider_cost - o.packaging - s.store_cost / s.orders AS allocated_cm,
       1 + CAST((julianday(o.order_date) - julianday(c.launch_ist)) / 7 AS INTEGER) AS week
FROM launched o CROSS JOIN costs c
JOIN store_nights s USING(store_id, order_date)
WHERE o.band = 'Night';

CREATE TABLE experiment AS
WITH totals AS (
    SELECT customer_id, COUNT(*) AS nights,
           SUM(gmv) AS gmv, SUM(delivery_fee) AS fees,
           SUM(variable_cm) AS variable_cm, SUM(allocated_cm) AS allocated_cm,
           SUM(week = 1) AS w1, SUM(week = 2) AS w2,
           SUM(week = 3) AS w3, SUM(week = 4) AS w4,
           SUM(week = 5) AS w5, SUM(week = 6) AS w6,
           SUM(week = 7) AS w7, SUM(week = 8) AS w8
    FROM night_orders GROUP BY customer_id
)
SELECT a.customer_id, a.experiment_group AS arm, u.city,
       julianday(c.launch_ist) - julianday(u.signup_date) AS tenure,
       COALESCE(t.nights, 0) AS nights, COALESCE(t.gmv, 0) AS gmv,
       COALESCE(t.fees, 0) AS fees, COALESCE(t.variable_cm, 0) AS variable_cm,
       COALESCE(t.allocated_cm, 0) AS allocated_cm,
       COALESCE(w1, 0) AS w1, COALESCE(w2, 0) AS w2,
       COALESCE(w3, 0) AS w3, COALESCE(w4, 0) AS w4,
       COALESCE(w5, 0) AS w5, COALESCE(w6, 0) AS w6,
       COALESCE(w7, 0) AS w7, COALESCE(w8, 0) AS w8
FROM assignments a CROSS JOIN costs c
LEFT JOIN customers u USING(customer_id)
LEFT JOIN totals t USING(customer_id);
