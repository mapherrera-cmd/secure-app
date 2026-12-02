import logging
import re
from flask import Flask, request
from markupsafe import escape
from prometheus_flask_exporter import PrometheusMetrics
from prometheus_client import Counter

app = Flask(__name__)
metrics = PrometheusMetrics(app)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("secureapp")

MAX_LEN = 200
PATRONES = re.compile(r"<\s*script|javascript:|onerror\s*=|onload\s*=|<\s*iframe|<\s*img", re.I)
suspicious = Counter("suspicious_requests", "Peticiones con patrones sospechosos de XSS")


@app.route("/")
def index():
    user_input = request.args.get("input", "")
    if len(user_input) > MAX_LEN:
        log.warning("Entrada demasiado larga desde %s", request.remote_addr)
        return "Entrada demasiado larga", 400
    if PATRONES.search(user_input):
        suspicious.inc()
        log.warning("Posible XSS desde %s: %r", request.remote_addr, user_input[:100])
    return f"<h1>{escape(user_input)}</h1>"


@app.after_request
def cabeceras(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'self'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    resp.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
