import pandas as pd
from load_to_db import CLEAN_DATA_PATH, get_engine, build_products_table, build_orders_table

df = pd.read_csv(r"D:/SUBJECTS/Data_Analyst/AnalystProjects/customer_churn_prediction/data/processed/online_retail_II_clean.csv", parse_dates=["InvoiceDate"])

# Normalize stock codes so 'abc' and 'ABC' don't clash in MySQL
df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()

engine = get_engine()

products = build_products_table(df)
print(f"products: {len(products):,} rows")
products.to_sql("products", engine, if_exists="append", index=False)
print("Loaded products.")

orders = build_orders_table(df)
print(f"orders: {len(orders):,} rows")
orders.to_sql("orders", engine, if_exists="append", index=False, chunksize=10000)
print("Loaded orders.")