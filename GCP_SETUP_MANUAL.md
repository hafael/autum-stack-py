# 🚀 Guia de Deploy: GitHub Actions + Google Cloud Platform (GCP)

Este guia descreve como configurar o deploy automatizado usando **GitHub Actions**, **GCP Artifact Registry**, **Compute Engine (VM)**, **Nginx** e **Certbot (SSL)**.

---

## 1. Pré-requisitos no GCP

1. **Artifact Registry:** Crie um repositório Docker no Artifact Registry (ex: `app-boilerplate` na região `us-central1`).
2. **Conta de Serviço (Service Account):** Crie uma Service Account com permissões de `Artifact Registry Writer` e gere a chave JSON.
3. **VM (Compute Engine):** Provisione uma VM Ubuntu/Debian com Docker e Docker Compose instalados e portas `80` e `443` liberadas no Firewall.

---

## 2. Configuração dos Secrets no GitHub

No repositório do GitHub (`Settings > Secrets and variables > Actions`), configure:

| Secret | Descrição |
| :--- | :--- |
| `GCP_PROJECT_ID` | ID do projeto no Google Cloud |
| `GCP_REGION` | Região do Artifact Registry (ex: `us-central1`) |
| `REPOSITORY` | Nome do repositório no Artifact Registry (ex: `app-boilerplate`) |
| `GCP_SA_KEY` | Conteúdo JSON da chave da Service Account |
| `GCP_VM_IP` | IP público da VM no Compute Engine |
| `GCP_VM_USER` | Usuário SSH da VM |
| `SSH_PRIVATE_KEY` | Chave privada SSH para acesso à VM |
| `VITE_PROJECT_NAME` | Nome exibido no Frontend (opcional) |

---

## 3. Configuração na VM de Produção

1. Crie o diretório da aplicação na VM (ex: `/app/app-boilerplate`) e adicione o arquivo `.env` de produção baseado no `.env-example`, preenchendo `DOMAIN`, `CERTBOT_EMAIL`, `SECRET_KEY`, `POSTGRES_*`, `GCP_PROJECT_ID` e `REPOSITORY`.
2. Após o primeiro deploy do GitHub Actions (ou após copiar `docker-compose.prod.yml` e `nginx/`), inicialize o certificado SSL Let's Encrypt:
   ```bash
   cd /app/app-boilerplate
   chmod +x nginx/init-ssl.sh
   ./nginx/init-ssl.sh
   ```
3. Suba toda a stack em produção:
   ```bash
   docker compose -f docker-compose.prod.yml up -d
   ```

A partir daí, todo `push` na branch `main` executará os testes (`pytest` e `vitest`), construirá as imagens Docker, enviará para o Artifact Registry e atualizará os containers na VM automaticamente.
