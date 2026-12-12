-- Таблицы учебного проекта в схеме, указанной в задании.
CREATE SCHEMA IF NOT EXISTS itresume19894;

-- Все внешние ключи ссылаются на полные имена таблиц.

CREATE TABLE IF NOT EXISTS itresume19894.customers (
    customer_id VARCHAR(5) PRIMARY KEY
        CHECK (char_length(customer_id) = 5),
    company_name VARCHAR(100) NOT NULL,
    contact_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS itresume19894.employees (
    employee_id INTEGER PRIMARY KEY,
    first_name VARCHAR(25) NOT NULL,
    last_name VARCHAR(35) NOT NULL,
    title VARCHAR(100) NOT NULL,
    birth_date DATE NOT NULL,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS itresume19894.orders (
    order_id INTEGER PRIMARY KEY,
    customer_id VARCHAR(5) NOT NULL
        REFERENCES itresume19894.customers(customer_id),
    employee_id INTEGER NOT NULL
        REFERENCES itresume19894.employees(employee_id),
    order_date DATE NOT NULL,
    ship_city VARCHAR(100) NOT NULL
);
