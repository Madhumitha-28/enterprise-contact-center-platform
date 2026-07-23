FROM apache/airflow:2.9.3-python3.12

USER root

RUN apt-get update && \
    apt-get install -y openjdk-17-jre-headless procps && \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PYSPARK_PYTHON=python3

RUN mkdir -p /opt/airflow/project/data && chmod -R 777 /opt/airflow/project/data


USER airflow

RUN pip install --no-cache-dir \
    pyspark==3.5.1 \
    pandas \
    pyarrow \
    psycopg2-binary \
    dbt-postgres