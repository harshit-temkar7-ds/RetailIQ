-- ============================================================
-- 04_customer_segmentation.sql
-- Customer segmentation, RFM, and CLV analysis
-- ============================================================

-- Customer KPI summary joined with profile
SELECT
    c.customer_id,
    c.name,
    c.segment,
    c.region,
    c.age,
    c.gender,
    COUNT(s.transaction_id)                           AS total_orders,
    ROUND(SUM(s.revenue), 2)                          AS total_revenue,
    ROUND(SUM(s.profit), 2)                           AS total_profit,
    ROUND(AVG(s.revenue), 2)                          AS avg_order_value,
    MIN(s.sale_date)                                  AS first_purchase,
    MAX(s.sale_date)                                  AS last_purchase
FROM customers c
LEFT JOIN sales s ON c.customer_id = s.customer_id
GROUP BY c.customer_id, c.name, c.segment, c.region, c.age, c.gender
ORDER BY total_revenue DESC
LIMIT 50;

-- Segment summary
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)                     AS customer_count,
    COUNT(s.transaction_id)                           AS total_orders,
    ROUND(SUM(s.revenue), 2)                          AS total_revenue,
    ROUND(AVG(s.revenue), 2)                          AS avg_order_value,
    ROUND(SUM(s.revenue) / COUNT(DISTINCT c.customer_id), 2) AS revenue_per_customer
FROM customers c
LEFT JOIN sales s ON c.customer_id = s.customer_id
GROUP BY c.segment
ORDER BY total_revenue DESC;

-- RFM scores (recency = days since last purchase, frequency = orders, monetary = total spend)
SELECT
    s.customer_id,
    c.name,
    c.segment,
    ROUND(JULIANDAY('2024-12-31') - JULIANDAY(MAX(s.sale_date))) AS recency_days,
    COUNT(s.transaction_id)                                        AS frequency,
    ROUND(SUM(s.revenue), 2)                                       AS monetary
FROM sales s
JOIN customers c ON s.customer_id = c.customer_id
GROUP BY s.customer_id, c.name, c.segment
ORDER BY monetary DESC
LIMIT 100;

-- Age group analysis
SELECT
    CASE
        WHEN c.age < 25 THEN 'Under 25'
        WHEN c.age BETWEEN 25 AND 34 THEN '25-34'
        WHEN c.age BETWEEN 35 AND 44 THEN '35-44'
        WHEN c.age BETWEEN 45 AND 54 THEN '45-54'
        ELSE '55+'
    END AS age_group,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(s.transaction_id)       AS orders,
    ROUND(SUM(s.revenue), 2)      AS total_revenue,
    ROUND(AVG(s.revenue), 2)      AS avg_order_value
FROM customers c
JOIN sales s ON c.customer_id = s.customer_id
GROUP BY age_group
ORDER BY total_revenue DESC;

-- Gender split
SELECT
    c.gender,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(s.transaction_id)       AS orders,
    ROUND(SUM(s.revenue), 2)      AS total_revenue,
    ROUND(AVG(s.revenue), 2)      AS avg_order_value
FROM customers c
JOIN sales s ON c.customer_id = s.customer_id
GROUP BY c.gender
ORDER BY total_revenue DESC;

-- Payment method preferences by segment
SELECT
    c.segment,
    s.payment_method,
    COUNT(*) AS orders,
    ROUND(SUM(s.revenue), 2) AS revenue
FROM sales s
JOIN customers c ON s.customer_id = c.customer_id
GROUP BY c.segment, s.payment_method
ORDER BY c.segment, revenue DESC;
