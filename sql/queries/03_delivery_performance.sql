-- Q3. On-time delivery rate overall and by state
SELECT
    customer_state,
    COUNT(*) AS orders,
    ROUND(100.0 * AVG(CASE WHEN delivered_on_time THEN 1 ELSE 0 END), 1) AS on_time_pct,
    ROUND(AVG(
        EXTRACT(EPOCH FROM (order_delivered_customer_date - order_purchase_timestamp)) / 86400.0
    )::NUMERIC, 1) AS avg_delivery_days
FROM v_orders_enriched
WHERE order_delivered_customer_date IS NOT NULL
GROUP BY customer_state
ORDER BY on_time_pct DESC;
