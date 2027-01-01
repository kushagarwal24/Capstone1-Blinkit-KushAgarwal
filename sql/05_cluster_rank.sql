-- B2: Which dark-store cluster has the worst late rate inside each city?
WITH cluster_totals AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
)
SELECT
    city,
    cluster,
    delivered_orders,
    late_orders,
    ROUND(100.0 - 100.0 * late_orders / delivered_orders, 2) AS compliance_pct,
    DENSE_RANK() OVER (PARTITION BY city ORDER BY 1.0 * late_orders / delivered_orders DESC) AS worst_rank
FROM cluster_totals
ORDER BY city, worst_rank;
