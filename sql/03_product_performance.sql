-- ============================================================
-- 03_product_performance.sql
-- Product & category level analytics
-- ============================================================

-- Revenue by category
SELECT
    category,
    COUNT(*)                                      AS orders,
    ROUND(SUM(quantity), 0)                       AS units_sold,
    ROUND(SUM(revenue), 2)                        AS total_revenue,
    ROUND(SUM(profit), 2)                         AS total_profit,
    ROUND(AVG(unit_price), 2)                     AS avg_unit_price,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS profit_margin_pct,
    ROUND(SUM(revenue) * 100.0 / (SELECT SUM(revenue) FROM sales), 2) AS revenue_share_pct
FROM sales
GROUP BY category
ORDER BY total_revenue DESC;

-- Top 20 products by revenue
SELECT
    product_name,
    category,
    COUNT(*)                                      AS orders,
    ROUND(SUM(quantity), 0)                       AS units_sold,
    ROUND(SUM(revenue), 2)                        AS total_revenue,
    ROUND(SUM(profit), 2)                         AS total_profit,
    ROUND(AVG(unit_price), 2)                     AS avg_price,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS profit_margin_pct
FROM sales
GROUP BY product_name, category
ORDER BY total_revenue DESC
LIMIT 20;

-- Category performance year-over-year
SELECT
    sale_year,
    category,
    ROUND(SUM(revenue), 2)   AS revenue,
    ROUND(SUM(profit), 2)    AS profit,
    COUNT(*)                 AS orders
FROM sales
GROUP BY sale_year, category
ORDER BY sale_year, revenue DESC;

-- Products with highest return rate
SELECT
    product_name,
    category,
    COUNT(*)                                         AS total_orders,
    SUM(return_flag)                                 AS returns,
    ROUND(SUM(return_flag) * 100.0 / COUNT(*), 2)   AS return_rate_pct,
    ROUND(SUM(revenue), 2)                           AS total_revenue
FROM sales
GROUP BY product_name, category
HAVING total_orders >= 50
ORDER BY return_rate_pct DESC
LIMIT 20;

-- Discount effectiveness by category
SELECT
    category,
    ROUND(AVG(discount_pct), 2)    AS avg_discount_pct,
    ROUND(SUM(discount_amount), 2) AS total_discount_given,
    ROUND(AVG(profit_margin), 2)   AS avg_profit_margin_pct,
    COUNT(*)                       AS discounted_orders
FROM sales
WHERE discount_pct > 0
GROUP BY category
ORDER BY total_discount_given DESC;
