# Predictive Maintenance Dashboard with Real-Time Alerts

A ready-to-run demonstration project that simulates industrial sensor streaming, predicts the chance of a machine failure within a 24-hour window, displays live readings, and raises alerts when the model probability crosses a configurable threshold.

> **Important academic/demo limitation:** The training data and failure labels are synthetic. This project demonstrates an end-to-end architecture; it is not a validated industrial safety or maintenance system. A real deployment needs plant-specific historical data, domain review, model validation, monitoring, and operational approval.

## Features
- Five sensor metrics: temperature, vibration, pressure, RPM, and electrical current.
- Separate sensor-generator and dashboard/model-serving Docker services.
- Random Forest binary classifier with probability output.
- Live web dashboard with polling, sensor cards, trend chart, risk gauge, and alert center.
- Configurable alert threshold (default 70%).
- Optional webhook and SMTP email notifications.
- SQLite storage for recent sensor readings.
- Health endpoint and deployment runbook.

## Architecture

```text
Synthetic Sensor Generator
          |
          v
    SQLite readings  <---- shared Docker volume
          |
          v
 Flask API + Random Forest model
       /       |        \
      v        v         v
 Dashboard  Prediction  Webhook / Email
```

The assignment allows Apache Kafka **or a simulated data generator**. This implementation uses the simulated generator to keep setup simple and reproducible. The generator is a separate container and writes one reading every two seconds.

## Run with Docker (recommended)

Requirements: Docker Desktop (Windows/macOS) or Docker Engine + Docker Compose.

1. Extract the ZIP file.
2. Open a terminal in the extracted `predictive-maintenance-dashboard` folder.
3. Build and start both services:

```bash
docker compose up --build
```

4. Open `http://localhost:5000` in your browser.
5. Wait a few seconds for sensor readings. The generator periodically creates a high-risk episode so you can see the alert state during a demo.
6. Stop the services with `Ctrl+C`, then run `docker compose down` when finished.

To remove the stored demo readings too:

```bash
docker compose down -v
```

## Run locally without Docker

Requirements: Python 3.11 recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python train_model.py
```

Open two terminals in the project folder. In terminal 1:

```bash
python sensor_generator.py
```

In terminal 2:

```bash
python app/server.py
```

Open `http://localhost:5000`.

## Optional notifications

Copy `.env.example` to `.env`, then set the values you need. Docker Compose automatically reads `.env`.

- `WEBHOOK_URL`: receives a JSON POST when a new reading crosses the risk threshold. This can connect to a custom webhook receiver or a compatible notification workflow.
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `ALERT_EMAIL_TO`: optional email delivery settings.

Do not commit real passwords, tokens, or private webhook URLs to GitHub. For a classroom demo, the dashboard's built-in Alert Center works without external notification credentials.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Dashboard page |
| GET | `/api/latest` | Latest reading with failure probability and status |
| GET | `/api/history` | Up to 30 recent readings with predictions |
| GET | `/api/health` | Service/model health information |

Example `/api/latest` response (values are illustrative):

```json
{
  "ready": true,
  "reading": {
    "machine_id": "MACHINE-01",
    "temperature": 95.2,
    "vibration": 7.0,
    "pressure": 3.5,
    "rpm": 2100,
    "current": 30.1,
    "failure_probability": 0.91,
    "status": "ALERT"
  }
}
```

## Model details

- Algorithm: RandomForestClassifier (binary classification).
- Input features: temperature, vibration, pressure, RPM, and current.
- Output: probability of the synthetic `failure within 24 hours` class.
- Threshold: 0.70 by default; set `ALERT_THRESHOLD` to change it.
- Training: `train_model.py` creates a reproducible synthetic dataset, performs a train/test split, prints metrics, and saves the model to `models/failure_model.joblib`.

The probability is a model estimate, not a guaranteed prediction. Synthetic validation scores must not be presented as real-world accuracy.

## Project structure

```text
predictive-maintenance-dashboard/
├── app/
│   ├── server.py
│   ├── templates/index.html
│   └── static/{style.css,dashboard.js}
├── data/                  # SQLite database is created at runtime
├── docs/deployment-runbook.md
├── models/                # trained model is generated at runtime
├── tests/test_model.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── sensor_generator.py
└── train_model.py
```

## Evaluation criteria mapping

- **Code quality & readability:** separated generator, model training, API, and frontend files.
- **Functionality & accuracy:** model predicts a binary label and dashboard displays probability/status. Accuracy is evaluated on held-out synthetic data only.
- **Efficiency & best practices:** SQLite persistence, bounded history, Docker services, environment-based configuration, and optional external alerts.

See `docs/deployment-runbook.md` for operations and troubleshooting.
