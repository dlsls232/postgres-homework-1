# Домашнее задание: работа с PostgreSQL

Проект загружает данные из CSV-файлов в базу данных PostgreSQL `north`.

## Что находится в проекте

- `create_tables.sql` — создание таблиц и связей между ними.
- `main.py` — подключение к базе данных и загрузка CSV.
- `north_data/` — исходные файлы с данными.
- `requirements.txt` — зависимости Python.
- `.env.example` — пример настроек подключения.

## Подготовка базы данных

1. Установить PostgreSQL и запустить сервер.
2. В pgAdmin или через psql создать базу данных с именем `north`.
3. Открыть базу `north`, открыть Query Tool и выполнить содержимое файла `create_tables.sql`.

## Запуск

Установить зависимости:

```bash
python -m pip install -r requirements.txt
```

Задать параметры подключения через переменные окружения. Например, в PowerShell:

```powershell
$env:DB_NAME="north"
$env:DB_USER="postgres"
$env:DB_PASSWORD="ваш_пароль"
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
```

Запустить загрузку:

```bash
python main.py
```

Скрипт берёт CSV-файлы из папки `north_data`. Сначала загружаются сотрудники и заказчики, затем заказы, чтобы не нарушать внешние ключи. Повторный запуск не добавляет дубликаты.

## Проверка

В Query Tool можно выполнить:

```sql
SELECT COUNT(*) FROM employees;
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM orders;
```

Также можно посмотреть несколько строк:

```sql
SELECT * FROM orders LIMIT 10;
```
