-- B1: At what time of day are orders late?
WITH delivered AS (
    SELECT
        delivery_minutes,
        CAST(STRFTIME('%H', order_ts) AS INTEGER) AS order_hour
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT
    CASE
        WHEN order_hour BETWEEN 7 AND 10 THEN '1 Morning'
        WHEN order_hour BETWEEN 11 AND 14 THEN '2 Midday'
        WHEN order_hour BETWEEN 15 AND 18 THEN '3 Afternoon'
        WHEN order_hour BETWEEN 19 AND 21 THEN '4 Evening'
        WHEN order_hour BETWEEN 22 AND 23 THEN '5 Night'
    END AS day_part,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM delivered
GROUP BY day_part
ORDER BY day_part;
