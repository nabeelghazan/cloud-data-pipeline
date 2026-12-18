python3 - << 'EOF'
readme = """# Cloud Data Pipeline (Airflow • PySpark • DuckDB • DevSecOps)

[https://github.com/nabeelghazan/cloud-data-pipeline/actions/workflows/ci.yml/badge.svg]

End-to-end containerized batch data pipeline built from scratch. It extracts customer purchases from **PostgreSQL** and movie reviews from CSV, lands them in **MinIO (S3-compatible object storage)**, processes reviews with **PySpark (3.5.1)** into **Parquet**, joins both datasets in **DuckDB**, and renders an interactive **Plotly** dashboard—orchestrated by **Apache Airflow** and scanned automatically with **Gitleaks** and **Trivy** in GitHub Actions.

## Architecture

```mermaid
flowchart LR
  PG["PostgreSQL (retail.user_purchase)"] --> S3["MinIO / S3 (raw/)"]
  CSV["movie_review.csv"] --> S3
  S3 --> SP["PySpark 3.5.1 (sentiment)"]
  SP --> P["MinIO / S3 (clean/*.parquet)"]
  S3 --> DDB["DuckDB (CTE Join)"]
  P --> DDB
  DDB --> OUT["behaviour_metrics.csv + dashboard.html"]
