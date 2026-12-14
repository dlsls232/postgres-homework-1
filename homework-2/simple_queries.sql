-- 1. Имя контакта и город заказчика
SELECT contact_name, city
FROM customers;

-- 2. Идентификатор заказа и количество дней между оформлением и отгрузкой
SELECT
    order_id,
    shipped_date - order_date AS days_to_ship
FROM orders;

-- 3. Все города, в которых зарегистрированы заказчики, без повторений
SELECT DISTINCT city
FROM customers;

-- 4. Количество заказов
SELECT COUNT(*) AS orders_count
FROM orders;

-- 5. Количество стран, в которые отправлялись заказы
SELECT COUNT(DISTINCT ship_country) AS countries_count
FROM orders;
