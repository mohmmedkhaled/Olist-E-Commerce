import os
from google.cloud import bigquery
from dotenv import load_dotenv

load_dotenv()
PROJECT_ID = os.getenv("PROJECT_ID")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

client = bigquery.Client(project=PROJECT_ID)

def check_duplicate_keys(table_name, key_column):
    """Check for duplicate keys in a specified table and column"""
 
    query = """
    SELECT {key_column}, COUNT(*) as cnt 
    FROM `{project}.olist_warehouse.{table}`
    GROUP BY 1
    HAVING cnt > 1
    LIMIT 1
    """.format(key_column=key_column, project=PROJECT_ID, table=table_name)
    
    results = client.query(query).to_dataframe()
    if not results.empty:
        raise ValueError(f"❌ Data Quality Error: Duplicate keys found in {table_name} on column {key_column}!")
    print(f"✅ Pass: Unique keys check for {table_name}.")

def check_null_values(table_name, column_name):
    """Check for NULL values in specified columns"""
    query = """
    SELECT COUNT(*) as null_count 
    FROM `{project}.olist_warehouse.{table}`
    WHERE {column} IS NULL
    """.format(project=PROJECT_ID, table=table_name, column=column_name)
    
    results = client.query(query).to_dataframe()
    null_count = results.iloc[0]['null_count']
    
    if null_count > 0:
        raise ValueError(f"❌ Data Quality Error: Found {null_count} NULL values in {table_name}.{column_name}!")
    print(f"✅ Pass: No NULL values in {table_name}.{column_name}.")

def main():
    print(" Starting Data Quality and Validation Checks...\n")
    try:
        # 1. make sure dimension tables have unique keys
        check_duplicate_keys("dim_products", "product_id")
        check_duplicate_keys("dim_customers", "customer_id")
        
        # 2. make sure fact tables have no NULL values in critical columns
        check_null_values("fact_order_items", "order_id")
        check_null_values("fact_order_items", "date_key")
        
        print("\n All Data Quality checks passed successfully! Your Warehouse is healthy.")
    except ValueError as e:
        print(e)

if __name__ == "__main__":
    main()