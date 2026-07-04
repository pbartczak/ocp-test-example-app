import os
import socket
import time

from flask import Flask, request

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "v1")
APP_NAME = os.environ.get("APP_NAME", "example")


@app.route("/")
def index():
    hostname = socket.gethostname()
    return (
        "<html><body>"
        f"<h1>{APP_NAME}</h1>"
        f"<p>Wersja: {APP_VERSION}</p>"
        f"<p>Pod: {hostname}</p>"
        "</body></html>\n"
    )


@app.route("/healthz")
def healthz():
    return "ok\n"


@app.route("/load")
def load():
    """Generuje sztuczne obciążenie CPU przez zadany czas (do testu HPA)."""
    duration = float(request.args.get("duration", "10"))
    end = time.time() + duration
    while time.time() < end:
        pass
    return f"generated {duration}s of CPU load\n"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
