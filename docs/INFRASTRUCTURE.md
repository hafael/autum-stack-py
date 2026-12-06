# Infrastructure Guide: Storage, Observability & Queues

## 1. Pluggable File Storage (`StorageService`)

`backend/app/services/storage_service.py` provides a unified `StorageService` interface (`save`, `delete`, `get_url`) with three drivers:

| `STORAGE_DRIVER` | Backend | Required Env Vars |
| :--- | :--- | :--- |
| `local` (default) | Local filesystem (`/static/...`) | `STORAGE_LOCAL_DIR`, `STORAGE_LOCAL_BASE_URL` |
| `s3` | AWS S3 or S3-compatible (MinIO, R2) | `STORAGE_S3_BUCKET`, `STORAGE_S3_REGION`, optional `STORAGE_S3_ENDPOINT_URL`, `STORAGE_S3_PUBLIC_URL` |
| `gcs` | Google Cloud Storage | `STORAGE_GCS_BUCKET`, optional `STORAGE_GCS_PUBLIC_URL` |

When switching to `s3` or `gcs` in production, install `boto3` or `google-cloud-storage` in `backend/requirements.txt`.

---

## 2. Structured Logging (`logs/`), Levels & Sentry

- **Laravel-style Log Files:** When `LOG_TO_FILE=true` (default), logs are written to `logs/backend.log` and `logs/frontend.log` with daily midnight rotation (`LOG_BACKUP_COUNT=14`).
- **Log Levels:** Every entry records its severity level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) via `LOG_LEVEL` (backend) and `VITE_LOG_LEVEL` (frontend).
- **Frontend Logger:** `frontend/src/services/logger.ts` (`logger.debug/info/warning/error/critical`) captures Vue `errorHandler`, `window.onerror`, `unhandledrejection`, and API 4xx/5xx failures, forwarding them to `POST /logs/frontend`.
- **JSON Logs:** `backend/app/core/logging.py` formats logs as single-line JSON by default (`LOG_FORMAT=json`, `LOG_LEVEL=INFO`).
- **Request Tracing:** Every HTTP request receives or echoes an `X-Request-ID` header, which is propagated into `contextvars` and included in all log records along with `method`, `path`, `status_code`, and `latency_ms`.
- **Sentry:** Set `SENTRY_DSN` (and optionally `SENTRY_TRACES_SAMPLE_RATE`) in `.env` and install `sentry-sdk[fastapi]` to enable error & performance monitoring.

---

## 3. Asynchronous Worker Queue

By default, background tasks (such as sending emails) use FastAPI's `BackgroundTasks` with zero external dependencies.

For production workloads requiring persistent retries and separate worker scaling, `docker-compose.yml` includes an optional `worker` profile powered by **Redis** and **arq** (`backend/app/worker.py`):

```bash
# Set REDIS_URL=redis://redis:6379/0 in .env, then start with the worker profile:
docker compose --profile worker up -d
```

Use `enqueue_or_background()` from `app.worker` to automatically dispatch to `arq` when `REDIS_URL` is set and fall back to `BackgroundTasks` otherwise.

---

## 4. Database Engines (PostgreSQL, MySQL, MariaDB)

PostgreSQL 15 is the default database engine. You can switch to **MySQL 8** or **MariaDB 11** during project initialization or via `.env`:

```bash
python3 ./autum init --db mysql
# or
python3 ./autum init --db mariadb
```

This configures `COMPOSE_PROFILES` (`postgres`, `mysql`, or `mariadb`) in `.env` for the unified `docker-compose.yml` along with `DATABASE_URL` (`mysql+pymysql://...`). `backend/app/database.py` also normalizes `mysql://` and `mariadb://` URLs to `mysql+pymysql://` and enables `pool_pre_ping=True` and `pool_recycle=3600`.
