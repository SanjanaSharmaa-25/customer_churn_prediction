CREATE DATABASE ecommerce_churn;
USE ecommerce_churn;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    country VARCHAR(100),
    first_order_date DATE
);

CREATE TABLE products (
    stock_code VARCHAR(20) PRIMARY KEY,
    description VARCHAR(255),
    is_non_product BOOLEAN
);

CREATE TABLE orders (
    order_line_id INT AUTO_INCREMENT PRIMARY KEY,
    invoice VARCHAR(20),
    customer_id INT,
    stock_code VARCHAR(20),
    quantity INT,
    invoice_date DATETIME,
    price DECIMAL(10,2),
    is_cancellation BOOLEAN,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (stock_code) REFERENCES products(stock_code)
);
SHOW TABLES;
