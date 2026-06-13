-- Q6. Top months by order volume
SELECT
    DATE_TRUNC('month', order_purchase_timestamp)::DATE AS month,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(order_value)::NUMERIC, 2) AS revenue
FROM v_orders_enriched
GROUP BY 1
ORDER BY orders DESC
LIMIT 6;
