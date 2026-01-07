import os
import requests

def register_n8n_tools(mcp):
    base_url = os.getenv("N8N_WEBHOOK_URL", "http://n8n:5678/webhook")

    @mcp.tool()
    def n8n_trigger(workflow_endpoint: str, data: dict) -> str:
        """Trigger an n8n workflow via webhook."""
        # Clean endpoint to ensure correct URL formation
        endpoint = workflow_endpoint.lstrip("/")
        url = f"{base_url}/{endpoint}"
        
        try:
            response = requests.post(url, json=data)
            response.raise_for_status()
            return f"Workflow triggered: {response.status_code}"
        except Exception as e:
            return f"n8n Error: {e}"
