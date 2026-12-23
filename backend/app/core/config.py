from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    APP_ENV: str = "local"
    APP_DEBUG: bool = True
    SECRET_KEY: str = "dev-only-insecure-secret-change-in-env-file-min-32-chars"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    ALGORITHM: str = "HS256"

    # Server URLs
    BACKEND_HOST: str = "127.0.0.1"
    BACKEND_PORT: int = 8000
    API_BASE_URL: str = "http://127.0.0.1:8000"

    # MySQL (utf8mb4 required for Tamil + English)
    MYSQL_HOST: str = "127.0.0.1"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "preppilot_user"
    MYSQL_PASSWORD: str = "preppilot_local_pass"
    MYSQL_DATABASE: str = "preppilot_db"
    DATABASE_URL: str = (
        "mysql+pymysql://preppilot_user:preppilot_local_pass"
        "@127.0.0.1:3306/preppilot_db?charset=utf8mb4"
    )

    # Groq API (LLM inference only; keep secret backend-side)
    GROQ_API_KEY: str = ""
    GROQ_PRIMARY_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_FAST_MODEL: str = "llama-3.1-8b-instant"
    GROQ_MULTILINGUAL_MODEL: str = "qwen/qwen3-32b"
    GROQ_TIMEOUT_SECONDS: int = 45
    GROQ_MAX_RETRIES: int = 2
    GROQ_TEMPERATURE: float = 0.2

    # Local Embeddings
    LOCAL_EMBED_MODEL: str = "BAAI/bge-m3"
    EMBED_DEVICE: str = "cpu"

    # Local Paths
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    ANONYMIZED_TELEMETRY: bool = False
    RESUME_UPLOAD_DIR: str = "./storage/resumes"
    AUDIO_TEMP_DIR: str = "./storage/audio"
    MAX_RESUME_SIZE_MB: int = 5

    # Voice
    STT_PROVIDER: str = "local"
    GROQ_WHISPER_MODEL: str = "whisper-large-v3-turbo"
    WHISPER_MODEL_SIZE: str = "small"
    WHISPER_DEVICE: str = "cpu"
    WHISPER_COMPUTE_TYPE: str = "int8"
    TTS_ENGINE: str = "pyttsx3"
    TTS_RATE: int = 170

    @property
    def data_dir(self) -> Path:
        return PROJECT_ROOT / "data"

    @property
    def logs_dir(self) -> Path:
        return PROJECT_ROOT / "logs"

    @property
    def resolved_resume_dir(self) -> Path:
        p = Path(self.RESUME_UPLOAD_DIR)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def resolved_audio_dir(self) -> Path:
        p = Path(self.AUDIO_TEMP_DIR)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def resolved_chroma_dir(self) -> Path:
        p = Path(self.CHROMA_PERSIST_DIR)
        return p if p.is_absolute() else PROJECT_ROOT / p


settings = Settings()
