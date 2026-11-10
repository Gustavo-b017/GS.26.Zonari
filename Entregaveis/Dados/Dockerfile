FROM apache/airflow:2.10.5-python3.12
# constraint oficial do Airflow 2.10.5 / py3.12 governa as versões de pandas/numpy/duckdb (1.1.3, 2.1.4, 1.26.4)
RUN pip install --no-cache-dir "apache-airflow==2.10.5" pandas duckdb h3==4.5.0 python-calamine==0.9.1 \
    --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.12.txt"
ENV PYTHONPATH=/opt/airflow
