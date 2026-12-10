"""Entraînement Spark MLlib; métriques calculées à l'exécution uniquement."""
from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator, BinaryClassificationEvaluator
from pathlib import Path
import argparse

def train(input_path: str, model_path: str):
    spark = SparkSession.builder.appName("predictive-maintenance-training").getOrCreate()
    df = spark.read.option("header", True).option("inferSchema", True).csv(input_path)
    label = StringIndexer(inputCol="machine_failure", outputCol="label", handleInvalid="keep")
    features = VectorAssembler(inputCols=["air_temperature_k","process_temperature_k","rotational_speed_rpm","torque_nm","tool_wear_min"], outputCol="features")
    model = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=50, seed=42)
    pipeline = Pipeline(stages=[label, features, model]); train_df, test_df = df.randomSplit([.8,.2], seed=42)
    fitted = pipeline.fit(train_df); pred = fitted.transform(test_df)
    metrics = {m: MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName=m).evaluate(pred) for m in ["accuracy","f1","weightedPrecision","weightedRecall"]}
    metrics["roc_auc"] = BinaryClassificationEvaluator(labelCol="label", rawPredictionCol="rawPrediction", metricName="areaUnderROC").evaluate(pred)
    Path(model_path).parent.mkdir(parents=True, exist_ok=True); fitted.write().overwrite().save(model_path); print(metrics); spark.stop(); return metrics

if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("input_path"); parser.add_argument("model_path"); args = parser.parse_args(); train(args.input_path, args.model_path)

