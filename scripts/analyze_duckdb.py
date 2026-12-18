import os
import shutil
import boto3
import duckdb
import plotly.express as px
from dotenv import load_dotenv

load_dotenv()

bucket = os.environ["S3_BUCKET"]
endpoint = os.getenv("S3_ENDPOINT_URL") or None
tmp_dir = "data/tmp"

# 1. Reset temp staging folder so old files never mix with new runs
if os.path.exists(tmp_dir):
    shutil.rmtree(tmp_dir)
os.makedirs(tmp_dir, exist_ok=True)

# 2. Download raw purchases CSV + clean Spark Parquet files from MinIO/S3
s3 = boto3.client(
    "s3",
    endpoint_url=endpoint,
    aws_access_key_id=os.environ["MINIO_ROOT_USER"],
    aws_secret_access_key=os.environ["MINIO_ROOT_PASSWORD"],
    region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-1"),
)

for prefix in ["raw/user_purchase/", "clean/movie_review/"]:
    resp = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    for obj in resp.get("Contents", []):
        key = obj["Key"]
        if key.endswith("/"):
            continue
        local_path = os.path.join(tmp_dir, key)
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        s3.download_file(bucket, key, local_path)

# 3. Join & aggregate with DuckDB (pre-aggregating each side avoids double-counting)
query = """
WITH purchases AS (
    SELECT
        customer_id,
        ROUND(SUM(quantity * unit_price), 2) AS amount_spent
    FROM read_csv_auto('data/tmp/raw/user_purchase/user_purchase.csv')
    GROUP BY customer_id
),
reviews AS (
    SELECT
        cid AS customer_id,
        SUM(CASE WHEN positive_review THEN 1 ELSE 0 END) AS num_positive_reviews,
        COUNT(*) AS num_reviews
    FROM read_parquet('data/tmp/clean/movie_review/*.parquet')
    GROUP BY cid
)
SELECT
    p.customer_id,
    p.amount_spent,
    COALESCE(r.num_positive_reviews, 0) AS num_positive_reviews,
    COALESCE(r.num_reviews, 0) AS num_reviews
FROM purchases p
LEFT JOIN reviews r ON p.customer_id = r.customer_id
ORDER BY p.customer_id;
"""

result_df = duckdb.sql(query).df()
print("\nFinal Customer Behaviour Metrics:")
print(result_df.to_string(index=False))

# 4. Save final CSV summary
output_csv = "data/behaviour_metrics.csv"
result_df.to_csv(output_csv, index=False)
print(f"\nSaved metrics to {output_csv}")

# 5. Build interactive HTML dashboard with Plotly
result_df["customer_label"] = "Customer " + result_df["customer_id"].astype(str)
fig = px.bar(
    result_df,
    x="customer_label",
    y="amount_spent",
    color="num_positive_reviews",
    hover_data=["num_reviews", "num_positive_reviews"],
    title="Customer Spend vs. Positive Movie Reviews",
    labels={
        "customer_label": "Customer",
        "amount_spent": "Total Amount Spent ($)",
        "num_positive_reviews": "Positive Reviews",
    },
)
fig.write_html("dashboard.html")
print("Generated interactive dashboard at dashboard.html")
