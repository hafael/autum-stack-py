# Autum Stack Py - Boilerplate Full-Stack SaaS em Python

> [Read in English](./README.md) · [Documentação (GitHub Pages)](https://hafael.github.io/autum-stack-py/) · [Baixar Última Release Estável](https://github.com/hafael/autum-stack-py/releases/latest)

Boilerplate pronto para produção baseado em convenção sobre configuração, utilizando **Python + FastAPI** no backend e **Vue.js 3 + TypeScript + Tailwind CSS + Pinia** no frontend, com CLI integrada (`./autum`), gerador de módulos CRUD, autenticação robusta, i18n, storage plugável, observabilidade e deploy via **Docker + Nginx + Certbot (SSL)** no **Google Cloud Platform (GCP)**.

## Quickstart (< 3 Minutos)

```bash
git clone https://github.com/hafael/autum-stack-py.git
cd autum-stack-py
python3 ./autum init
make up
```

Acesse:
- **Frontend:** `http://localhost:5173`
- **API / Swagger Docs:** `http://localhost:8000/docs`
- **Healthcheck:** `http://localhost:8000/health`

## Guias e Documentação

- **Gerador de Módulos (`make:module`):** [docs/MODULE_GUIDE.md](./docs/MODULE_GUIDE.md)
- **Autum Nitro (Desenvolvimento Assistido por IA):** [docs/NITRO_GUIDE.md](./docs/NITRO_GUIDE.md) (`./autum nitro:install`, guidelines, Agent Skills e servidor MCP)
- **Infraestrutura (Storage, Logs, Sentry, Filas):** [docs/INFRASTRUCTURE.md](./docs/INFRASTRUCTURE.md)
- **Internacionalização (i18n):** [docs/I18N_GUIDE.md](./docs/I18N_GUIDE.md)
- **Deploy em Produção (GCP + SSL):** [docs/GCP_SETUP_MANUAL.md](./docs/GCP_SETUP_MANUAL.md) *(o workflow `ci-cd.yml` é opcional e fica desativado por padrão via `workflow_dispatch` até que você configure sua conta GCP)*

## Executando Testes

- **Backend (Pytest):** `docker compose exec -T api python -m pytest app/tests -v`
- **Frontend (Vitest):** `docker compose exec -T frontend npm test -- --run`
- **E2E (Playwright):** `cd frontend && npm run test:e2e`
