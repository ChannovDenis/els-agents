import sys
import os
import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import asyncio

# Adjust path to import agent modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from handlers import ContentHandlers
import prompts

class TestContentHandlers(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.mock_mcp = MagicMock()
        self.mock_mcp.call_tool = AsyncMock()
        
        self.handlers = ContentHandlers(self.mock_mcp)
        
        self.mock_update = MagicMock()
        self.mock_context = MagicMock()
        self.mock_update.effective_user.username = "testcreator"
        self.mock_update.effective_chat.id = 555
        self.mock_update.message.reply_text = AsyncMock()

    async def test_content_flow_success(self):
        # Setup input
        self.mock_update.message.text = '/content "Future of AI"'
        
        # Mock Claude response
        # The handler logic handles raw string or dict. Let's mock a dict structure first as per meeting agent.
        # But wait, in handlers.py I wrote logic:
        # result = await session.call_tool(...)
        # script = script_response if isinstance(script_response, str) else str(script_response)
        # So essentially any return is fine.
        self.mock_mcp.call_tool.side_effect = [
            "Generated Script Content", # claude_generate
            {"id": "node_123"},         # neo4j_create_node
            "Workflow Triggered"        # n8n_trigger
        ]
        
        await self.handlers.content_gen(self.mock_update, self.mock_context)
        
        # Verify Claude Call
        self.mock_mcp.call_tool.assert_any_call(
            "claude_generate", 
            {"prompt": prompts.CONTENT_SCRIPT_GEN.format(topic="Future of AI"), "system": "You are a scriptwriter."}
        )
        
        # Verify Neo4j Call
        # We check if a call was made with label ContentDraft
        calls = self.mock_mcp.call_tool.call_args_list
        neo_call = [c for c in calls if c[0][0] == "neo4j_create_node"]
        self.assertTrue(neo_call)
        self.assertEqual(neo_call[0][0][1]['label'], "ContentDraft")
        self.assertEqual(neo_call[0][0][1]['properties']['topic'], "Future of AI")
        self.assertEqual(neo_call[0][0][1]['properties']['script'], "Generated Script Content")

        # Verify n8n Call
        n8n_call = [c for c in calls if c[0][0] == "n8n_trigger"]
        self.assertTrue(n8n_call)
        self.assertEqual(n8n_call[0][0][1]['workflow_endpoint'], "content-video-gen")
        self.assertEqual(n8n_call[0][0][1]['data']['script'], "Generated Script Content")
        
        # Verify Telegram Reply (Success)
        # Should be called 2 times: "Generating..." and "Ready..."
        self.assertEqual(self.mock_update.message.reply_text.call_count, 2)
        
    async def test_content_no_topic(self):
        self.mock_update.message.text = "/content"
        await self.handlers.content_gen(self.mock_update, self.mock_context)
        
        # Should verify usage help
        self.mock_update.message.reply_text.assert_called_once()
        args = self.mock_update.message.reply_text.call_args[0][0]
        self.assertIn("Укажите тему", args)

if __name__ == '__main__':
    unittest.main()
