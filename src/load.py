
import mysql.connector
from pathlib import Path
from decimal import Decimal

from extract import extract_data
from transform import transform_data


# Update this password to your own local MySQL password.
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "150720",
    "database": "sales_etl"
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def load_data(df):
    if df is None or df.empty:
        print("No data to load.")
        return False

    insert_query = """
        INSERT INTO staging_sales (
            order_id,
            customer_id,
            product_id,
            quantity,
            unit_price,
            order_date,
            total_amount
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    records = [
        (
            int(row.order_id),
            int(row.customer_id),
            int(row.product_id),
            int(row.quantity),
            Decimal(str(row.unit_price)),
            row.order_date.to_pydatetime(),
            Decimal(str(row.total_amount))
        )
        for row in df.itertuples(index=False)
    ]

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # Refresh the staging table on each run.
        cursor.execute("TRUNCATE TABLE staging_sales")

        cursor.executemany(insert_query, records)
        connection.commit()

        print(f"Successfully loaded {cursor.rowcount} rows.")
        return True

    except mysql.connector.Error as error:
        if connection and connection.is_connected():
            connection.rollback()

        print("Database loading error:", error)
        return False

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    raw_df = extract_data()

    if raw_df is not None:
        clean_df = transform_data(raw_df)
        load_data(clean_df)
