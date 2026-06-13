-- Q1. Monthly revenue trend with month-over-month growth
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', order_purchase_timestamp)::DATE AS month,
        SUM(item_revenue) AS revenue,
        COUNT(DISTINCT order_id) AS orders
    FROM v_orders_enriched
    GROUP BY 1
)
SELECT
    month,
    ROUND(revenue::NUMERIC, 2) AS revenue,
    orders,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
        / NULLIF(LAG(revenue) OVER (ORDER BY month), 0),
        1
    ) AS mom_growth_pct
FROM monthly
ORDER BY month;
