# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- **Autum Nitro (`autum.nitro`):** Coupled AI-assisted development toolkit integrated into `./autum` (`nitro:install`, `nitro:update`, `nitro:mcp`), including stack detection, tailored guidelines (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/autum-stack-py.mdc`, `.github/copilot-instructions.md`), on-demand Agent Skills (`.agents/skills/`), `.ai/rules/` preservation, and a zero-dependency `stdio` MCP server (`application-info`, `list-modules`, `list-routes`, `database-schema`, `read-logs`, `search-docs`).
- **Documentation:** Added `docs/NITRO_GUIDE.md` and updated `README.md`, `README.pt-BR.md`, `packages/autum-framework/README.md`, and `docs/index.html` (`i18n.js`).

### Changed
- **Internationalization & Scripts:** Translated backend utility scripts, `nginx/init-ssl.sh`, `scripts/backup_remote.sh`, `scripts/restore_remote.sh`, `.env-example`, and `docs/GCP_SETUP_MANUAL.md` to English.
- **Repository Organization:** Moved `reset_db.py`, `normalize_usernames.py`, and `manage_backup.py` into `backend/scripts/`; moved `GCP_SETUP_MANUAL.md` into `docs/`; parameterized `REMOTE_PATH` in `scripts/backup_remote.sh` and `scripts/restore_remote.sh` from `.env` (`REPOSITORY`).

### Removed
- Removed redundant `backend/manage_env.py` (superseded by `./autum key:generate`) and `backend/run_tests.sh` (superseded by `./autum test --backend-only`).

## [1.0.0] - 2026-12-06

### Added
- **CLI & Developer Experience:** `./autum` CLI (`init`, `key:generate`, `migrate`, `rollback`, `seed`, `test`, `make:module`) and root `Makefile`.
- **Full-Stack Module Generator:** `./autum make:module <ResourceName>` scaffolding models, schemas, repositories, services, routers, Vue views, and tests.
- **Security Hardening & Auth:** Password policy validation, configurable auth rate limiting, optional email verification, refresh token rotation/revocation (`/auth/refresh`, `/auth/logout`), and Nginx/API security headers.
- **Global Generalization:** Optional IBGE integration (`VITE_ENABLE_BR_IBGE=false` by default), neutral i18n legal pages (`/privacy`, `/terms`), and expanded API test coverage.
- **Infrastructure Abstractions:** `StorageService` with `local`, `s3`, and `gcs` drivers; structured JSON logging with `X-Request-ID`; optional Sentry integration; optional Redis + `arq` worker profile in `docker-compose.yml`.
- **Open Source & E2E:** Playwright E2E test suite, English primary documentation, `LICENSE` (MIT), `CONTRIBUTING.md`, and GitHub issue/PR templates.
