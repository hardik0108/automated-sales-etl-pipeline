
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FILE_PATH = BASE_DIR / "data" / "my_sales.csv"

def extract_data():
    try:
        df = pd.read_csv(
            FILE_PATH,
            parse_dates=["order_date"]
        )

        print("Data extracted successfully!")
        print("Shape:", df.shape)
        print(df.head())

        return df

    except FileNotFoundError:
        print("Error: CSV file not found.")
        return None

    except Exception as e:
        print("Extraction failed:", e)
        return None


if __name__ == "__main__":
    sales_df = extract_data()