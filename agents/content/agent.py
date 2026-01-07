import os
import asyncio
import logging
from dotenv import load_dotenv
from telegram.ext import ApplicationBuilder, CommandHandler
from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
import yaml

from handlers import ContentHandlers

# Check if debug mode is active
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO if not DEBUG else logging.DEBUG
)
logger = logging.getLogger(__name__)

def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

class MCPClientParams:
    def __init__(self, server_url):
        self.url = server_url

    async def call_tool(self, name, args):
        try:
            async with sse_client(self.url) as streams:
                async with ClientSession(streams[0], streams[1]) as session:
                    await session.initialize()
                    result = await session.call_tool(name, arguments=args)
                    if result.content:
                        # Extract text content
                        text_content = result.content[0].text
                        return text_content
                    return None
        except Exception as e:
            logger.error(f"MCP Call Failed ({name}): {e}")
            raise e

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
    handlers = ContentHandlers(mcp)

    # Initialize Bot
    app = ApplicationBuilder().token(token).build()

    # Register Commands
    app.add_handler(CommandHandler("start", handlers.start))
    app.add_handler(CommandHandler("content", handlers.content_gen))

    logger.info("Starting POLLING (Content Agent)...")
    app.run_polling()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
