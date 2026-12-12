"""Загрузка исходных Northwind CSV в PostgreSQL согласно заданию."""

import csv
import os
from datetime import date
from pathlib import Path
from typing import Callable

import psycopg2
from psycopg2.extensions import connection as Connection
from psycopg2.extensions import cursor as Cursor


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "north_data"
def get_connection() -> Connection:
    """Открывает соединение с параметрами из окружения."""
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise RuntimeError(
            "Не задан DB_PASSWORD. Укажите пароль PostgreSQL "
            "в переменной окружения перед запуском."
        )

    return psycopg2.connect(
        dbname=os.getenv("DB_NAME", "analysis"),
        user=os.getenv("DB_USER", "simple"),
        password=password,
        host=os.getenv("DB_HOST", "sql_db"),
        port=os.getenv("DB_PORT", "5432"),
        connect_timeout=10,
    )


def read_csv(file_name: str) -> list[dict[str, str]]:
    """Читает CSV в UTF-8 (включая BOM) и проверяет наличие файла."""
    # Сначала ищем файл в штатной папке north_data, затем рядом с main.py.
    # Для совместимости допускаем расширение .txt, если одноимённого .csv нет.
    requested_path = Path(file_name)
    candidates = [DATA_DIR / requested_path, BASE_DIR / requested_path]
    if requested_path.suffix.lower() == ".csv":
        txt_name = requested_path.with_suffix(".txt")
        candidates.extend([DATA_DIR / txt_name, BASE_DIR / txt_name])

    file_path = next((path for path in candidates if path.is_file()), None)
    if file_path is None:
        searched = ", ".join(str(path) for path in candidates)
        raise FileNotFoundError(
            f"Не найден файл данных {file_name!r}. Проверены пути: {searched}. "
            "Положите исходные файлы в папку north_data рядом с main.py."
        )

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError(f"В файле {file_name} отсутствует заголовок CSV.")
        return list(reader)


def required(row: dict[str, str], field: str, file_name: str) -> str:
    """Возвращает обязательное непустое значение CSV."""
    value = row.get(field)
    if value is None or value.strip() == "":
        raise ValueError(
            f"В файле {file_name} найдено пустое обязательное поле {field!r}."
        )
    return value.strip()


def parse_date(value: str, field: str, file_name: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            f"Некорректная дата в {file_name}, поле {field}: {value!r}."
        ) from exc


def insert_rows(
    cur: Cursor,
    rows: list[dict[str, str]],
    file_name: str,
    query: str,
    values_factory: Callable[[dict[str, str]], tuple],
) -> int:
    """Вставляет записи по одной; RETURNING * обрабатывается для каждого INSERT."""
    inserted = 0
    for row_number, row in enumerate(rows, start=2):
        try:
            values = values_factory(row)
            cur.execute(query, values)
            # У каждого INSERT ... RETURNING * собственный набор результатов.
            # Его нужно прочитать до следующего execute на том же cursor.
            returned_rows = cur.fetchall()
            inserted += len(returned_rows)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(
                f"Ошибка в файле {file_name}, строка {row_number}: {exc}"
            ) from exc
    return inserted


def load_customers(cur: Cursor) -> int:
    file_name = "customers_data.csv"
    rows = read_csv(file_name)
    query = """
        INSERT INTO itresume19894.customers
            (customer_id, company_name, contact_name)
        VALUES (%s, %s, %s)
        ON CONFLICT (customer_id) DO NOTHING
        RETURNING *;
    """

    def values(row: dict[str, str]) -> tuple:
        customer_id = required(row, "customer_id", file_name)
        if len(customer_id) != 5:
            raise ValueError(
                f"customer_id должен содержать ровно 5 символов: {customer_id!r}"
            )
        return (
            customer_id,
            required(row, "company_name", file_name),
            required(row, "contact_name", file_name),
        )

    return insert_rows(cur, rows, file_name, query, values)


def load_employees(cur: Cursor) -> int:
    file_name = "employees_data.csv"
    rows = read_csv(file_name)
    query = """
        INSERT INTO itresume19894.employees
            (employee_id, first_name, last_name, title, birth_date, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (employee_id) DO NOTHING
        RETURNING *;
    """

    def values(row: dict[str, str]) -> tuple:
        notes = row.get("notes", "")
        return (
            int(required(row, "employee_id", file_name)),
            required(row, "first_name", file_name),
            required(row, "last_name", file_name),
            required(row, "title", file_name),
            parse_date(required(row, "birth_date", file_name), "birth_date", file_name),
            notes if notes and notes.strip() else None,
        )

    return insert_rows(cur, rows, file_name, query, values)


def load_orders(cur: Cursor) -> int:
    file_name = "orders_data.csv"
    rows = read_csv(file_name)
    query = """
        INSERT INTO itresume19894.orders
            (order_id, customer_id, employee_id, order_date, ship_city)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (order_id) DO NOTHING
        RETURNING *;
    """

    def values(row: dict[str, str]) -> tuple:
        customer_id = required(row, "customer_id", file_name)
        if len(customer_id) != 5:
            raise ValueError(
                f"customer_id должен содержать ровно 5 символов: {customer_id!r}"
            )
        return (
            int(required(row, "order_id", file_name)),
            customer_id,
            int(required(row, "employee_id", file_name)),
            parse_date(required(row, "order_date", file_name), "order_date", file_name),
            required(row, "ship_city", file_name),
        )

    return insert_rows(cur, rows, file_name, query, values)


def main() -> None:
    schema_path = BASE_DIR / "create_tables.sql"
    if not schema_path.is_file():
        raise FileNotFoundError(f"Не найден SQL-файл схемы: {schema_path}")

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(schema_path.read_text(encoding="utf-8"))

            # Сначала независимые таблицы, затем orders (внешние ключи).
            inserted_customers = load_customers(cur)
            conn.commit()
            cur.execute("SELECT * FROM itresume19894.customers ORDER BY customer_id;")
            conn.commit()
            res_customers = cur.fetchall()

            inserted_employees = load_employees(cur)
            conn.commit()
            cur.execute("SELECT * FROM itresume19894.employees ORDER BY employee_id;")
            conn.commit()
            res_employees = cur.fetchall()

            inserted_orders = load_orders(cur)
            conn.commit()
            cur.execute("SELECT * FROM itresume19894.orders ORDER BY order_id;")
            conn.commit()
            res_orders = cur.fetchall()

        print("Загрузка данных успешно завершена.")
        print(f"Новых заказчиков: {inserted_customers}; всего в таблице: {len(res_customers)}")
        print(f"Новых сотрудников: {inserted_employees}; всего в таблице: {len(res_employees)}")
        print(f"Новых заказов: {inserted_orders}; всего в таблице: {len(res_orders)}")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
