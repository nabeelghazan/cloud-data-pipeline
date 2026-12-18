from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "nabeel",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="my_cloud_data_pipeline",
    description="Postgres + CSV -> MinIO/S3 -> PySpark Parquet -> DuckDB + Plotly",
    default_args=default_args,
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    tags=["cloud", "devops", "etl"],
) as dag:
    ingest = BashOperator(
        task_id="ingest_to_s3",
        bash_command="cd /opt/airflow/project && python scripts/ingest.py",
    )

    transform = BashOperator(
        task_id="spark_transform_to_parquet",
        bash_command="cd /opt/airflow/project && python scripts/transform_spark.py",
    )

    analyze = BashOperator(
        task_id="duckdb_analyze_and_dashboard",
        bash_command="cd /opt/airflow/project && python scripts/analyze_duckdb.py",
    )

    ingest >> transform >> analyze
