FROM python:3.12-slim-bookworm

RUN apt-get update && \
    apt-get install -y openjdk-17-jre-headless procps && \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PYSPARK_PYTHON=python3

WORKDIR /app

COPY requirements-pyspark.txt .
RUN pip install --no-cache-dir -r requirements-pyspark.txt

COPY . /app