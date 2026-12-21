-- 'Z' means UTC. Naive timestamps are already in India Standard Time.
-- Normalize before deduplication so cross-system copies compare equal.
CREATE TABLE normalized AS
SELECT r.order_id, r.customer_id, r.store_id, s.city,
       CASE WHEN r.created_at LIKE '%Z' THEN datetime(r.created_at, '+330 minutes')
            ELSE datetime(r.created_at) END AS placed_ist,
       r.status, r.is_test, r.gmv, r.discount, r.delivery_fee,
       r.promised_minutes, r.delivered_minutes, r.rider_id, r.promo_code
FROM raw_orders r LEFT JOIN stores s USING (store_id);

-- Fail if two records for an ID disagree after normalization.
CREATE TABLE events AS SELECT DISTINCT * FROM normalized;
CREATE UNIQUE INDEX event_id ON events(order_id);

-- Refund IDs have an extra -R. Retain the positive magnitude for subtraction.
CREATE TABLE refunds AS
SELECT substr(order_id, 1, length(order_id)-2) AS order_id, SUM(-gmv) AS refunded
FROM events
WHERE status = 'REFUNDED' AND is_test = 'False'
GROUP BY 1;
CREATE UNIQUE INDEX refund_id ON refunds(order_id);

CREATE TABLE delivered AS
SELECT e.order_id, e.customer_id, e.store_id, e.city, e.placed_ist,
       date(e.placed_ist) AS order_date,
       CAST(strftime('%H', e.placed_ist) AS INTEGER) AS hour_ist,
       e.gmv, e.discount, e.delivery_fee, coalesce(r.refunded, 0) AS refunded,
       e.delivered_minutes <= e.promised_minutes AS on_time
FROM events e LEFT JOIN refunds r USING (order_id)
WHERE e.status = 'DELIVERED' AND e.is_test = 'False';
CREATE UNIQUE INDEX delivered_id ON delivered(order_id);

CREATE TABLE launched AS
SELECT d.*, CASE WHEN hour_ist < 4 THEN 'Night' ELSE 'Day' END AS band,
       c.goods_margin * (d.gmv - d.discount) + d.delivery_fee AS revenue,
       h.rider_cost, c.packaging
FROM delivered d CROSS JOIN costs c LEFT JOIN rider_hours h USING (hour_ist)
WHERE d.placed_ist >= c.launch_ist;
CREATE INDEX night_customers ON launched(band, customer_id);

-- Use the last delivered order date, never a later refund posting date.
CREATE TABLE store_nights AS
WITH RECURSIVE calendar(dt) AS (
    SELECT date(launch_ist) FROM costs
    UNION ALL
    SELECT date(dt, '+1 day') FROM calendar
    WHERE dt < (SELECT MAX(order_date) FROM delivered)
), demand AS (
    SELECT store_id, order_date, COUNT(*) AS n
    FROM launched WHERE band = 'Night' GROUP BY store_id, order_date
)
SELECT s.city, s.store_id, dt AS order_date, coalesce(d.n, 0) AS orders,
       c.store_cost
FROM stores s CROSS JOIN calendar CROSS JOIN costs c
LEFT JOIN demand d ON d.store_id = s.store_id AND d.order_date = dt
WHERE s.night_enabled = 'True';

-- Aggregate costs separately so each store-night is charged exactly once.
-- The city rollup is equivalent to per-store-night allocation plus idle-night costs.
CREATE VIEW economics AS
WITH variable AS (
    SELECT city, band, COUNT(*) AS orders, SUM(revenue) AS revenue,
           SUM(rider_cost) AS rider, SUM(packaging) AS packaging
    FROM launched GROUP BY city, band
), fixed AS (
    SELECT city, 'Night' AS band, SUM(store_cost) AS store_cost
    FROM store_nights GROUP BY city
), segments AS (
    SELECT city, band FROM variable UNION SELECT city, band FROM fixed
)
SELECT city, band, coalesce(v.orders, 0) AS orders,
       coalesce(v.revenue, 0) AS revenue, coalesce(v.rider, 0) AS rider,
       coalesce(v.packaging, 0) AS packaging, coalesce(f.store_cost, 0) AS store_cost,
       coalesce(v.revenue - v.rider - v.packaging, 0) - coalesce(f.store_cost, 0) AS cm
FROM segments LEFT JOIN variable v USING(city, band)
LEFT JOIN fixed f USING(city, band);
