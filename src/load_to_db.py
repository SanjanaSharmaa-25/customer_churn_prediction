"""
Loads the cleaned Online Retail II data into MySQL,
splitting it into customers, products, and orders tables.
"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

CLEAN_DATA_PATH = Path("data/processed/online_retail_II_clean.csv")


from urllib.parse import quote_plus

def get_engine():
    user = os.getenv("DB_USER")
    password = quote_plus(os.getenv("DB_PASSWORD"))
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")

    url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}"
    return create_engine(url)


def build_customers_table(df: pd.DataFrame) -> pd.DataFrame:
    customer_df = df.dropna(subset=["Customer ID"]).copy()
    customer_df["Customer ID"] = customer_df["Customer ID"].astype(int)

    customers = (
        customer_df.groupby("Customer ID")
        .agg(
            country=("Country", "first"),
            first_order_date=("InvoiceDate", "min"),
        )
        .reset_index()
        .rename(columns={"Customer ID": "customer_id"})
    )
    customers["first_order_date"] = pd.to_datetime(customers["first_order_date"]).dt.date
    return customers


def build_products_table(df: pd.DataFrame) -> pd.DataFrame:
    products = (
        df.groupby("StockCode")
        .agg(
            description=("Description", "first"),
            is_non_product=("is_non_product", "first"),
        )
        .reset_index()
        .rename(columns={"StockCode": "stock_code"})
    )
    return products


def build_orders_table(df: pd.DataFrame) -> pd.DataFrame:
    orders = df.dropna(subset=["Customer ID"]).copy()
    orders["Customer ID"] = orders["Customer ID"].astype(int)

    orders = orders.rename(
        columns={
            "Invoice": "invoice",
            "Customer ID": "customer_id",
            "StockCode": "stock_code",
            "Quantity": "quantity",
            "InvoiceDate": "invoice_date",
            "Price": "price",
        }
    )
    return orders[
        ["invoice", "customer_id", "stock_code", "quantity",
         "invoice_date", "price", "is_cancellation"]
    ]


if __name__ == "__main__":
    df = pd.read_csv(CLEAN_DATA_PATH, parse_dates=["InvoiceDate"])

    engine = get_engine()

    customers = build_customers_table(df)
    products = build_products_table(df)
    orders = build_orders_table(df)

    print(f"customers: {len(customers):,} rows")
    print(f"products: {len(products):,} rows")
    print(f"orders: {len(orders):,} rows")

    customers.to_sql("customers", engine, if_exists="append", index=False)
    print("Loaded customers table.")

    products.to_sql("products", engine, if_exists="append", index=False)
    print("Loaded products table.")

    orders.to_sql("orders", engine, if_exists="append", index=False)
    print("Loaded orders table.")

    print("\nAll tables loaded successfully.")