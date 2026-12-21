-- The first two corrections overlap. Exclusions follow in sequence.
SELECT 'Raw rows' AS measure, COUNT(*) AS n FROM raw_orders
UNION ALL SELECT 'UTC rows converted to IST', COUNT(*) FROM raw_orders WHERE created_at LIKE '%Z'
UNION ALL SELECT 'Raw city labels corrected from store ID', COUNT(*)
  FROM raw_orders r JOIN stores s USING(store_id) WHERE r.city <> s.city
UNION ALL SELECT 'Duplicate copies removed', COUNT(*) - COUNT(DISTINCT order_id) FROM raw_orders
UNION ALL SELECT 'Distinct events', COUNT(*) FROM events
UNION ALL SELECT 'Test events removed', COUNT(*) FROM events WHERE is_test = 'True'
UNION ALL SELECT 'Non-test events', COUNT(*) FROM events WHERE is_test = 'False'
UNION ALL SELECT 'Non-test cancellations excluded', COUNT(*) FROM events WHERE is_test = 'False' AND status = 'CANCELLED'
UNION ALL SELECT 'Refund events linked to deliveries', COUNT(*) FROM events WHERE is_test = 'False' AND status = 'REFUNDED'
UNION ALL SELECT 'Delivered orders, all weeks', COUNT(*) FROM delivered
UNION ALL SELECT 'Delivered orders since launch', COUNT(*) FROM launched
UNION ALL SELECT 'Night orders', COUNT(*) FROM launched WHERE band = 'Night'
UNION ALL SELECT 'Day orders', COUNT(*) FROM launched WHERE band = 'Day'
UNION ALL SELECT 'Enabled store-nights charged', COUNT(*) FROM store_nights
UNION ALL SELECT 'Store-nights with no orders', COUNT(*) FROM store_nights WHERE orders = 0
UNION ALL SELECT 'Night customers', COUNT(DISTINCT customer_id) FROM launched WHERE band = 'Night'
UNION ALL SELECT 'Repeat night customers', COUNT(*) FROM (
  SELECT customer_id FROM launched WHERE band = 'Night' GROUP BY customer_id HAVING COUNT(*) >= 2
)
UNION ALL SELECT 'Assigned users / ' || experiment_group, COUNT(*) FROM assignments GROUP BY experiment_group
UNION ALL SELECT 'Night orders / ' || experiment_group, COUNT(*) FROM launched
  JOIN assignments USING(customer_id) WHERE band = 'Night' GROUP BY experiment_group;
