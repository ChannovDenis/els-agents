import sys
import os
import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import asyncio

# Adjust path to import agent modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from handlers import MeetingHandlers

class TestMeetingHandlers(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        # Mock MCP Client
        self.mock_mcp = MagicMock()
        self.mock_mcp.call_tool = AsyncMock()
        
        self.handlers = MeetingHandlers(self.mock_mcp)
        
        # Mock Update and Context
        self.mock_update = MagicMock()
        self.mock_context = MagicMock()
        
        # User & Chat setup
        self.mock_user = MagicMock()
        self.mock_user.id = 123456789
        self.mock_user.username = "testuser"
        self.mock_user.full_name = "Test User"
        
        self.mock_chat = MagicMock()
        self.mock_chat.id = 987654321
        
        self.mock_update.effective_user = self.mock_user
        self.mock_update.effective_chat = self.mock_chat
        
        # Mock Message reply
        self.mock_update.message.reply_text = AsyncMock()

    async def test_start_creates_person(self):
        # Setup: Neo4j query returns None (User doesn't exist)
        self.mock_mcp.call_tool.return_value = None
        
        await self.handlers.start(self.mock_update, self.mock_context)
        
        # Check if neo4j_query was called to check existence
        self.mock_mcp.call_tool.assert_any_call(
            "neo4j_query", 
            {"query": "MATCH (p:Person {telegram_id: 'testuser'}) RETURN p"}
        )
        
        # Check if neo4j_create_node was called
        # We need to verify the arguments more loosely if necessary, 
        # but let's check specific keys
        calls = self.mock_mcp.call_tool.call_args_list
        create_call = [c for c in calls if c[0][0] == "neo4j_create_node"]
        self.assertTrue(create_call, "neo4j_create_node should be called")
        
        args = create_call[0][0][1]
        self.assertEqual(args['label'], "Person")
        self.assertEqual(args['properties']['telegram_id'], "testuser")
        
        # Check reply
        self.mock_update.message.reply_text.assert_called_once()

    async def test_meeting_creation_success(self):
        # Setup: /meeting command text
        self.mock_update.message.text = '/meeting "Code Sync" 12.01 10:00 @alice'
        self.mock_update.message.message_id = 111
        
        # Mock Person lookup for alice
        def mcp_side_effect(tool, args):
            if tool == "neo4j_query":
                if "RETURN p.id" in args['query']:
                     # Finding alice
                     return [{"id": "alice_uuid"}]
                if "RETURN p.telegram_chat_id" in args['query']:
                     # Notify alice
                     return [{"chat_id": 999}]
            return None
            
        self.mock_mcp.call_tool.side_effect = mcp_side_effect

        await self.handlers.meeting(self.mock_update, self.mock_context)
        
        # Verify Meeting Created
        calls = self.mock_mcp.call_tool.call_args_list
        create_meeting = [c for c in calls if c[0][0] == "neo4j_create_node" and c[0][1]['label'] == "Meeting"]
        self.assertTrue(create_meeting)
        self.assertEqual(create_meeting[0][0][1]['properties']['title'], "Code Sync")
        
        # Verify Relationship Created (Creator + Alice)
        rels = [c for c in calls if c[0][0] == "neo4j_create_relationship"]
        self.assertTrue(len(rels) >= 1) 
        
        # Verify Notification sent via MCP
        notify = [c for c in calls if c[0][0] == "telegram_send_many"]
        self.assertTrue(notify)
        self.assertIn("999", notify[0][0][1]['chat_ids'])

if __name__ == '__main__':
    unittest.main()
