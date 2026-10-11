use sales_etl;

select * from staging_sales;

SELECT COUNT(*) AS total_records
FROM staging_sales;

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_items_sold,
    SUM(total_amount) AS total_revenue
FROM staging_sales;

SELECT
    p.product_name,
    SUM(s.quantity) AS quantity_sold,
    SUM(s.total_amount) AS revenue
FROM staging_sales s
LEFT JOIN products p
    ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY revenue DESC;

SELECT
    DATE(order_date) AS sales_date,
    SUM(total_amount) AS daily_revenue
FROM staging_sales
GROUP BY DATE(order_date)
ORDER BY sales_date;

SELECT
    c.customer_name,
    SUM(s.total_amount) AS total_spent,
    COUNT(DISTINCT s.order_id) AS total_orders
FROM staging_sales s
LEFT JOIN customers c
    ON s.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name
ORDER BY total_spent DESC;

SELECT
    p.category,
    SUM(s.quantity) AS items_sold,
    SUM(s.total_amount) AS revenue
FROM staging_sales s
LEFT JOIN products p
    ON s.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC;


