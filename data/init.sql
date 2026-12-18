CREATE SCHEMA IF NOT EXISTS retail;

CREATE TABLE IF NOT EXISTS retail.user_purchase (
    customer_id INT,
    invoice_date DATE,
    quantity INT,
    unit_price NUMERIC(10, 2)
);

INSERT INTO retail.user_purchase (customer_id, invoice_date, quantity, unit_price) VALUES
    (101, '2026-12-01', 2, 15.50),
    (101, '2026-12-05', 1, 40.00),
    (102, '2026-12-03', 3, 12.00),
    (103, '2026-12-04', 1, 25.00),
    (104, '2026-12-06', 4, 9.99);
