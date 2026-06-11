-- ============================================================
-- 05_regional_analysis.sql
-- Regional and city-level sales analysis
-- ============================================================

-- Region summary
SELECT
    s.region,
    COUNT(DISTINCT s.customer_id)                     AS unique_customers,
    COUNT(s.transaction_id)                           AS total_orders,
    ROUND(SUM(s.revenue), 2)                          AS total_revenue,
    ROUND(SUM(s.profit), 2)                           AS total_profit,
    ROUND(AVG(s.revenue), 2)                          AS avg_order_value,
    ROUND(SUM(s.profit) * 100.0 / SUM(s.revenue), 2) AS profit_margin_pct,
    ROUND(SUM(s.revenue) * 100.0 / (SELECT SUM(revenue) FROM sales), 2) AS revenue_share_pct
FROM sales s
GROUP BY s.region
ORDER BY total_revenue DESC;

-- City level (top 20)
SELECT
    s.city,
    s.region,
    COUNT(s.transaction_id)    AS orders,
    ROUND(SUM(s.revenue), 2)   AS total_revenue,
    ROUND(AVG(s.revenue), 2)   AS avg_order_value
FROM sales s
GROUP BY s.city, s.region
ORDER BY total_revenue DESC
LIMIT 20;

-- Region × Category cross-tab
SELECT
    s.region,
    s.category,
    COUNT(*)                                          AS orders,
    ROUND(SUM(s.revenue), 2)                          AS revenue,
    ROUND(SUM(s.profit), 2)                           AS profit,
    ROUND(SUM(s.profit) * 100.0 / SUM(s.revenue), 2) AS margin_pct
FROM sales s
GROUP BY s.region, s.category
ORDER BY s.region, revenue DESC;

-- Monthly revenue by region (for trend lines)
SELECT
    s.region,
    s.sale_year,
    s.sale_month,
    ROUND(SUM(s.revenue), 2) AS revenue,
    COUNT(*)                 AS orders
FROM sales s
GROUP BY s.region, s.sale_year, s.sale_month
ORDER BY s.region, s.sale_year, s.sale_month;

-- Region return rates
SELECT
    region,
    COUNT(*)                                           AS total_orders,
    SUM(return_flag)                                   AS returns,
    ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2)     AS return_rate_pct
FROM sales
GROUP BY region
ORDER BY return_rate_pct DESC;
