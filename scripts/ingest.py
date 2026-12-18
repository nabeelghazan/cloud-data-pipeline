import csv
import io
import os
import boto3
import psycopg2
from dotenv import load_dotenv

load_dotenv()

bucket = os.environ["S3_BUCKET"]
endpoint = os.getenv("S3_ENDPOINT_URL") or None

s3 = boto3.client(
    "s3",
    endpoint_url=endpoint,
    aws_access_key_id=os.environ["MINIO_ROOT_USER"],
    aws_secret_access_key=os.environ["MINIO_ROOT_PASSWORD"],
    region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-1"),
)

# 1. Create bucket if it doesn't exist
existing = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
if bucket not in existing:
    s3.create_bucket(Bucket=bucket)
    print(f"Created bucket: {bucket}")

# 2. Export Postgres table -> CSV in memory -> S3
conn = psycopg2.connect(
    host=os.environ["POSTGRES_HOST"],
    port=os.environ["POSTGRES_PORT"],
    dbname=os.environ["POSTGRES_DB"],
    user=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
)
cur = conn.cursor()
cur.execute("SELECT customer_id, invoice_date, quantity, unit_price FROM retail.user_purchase;")
rows = cur.fetchall()
headers = [desc[0] for desc in cur.description]
cur.close()
conn.close()

buf = io.StringIO()
writer = csv.writer(buf)
writer.writerow(headers)
writer.writerows(rows)

s3.put_object(
    Bucket=bucket,
    Key="raw/user_purchase/user_purchase.csv",
    Body=buf.getvalue().encode("utf-8"),
)
print(f"Uploaded {len(rows)} purchase rows to s3://{bucket}/raw/user_purchase/user_purchase.csv")

# 3. Upload local movie_review.csv -> S3
s3.upload_file("data/movie_review.csv", bucket, "raw/movie_review.csv")
print(f"Uploaded data/movie_review.csv to s3://{bucket}/raw/movie_review.csv")
