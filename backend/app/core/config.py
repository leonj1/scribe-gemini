from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    LLM_API_KEY: str
    MYSQL_URL: str
    AUDIO_STORAGE_PATH: str = "/app/audio_files"
    JWT_SECRET: str

    class Config:
        env_file = ".env"

settings = Settings()
