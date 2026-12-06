# Contributing to Autum Stack Py

Thank you for your interest in contributing to **Autum Stack Py**!

## Development Setup

1. Fork and clone the repository.
2. Run `python3 ./autum init` to generate `.env` and local configuration.
3. Start the stack with `make up`.

## Coding Standards

- **Backend:** Follow PEP 8, keep layers separated (`Model -> Schema -> Repository -> Service -> Router`), and localize user-facing strings via `backend/app/locales/*.json`.
- **Frontend:** Use `<script setup lang="ts">`, Tailwind CSS utility classes, and localize all UI copy in `frontend/src/locales/{en,pt-BR,es}.json`.
- **Tests:** Every new feature or bug fix should include automated tests (Pytest for backend, Vitest/Playwright for frontend).

## Verification Before Opening a PR

Run the full test and lint checks:

```bash
# Backend tests
docker compose exec -T api python -m pytest app/tests -v

# Backend lint & typecheck
cd backend && ruff check . && mypy -p app

# Frontend unit tests & typecheck
docker compose exec -T frontend npm test -- --run
docker compose exec -T frontend npm run typecheck
```

## Pull Request Process

1. Create a feature branch from `main`.
2. Keep PRs focused and small.
3. Fill out the PR template and link any relevant issue.
