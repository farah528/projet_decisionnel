FROM python:3.11-slim
WORKDIR /app
COPY requirements/base.txt /tmp/base.txt
COPY requirements/dashboard.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY . /app

