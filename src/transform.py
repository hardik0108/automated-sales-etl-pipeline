
import pandas as pd
from extract import extract_data

def transform_data(df):
    if df is None:
        return None

    df = df.copy()
    original_count = len(df)

    # Remove exact duplicate records
    df = df.drop_duplicates()

    # Convert numeric columns safely
    numeric_cols = [
        "order_id", "customer_id", "product_id",
        "quantity", "unit_price"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    # Convert dates, marking invalid dates as NaT
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )

    # Remove missing and invalid values
    required = numeric_cols + ["order_date"]
    df = df.dropna(subset=required)

    # IDs and quantity must be whole numbers
    integer_cols = [
        "order_id", "customer_id",
        "product_id", "quantity"
    ]

    for col in integer_cols:
        df = df[df[col] % 1 == 0]

    # Apply business validation rules
    df = df[
        (df["order_id"] > 0) &
        (df["customer_id"] > 0) &
        (df["product_id"] > 0) &
        (df["quantity"] > 0) &
        (df["unit_price"] >= 0)
    ].copy()

    # Convert whole-number columns to integers
    for col in integer_cols:
        df[col] = df[col].astype("int64")

    # Calculate sales amount
    df["total_amount"] = (
        df["quantity"] * df["unit_price"]
    ).round(2)

    # Reset index after cleaning
    df = df.reset_index(drop=True)

    print("Original rows:", original_count)
    print("Clean rows:", len(df))
    print("Removed rows:", original_count - len(df))
    print("Missing values:\n", df.isnull().sum())
    print("Cleaned data:\n", df)

    return df


if __name__ == "__main__":
    raw_df = extract_data()
    clean_df = transform_data(raw_df)

    if clean_df is not None:
        print("\nFinal shape:", clean_df.shape)
        print("Total sales:", clean_df["total_amount"].sum())
        print("Duplicate rows:", clean_df.duplicated().sum())
        print("Missing values:", clean_df.isnull().sum().sum())