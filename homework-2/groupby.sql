-- 1. Уникальные города, заканчивающиеся на 'burg', и страны
SELECT DISTINCT ship_city, ship_country
FROM orders
WHERE ship_city LIKE '%burg';

-- 2. Первые 10 заказов в страны, название которых начинается на 'P',
-- отсортированные по весу от большего к меньшему
SELECT order_id, customer_id, freight, ship_country
FROM orders
WHERE ship_country LIKE 'P%'
ORDER BY freight DESC
LIMIT 10;

-- 3. Имя, фамилия и телефон сотрудников, у которых не указан регион
SELECT first_name, last_name, home_phone
FROM employees
WHERE region IS NULL;

-- 4. Количество поставщиков в каждой стране
SELECT country, COUNT(*) AS suppliers_count
FROM suppliers
GROUP BY country
ORDER BY suppliers_count DESC;

-- 5. Суммарный вес заказов по странам, где регион отгрузки известен.
-- Оставляем страны с суммарным весом больше 2750
SELECT ship_country, SUM(freight) AS total_freight
FROM orders
WHERE ship_region IS NOT NULL
GROUP BY ship_country
HAVING SUM(freight) > 2750
ORDER BY total_freight DESC;

-- 6. Страны, в которых зарегистрированы заказчики, поставщики и сотрудники
SELECT country
FROM customers
WHERE country IS NOT NULL
INTERSECT
SELECT country
FROM suppliers
WHERE country IS NOT NULL
INTERSECT
SELECT country
FROM employees
WHERE country IS NOT NULL;

-- 7. Страны, в которых есть заказчики и поставщики, но нет сотрудников
(
    SELECT country
    FROM customers
    WHERE country IS NOT NULL
    INTERSECT
    SELECT country
    FROM suppliers
    WHERE country IS NOT NULL
)
EXCEPT
SELECT country
FROM employees
WHERE country IS NOT NULL;
