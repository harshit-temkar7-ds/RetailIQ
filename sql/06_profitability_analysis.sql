-- ============================================================
-- 06_profitability_analysis.sql
-- Profit margin deep-dives across all dimensions
-- ============================================================

-- Overall profitability
SELECT
    ROUND(SUM(revenue), 2)                        AS gross_revenue,
    ROUND(SUM(cost), 2)                           AS total_cost,
    ROUND(SUM(profit), 2)                         AS gross_profit,
    ROUND(SUM(discount_amount), 2)                AS total_discounts,
    ROUND(SUM(net_revenue), 2)                    AS net_revenue,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS gross_margin_pct,
    ROUND(SUM(profit) * 100.0 / SUM(net_revenue), 2) AS net_margin_pct
FROM sales;

-- Profitability by category
SELECT
    category,
    ROUND(SUM(revenue), 2)                        AS revenue,
    ROUND(SUM(cost), 2)                           AS cost,
    ROUND(SUM(profit), 2)                         AS profit,
    ROUND(AVG(profit_margin), 2)                  AS avg_margin_pct,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS effective_margin_pct
FROM sales
GROUP BY category
ORDER BY profit DESC;

-- Profitability by region
SELECT
    region,
    ROUND(SUM(revenue), 2)                        AS revenue,
    ROUND(SUM(profit), 2)                         AS profit,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS margin_pct,
    ROUND(AVG(discount_pct), 2)                   AS avg_discount_pct
FROM sales
GROUP BY region
ORDER BY margin_pct DESC;

-- Discount bucket profitability
SELECT
    CASE
        WHEN discount_pct = 0        THEN '0% (No discount)'
        WHEN discount_pct <= 10      THEN '1-10%'
        WHEN discount_pct <= 20      THEN '11-20%'
        WHEN discount_pct <= 30      THEN '21-30%'
        ELSE '30%+'
    END AS discount_bucket,
    COUNT(*)                                      AS orders,
    ROUND(SUM(revenue), 2)                        AS revenue,
    ROUND(SUM(profit), 2)                         AS profit,
    ROUND(AVG(profit_margin), 2)                  AS avg_margin_pct
FROM sales
GROUP BY discount_bucket
ORDER BY avg_margin_pct DESC;

-- Most and least profitable products (min 100 orders)
SELECT
    product_name,
    category,
    COUNT(*)                                      AS orders,
    ROUND(AVG(profit_margin), 2)                  AS avg_margin_pct,
    ROUND(SUM(profit), 2)                         AS total_profit,
    ROUND(SUM(revenue), 2)                        AS total_revenue
FROM sales
GROUP BY product_name, category
HAVING orders >= 100
ORDER BY avg_margin_pct DESC
LIMIT 15;

-- Profitability trend by quarter
SELECT
    sale_year,
    sale_quarter,
    ROUND(SUM(revenue), 2)                        AS revenue,
    ROUND(SUM(profit), 2)                         AS profit,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS margin_pct
FROM sales
GROUP BY sale_year, sale_quarter
ORDER BY sale_year, sale_quarter;
