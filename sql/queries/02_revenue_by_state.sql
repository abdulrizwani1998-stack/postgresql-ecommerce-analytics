-- Q2. Revenue by customer state (top 10)
SELECT
    customer_state,
    ROUND(SUM(order_value)::NUMERIC, 2) AS revenue,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(order_value)::NUMERIC, 2) AS avg_order_value
FROM v_orders_enriched
GROUP BY customer_state
ORDER BY revenue DESC
LIMIT 10;
