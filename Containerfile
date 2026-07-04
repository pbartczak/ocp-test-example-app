FROM registry.access.redhat.com/ubi9/python-312:latest

ARG APP_VERSION=v1
ENV APP_VERSION=${APP_VERSION}
ENV APP_NAME=example

WORKDIR /opt/app-root/src

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8080

CMD ["python", "app.py"]
