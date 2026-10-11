import sys
import logging
from pathlib import Path

# Allow Python to import files from src/
BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)
sys.path.insert(0, str(SRC_DIR))

from extract import extract_data
from transform import transform_data
from load import load_data, get_connection


# Configure logging
logging.basicConfig(
    filename=LOG_DIR / "etl.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


def run_pipeline():
    logging.info("ETL pipeline started")
    print("\n=== Automated Sales ETL Pipeline ===")

    try:
        # Step 1: Extract
        print("\nStep 1: Extracting data...")
        raw_df = extract_data()

        if raw_df is None or raw_df.empty:
            raise ValueError("Extraction returned no data.")

        logging.info("Extraction successful: %s rows", len(raw_df))

        # Step 2: Transform
        print("\nStep 2: Cleaning data...")
        clean_df = transform_data(raw_df)

        if clean_df is None or clean_df.empty:
            raise ValueError("Transformation returned no clean data.")

        logging.info("Transformation successful: %s rows", len(clean_df))

        # Step 3: Load
        print("\nStep 3: Loading data into MySQL...")
        success = load_data(clean_df)

        if not success:
            raise RuntimeError("Loading data into MySQL failed.")

        logging.info("Data loaded successfully")

        # Step 4: Generate a summary report
        print("\nStep 4: Generating sales summary...")

        connection = get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                SELECT
                    COUNT(*) AS total_records,
                    COUNT(DISTINCT order_id) AS total_orders,
                    SUM(quantity) AS items_sold,
                    SUM(total_amount) AS total_revenue
                FROM staging_sales
            """)

            result = cursor.fetchone()

            print("\n--- Sales Summary ---")
            print("Total records:", result[0])
            print("Total orders:", result[1])
            print("Items sold:", result[2])
            print("Total revenue: Rs.", result[3])

            logging.info(
                "Report generated: records=%s, orders=%s, "
                "items=%s, revenue=%s",
                result[0], result[1], result[2], result[3]
            )

        finally:
            cursor.close()
            connection.close()

        logging.info("ETL pipeline completed successfully")
        print("\nETL pipeline completed successfully!")

    except Exception as error:
        logging.exception("ETL pipeline failed")
        print("\nETL pipeline failed:", error)


if __name__ == "__main__":
    run_pipeline()