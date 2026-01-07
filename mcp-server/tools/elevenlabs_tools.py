import os
import requests
import uuid

def register_elevenlabs_tools(mcp):
    api_key = os.getenv("ELEVENLABS_API_KEY")
    # Default voice (Rachel)
    default_voice_id = "21m00Tcm4TlvDq8ikWAM" 

    @mcp.tool()
    def elevenlabs_tts(text: str, voice_id: str = None) -> str:
        """
        Generates audio from text using ElevenLabs API.
        Returns the path to the saved audio file.
        """
        if not api_key:
            return "Error: ELEVENLABS_API_KEY not set."

        v_id = voice_id if voice_id else default_voice_id
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{v_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": api_key
        }
        
        data = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.5
            }
        }
        
        try:
            response = requests.post(url, json=data, headers=headers)
            response.raise_for_status()
            
            # Save file locally (shared volume expectation or just return path)
            # In docker, we can save to a volume visible to n8n or just return URL if hosted.
            # Only for this MVP we might save to 'static' or similar? 
            # The prompt says "Returns URL/Path".
            # Let's assume we save to ./output/audio/ 
            
            output_dir = "output/audio"
            os.makedirs(output_dir, exist_ok=True)
            filename = f"{uuid.uuid4()}.mp3"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, "wb") as f:
                f.write(response.content)
                
            # Ideally return a URL if we had a web server serving this.
            # Returning absolute path for now.
            return str(os.path.abspath(filepath))
            
        except Exception as e:
            return f"ElevenLabs Error: {e}"
