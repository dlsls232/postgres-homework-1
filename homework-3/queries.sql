-- 1. Заказы клиентов из Лондона, которые обслуживают сотрудники из Лондона
-- и которые доставляет компания United Package.

SELECT
    c.company_name AS customer,
    CONCAT(e.first_name, ' ', e.last_name) AS employee
FROM customers AS c
JOIN orders AS o
    ON o.customer_id = c.customer_id
JOIN employees AS e
    ON e.employee_id = o.employee_id
JOIN shippers AS s
    ON s.shipper_id = o.ship_via
WHERE c.city = 'London'
  AND e.city = 'London'
  AND s.company_name = 'United Package';


-- 2. Продукты из категорий Dairy Products и Condiments,
-- которые не сняты с продажи и которых осталось меньше 25.

SELECT
    p.product_name,
    p.units_in_stock,
    s.contact_name,
    s.phone
FROM products AS p
JOIN suppliers AS s
    ON s.supplier_id = p.supplier_id
JOIN categories AS c
    ON c.category_id = p.category_id
WHERE p.discontinued = 0
  AND p.units_in_stock < 25
  AND c.category_name IN ('Dairy Products', 'Condiments')
ORDER BY p.units_in_stock;


-- 3. Заказчики, которые не сделали ни одного заказа.

SELECT
    c.company_name
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.customer_id = c.customer_id
);


-- 4. Уникальные названия продуктов, которые заказывали в количестве 10 единиц.
-- Используется подзапрос для отбора идентификаторов продуктов.

SELECT DISTINCT
    p.product_name
FROM products AS p
WHERE p.product_id IN (
    SELECT od.product_id
    FROM order_details AS od
    WHERE od.quantity = 10
);
