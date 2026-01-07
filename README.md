# ELS Agent Orchestra - Deployment Guide

## Prerequisites
- **Docker Engine** & **Docker Compose** installed.
- **Git** installed.
- **Domain** pointed to your VPS (for n8n).

## 🚀 Quick Start (One-Click)

1.  **Clone & Enter Repository**
    ```bash
    git clone <repo_url> els-orchestra
    cd els-orchestra
    ```

2.  **Configure Environment**
    Copy the template and edit it:
    ```bash
    cp .env.template .env
    nano .env
    ```
    > **Critical**: You MUST set `TELEGRAM_BOT_TOKEN`, `ANTHROPIC_API_KEY`, and `ELEVENLABS_API_KEY`.

3.  **Run Deployment**
    ```bash
    chmod +x deploy.sh
    ./deploy.sh
    ```
    *This script will build containers, start services, wait for healthchecks, and initialize the Neo4j schema.*

4.  **Confirm Status**
    ```bash
    chmod +x test_e2e.sh
    ./test_e2e.sh
    ```

## ⚙️ Components
| Service | URL / Command | Description |
|---------|---------------|-------------|
| **Neo4j** | http://localhost:7474 | Graph Database (User: `neo4j` / Pwd: in `.env`) |
| **n8n** | http://localhost:5678 | Workflow Automation |
| **Meeting Agent** | Telegram Bot | Handles `/meeting`, `/start` |
| **Content Agent** | Telegram Bot | Handles `/content` |

## 🛠 Troubleshooting
- **Containers Unhealthy?** Run `docker compose logs <service_name>`.
- **Bot not responding?** Check `.env` token and ensure no other bot instance is running.
- **n8n Connectivity?** Ensure `WEBHOOK_URL` in `.env` matches your external IP/Domain.

## 🔄 Updating
To deploy new changes:
```bash
git pull
./deploy.sh
```
