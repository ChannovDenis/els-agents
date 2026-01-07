from telegram import Update
from telegram.ext import ContextTypes
import logging
from parser import parse_meeting_command, parse_recorder_change
import json

logger = logging.getLogger(__name__)

class MeetingHandlers:
    def __init__(self, mcp):
        self.mcp = mcp

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        # 1. Check/Create Person in Neo4j
        try:
            # Try to find existing
            query = f"MATCH (p:Person {{telegram_id: '{user.username}'}}) RETURN p"
            result = await self.mcp.call_tool("neo4j_query", {"query": query})
            
            if not result:
                # Create new
                await self.mcp.call_tool("neo4j_create_node", {
                    "label": "Person",
                    "properties": {
                        "id": str(user.id), # using tg numeric id as distinct id for now or uuid? ExecSpec says string id. using tg id is safer for unique checks.
                        "telegram_id": user.username,
                        "telegram_chat_id": chat_id,
                        "name": user.full_name,
                        "default_recorder_tool": "fireflies"
                    }
                })
        except Exception as e:
            logger.error(f"Error in start/neo4j: {e}")
            await update.message.reply_text(f"⚠️ Ошибка базы данных: {e}")
            return

        full_text = (
            "👋 Привет! Я координатор встреч ЕЮС.\n\n"
            "📋 Команды:\n"
            "/meeting \"Название\" ДД.ММ ЧЧ:ММ @user1 @user2\n"
            "/my — мои встречи\n"
            "/rec ID @user — сменить записывающего\n"
            "/done ID — встреча завершена\n\n"
            "🎯 Больше никаких 7 ботов на одной встрече!"
        )
        await update.message.reply_text(full_text)

    async def meeting(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        parsed = parse_meeting_command(text)
        
        if not parsed:
            await update.message.reply_text(
                "❌ Неверный формат!\n"
                "Пример: /meeting \"Созвон\" 12.01 15:00 @user1 @user2"
            )
            return

        current_user = update.effective_user.username
        # Add creator to participants if not there
        if current_user not in parsed["participants"]:
            parsed["participants"].insert(0, current_user)

        try:
            # 1. Create Meeting Node
            meeting_props = {
                "id": str(update.message.message_id), # Simple ID generation using msg id? better uuid but ok for prototype
                "title": parsed["title"],
                "datetime": parsed["datetime"],
                "status": "scheduled",
                "created_at": parsed["datetime"] # placeholder
            }
            # Using uuid for meeting id would be better
            import uuid
            meeting_id = str(uuid.uuid4())[:8]
            meeting_props["id"] = meeting_id

            await self.mcp.call_tool("neo4j_create_node", {
                "label": "Meeting",
                "properties": meeting_props
            })

            # 2. Add Participants & Determine Recorder
            recorder = parsed["participants"][0] # First one is recorder by default
            
            for i, p_username in enumerate(parsed["participants"]):
                is_recorder = (p_username == recorder)
                
                # Find Person ID by username (assuming they exist, if not we might need to create stub or warn)
                # For this prototype we assume they exist or we create loose relationship based on username lookup?
                # Best practice: Match Person by telegram_id.
                
                # Ensure person exists (optional, or just link)
                # We'll try to link to existing Person nodes.
                
                # Relation: (:Person)-[:PARTICIPATES_IN]->(:Meeting)
                # We need ids. 
                # Find node id for username:
                find_q = f"MATCH (p:Person {{telegram_id: '{p_username}'}}) RETURN p.id as id"
                res = await self.mcp.call_tool("neo4j_query", {"query": find_q})
                
                if res:
                    p_id = res[0]['id']
                    await self.mcp.call_tool("neo4j_create_relationship", {
                        "from_id": p_id,
                        "to_id": meeting_id,
                        "type": "PARTICIPATES_IN",
                        "properties": {"is_recorder": is_recorder}
                    })
                else:
                    logger.warning(f"Person {p_username} not found in DB.")

            # 3. Notify Creator
            response_text = (
                "✅ Встреча создана!\n\n"
                f"📋 {parsed['title']}\n"
                f"📅 {parsed['raw_date']}\n"
                f"👥 {', '.join(['@'+p for p in parsed['participants']])}\n"
                f"📝 Записывает: @{recorder}\n\n"
                f"ID: {meeting_id}"
            )
            await update.message.reply_text(response_text)

            # 4. Notify Participants (via MCP because we might not have their chat_ids locally accessible easily 
            # unless we query DB where we stored chat_id on /start)
            
            # Get chat_ids for participants
            params_usernames = list(set(parsed["participants"]) - {current_user}) # don't notify creator again
            if params_usernames:
                q_notify = f"MATCH (p:Person) WHERE p.telegram_id IN {json.dumps(params_usernames)} RETURN p.telegram_chat_id as chat_id"
                notify_res = await self.mcp.call_tool("neo4j_query", {"query": q_notify})
                
                chat_ids = [str(r['chat_id']) for r in notify_res if r['chat_id']]
                
                if chat_ids:
                    msg = (
                        "📅 Новая встреча!\n\n"
                        f"📋 {parsed['title']}\n"
                        f"📅 {parsed['raw_date']}\n"
                        f"👥 Участники: {', '.join(['@'+p for p in parsed['participants']])}\n\n"
                        f"📝 Записывает: @{recorder}\n"
                        "⚠️ НЕ запускайте своих ботов!\n\n"
                        f"Создал: @{current_user}"
                    )
                    await self.mcp.call_tool("telegram_send_many", {
                        "chat_ids": chat_ids,
                        "text": msg
                    })

        except Exception as e:
            logger.error(f"Error in meeting creation: {e}")
            await update.message.reply_text(f"⚠️ Ошибка: {e}")

    async def my_meetings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user.username
        try:
            query = (
                f"MATCH (p:Person {{telegram_id: '{user}'}})-[:PARTICIPATES_IN]->(m:Meeting) "
                "WHERE m.status = 'scheduled' "
                "RETURN m.id as id, m.title as title, m.datetime as dt, m.recorder_tool as rec_tool "
                "ORDER BY m.datetime ASC"
            )
            data = await self.mcp.call_tool("neo4j_query", {"query": query})
            
            if not data:
                await update.message.reply_text("📅 У вас нет запланированных встреч.")
                return

            text = "📅 Ваши встречи:\n\n"
            for i, m in enumerate(data, 1):
                # Format datetime nicely
                dt_str = m['dt'].replace('T', ' ')
                text += f"{i}. {m['title']} — {dt_str}\n   ID: {m['id']}\n\n"
            
            text += f"Всего: {len(data)}"
            await update.message.reply_text(text)
            
        except Exception as e:
             await update.message.reply_text(f"⚠️ Ошибка: {e}")

    async def change_recorder(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        parsed = parse_recorder_change(update.message.text)
        if not parsed:
             await update.message.reply_text("❌ Формат: /rec ID @username")
             return
             
        # Logic to update recorder in Neo4j and notify
        # Ignoring for brevity in this step, similar logic to creation
        await update.message.reply_text(f"🔄 (Заглушка) Смена записывающего для {parsed['meeting_id']} на @{parsed['new_recorder']}")

    async def complete_meeting(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # /done ID
        parts = update.message.text.split()
        if len(parts) < 2:
             await update.message.reply_text("❌ Формат: /done ID")
             return
        
        m_id = parts[1]
        try:
            q = f"MATCH (m:Meeting {{id: '{m_id}'}}) SET m.status = 'completed' RETURN m"
            await self.mcp.call_tool("neo4j_query", {"query": q})
            await update.message.reply_text(f"✅ Встреча {m_id} завершена. Жду транскрипт.")
        except Exception as e:
             await update.message.reply_text(f"⚠️ Ошибка: {e}")
