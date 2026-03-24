# Soundverse

Soundverse is a **music clip play API** built with **FastAPI**. It lists audio clips, proxies streaming from remote URLs, tracks play counts, exposes **Prometheus** metrics, and can run alongside **Grafana** for dashboards.

## Features

- **REST API** for listing clips, creating clips, streaming audio, and per-clip play statistics
- **PostgreSQL** persistence (SQLAlchemy); tables are created on startup; sample clips are seeded when the database is empty
- **Observability**: Prometheus scrapes `/metrics`; optional Grafana stack via Docker Compose

## Prerequisites

- **Python 3.11+** (for local development)
- **PostgreSQL** database reachable from your machine (connection string required)
- **Docker** and **Docker Compose** (optional, for the full stack with Prometheus and Grafana)

---

## Clone from GitHub

Replace the URL below if you use a fork or a different remote.

**HTTPS**

```bash
git clone https://github.com/saffronAayush/Soundverse.git
cd Soundverse
```

**SSH** (if your SSH keys are set up with GitHub)

```bash
git clone git@github.com:saffronAayush/Soundverse.git
cd Soundverse
```

---

## Configuration

1. Copy the environment template and edit it:

   ```bash
   cp .env.sample .env
   ```

2. Set **`DATABASE_URL`** in `.env` to your PostgreSQL connection string.

   The app accepts `postgres://` or `postgresql://` URLs (including providers such as Aiven). See `.env.sample` for other variables (`APP_NAME`, `CORS_ORIGINS`, etc.).

---

## Run locally (without Docker)

From the project root (where `requirements.txt` lives):

```bash
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **macOS/Linux:** `source .venv/bin/activate`

Then install dependencies and start the API:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be at **http://localhost:8000**. Interactive docs: **http://localhost:8000/docs**.

---

## Run with Docker Compose (API + Prometheus + Grafana)

Ensure `.env` exists and **`DATABASE_URL`** is valid (same as local setup).

```bash
docker compose up --build
```

| Service    | URL                     | Notes                                      |
|-----------|--------------------------|--------------------------------------------|
| API       | http://localhost:8000    | FastAPI application                        |
| Prometheus| http://localhost:9090    | Scrapes `api:8000/metrics`                 |
| Grafana   | http://localhost:3000    | Default login from compose: `admin` / `admin` |

---

## API overview

| Method | Path                      | Description                          |
|--------|---------------------------|--------------------------------------|
| `GET`  | `/health`                 | Health check                         |
| `GET`  | `/play`                   | List all clips                       |
| `POST` | `/play`                   | Create a clip (JSON body)            |
| `GET`  | `/play/{id}/stream`       | Stream clip audio (increments plays) |
| `GET`  | `/play/{id}/stats`        | Clip metadata including play count   |
| `GET`  | `/metrics`                | Prometheus metrics (when instrumented)|

---

## Project layout

| Path | Purpose |
|------|---------|
| `app/main.py` | FastAPI app, routes, middleware |
| `app/models.py` | SQLAlchemy `Clip` model |
| `app/database.py` | Engine and session |
| `app/config.py` | Settings from environment |
| `app/seed.py` | Initial demo clips |
| `docker-compose.yml` | API, Prometheus, Grafana |
| `prometheus.yml` | Prometheus scrape config |
| `grafana/provisioning/` | Grafana datasource provisioning |
