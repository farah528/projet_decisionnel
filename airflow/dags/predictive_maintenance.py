from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG("predictive_maintenance", start_date=datetime(2026,1,1), schedule="@hourly", catchup=False, default_args={"retries":2,"retry_delay":timedelta(minutes=2)}) as dag:
    sources = BashOperator(task_id="verify_sources", bash_command="test -d /opt/project/data/raw")
    pipeline = BashOperator(task_id="run_medallion_quality", bash_command="cd /opt/project && python scripts/run_local_pipeline.py")
    model = BashOperator(task_id="train_model", bash_command="echo 'Spark MLlib job is submitted by the Spark runtime'", trigger_rule="all_done")
    sources >> pipeline >> model

