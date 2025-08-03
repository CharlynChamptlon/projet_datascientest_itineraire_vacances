from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago


from s01_create_ville_and_liaisons import main as main_create_ville_and_liaisons
from s02_data_transform_poi import main as main_data_transform_poi

default_args = {
    'owner': 'airflow',
    'retries': 1,
}

with DAG(
    'a_pipeline_communes_poi',
    default_args=default_args,
    start_date=days_ago(0),
    description='DAG pour traiter villes, liaisons et POI avec PythonOperator',
    schedule_interval=None,
    catchup=False,
) as dag:

    t1 = PythonOperator(
        task_id='create_ville_and_liaisons',
        python_callable=main_create_ville_and_liaisons,
    )

    t2 = PythonOperator(
        task_id='data_transform_poi',
        python_callable=main_data_transform_poi,
    )

    t1 >> t2
