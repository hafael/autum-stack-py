# 🚀 Deployment Guide: GitHub Actions + Google Cloud Platform (GCP)

This guide describes how to configure automated deployment using **GitHub Actions**, **GCP Artifact Registry**, **Compute Engine (VM)**, **Nginx**, and **Certbot (SSL)**.

---

## 1. GCP Prerequisites

1. **Artifact Registry:** Create a Docker repository in Artifact Registry (e.g., `app-boilerplate` in region `us-central1`).
2. **Service Account:** Create a Service Account with `Artifact Registry Writer` permissions and generate its JSON key.
3. **VM (Compute Engine):** Provision an Ubuntu/Debian VM with Docker and Docker Compose installed and ports `80` and `443` allowed in the firewall.

---

## 2. GitHub Secrets Configuration

In your GitHub repository (`Settings > Secrets and variables > Actions`), configure:

| Secret | Description |
| :--- | :--- |
| `GCP_PROJECT_ID` | Google Cloud project ID |
| `GCP_REGION` | Artifact Registry region (e.g., `us-central1`) |
| `REPOSITORY` | Artifact Registry repository name (e.g., `app-boilerplate`) |
| `GCP_SA_KEY` | JSON contents of the Service Account key |
| `GCP_VM_IP` | Public IP address of the Compute Engine VM |
| `GCP_VM_USER` | SSH username for the VM |
| `SSH_PRIVATE_KEY` | Private SSH key for VM access |
| `VITE_PROJECT_NAME` | Application display name in the Frontend (optional) |

---

## 3. Production VM Setup

1. Create the application directory on the VM (e.g., `/app/app-boilerplate`) and add a production `.env` file based on `.env-example`, filling in `DOMAIN`, `CERTBOT_EMAIL`, `SECRET_KEY`, `POSTGRES_*`, `GCP_PROJECT_ID`, and `REPOSITORY`.
2. After the first GitHub Actions deploy (or after copying `docker-compose.prod.yml` and `nginx/`), initialize the Let's Encrypt SSL certificate:
   ```bash
   cd /app/app-boilerplate
   chmod +x nginx/init-ssl.sh
   ./nginx/init-ssl.sh
   ```
3. Start the full production stack:
   ```bash
   docker compose -f docker-compose.prod.yml up -d
   ```

From this point on, triggering the workflow runs the tests (`pytest` and `vitest`), builds the Docker images, pushes them to Artifact Registry, and updates the containers on the VM automatically.
