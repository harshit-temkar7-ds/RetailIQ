-- ============================================================
-- 02_monthly_trends.sql
-- Monthly sales trends and seasonality analysis
-- ============================================================

-- Monthly revenue trend
SELECT
    sale_year,
    sale_month,
    ROUND(SUM(revenue), 2)                        AS monthly_revenue,
    ROUND(SUM(profit), 2)                         AS monthly_profit,
    COUNT(*)                                      AS orders,
    ROUND(AVG(revenue), 2)                        AS avg_order_value,
    ROUND(SUM(profit) * 100.0 / SUM(revenue), 2)  AS profit_margin_pct
FROM sales
GROUP BY sale_year, sale_month
ORDER BY sale_year, sale_month;

-- Month-over-month growth (using LAG via subquery)
SELECT
    curr.sale_year,
    curr.sale_month,
    curr.monthly_revenue,
    prev.monthly_revenue                                          AS prev_revenue,
    ROUND(
        (curr.monthly_revenue - prev.monthly_revenue) * 100.0
        / NULLIF(prev.monthly_revenue, 0), 2
    )                                                             AS mom_growth_pct
FROM (
    SELECT sale_year, sale_month,
           ROUND(SUM(revenue), 2) AS monthly_revenue
    FROM sales
    GROUP BY sale_year, sale_month
) curr
LEFT JOIN (
    SELECT sale_year, sale_month,
           ROUND(SUM(revenue), 2) AS monthly_revenue
    FROM sales
    GROUP BY sale_year, sale_month
) prev
  ON (curr.sale_year = prev.sale_year AND curr.sale_month = prev.sale_month + 1)
  OR (curr.sale_year = prev.sale_year + 1 AND curr.sale_month = 1 AND prev.sale_month = 12)
ORDER BY curr.sale_year, curr.sale_month;

-- Average revenue by month number (seasonality)
SELECT
    sale_month,
    ROUND(AVG(monthly_revenue), 2) AS avg_monthly_revenue
FROM (
    SELECT sale_year, sale_month,
           SUM(revenue) AS monthly_revenue
    FROM sales
    GROUP BY sale_year, sale_month
) t
GROUP BY sale_month
ORDER BY sale_month;

-- Weekend vs weekday revenue
SELECT
    CASE WHEN is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*)                   AS orders,
    ROUND(SUM(revenue), 2)     AS total_revenue,
    ROUND(AVG(revenue), 2)     AS avg_order_value
FROM sales
GROUP BY is_weekend;
