-- 1. Заказы, доставленные во Францию, Германию и Испанию
SELECT *
FROM orders
WHERE ship_country IN ('France', 'Germany', 'Spain');

-- 2. Уникальные страны и города доставки, сортировка по стране и городу
SELECT DISTINCT ship_country, ship_city
FROM orders
ORDER BY ship_country, ship_city;

-- 3. Среднее количество дней доставки в Германию
SELECT AVG(shipped_date - order_date) AS average_delivery_days
FROM orders
WHERE ship_country = 'Germany'
  AND shipped_date IS NOT NULL
  AND order_date IS NOT NULL;

-- 4. Минимальная и максимальная цена товаров, которые не сняты с продажи
SELECT
    MIN(unit_price) AS min_price,
    MAX(unit_price) AS max_price
FROM products
WHERE discontinued <> 1;

-- 5. Минимальная и максимальная цена товаров, которые не сняты с продажи
-- и которых на складе не меньше 20
SELECT
    MIN(unit_price) AS min_price,
    MAX(unit_price) AS max_price
FROM products
WHERE discontinued <> 1
  AND units_in_stock >= 20;
