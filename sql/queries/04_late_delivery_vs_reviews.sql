-- Q4. Late delivery impact on review scores
SELECT
    CASE WHEN delivered_on_time THEN 'On time' ELSE 'Late' END AS delivery_bucket,
    COUNT(*) AS orders,
    ROUND(AVG(avg_review_score)::NUMERIC, 2) AS avg_review_score
FROM v_orders_enriched
WHERE avg_review_score IS NOT NULL
  AND order_delivered_customer_date IS NOT NULL
GROUP BY 1
ORDER BY 1;
