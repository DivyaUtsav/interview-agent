import edge_tts
import asyncio
import os

class TTSEngine:
    def __init__(self):
        print("Loading edge-tts TTS model...")
        self.voice = "en-US-AriaNeural"
        print("edge-tts TTS model loaded.")

    async def _generate_speech(self, text: str, output_path: str):
        """Internal async method to generate speech."""
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_path)

    def speak(self, text: str, output_path: str):
        """
        Generates audio from text and saves it to the specified output path.
        """
        try:
            # Run the async generation synchronously
            asyncio.run(self._generate_speech(text, output_path))
            
            # Verify file was created
            if not os.path.exists(output_path):
                raise RuntimeError(f"TTS failed to create audio file at {output_path}")
            
            print(f"✓ Generated audio: {output_path} ({os.path.getsize(output_path)} bytes)")
            
        except Exception as e:
            print(f"TTS Error: {e}")
            raise RuntimeError(f"Failed to generate speech: {str(e)}")

# Singleton instance
_tts_engine = None

def get_tts_engine():
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = TTSEngine()
    return _tts_engine
