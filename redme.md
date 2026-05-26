# Olist E-Commerce End-to-End ELT Pipeline

An end-to-end cloud data engineering project that builds a modern Data Warehouse (DWH) for the Olist E-commerce dataset on Google Cloud Platform (GCP). The system automates daily Data Extraction, Loading, Transformation, and Quality Assurance using Terraform, Apache Airflow (Cloud Composer), and Google BigQuery.



## 🏗️ System Architecture & Workflow

The pipeline follows a modern **ELT (Extract, Load, Transform)** pattern optimized for cloud data warehouses:

1. **Extraction & Loading (`extract_load.py`)**: Fetches raw data from source files and loads them directly into Google BigQuery landing datasets as Staging tables without prior modification.
2. **Transformation (`transform.py`)**: Uses optimized SQL queries inside BigQuery to clean, aggregate, and restructure the staging tables into an analytics-ready **Star Schema** (Fact and Dimension tables), as well as creating optimized Materialized Views.
3. **Data Quality & Validation (`data_quality.py`)**: Executes critical logical tests (Primary Key Uniqueness, Null-value checking on crucial fields, and row-integrity tests) to guarantee data sanity before final reporting.
4. **Orchestration & Scheduling (`olist_dag.py`)**: A centralized Apache Airflow DAG that manages task dependencies, handles retries, and schedules the pipeline execution on a daily basis.

---

## 🛠️ Tech Stack & Tools

- **Cloud Platform:** Google Cloud Platform (GCP)
- **Data Warehouse:** Google BigQuery
- **Orchestration:** Apache Airflow (Managed via GCP Cloud Composer 2)
- **Infrastructure as Code (IaC):** Terraform
- **Programming Language:** Python 3 (using `google-cloud-bigquery` & `pandas`)

---

## 📂 Project Structure

```text
Olist_dataset/
├── ELT/
│   ├── extract_load.py       # Handles ingestion from raw sources to BigQuery staging
│   ├── transform.py          # Executes Star Schema transformation & Materialized Views
│   └── data_quality.py       # Data validation scripts (Null checks, Duplicate checks)
├── airflow/
│   └── olist_dag.py          # Apache Airflow Directed Acyclic Graph (DAG) configuration
├── main.tf                   # Infrastructure as Code deploying Cloud Composer 2 on GCP
├── .gitignore                # Protects sensitive environment variables and credentials
└── README.md                 # Project documentation

🚀 Infrastructure Deployment (IaC)
The system's infrastructure is completely reproducible and automated using Terraform. It dynamically activates Google Cloud APIs and provisions a Cloud Composer 2 (Airflow) environment.

To deploy the cloud infrastructure, configure your main.tf with your GCP credentials and execute:
terraform init
terraform plan
terraform apply

🛡️ Data Quality Framework
To prevent corrupted or duplicate data from reaching BI dashboards, the pipeline includes an automated validation layer (data_quality.py). The pipeline triggers a ValueError exception and halts execution if any of the following checks fail:

Uniqueness Test: Checks for primary key duplicates in critical dimension tables (e.g., product_id in dim_products, customer_id in dim_customers).

Null Value Integrity Test: Ensures that critical keys and transaction variables in the fact tables (fact_order_items) do not contain missing values.

📆 Orchestration with Apache Airflow
The workflow logic is handled by a daily scheduled Airflow DAG. Tasks run sequentially with rigorous dependencies:

Plaintext
[Extract & Load]  ➡️  [Star Schema Transform]  ➡️  [Data Quality Checks]
Schedule: Run daily at midnight (@daily).

Fault Tolerance: Includes automatic task retry mechanisms (1 retry after a 5-minute cooldown) to overcome transient cloud network glitches.

🔒 Security & Best Practices
Identity & Access Management (IAM): Implemented least-privilege security models across Service Accounts (roles/composer.worker, roles/composer.ServiceAgentV2Ext).

Credential Protection: High-security posture using .gitignore configurations that completely mask locally stored service account keys (*.json) and environment setup files (.env) from public version control.

