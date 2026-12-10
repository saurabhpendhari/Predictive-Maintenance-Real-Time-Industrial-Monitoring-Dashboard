"""Simulate a streaming industrial sensor source and persist readings to SQLite."""
import os
import sqlite3
import time
from datetime import datetime, timezone
import numpy as np

DB_PATH = os.getenv("DB_PATH", "data/sensors.db")
INTERVAL = float(os.getenv("GENERATOR_INTERVAL", "2"))


def connect():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("""CREATE TABLE IF NOT EXISTS readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        machine_id TEXT NOT NULL,
        temperature REAL NOT NULL,
        vibration REAL NOT NULL,
        pressure REAL NOT NULL,
        rpm REAL NOT NULL,
        current REAL NOT NULL
    )""")
    conn.commit()
    return conn


def generate_reading(step):
    rng = np.random.default_rng()
    # Periodic elevated-risk episodes make alerts visible during a demo.
    alert_episode = (step % 90) >= 62 and (step % 90) <= 78
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "machine_id": "MACHINE-01",
        "temperature": round(float(rng.normal(96 if alert_episode else 68, 4)), 2),
        "vibration": round(float(rng.normal(7.1 if alert_episode else 2.8, 0.45)), 2),
        "pressure": round(float(rng.normal(3.6 if alert_episode else 7.2, 0.35)), 2),
        "rpm": round(float(rng.normal(2110 if alert_episode else 1480, 55)), 2),
        "current": round(float(rng.normal(30 if alert_episode else 17, 1.8)), 2),
    }


def main():
    conn = connect()
    step = 0
    print(f"Sensor generator writing to {DB_PATH} every {INTERVAL}s")
    while True:
        row = generate_reading(step)
        conn.execute(
            "INSERT INTO readings(timestamp,machine_id,temperature,vibration,pressure,rpm,current) VALUES(?,?,?,?,?,?,?)",
            (row["timestamp"], row["machine_id"], row["temperature"], row["vibration"], row["pressure"], row["rpm"], row["current"]),
        )
        conn.commit()
        step += 1
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
