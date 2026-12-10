# Deployment Runbook

## 1. Purpose
Operate the classroom predictive-maintenance demo consisting of a sensor generator and a Flask prediction/dashboard service.

## 2. Start / stop

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f dashboard
docker compose logs -f sensor-generator
docker compose down
```

Dashboard URL: `http://localhost:5000`
Health check: `http://localhost:5000/api/health`

## 3. Verify normal operation
1. Confirm both containers are running with `docker compose ps`.
2. Open `/api/health`; expect `status: ok` and `model_loaded: true`.
3. Open `/api/latest`; after the generator writes its first row, expect `ready: true` and a `reading` object.
4. Confirm all five sensor values update on the dashboard approximately every two seconds.
5. Observe the alert center. The simulator periodically creates high-risk readings; probability above the configured threshold should display ALERT.

## 4. Configuration
- `ALERT_THRESHOLD`: probability threshold from 0 to 1; default 0.70.
- `GENERATOR_INTERVAL`: seconds between simulated readings; default 2.
- `DB_PATH`: SQLite database location inside the container.
- `MODEL_PATH`: model artifact location.
- `WEBHOOK_URL` and SMTP variables: optional notification integrations.

After changing environment variables, recreate services:

```bash
docker compose up -d --build --force-recreate
```

## 5. Troubleshooting

| Symptom | Checks / action |
|---|---|
| Dashboard does not open | Check `docker compose ps` and dashboard logs; confirm port 5000 is free. |
| Waiting for sensor data | Check sensor-generator logs and confirm both services mount `sensor_data`. |
| Model file missing | The dashboard trains and saves the model on first startup; inspect dashboard logs and write permissions. |
| Alerts do not arrive by email | Confirm SMTP host, port, credentials, recipient, and provider security requirements. |
| Webhook notification fails | Confirm URL reachability and inspect dashboard logs. Dashboard alert display is independent of webhook delivery. |
| Old demo data remains | Run `docker compose down -v` to remove the named volume, then start again. |

## 6. Rollback
For a local classroom demo, stop the stack with `docker compose down`. To return to a clean data state, remove the volume using `docker compose down -v`. Keep a copy of any data you need before deleting the volume.

## 7. Production-readiness warning
Do not connect this synthetic model to real industrial control systems. Before any real use, replace synthetic training data with approved plant history, validate labels and probability calibration, conduct domain and cybersecurity reviews, add authentication and authorization, secure secrets, monitor drift and service health, and obtain operational sign-off. Alerts should support qualified human decisions, not automatically control machinery.
