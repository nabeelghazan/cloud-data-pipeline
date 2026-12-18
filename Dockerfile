FROM apache/airflow:2.9.2

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*

USER airflow
RUN pip install --no-cache-dir \
    "pyspark==3.5.1" \
    duckdb \
    plotly \
    pandas \
    numpy \
    python-dotenv \
    psycopg2-binary \
    boto3
