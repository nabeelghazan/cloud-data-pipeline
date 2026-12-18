import os
from dotenv import load_dotenv
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

load_dotenv()

bucket = os.environ["S3_BUCKET"]
endpoint = os.getenv("S3_ENDPOINT_URL") or "https://s3.amazonaws.com"
access_key = os.environ["MINIO_ROOT_USER"]
secret_key = os.environ["MINIO_ROOT_PASSWORD"]

spark = (
    SparkSession.builder
    .appName("MovieReviewClassifier")
    .master("local[*]")
    .config(
        "spark.jars.packages",
        "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262",
    )
    .config("spark.hadoop.fs.s3a.endpoint", endpoint)
    .config("spark.hadoop.fs.s3a.access.key", access_key)
    .config("spark.hadoop.fs.s3a.secret.key", secret_key)
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false" if endpoint.startswith("http://") else "true")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# 1. Read raw CSV from MinIO/S3
raw_path = f"s3a://{bucket}/raw/movie_review.csv"
df = spark.read.option("header", "true").option("inferSchema", "true").csv(raw_path)

# 2. Classify each review (true = positive, false = negative)
positive_words = "amazing|inspiring|great|fantastic|good|excellent|love"
clean_df = df.withColumn(
    "positive_review",
    F.lower(F.col("review_str")).rlike(positive_words),
)

clean_df.show(truncate=False)

# 3. Write cleaned output as Parquet back to MinIO/S3
clean_path = f"s3a://{bucket}/clean/movie_review/"
clean_df.write.mode("overwrite").parquet(clean_path)

print(f"Saved cleaned Parquet files to {clean_path}")
spark.stop()

