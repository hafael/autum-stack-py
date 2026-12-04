# Autum Stack Py - Python Full-Stack SaaS Boilerplate

Boilerplate pronto para produção para projetos baseados em **Python + FastAPI** no backend e **Vue.js 3 + TypeScript + Tailwind CSS + Pinia** no frontend, com infraestrutura completa em **Docker + Nginx + Certbot (SSL)** e pipeline **CI/CD via GitHub Actions para Google Cloud Platform (GCP)**.

## 🛠️ Stack Tecnológica

- **Backend:** Python 3.11 + FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL 15.
- **Frontend:** Vue.js 3 + TypeScript + Tailwind CSS v4 + Pinia + Vue Router + Vite.
- **Infra:** Docker + Docker Compose + Nginx + Certbot (Let's Encrypt SSL).
- **CI/CD:** GitHub Actions + Google Cloud Platform (Artifact Registry + Compute Engine).

## 🚀 Recursos Incluídos

- **Autenticação Completa:** Cadastro, Login (JWT), Recuperação de Senha (Resend) e Upload de Avatar.
- **Chaves de API (`X-API-Key`):** Criação, listagem e revogação de chaves de acesso para integrações externas (`/api/v1/ping`, `/api/v1/me`).
- **Painel Administrativo:** Controle de papéis (`user`, `admin`, `superadmin`), métricas de usuários e gerenciamento de contas.
- **Tema Claro/Escuro:** Alternância de tema persistente no frontend.
- **Testes Automatizados:** Pytest (Backend) e Vitest (Frontend) integrados ao GitHub Actions.
- **Infraestrutura SSL:** Proxy reverso Nginx com redirecionamento HTTPS e renovação automática via Certbot.

## ⚙️ Configuração Local (Desenvolvimento)

1. **Copie as variáveis de ambiente:**
   ```bash
   cp .env-example .env
   ```
   Ajuste `PROJECT_NAME`, `VITE_PROJECT_NAME`, `SECRET_KEY` e credenciais conforme necessário.

2. **Suba os containers:**
   ```bash
   docker compose up --build
   ```
   O backend executará automaticamente as migrações do Alembic (`alembic upgrade head`) e o seed inicial (`python master_seed.py`).

3. **Acesse a aplicação:**
   - **Frontend:** `http://localhost:5173`
   - **API / Swagger Docs:** `http://localhost:8000/docs`
   - **Healthcheck:** `http://localhost:8000/health`

## 🧪 Executando os Testes

**Backend (Pytest):**
```bash
cd backend && PYTHONPATH=. pytest app/tests -v
# Ou via Docker:
./backend/run_tests.sh
```

**Frontend (Vitest):**
```bash
cd frontend && npm test -- --run
```

## 🌐 Deploy em Produção (GCP + SSL)

Consulte o guia completo em [GCP_SETUP_MANUAL.md](./GCP_SETUP_MANUAL.md) para configurar os Secrets do GitHub Actions, Artifact Registry, Compute Engine e certificados SSL via Certbot (`./nginx/init-ssl.sh`).
