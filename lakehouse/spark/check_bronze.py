from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CheckBronze")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    .getOrCreate()
)

df = spark.read.format("delta").load("/opt/project/data/bronze/events")

print("TOTAL EVENTS:", df.count())

spark.stop()
