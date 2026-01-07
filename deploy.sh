#!/bin/bash

# ELS Agent Orchestra - One-Click Deployment Script

set -e

echo "🚀 Starting ELS Agent Orchestra Deployment..."

# 1. Environment Check
if [ ! -f .env ]; then
    echo "⚠️ .env file not found!"
    if [ -f .env.template ]; then
        echo "📝 Creating .env from template..."
        cp .env.template .env
        echo "❌ ACTION REQUIRED: Please edit .env with your keys and re-run this script."
        exit 1
    else
        echo "❌ Error: .env.template missing. Cannot proceed."
        exit 1
    fi
fi

# Load env variables for checks (optional validation could go here)
source .env

if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "❌ Error: TELEGRAM_BOT_TOKEN or ANTHROPIC_API_KEY is missing in .env"
    exit 1
fi

# 2. Docker Setup
echo "🐳 Stopping existing containers..."
docker compose down --remove-orphans || true

echo "🔨 Building and Starting Services..."
docker compose up -d --build

# 3. Health Checks
echo "⏳ Waiting for services to be healthy..."
# Simple wait loop for Neo4j mainly
retries=0
while [ $retries -lt 30 ]; do
    if docker compose ps | grep -q "(healthy)"; then
        echo "✅ Services are starting up..."
        break
    fi
    echo -n "."
    sleep 2
    retries=$((retries+1))
done

# 4. Neo4j Initialization
echo "🗄️ Initializing Neo4j Schema..."
# Wait specifically for Neo4j HTTP
until curl -s http://localhost:7474 > /dev/null; do
    echo "Waiting for Neo4j..."
    sleep 5
done

# Execute init.cypher
docker exec -i els-neo4j cypher-shell -u neo4j -p "${NEO4J_AUTH##*/}" < neo4j/init.cypher

# 5. n8n Workflow Import
echo "⚡ Importing n8n Workflows..."
# This requires n8n to be up and API key if set. 
# For MVP/First deploy without API key setup in env, we might prompt user or skip.
# Assuming automate via simple file copy if n8n allows imports from CLI (deprecated) or API.
# For now, we will output instructions.

echo "
🎉 Deployment Complete!

👉 Next Steps:
1. Open n8n at ${N8N_PROTOCOL}://${N8N_HOST} (or http://localhost:5678)
2. Setup your owner account.
3. Import workflows from 'n8n-workflows/' JSON files.
4. Activate the workflows.

✅ ELS Agent Orchestra is running!
"
