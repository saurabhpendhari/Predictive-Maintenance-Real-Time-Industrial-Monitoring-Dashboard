import os
import sys
import sqlite3
import smtplib
from email.message import EmailMessage
from pathlib import Path
from datetime import datetime, timezone

import joblib
import numpy as np
import requests
from flask import Flask, jsonify, render_template

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from train_model import train_and_save, FEATURES

DB_PATH = os.getenv("DB_PATH", str(ROOT / "data" / "sensors.db"))
MODEL_PATH = os.getenv("MODEL_PATH", str(ROOT / "models" / "failure_model.joblib"))
THRESHOLD = float(os.getenv("ALERT_THRESHOLD", "0.70"))
app = Flask(__name__, template_folder="templates", static_folder="static")
last_alert_id = None


def db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL,
        machine_id TEXT NOT NULL, temperature REAL NOT NULL,
        vibration REAL NOT NULL, pressure REAL NOT NULL,
        rpm REAL NOT NULL, current REAL NOT NULL
    )""")
    conn.commit()
    return conn


def load_model():
    path = Path(MODEL_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        train_and_save(path)
    bundle = joblib.load(path)
    return bundle["model"]

model = load_model()


def send_alert(reading, probability):
    message = {
        "event": "predictive_maintenance_alert",
        "machine_id": reading["machine_id"],
        "failure_probability": round(probability, 4),
        "threshold": THRESHOLD,
        "timestamp": reading["timestamp"],
        "message": "Predicted failure risk exceeded configured threshold. Inspect machine.",
    }
    webhook = os.getenv("WEBHOOK_URL", "").strip()
    if webhook:
        try:
            requests.post(webhook, json=message, timeout=5).raise_for_status()
        except requests.RequestException as exc:
            app.logger.warning("Webhook alert failed: %s", exc)
    host, recipient = os.getenv("SMTP_HOST"), os.getenv("ALERT_EMAIL_TO")
    if host and recipient:
        try:
            email = EmailMessage()
            email["Subject"] = f"Maintenance alert: {reading['machine_id']}"
            email["From"] = os.getenv("SMTP_USER", "predictive-maintenance@localhost")
            email["To"] = recipient
            email.set_content(str(message))
            with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=8) as server:
                server.starttls()
                user, password = os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD")
                if user and password:
                    server.login(user, password)
                server.send_message(email)
        except Exception as exc:
            app.logger.warning("Email alert failed: %s", exc)


def enrich(row):
    reading = dict(row)
    values = np.array([[reading[key] for key in FEATURES]], dtype=float)
    probability = float(model.predict_proba(values)[0][1])
    reading["failure_probability"] = round(probability, 4)
    reading["status"] = "ALERT" if probability >= THRESHOLD else "NORMAL"
    reading["threshold"] = THRESHOLD
    return reading


@app.get("/")
def index():
    return render_template("index.html", threshold=int(THRESHOLD * 100))


@app.get("/api/latest")
def latest():
    global last_alert_id
    conn = db()
    row = conn.execute("SELECT * FROM readings ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    if row is None:
        return jsonify({"ready": False, "message": "Waiting for sensor data..."})
    result = enrich(row)
    if result["failure_probability"] >= THRESHOLD and result["id"] != last_alert_id:
        send_alert(result, result["failure_probability"])
        last_alert_id = result["id"]
    return jsonify({"ready": True, "reading": result})


@app.get("/api/history")
def history():
    conn = db()
    rows = conn.execute("SELECT * FROM readings ORDER BY id DESC LIMIT 30").fetchall()
    conn.close()
    return jsonify([enrich(row) for row in reversed(rows)])


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "model_loaded": model is not None,
                    "alert_threshold": THRESHOLD,
                    "timestamp": datetime.now(timezone.utc).isoformat()})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
