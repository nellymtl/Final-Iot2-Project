import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import functions as F

args = getResolvedOptions(sys.argv, ["JOB_NAME", "RAW_BUCKET", "CURATED_BUCKET", "DATABASE_NAME"])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args["JOB_NAME"], args)

raw_path = f"s3://{args['RAW_BUCKET']}/raw/telemetry/"
curated_path = f"s3://{args['CURATED_BUCKET']}/curated/telemetry/"

dyf = glueContext.create_dynamic_frame.from_options(
    connection_type="s3",
    connection_options={"paths": [raw_path], "recurse": True},
    format="json",
    transformation_ctx="raw_telemetry",
)

df = dyf.toDF()
if df.count() > 0:
    df_clean = (
        df.withColumn("device_id", F.coalesce(F.col("device_id"), F.col("deviceId")).cast("string"))
          .withColumn("ts", F.col("ts").cast("string"))
          .withColumn("soil_moisture", F.col("soil_moisture").cast("double"))
          .withColumn("temperature", F.col("temperature").cast("double"))
          .withColumn("outdoor_temperature", F.col("outdoor_temperature").cast("double"))
          .withColumn("pump", F.col("pump").cast("boolean"))
          .withColumn("fan", F.col("fan").cast("boolean"))
          .withColumn("pump_seconds", F.col("pump_seconds").cast("int"))
          .withColumn("pump_reason", F.col("pump_reason").cast("string"))
          .withColumn("fan_seconds", F.col("fan_seconds").cast("int"))
          .withColumn("fan_reason", F.col("fan_reason").cast("string"))
          .withColumn("parsed_ts", F.to_timestamp("ts"))
          .withColumn("year", F.date_format("parsed_ts", "yyyy"))
          .withColumn("month", F.date_format("parsed_ts", "MM"))
          .withColumn("day", F.date_format("parsed_ts", "dd"))
          .dropDuplicates(["device_id", "ts"])
    )

    (
        df_clean.write
        .mode("append")
        .partitionBy("year", "month", "day")
        .parquet(curated_path)
    )

job.commit()
