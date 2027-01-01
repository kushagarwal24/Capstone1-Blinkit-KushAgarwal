-- A3: Is SLA compliance falling from week to week?
-- STRFTIME('%W') gives 44 to 47 for the four weeks, so 43 is subtracted to get weeks 1 to 4.
SELECT
    CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY week
ORDER BY week;
