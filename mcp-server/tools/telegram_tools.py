import os
import asyncio
from telegram import Bot

def register_telegram_tools(mcp):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        # Handle missing token gracefully, perhaps log a warning
        return

    bot = Bot(token=token)

    @mcp.tool()
    async def telegram_send(chat_id: str, text: str, parse_mode: str = None) -> str:
        """Send a message to a single Telegram user or chat."""
        try:
            await bot.send_message(chat_id=chat_id, text=text, parse_mode=parse_mode)
            return "Message sent successfully."
        except Exception as e:
            return f"Failed to send message: {e}"

    @mcp.tool()
    async def telegram_send_many(chat_ids: list[str], text: str) -> dict:
        """Send the same message to multiple users."""
        results = {}
        for chat_id in chat_ids:
            try:
                await bot.send_message(chat_id=chat_id, text=text)
                results[chat_id] = "Success"
            except Exception as e:
                results[chat_id] = f"Error: {e}"
        return results
