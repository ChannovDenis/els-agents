#!/bin/bash

# EELS Agent Orchestra - E2E Verification Script
# Usage: ./test_e2e.sh

echo "🔍 Verifying ELS Agent Orchestra Health..."

# 1. Check Container Status
echo "--- Docker Containers ---"
docker compose ps
if [ $? -eq 0 ]; then
    echo "✅ Docker Compose is running."
else
    echo "❌ Docker Compose issues detected."
    exit 1
fi

# 2. Check Neo4j Connectivity
echo "--- Neo4j Connectivity ---"
if docker exec els-mcp-server python3 -c "from neo4j import GraphDatabase; import os; uri=os.getenv('NEO4J_URI'); auth=(os.getenv('NEO4J_USER'), os.getenv('NEO4J_PASSWORD')); driver=GraphDatabase.driver(uri, auth=auth); driver.verify_connectivity(); print('Connected!')" 2>/dev/null; then
    echo "✅ MCP Server can connect to Neo4j."
else
    echo "❌ MCP Server failed to connect to Neo4j."
fi

# 3. Check Telegram Bot (Mock / API Ping)
# We can't easily simulate an incoming Telegram webhook without triggering the actual bot logic via Telegram servers,
# but we can check if the bot agent is polling (logs).
echo "--- Meeting Agent Logs (Last 5) ---"
docker logs --tail 5 els-meeting-agent

# 4. Check Content Agent Logs
echo "--- Content Agent Logs (Last 5) ---"
docker logs --tail 5 els-content-agent

echo "
📋 Test Summary:
- If containers are Up (healthy) and logs show 'Starting POLLING', the system is active.
- To test logic fully, use your Telegram client and send /start to the bot.
"
