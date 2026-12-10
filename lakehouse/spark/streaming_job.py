"""Job Spark Structured Streaming CDC Kafka vers Delta Bronze.

Le job conserve la valeur JSON originale et ajoute les métadonnées d'ingestion.
Les couches Silver et Gold sont construites par les jobs batch/streaming suivants.
"""
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType, BooleanType

EVENT_SCHEMA = StructType([
    StructField("event_id", StringType()), StructField("event_ts", StringType()), StructField("equipment_id", StringType()), StructField("type", StringType()),
    StructField("air_temperature_k", DoubleType()), StructField("process_temperature_k", DoubleType()), StructField("rotational_speed_rpm", IntegerType()),
    StructField("torque_nm", DoubleType()), StructField("tool_wear_min", IntegerType()), StructField("machine_failure", IntegerType()),
    StructField("failure_type", StringType()), StructField("is_synthetic", BooleanType()), StructField("source", StringType())
])

def build_job(kafka_bootstrap: str, bronze_path: str, checkpoint: str):
    spark = (SparkSession.builder.appName("pm-kafka-to-delta-bronze").config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension").config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog").getOrCreate())
    raw = (spark.readStream.format("kafka").option("kafka.bootstrap.servers", kafka_bootstrap).option("subscribe", "pm.public.sensor_events").option("startingOffsets", "earliest").option("failOnDataLoss", "false").load())
    parsed = raw.select(F.col("timestamp").alias("ingestion_ts"), F.col("value").cast("string").alias("raw_message"), F.from_json(F.col("value").cast("string"), EVENT_SCHEMA).alias("event")).select("ingestion_ts","raw_message","event.*").withColumn("source", F.coalesce("source", F.lit("debezium_kafka")))
    return parsed.writeStream.format("delta").option("checkpointLocation", checkpoint).outputMode("append").start(bronze_path)

if __name__ == "__main__":
    query = build_job("kafka:9092", "/opt/project/data/bronze/events", "/opt/project/data/bronze/_checkpoints")
    query.awaitTermination()

