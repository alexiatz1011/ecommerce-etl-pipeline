-- QUERY 1: Top 10 Products by Gross Sales

SELECT
    p.stock_code,
    p.product_description,
    SUM(f.quantity) AS total_quantity,
    ROUND(SUM(f.total_amount), 2) AS gross_sales
FROM fact_sales f
JOIN dim_product p
    ON f.product_key = p.product_key
WHERE f.is_cancelled = FALSE
GROUP BY p.stock_code, p.product_description
ORDER BY gross_sales DESC
LIMIT 10;


-- QUERY 2: Monthly Sales Performance

SELECT
    d.year,
    d.month,
    COUNT(DISTINCT f.invoice) AS total_invoices,
    ROUND(
        SUM(CASE
            WHEN f.is_cancelled = FALSE
            THEN f.total_amount
            ELSE 0
        END), 2
    ) AS gross_sales,
    ROUND(SUM(f.total_amount), 2) AS net_sales
FROM fact_sales f
JOIN dim_date d
    ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;


-- QUERY 3: Cancellation Impact on Sales

SELECT
    d.year,
    COUNT(DISTINCT CASE
        WHEN f.is_cancelled = TRUE
        THEN f.invoice
    END) AS cancelled_invoices,
    ROUND(
        SUM(CASE
            WHEN f.is_cancelled = TRUE
            THEN ABS(f.total_amount)
            ELSE 0
        END), 2
    ) AS cancellation_amount,
    ROUND(
        SUM(CASE
            WHEN f.is_cancelled = FALSE
            THEN f.total_amount
            ELSE 0
        END), 2
    ) AS gross_sales,
    ROUND(SUM(f.total_amount), 2) AS net_sales
FROM fact_sales f
JOIN dim_date d
    ON f.date_key = d.date_key
GROUP BY d.year
ORDER BY d.year;