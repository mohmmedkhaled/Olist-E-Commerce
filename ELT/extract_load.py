import os
import pandas as pd
from sqlalchemy import create_engine
from google.cloud import bigquery
from dotenv import load_dotenv

# load the environment variables from the .env file
load_dotenv()
# set the path to the Google Cloud service account key
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
PROJECT_ID = os.getenv("PROJECT_ID")

# get the database connection parameters from environment variables
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
PROJECT_ID = os.getenv("PROJECT_ID")

def get_sql_engine():
    
    conn_string = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(conn_string)

def load_to_bigquery(df, table_name):

    key_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    client = bigquery.Client.from_service_account_json(
        key_path, 
        project=PROJECT_ID
    )
    
    table_id = f"{PROJECT_ID}.olist_staging.{table_name}"
    
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",
        autodetect=True
    )
    
    print(f"🚀 Hard-loading {table_name} using Service Account Key...")
    
    try:
        job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
        job.result()
        print(f"✅ {table_name} Loaded Successfully to BigQuery.")
    except Exception as e:
        print(f"❌ Failed to load {table_name}: {e}")

def run_etl():
   
    tables = [
        "raw_orders",
        "raw_order_items",
        "raw_products",
        "raw_customers",
        "raw_product_category_name_translation"
    ]
    
    engine = get_sql_engine()
    
    for table in tables:
        try:
            print(f"Reading from {table}...")
            df = pd.read_sql(f'SELECT * FROM "{table}"', engine) 
            
           
            for col in df.columns:
                if 'date' in col or 'timestamp' in col:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
            
            load_to_bigquery(df, table)
        except Exception as e:
            print(f"❌ Error in {table}: {e}")

if __name__ == "__main__":
    run_etl()