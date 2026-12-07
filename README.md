# Autum Stack Py

> [Leia em Português (pt-BR)](./README.pt-BR.md) · [Documentation (GitHub Pages)](https://hafael.github.io/autum-stack-py/) · [Download Latest Stable Release](https://github.com/hafael/autum-stack-py/releases/latest)

**Autum Stack Py** is a production-ready, convention-over-configuration full-stack SaaS boilerplate built with **Python + FastAPI** on the backend and **Vue 3 + TypeScript + Tailwind CSS + Pinia** on the frontend. It comes batteries-included with an integrated CLI (`autum`), modular CRUD scaffolding, authentication hardening, i18n, pluggable storage, structured observability, and Docker/Nginx/GCP deployment.

---

## Quickstart (< 3 Minutes)

```bash
# 1. Clone the repository
git clone https://github.com/hafael/autum-stack-py.git
cd autum-stack-py

# 2. Interactive setup wizard (.env, SECRET_KEY, manifest, package.json)
python3 ./autum init

# 3. Start PostgreSQL, FastAPI, and Vue with Docker Compose
make up
```

Once running:
- **Frontend:** `http://localhost:5173`
- **API / Swagger Docs:** `http://localhost:8000/docs`
- **Healthcheck:** `http://localhost:8000/health`

---

## Tech Stack

- **Backend:** Python 3.11, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 15 (or MySQL 8 / MariaDB 11)
- **Frontend:** Vue 3, TypeScript, Tailwind CSS v4, Pinia, Vue Router, Vite, PWA
- **CLI:** `./autum` (integrated Python CLI) + `Makefile`
- **Infra & Observability:** Docker Compose, Nginx, Certbot (SSL), JSON structured logging (`request_id`), optional Sentry, optional Redis + `arq` worker
- **Testing & Quality:** Pytest, Vitest, Playwright (E2E), Ruff, Mypy, `vue-tsc`

---

## Key Features

- **Production Authentication & Security:**
  - Registration, JWT login, refresh token rotation & revocation (`/auth/refresh`, `/auth/logout`)
  - Password policy enforcement with localized error messages
  - Optional email verification (`REQUIRE_EMAIL_VERIFICATION`) & password recovery via Resend
  - Configurable auth rate limiting (`RATE_LIMIT_ENABLED`) and security headers
- **API Keys (`X-API-Key`):** Create, list, and revoke user API keys for external integrations (`/api/v1/ping`, `/api/v1/me`)
- **Admin Dashboard:** Role-based access (`user`, `admin`, `superadmin`), user metrics, and account management
- **Internationalization (i18n):** Built-in `en`, `pt-BR`, and `es` locales across both backend (`Accept-Language` / user preference) and frontend (see [docs/I18N_GUIDE.md](./docs/I18N_GUIDE.md))
- **Full-Stack Module Generator:** Scaffold `Model -> Schema -> Repository -> Service -> Router -> View -> Tests` in one command (`./autum make:module Note`) — see [docs/MODULE_GUIDE.md](./docs/MODULE_GUIDE.md)
- **Pluggable Infrastructure:** `StorageService` (`local`, `s3`, `gcs`), JSON logging with `X-Request-ID`, Sentry hook, and optional Redis + `arq` background worker — see [docs/INFRASTRUCTURE.md](./docs/INFRASTRUCTURE.md)
- **Autum Nitro (AI-Assisted Development):** Coupled CLI + `stdio` MCP server, versioned guidelines (`AGENTS.md`, `CLAUDE.md`, Cursor `.mdc`, Copilot), and on-demand Agent Skills (`.agents/skills/`) — see [docs/NITRO_GUIDE.md](./docs/NITRO_GUIDE.md)

---

## CLI & Makefile Reference

| Command | Description |
| :--- | :--- |
| `make init` / `./autum init` | Interactive project initialization (`.env`, `SECRET_KEY`, frontend metadata) |
| `make key-generate` / `./autum key:generate` | Generate a cryptographically secure `SECRET_KEY` in `.env` |
| `make up` / `make down` | Start / stop Docker containers |
| `make migrate` / `make rollback` | Run `alembic upgrade head` / `downgrade -1` |
| `make seed` | Run `master_seed.py` (idempotent; use `--reset-passwords` to reset) |
| `./autum make:module <Name>` | Generate a full-stack CRUD module (`--api-only` for backend only) |
| `./autum nitro:install` | Install AI guidelines, Agent Skills, and MCP config (`--agents`, `--no-mcp`, `--no-skills`) |
| `./autum nitro:update` | Refresh Nitro guidelines and skills while preserving `.ai/rules/` |
| `./autum nitro:mcp` | Start the Autum Nitro MCP server over `stdio` |
| `make test` | Run backend (Pytest) and frontend (Vitest) test suites |
| `make lint` | Run backend (`mypy`, `ruff`) and frontend (`vue-tsc`) checks |

---

## Running Tests

### Backend (Pytest)
```bash
docker compose exec -T api python -m pytest app/tests -v
```

### Frontend Unit Tests (Vitest)
```bash
docker compose exec -T frontend npm test -- --run
```

### End-to-End Tests (Playwright)
With the stack running (`make up`):
```bash
cd frontend
npx playwright install chromium
npm run test:e2e
```

---

## Production Deployment (GCP + Docker + SSL)

See [docs/GCP_SETUP_MANUAL.md](./docs/GCP_SETUP_MANUAL.md) for configuring GitHub Actions secrets, Artifact Registry, Compute Engine, and Let's Encrypt SSL certificates (`./nginx/init-ssl.sh`).

> **Note on GitHub Actions:** `.github/workflows/ci-cd.yml` is disabled on automatic commits (`workflow_dispatch` only) so clones and forks do not fail without GCP credentials. Trigger it manually in **Actions** or re-enable `push`/`pull_request` triggers once your GCP secrets are configured.

---

## Contributing & License

Contributions are welcome! Please read [CONTRIBUTING.md](./CONTRIBUTING.md) before opening a pull request.
Released under the [MIT License](./LICENSE).
