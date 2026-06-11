-- ============================================================
-- 01_revenue_analysis.sql
-- Overall and yearly revenue analytics
-- ============================================================

-- Total revenue, profit, orders
SELECT
    COUNT(*)                                    AS total_orders,
    ROUND(SUM(revenue), 2)                      AS total_revenue,
    ROUND(SUM(profit), 2)                       AS total_profit,
    ROUND(SUM(discount_amount), 2)              AS total_discount,
    ROUND(AVG(revenue), 2)                      AS avg_order_value,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2) AS profit_margin_pct
FROM sales;

-- Revenue by year
SELECT
    sale_year,
    COUNT(*)                                      AS orders,
    ROUND(SUM(revenue), 2)                        AS total_revenue,
    ROUND(SUM(profit), 2)                         AS total_profit,
    ROUND(AVG(revenue), 2)                        AS avg_order_value,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS profit_margin_pct
FROM sales
GROUP BY sale_year
ORDER BY sale_year;

-- Revenue by year and quarter
SELECT
    sale_year,
    sale_quarter,
    ROUND(SUM(revenue), 2)  AS revenue,
    ROUND(SUM(profit), 2)   AS profit,
    COUNT(*)                AS orders
FROM sales
GROUP BY sale_year, sale_quarter
ORDER BY sale_year, sale_quarter;

-- Daily revenue (last 90 days equivalent — all data)
SELECT
    sale_date,
    ROUND(SUM(revenue), 2)  AS daily_revenue,
    ROUND(SUM(profit), 2)   AS daily_profit,
    COUNT(*)                AS orders
FROM sales
GROUP BY sale_date
ORDER BY sale_date;
