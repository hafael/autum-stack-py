# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-12-06

### Added
- **CLI & Developer Experience:** `./autum` CLI (`init`, `key:generate`, `migrate`, `rollback`, `seed`, `test`, `make:module`) and root `Makefile`.
- **Full-Stack Module Generator:** `./autum make:module <ResourceName>` scaffolding models, schemas, repositories, services, routers, Vue views, and tests.
- **Security Hardening & Auth:** Password policy validation, configurable auth rate limiting, optional email verification, refresh token rotation/revocation (`/auth/refresh`, `/auth/logout`), and Nginx/API security headers.
- **Global Generalization:** Optional IBGE integration (`VITE_ENABLE_BR_IBGE=false` by default), neutral i18n legal pages (`/privacy`, `/terms`), and expanded API test coverage.
- **Infrastructure Abstractions:** `StorageService` with `local`, `s3`, and `gcs` drivers; structured JSON logging with `X-Request-ID`; optional Sentry integration; optional Redis + `arq` worker profile in `docker-compose.yml`.
- **Open Source & E2E:** Playwright E2E test suite, English primary documentation, `LICENSE` (MIT), `CONTRIBUTING.md`, and GitHub issue/PR templates.
