import os
import logging
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize MCP Server
mcp = FastMCP("ELS-agent-orchestrator")

# Import tools
from tools.neo4j_tools import register_neo4j_tools
from tools.telegram_tools import register_telegram_tools
from tools.claude_tools import register_claude_tools
from tools.qdrant_tools import register_qdrant_tools
from tools.n8n_tools import register_n8n_tools

# Register tools
register_neo4j_tools(mcp)
register_telegram_tools(mcp)
register_claude_tools(mcp)
register_qdrant_tools(mcp)
register_n8n_tools(mcp)

from tools.elevenlabs_tools import register_elevenlabs_tools
register_elevenlabs_tools(mcp)

if __name__ == "__main__":
    mcp.run()
