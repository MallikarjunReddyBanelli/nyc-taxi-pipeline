from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

default_args = {
    'owner': 'mallikarjun',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'nyc_taxi_pipeline',
    default_args=default_args,
    description='End-to-end NYC taxi data pipeline',
    schedule_interval='@daily',
    catchup=False,
    tags=['nyc-taxi'],
)

# Task 1: Check if source data exists in S3
check_s3_data = BashOperator(
    task_id='check_s3_data',
    bash_command='echo "Checking S3 for new taxi data files..."',
    dag=dag,
)

# Task 2: Validate raw data quality
validate_data = BashOperator(
    task_id='validate_raw_data',
    bash_command='echo "Running Great Expectations validation checks..."',
    dag=dag,
)

# Task 3: Run dbt staging models
run_dbt_staging = BashOperator(
    task_id='run_dbt_staging',
    bash_command='echo "Running dbt staging models..."',
    dag=dag,
)

# Task 4: Run dbt mart models (dimensions + facts)
run_dbt_marts = BashOperator(
    task_id='run_dbt_marts',
    bash_command='echo "Running dbt mart models (dims + facts)..."',
    dag=dag,
)

# Task 5: Run dbt tests
run_dbt_tests = BashOperator(
    task_id='run_dbt_tests',
    bash_command='echo "Running dbt tests..."',
    dag=dag,
)

# Task 6: Generate dbt docs
generate_docs = BashOperator(
    task_id='generate_dbt_docs',
    bash_command='echo "Generating dbt documentation..."',
    dag=dag,
)

# Define task dependencies (the DAG structure)
check_s3_data >> validate_data >> run_dbt_staging >> run_dbt_marts >> run_dbt_tests >> generate_docs