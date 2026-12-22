-- Equal eight-week windows. Daytime is 04:00 through 23:59:59 IST in both.
WITH daytime AS (
    SELECT d.customer_id,
           SUM(d.placed_ist < c.launch_ist) AS before_day,
           SUM(d.placed_ist >= c.launch_ist) AS after_day,
           SUM(CASE WHEN d.placed_ist < c.launch_ist THEN d.gmv ELSE 0 END) AS before_gmv
    FROM delivered d CROSS JOIN costs c
    WHERE d.hour_ist >= 4
      AND d.placed_ist >= datetime(c.launch_ist, '-56 days')
      AND d.placed_ist < datetime(c.launch_ist, '+56 days')
    GROUP BY d.customer_id
)
SELECT e.*, COALESCE(d.before_day, 0) AS before_day,
       COALESCE(d.after_day, 0) AS after_day, COALESCE(d.before_gmv, 0) AS before_gmv
FROM experiment e LEFT JOIN daytime d USING(customer_id)
ORDER BY e.customer_id;
