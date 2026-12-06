.PHONY: help init key-generate up down logs test test-packages lint security-check migrate rollback seed shell-api shell-db

help:
	@echo "Autum Stack Py - Available commands:"
	@echo "  make init          Initialize project (.env, SECRET_KEY, manifest, package.json)"
	@echo "  make key-generate  Generate a new SECRET_KEY in .env"
	@echo "  make up            Build and start all Docker containers"
	@echo "  make down          Stop all Docker containers"
	@echo "  make logs          Follow Docker container logs"
	@echo "  make test          Run backend and frontend test suites"
	@echo "  make test-packages Run autum-framework and @autum/stack-py-vue test suites"
	@echo "  make lint          Run backend (mypy/ruff) and frontend (vue-tsc) checks"
	@echo "  make security-check Run bandit, pip-audit and npm audit security checks"
	@echo "  make migrate       Run Alembic migrations in the API container"
	@echo "  make rollback      Rollback the last Alembic migration"
	@echo "  make seed          Run master_seed.py in the API container"
	@echo "  make shell-api     Open a shell inside the API container"
	@echo "  make shell-db      Open a psql shell inside the PostgreSQL container"

init:
	python3 ./autum init

key-generate:
	python3 ./autum key:generate

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f

test:
	python3 ./autum test

test-packages:
	cd packages/autum-framework && pytest -v
	npm --prefix packages/autum-vue test -- --run

lint:
	cd backend && MYPYPATH=../packages/autum-framework/src mypy -p app
	npm --prefix packages/autum-vue run typecheck

security-check:
	bandit -r packages/autum-framework/src -ll
	cd backend && bandit -r app -ll -x app/tests
	cd backend && pip-audit -r requirements.txt
	npm audit --prefix packages/autum-vue --audit-level=high
	npm audit --prefix frontend --audit-level=high

migrate:
	python3 ./autum migrate

rollback:
	python3 ./autum rollback

seed:
	python3 ./autum seed

shell-api:
	docker compose exec api /bin/sh

shell-db:
	@if [ "$$DB_ENGINE" = "mysql" ]; then \
		docker compose exec db-mysql mysql -u $${MYSQL_USER:-admin} -p$${MYSQL_PASSWORD:-secret} $${MYSQL_DATABASE:-app_db}; \
	elif [ "$$DB_ENGINE" = "mariadb" ]; then \
		docker compose exec db-mariadb mariadb -u $${MARIADB_USER:-admin} -p$${MARIADB_PASSWORD:-secret} $${MARIADB_DATABASE:-app_db}; \
	else \
		docker compose exec db psql -U $${POSTGRES_USER:-admin} -d $${POSTGRES_DB:-app_db}; \
	fi
