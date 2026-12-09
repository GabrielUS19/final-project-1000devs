from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "LangGraph Agent API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "1000devs"
    DATABASE_URL: str | None = None
    SECRET_KEY: str = "dev-only-secret-key-change-before-deployment-12345"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DEFAULT_USER_EMAIL: str = "admin@example.com"
    DEFAULT_USER_PASSWORD: str = "dev-password-change-me"

    @property
    def database_url(self) -> str:
        return self.DATABASE_URL or (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # Explicit browser origins (avoid ["*"] when allow_credentials=True)
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ]

    # Google Cloud Storage & Docs
    GOOGLE_PROJECT_ID: str | None = None
    GCS_BUCKET_NAME: str = "1000devs-agent-docs"
    GCS_DOCS_FOLDER: str = "documentos/"
    DOCS_CACHE_TTL_SECONDS: int = 3600

    # Vertex AI / Gemini Models
    GUARDRAIL_MODEL_NAME: str = "gemini-3.1-flash-lite"
    MAIN_MODEL_NAME: str = "gemini-3.5-flash"

    # Prompts
    PROMPTS_DIR: Path = BASE_DIR / "prompts"
    MAIN_PROMPT_FILE: str = "main_prompts.md"
    GUARDRAIL_PROMPT_FILE: str = "guardrail_prompts.md"

    @property
    def main_prompt_path(self) -> Path:
        return self.PROMPTS_DIR / self.MAIN_PROMPT_FILE

    @property
    def guardrail_prompt_path(self) -> Path:
        return self.PROMPTS_DIR / self.GUARDRAIL_PROMPT_FILE


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()


settings = get_settings()
