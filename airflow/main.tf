provider "google" {
  project = var.project_id
  region  = var.region  

  credentials = file("key.json")  
}

# 1. initialize Cloud Composer API
resource "google_project_service" "composer_api" {
  project            = var.project_id
  service            = "composer.googleapis.com"
  disable_on_destroy = false
}

# 2. Cloud Composer 2
resource "google_composer_environment" "olist_pipeline_env" {
  name   = "olist-airflow-env"
  region = var.region

  config {
    software_config {
      image_version = "composer-2-airflow-2" 
    }

    # configure the environment size
    environment_size = "ENVIRONMENT_SIZE_SMALL"

    node_config {
      service_account = "bigquery-loader@my-project-665166.iam.gserviceaccount.com" 
    }
  }

  
  depends_on = [google_project_service.composer_api]
}

# 3. output the GCS bucket for DAGs
output "gcs_dag_bucket" {
  value       = google_composer_environment.olist_pipeline_env.config[0].dag_gcs_prefix
  description = "The GCS bucket for storing DAGs"
}

