from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

# Default arguments for the DAG
default_args = {
    'owner': 'olist_data_engineer',
    'depends_on_past': False,
    'start_date': datetime(2026, 5, 1), # end date
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,                        # try once if the task fails
    'retry_delay': timedelta(minutes=5), # wait 5 minutes before retrying
}


with DAG(
    'olist_ecommerce_elt_pipeline',
    default_args=default_args,
    description='Automated daily ELT pipeline for Olist E-commerce Data Warehouse',
    schedule_interval='@daily',         # Automated daily execution at 12 AM
    catchup=False,                       # Do not run missed intervals
    tags=['olist', 'bigquery', 'elt'],
) as dag:

    # Note: In the Cloud Composer environment, the default folder for uploaded files is /home/airflow/gcs/dags/
    BASE_PATH = "/home/airflow/gcs/dags"

    # first task: extract and load data to staging area
    task_extract_load = BashOperator(
        task_id='extract_and_load_to_staging',
        bash_command=f'python3 {BASE_PATH}/extract_load.py',
    )

    # second task: transform data and load to star schema in BigQuery
    task_transform = BashOperator(
        task_id='star_schema_transformation',
        bash_command=f'python3 {BASE_PATH}/transform.py',
    )

    # third task: data quality validation
    task_data_quality = BashOperator(
        task_id='data_quality_validation',
        bash_command=f'python3 {BASE_PATH}/data_quality.py',
    )

    
    task_extract_load >> task_transform >> task_data_quality