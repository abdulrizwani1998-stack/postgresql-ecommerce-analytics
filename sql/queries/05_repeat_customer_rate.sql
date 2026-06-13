-- Q5. Repeat customer rate overall and by first-order year
WITH first_orders AS (
    SELECT
        customer_unique_id,
        MIN(order_purchase_timestamp) AS first_order_ts,
        COUNT(DISTINCT order_id) AS lifetime_orders
    FROM v_orders_enriched
    GROUP BY customer_unique_id
)
SELECT
    DATE_TRUNC('year', first_order_ts)::DATE AS cohort_year,
    COUNT(*) AS customers,
    ROUND(100.0 * AVG(CASE WHEN lifetime_orders > 1 THEN 1 ELSE 0 END), 1) AS repeat_customer_pct
FROM first_orders
GROUP BY 1
ORDER BY 1;
