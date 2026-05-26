import os
from google.cloud import bigquery
from dotenv import load_dotenv

# 1. Configure Environment Variables
load_dotenv()
PROJECT_ID = os.getenv("PROJECT_ID")
key_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

# Activate Identity
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = key_path

client = bigquery.Client(project=PROJECT_ID)

def run_transform_query(query, description):
# Helper function to run a transformation query and handle exceptions
    print(f"⏳ Running: {description}...")
    try:
        query_job = client.query(query)
        query_job.result()  # Wait for the job to complete
        print(f"✅ Success: {description}")
    except Exception as e:
        print(f"❌ Error in {description}: {e}")

# --- Define Transformation Queries (SQL Scripts) ---

# 1. Dimension Products
sql_dim_products = f"""
CREATE OR REPLACE TABLE `{PROJECT_ID}.olist_warehouse.dim_products` AS
SELECT 
    p.product_id,
    COALESCE(t.product_category_name_english, p.product_category_name) AS category_name,
    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm
FROM `{PROJECT_ID}.olist_staging.raw_products` AS p
LEFT JOIN `{PROJECT_ID}.olist_staging.raw_product_category_name_translation` AS t 
    ON p.product_category_name = t.product_category_name;
"""

# 2. Dimension Customers
sql_dim_customers = f"""
CREATE OR REPLACE TABLE `{PROJECT_ID}.olist_warehouse.dim_customers` AS
SELECT 
    customer_id,
    customer_unique_id,
    customer_city,
    customer_state
FROM `{PROJECT_ID}.olist_staging.raw_customers`;
"""

# 3. Dimension Date
sql_dim_date = f"""
CREATE OR REPLACE TABLE `{PROJECT_ID}.olist_warehouse.dim_date` AS
SELECT
    DISTINCT
    FORMAT_TIMESTAMP('%Y%m%d', order_purchase_timestamp) AS date_key,
    order_purchase_timestamp AS full_date,
    EXTRACT(YEAR FROM order_purchase_timestamp) AS year,
    EXTRACT(MONTH FROM order_purchase_timestamp) AS month,
    EXTRACT(DAY FROM order_purchase_timestamp) AS day,
    FORMAT_TIMESTAMP('%B', order_purchase_timestamp) AS month_name
FROM `{PROJECT_ID}.olist_staging.raw_orders`;
"""

# 4. Fact Order Items
sql_fact_order_items = f"""
CREATE OR REPLACE TABLE `{PROJECT_ID}.olist_warehouse.fact_order_items` AS
SELECT 
    oi.order_id,
    oi.order_item_id,
    oi.product_id,
    oi.seller_id,
    o.customer_id,
    FORMAT_TIMESTAMP('%Y%m%d', o.order_purchase_timestamp) AS date_key,
    oi.price,
    oi.freight_value,
    (oi.price + oi.freight_value) AS total_item_value
FROM `{PROJECT_ID}.olist_staging.raw_order_items` AS oi
JOIN `{PROJECT_ID}.olist_staging.raw_orders` AS o ON oi.order_id = o.order_id;
"""

def main():
    print(f" Starting Transformation Process in Project: {PROJECT_ID}\n")
    
    # Run the transformation queries in order
    run_transform_query(sql_dim_products, "Creating dim_products")
    run_transform_query(sql_dim_customers, "Creating dim_customers")
    run_transform_query(sql_dim_date, "Creating dim_date")
    run_transform_query(sql_fact_order_items, "Creating fact_order_items")

    print("\n⭐ All transformations completed. Your Star Schema is ready in olist_warehouse!")

if __name__ == "__main__":
    main()