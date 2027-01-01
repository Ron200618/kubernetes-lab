from prometheus_client import (
    Histogram,
    Counter,
    generate_latest,
    CONTENT_TYPE_LATEST
)

from flask import Flask, g, request, Response
import os
import psycopg2
import time
app = Flask(__name__)

REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "Time spent processing HTTP requests"
)

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"]
)

@app.before_request
def start_timer():
    g.start_time = time.perf_counter()

@app.after_request
def record_metrics(response):
    duration = time.perf_counter() - g.start_time
    REQUEST_DURATION.observe(duration)
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url_rule.rule if request.url_rule else "unknown",
        status=str(response.status_code)
    ).inc()
    return response

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )

@app.route("/metrics")
def metrics():
    return Response(
        generate_latest(),
        content_type=CONTENT_TYPE_LATEST
    )

@app.route("/")
def home():
    return "Docker Backend is running!"

@app.route("/health")
def health():
    return "OK", 200

@app.route("/users")
def users():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, name FROM users;")
    rows = cur.fetchall()

    cur.close()
    conn.close()

    return {"users": [
        {"id": row[0], "name": row[1]}
        for row in rows
    ]}
