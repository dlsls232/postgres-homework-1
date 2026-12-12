import csv
import os
from pathlib import Path

import psycopg2


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "north_data"


def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME", "north"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )


def read_csv(file_name):
    file_path = DATA_DIR / file_name

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load_employees(cursor):
    rows = read_csv("employees_data.csv")
    query = """
        INSERT INTO employees (
            employee_id, first_name, last_name, title, birth_date, notes
        )
        VALUES (
            %(employee_id)s, %(first_name)s, %(last_name)s,
            %(title)s, %(birth_date)s, %(notes)s
        )
        ON CONFLICT (employee_id) DO NOTHING;
    """
    cursor.executemany(query, rows)
    return len(rows)


def load_customers(cursor):
    rows = read_csv("customers_data.csv")
    query = """
        INSERT INTO customers (customer_id, company_name, contact_name)
        VALUES (%(customer_id)s, %(company_name)s, %(contact_name)s)
        ON CONFLICT (customer_id) DO NOTHING;
    """
    cursor.executemany(query, rows)
    return len(rows)


def load_orders(cursor):
    rows = read_csv("orders_data.csv")
    query = """
        INSERT INTO orders (
            order_id, customer_id, employee_id, order_date, ship_city
        )
        VALUES (
            %(order_id)s, %(customer_id)s, %(employee_id)s,
            %(order_date)s, %(ship_city)s
        )
        ON CONFLICT (order_id) DO NOTHING;
    """
    cursor.executemany(query, rows)
    return len(rows)


def main():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            schema_path = BASE_DIR / "create_tables.sql"
            cursor.execute(schema_path.read_text(encoding="utf-8"))

            employees_count = load_employees(cursor)
            customers_count = load_customers(cursor)
            orders_count = load_orders(cursor)

    print(f"Обработано сотрудников: {employees_count}")
    print(f"Обработано заказчиков: {customers_count}")
    print(f"Обработано заказов: {orders_count}")
    print("Загрузка данных завершена.")


if __name__ == "__main__":
    main()
