import os
import anthropic
import json

def register_claude_tools(mcp):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return

    client = anthropic.Anthropic(api_key=api_key)

    @mcp.tool()
    def claude_complete(prompt: str, system: str = "", max_tokens: int = 1024) -> str:
        """Get a completion from Claude 3.5 Sonnet."""
        try:
            message = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=max_tokens,
                system=system,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
        except Exception as e:
            return f"Claude API Error: {e}"

    @mcp.tool()
    def claude_extract_json(text: str, schema: dict) -> dict:
        """Extract structured JSON from text using a schema."""
        system_prompt = f"You are a data extraction assistant. Extract the following information from the text and return ONLY valid JSON matching this schema: {json.dumps(schema)}"
        try:
            message = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2048,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": text}
                ]
            )
            # Find JSON block if Claude wraps it in markdown
            content = message.content[0].text
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            return json.loads(content)
        except Exception as e:
            return {"error": str(e)}
