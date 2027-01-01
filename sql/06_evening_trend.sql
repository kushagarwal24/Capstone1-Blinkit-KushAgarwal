-- E3 (X3): Does the weekly fall come from more Evening orders, a worse Evening, or both?
WITH delivered AS (
    SELECT
        CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week,
        CASE WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN 1 ELSE 0 END AS is_evening,
        CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END AS on_time
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT
    week,
    COUNT(*) AS delivered_orders,
    ROUND(100.0 * AVG(is_evening), 2) AS evening_share_pct,
    ROUND(100.0 * AVG(CASE WHEN is_evening = 1 THEN on_time END), 2) AS evening_compliance_pct,
    ROUND(100.0 * AVG(CASE WHEN is_evening = 0 THEN on_time END), 2) AS other_compliance_pct,
    ROUND(100.0 * AVG(on_time), 2) AS compliance_pct
FROM delivered
GROUP BY week
ORDER BY week;
