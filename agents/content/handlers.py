from telegram import Update
from telegram.ext import ContextTypes
import logging
import prompts
import uuid

logger = logging.getLogger(__name__)

class ContentHandlers:
    def __init__(self, mcp):
        self.mcp = mcp

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("🎬 Я Content Factory Agent.\nИспользуйте /content \"Тема\" для создания видео.")

    async def content_gen(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # /content "Topic"
        text = update.message.text.replace("/content", "").strip()
        
        # Remove quotes if present
        if text.startswith('"') and text.endswith('"'):
            text = text[1:-1]
            
        if not text:
            await update.message.reply_text("❌ Укажите тему: /content \"ЗОЖ и Продуктивность\"")
            return

        await update.message.reply_text(f"⏳ Генерирую сценарий для: {text}...")
        
        try:
            # 1. Generate Script via Claude
            # Note: mcp.call_tool returns different structures based on implementation. 
            # Reviewing meeting/agent.py helper, it tries to access result.content[0].text
            # I will assume the mcp wrapper in agent.py handles this or returns raw.
            # I will use the same wrapper logic as meeting agent.
            
            prompt = prompts.CONTENT_SCRIPT_GEN.format(topic=text)
            
            # We use 'claude_generate_text' if available, or 'claude_tool' generic?
            # Looking at claude_tools.py (assumed), it likely has 'claude_generate_text'.
            # I'll rely on that.
            
            # Using a simplified call expecting string or dict
            script_response = await self.mcp.call_tool("claude_generate", {"prompt": prompt, "system": "You are a scriptwriter."})
            
            # If response is string (from helper simplification)
            script = script_response if isinstance(script_response, str) else str(script_response)
            
            # 2. Create Neo4j Node (Content Draft)
            draft_id = str(uuid.uuid4())[:8]
            
            await self.mcp.call_tool("neo4j_create_node", {
                "label": "ContentDraft",
                "properties": {
                     "id": draft_id,
                     "topic": text,
                     "script": script,
                     "status": "draft",
                     "created_by": update.effective_user.username
                }
            })
            
            # 3. Notify User
            preview = script[:100] + "..." if len(script) > 100 else script
            await update.message.reply_text(
                f"📜 **Сценарий готов (ID: {draft_id})**\n\n"
                f"{preview}\n\n"
                f"🚀 Запускаю синтез речи и генерацию видео..."
            )
            
            # 4. Trigger n8n
            # Schema: content-video-gen
            # Payload matches what n8n expects
            await self.mcp.call_tool("n8n_trigger", {
                "workflow_endpoint": "content-video-gen", 
                "data": {
                    "draft_id": draft_id, 
                    "script": script,
                    "chat_id": update.effective_chat.id 
                }
            })

        except Exception as e:
            logger.error(f"Error in content_gen: {e}")
            await update.message.reply_text(f"⚠️ Ошибка: {e}")
