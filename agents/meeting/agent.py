import os
import asyncio
import logging
from dotenv import load_dotenv
from telegram.ext import ApplicationBuilder, CommandHandler
from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
import yaml

from handlers import MeetingHandlers

# Check if debug mode is active
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO if not DEBUG else logging.DEBUG
)
logger = logging.getLogger(__name__)

# Simple config loader
def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

class MCPClientParams:
    # Wrapper to abstract calls
    def __init__(self, server_url):
        self.url = server_url
        self.session = None

    async def call_tool(self, name, args):
        # In a real impl with mcp sdk, we need an active session.
        # For this PoC, we might establish connection per call or keep it open.
        # Since I'm using "fastmcp", it provides tools via JSON-RPC.
        # If the mcp python SDK is too complex to wire up in 5 mins for SSE client manually,
        # I will fall back to a direct JSON-RPC over HTTP Call if possible, BUT ExecSpec says use MCP.
        
        # We will attempt standards-compliant SSE client.
        async with sse_client(self.url) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                await session.initialize()
                # List tools to map name? mcp sdk does call_tool by name
                result = await session.call_tool(name, arguments=args)
                # Result is a CallToolResult, we need just the data usually
                # Assuming result.content is what we want.
                # Content is text or image.
                if result.content:
                     # Parse JSON if it looks like one, or return text
                     try:
                         import json
                         return json.loads(result.content[0].text)
                     except:
                         return result.content[0].text
                return None

def main():
    load_dotenv()
    config = load_config()
    token = os.getenv(config.get("bot_token_env"))
    
    if not token:
        logger.error("No bot token found!")
        return

    mcp_url = os.getenv("MCP_SERVER_URL", "http://mcp-server:3000/sse")
    
    # Initialize MCP wrapper
    mcp = MCPClientParams(mcp_url)
    
    # Initialize Handlers
    handlers = MeetingHandlers(mcp)

    # Initialize Bot
    app = ApplicationBuilder().token(token).build()

    # Register Commands
    app.add_handler(CommandHandler("start", handlers.start))
    app.add_handler(CommandHandler("meeting", handlers.meeting))
    app.add_handler(CommandHandler("my", handlers.my_meetings))
    app.add_handler(CommandHandler("rec", handlers.change_recorder))
    app.add_handler(CommandHandler("done", handlers.complete_meeting))

    logger.info("Starting POLLING...")
    app.run_polling()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
