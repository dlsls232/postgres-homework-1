# Домашнее задание: Python + PostgreSQL

Проект загружает предоставленные CSV-файлы Northwind в PostgreSQL в схему
`itresume19894`. Исходные CSV не изменялись.

## Структура

- `main.py` — подключение и загрузка данных.
- `create_tables.sql` — таблицы, ограничения и внешние ключи.
- `north_data/customers_data.csv` — заказчики.
- `north_data/employees_data.csv` — сотрудники.
- `north_data/orders_data.csv` — заказы.
- `.env.example` — шаблон параметров подключения.
- `requirements.txt` — зависимость psycopg2.

## Настройки подключения

Параметры по умолчанию соответствуют условию задания:

| Переменная | Значение по умолчанию |
|---|---|
| DB_HOST | `sql_db` |
| DB_PORT | `5432` |
| DB_NAME | `analysis` |
| DB_USER | `simple` |
| DB_PASSWORD | задаётся отдельно |

Пароль не хранится в репозитории. Получите его из исходного условия задания
и задайте в переменной окружения `DB_PASSWORD`.

## Запуск в Windows PowerShell

1. Установите Python 3.10+.
2. Распакуйте проект и откройте PowerShell в папке проекта.
3. Создайте виртуальное окружение и установите зависимости:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

4. Задайте пароль и при необходимости переопределите параметры подключения:

```powershell
$env:DB_PASSWORD = "ПАРОЛЬ_ИЗ_УСЛОВИЯ"
# При необходимости:
# $env:DB_HOST = "sql_db"
# $env:DB_PORT = "5432"
# $env:DB_NAME = "analysis"
# $env:DB_USER = "simple"
```

5. Запустите:

```powershell
py main.py
```

Скрипт сам выполняет `create_tables.sql`; вручную запускать SQL-файл
предварительно не требуется. Схема `itresume19894` должна существовать
в базе и быть доступна пользователю подключения.

## Что обеспечивает скрипт

- Все SQL-обращения используют полные имена `itresume19894.table_name`.
- Таблицы соответствуют типам, длинам и NOT NULL из задания.
- Сотрудники и заказчики загружаются до заказов, чтобы соблюсти внешние ключи.
- Каждая строка вставляется отдельным параметризованным INSERT с `RETURNING *`.
- Результат каждого `RETURNING` читается до следующего запроса на cursor.
- `ON CONFLICT DO NOTHING` позволяет безопасно повторить запуск без дублей.
- Даты разбираются явно; пустое необязательное поле notes передаётся как SQL NULL.
- При ошибке транзакция откатывается, соединение закрывается.

## Проверка после запуска

Выполните в Query Tool:

```sql
SELECT COUNT(*) FROM itresume19894.customers;
SELECT COUNT(*) FROM itresume19894.employees;
SELECT COUNT(*) FROM itresume19894.orders;

SELECT *
FROM itresume19894.orders
ORDER BY order_id
LIMIT 10;
```

Для проверки внешних ключей:

```sql
SELECT COUNT(*) AS orders_without_customer
FROM itresume19894.orders o
LEFT JOIN itresume19894.customers c USING (customer_id)
WHERE c.customer_id IS NULL;

SELECT COUNT(*) AS orders_without_employee
FROM itresume19894.orders o
LEFT JOIN itresume19894.employees e USING (employee_id)
WHERE e.employee_id IS NULL;
```

Оба последних запроса должны вернуть 0.
