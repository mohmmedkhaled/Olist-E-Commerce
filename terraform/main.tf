
provider "google" {
  project = var.project_id
  region  = var.region
}

# 1. Dataset for Staging (Raw Data)
resource "google_bigquery_dataset" "staging_dataset" {
  dataset_id                  = "olist_staging"
  friendly_name               = "Olist Staging"
  description                 = "Raw data imported from PostgreSQL"
  location                    = var.region
  delete_contents_on_destroy = true
}

# 2.Dataset (Warehouse - Star Schema)
resource "google_bigquery_dataset" "warehouse_dataset" {
  dataset_id                  = "olist_warehouse"
  friendly_name               = "Olist Warehouse"
  description                 = "Final Star Schema tables"
  location                    = var.region
  delete_contents_on_destroy = true
}

# 3. Storage Bucket for Data Lake
resource "google_storage_bucket" "data_lake" {
  name                        = "${var.project_id}-olist-lake"
  location                    = var.region
  force_destroy               = true
  uniform_bucket_level_access = true
}