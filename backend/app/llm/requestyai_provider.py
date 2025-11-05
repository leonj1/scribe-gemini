from app.llm.interface import LLMProvider

class RequestYaiProvider(LLMProvider):
    def transcribe_audio(self, audio_path: str) -> str:
        # This is a mock implementation.
        # In a real application, this would call the RequestYAI API.
        return f"This is a dummy transcription for the audio file at {audio_path}"
