CREATE TABLE raw_orders (
    order_id TEXT NOT NULL, customer_id TEXT, store_id TEXT, rider_id TEXT,
    city TEXT, created_at TEXT NOT NULL, source_system TEXT, status TEXT,
    gmv REAL, discount REAL, delivery_fee REAL, promo_code TEXT,
    promised_minutes INTEGER, delivered_minutes REAL, is_test TEXT
);
CREATE TABLE stores (store_id TEXT PRIMARY KEY, city TEXT, night_enabled TEXT);
CREATE TABLE assignments (
    customer_id TEXT PRIMARY KEY, experiment_group TEXT, assigned_at TEXT
);
CREATE TABLE rider_hours (hour_ist INTEGER PRIMARY KEY, rider_cost REAL);
CREATE TABLE costs (launch_ist TEXT, goods_margin REAL, packaging REAL, store_cost REAL);
