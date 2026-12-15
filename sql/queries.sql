-- ============================================================
-- Retail Sales Analysis -- Core Business Questions
-- Table: orders_raw (one row per line item, uncleaned)
-- Note: every query below filters out cancellations (InvoiceNo
-- starting with 'C') and bad data-entry rows (Quantity <= 0 or
-- UnitPrice <= 0) at the query level, since revenue answers
-- must never include cancelled or corrupted orders.
-- ============================================================

-- Q1: Monthly revenue trend
SELECT
    strftime('%Y-%m', InvoiceDate)                  AS month,
    ROUND(SUM(Quantity * UnitPrice), 2)              AS revenue,
    COUNT(DISTINCT InvoiceNo)                        AS orders
FROM orders_raw
WHERE InvoiceNo NOT LIKE 'C%' AND Quantity > 0 AND UnitPrice > 0
GROUP BY month
ORDER BY month;

-- Q2: Top 10 products by revenue
SELECT
    Description,
    Category,
    ROUND(SUM(Quantity * UnitPrice), 2)              AS revenue,
    SUM(Quantity)                                    AS units_sold
FROM orders_raw
WHERE InvoiceNo NOT LIKE 'C%' AND Quantity > 0 AND UnitPrice > 0
GROUP BY Description, Category
ORDER BY revenue DESC
LIMIT 10;

-- Q3: Revenue by category
SELECT
    Category,
    ROUND(SUM(Quantity * UnitPrice), 2)              AS revenue,
    ROUND(100.0 * SUM(Quantity * UnitPrice) /
        (SELECT SUM(Quantity * UnitPrice) FROM orders_raw
         WHERE InvoiceNo NOT LIKE 'C%' AND Quantity > 0 AND UnitPrice > 0), 1) AS pct_of_total
FROM orders_raw
WHERE InvoiceNo NOT LIKE 'C%' AND Quantity > 0 AND UnitPrice > 0
GROUP BY Category
ORDER BY revenue DESC;

-- Q4: Revenue by country (note: Country still has messy casing here --
-- cleaned in step 03)
SELECT
    TRIM(UPPER(Country))                             AS country_norm,
    ROUND(SUM(Quantity * UnitPrice), 2)              AS revenue,
    COUNT(DISTINCT InvoiceNo)                        AS orders
FROM orders_raw
WHERE InvoiceNo NOT LIKE 'C%' AND Quantity > 0 AND UnitPrice > 0
GROUP BY country_norm
ORDER BY revenue DESC;

-- Q5: Average order value (AOV) overall
SELECT
    ROUND(SUM(Quantity * UnitPrice) * 1.0 / COUNT(DISTINCT InvoiceNo), 2) AS avg_order_value
FROM orders_raw
WHERE InvoiceNo NOT LIKE 'C%' AND Quantity > 0 AND UnitPrice > 0;

-- Q6: Repeat purchase rate (share of known customers with 2+ orders)
WITH customer_orders AS (
    SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS n_orders
    FROM orders_raw
    WHERE InvoiceNo NOT LIKE 'C%' AND Quantity > 0 AND UnitPrice > 0
      AND CustomerID IS NOT NULL
    GROUP BY CustomerID
)
SELECT
    COUNT(*)                                          AS known_customers,
    SUM(CASE WHEN n_orders >= 2 THEN 1 ELSE 0 END)    AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN n_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS repeat_rate_pct
FROM customer_orders;

-- Q7: Cancellation rate (share of invoices that were cancelled)
SELECT
    SUM(CASE WHEN InvoiceNo LIKE 'C%' THEN 1 ELSE 0 END) * 1.0
        / COUNT(DISTINCT InvoiceNo) * 100                AS cancellation_rate_pct
FROM (SELECT DISTINCT InvoiceNo FROM orders_raw);
