import os
from pathlib import Path
from typing import ClassVar
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    # =========================
    # Paths
    # =========================
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    RAW_DOCS_DIR: Path = DATA_DIR / "raw_docs"
    VECTORSTORE_DIR: Path = DATA_DIR / "vectorstore"

    # =========================
    # Embeddings
    # =========================
    EMBEDDING_MODEL_NAME: str = "BAAI/bge-large-en-v1.5"
    EMBEDDING_DEVICE: str = "cpu"   # "cuda" if GPU available
    EMBEDDING_BATCH_SIZE: int = 32
    NORMALIZE_EMBEDDINGS: bool = True

    # =========================
    # Chunking
    # =========================
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 100
    CHUNKING_STRATEGY: str = "recursive"  # fixed | recursive | semantic

    # =========================
    # Vector Store
    # =========================
    VECTORSTORE_TYPE: str = "faiss"  # faiss | chroma
    TOP_K: int = 5

    # =========================
    # LLM
    # =========================
    LLM_PROVIDER: str = "cloud"   # "local" | "cloud"
    LLM_MODEL_NAME: str = "mistralai/Mistral-7B-Instruct-v0.2"
    LLM_DEVICE: str = "cpu"
    MAX_NEW_TOKENS: int = 3000  # Increased from 512 to allow reasoning + output
    TEMPERATURE: float = 0.1

    # Cloud LLM config - Multi-Provider Support
    # -------------------------
    # Supported providers: "azure_openai", "openai", "gemini", "claude", "local"
    LLM_CLOUD_PROVIDER: str = os.getenv("LLM_CLOUD_PROVIDER", "azure_openai")
    
    # Model name by provider (can be overridden per provider)
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    
    # Provider-specific config (Azure OpenAI)
    AZURE_OPENAI_API_KEY: str | None = os.getenv("AZURE_OPENAI_API_KEY") or os.getenv("CLOUD_API_KEY")
    AZURE_OPENAI_API_BASE: str | None = os.getenv("AZURE_OPENAI_API_BASE") or os.getenv("CLOUD_API_BASE")
    AZURE_OPENAI_API_VERSION: str = os.getenv("AZURE_OPENAI_API_VERSION", os.getenv("CLOUD_API_VERSION", "2024-02-15-preview"))
    AZURE_OPENAI_MODEL: str = os.getenv("AZURE_OPENAI_MODEL", "gpt-4o-mini")
    
    # Provider-specific config (OpenAI)
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Provider-specific config (Google Gemini)
    GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")  # gemini-1.5-pro, gemini-1.5-flash
    
    # Provider-specific config (Anthropic Claude)
    CLAUDE_API_KEY: str | None = os.getenv("CLAUDE_API_KEY")
    CLAUDE_MODEL: str = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")  # claude-3-opus, claude-3-sonnet, claude-3-haiku
    
    # Provider-specific config (xAI Grok)
    GROK_API_KEY: str | None = os.getenv("GROK_API_KEY")
    GROK_MODEL: str = os.getenv("GROK_MODEL", "grok-beta")  # grok-beta, grok-vision-beta
    GROK_API_BASE: str = os.getenv("GROK_API_BASE", "https://api.x.ai/v1")
    
    # Legacy config (backward compatibility)
    CLOUD_LLM_PROVIDER: str = os.getenv("CLOUD_LLM_PROVIDER", "azure_openai")
    CLOUD_MODEL_NAME: str = os.getenv("CLOUD_MODEL_NAME", "gpt-4o-mini")
    CLOUD_API_KEY: str | None = os.getenv("CLOUD_API_KEY")
    CLOUD_API_BASE: str | None = os.getenv("CLOUD_API_BASE")
    CLOUD_API_VERSION: str = os.getenv("CLOUD_API_VERSION", "2024-02-15-preview")

    # =========================
    # Weather API (Phase 0)
    # =========================
    OPENWEATHER_API_KEY: str | None = os.getenv("OPENWEATHER_API_KEY")

    # =========================
    # Other Settings
    # =========================
    SUPPORTED_EXTENSIONS: ClassVar[set[str]] = {".pdf", ".docx", ".md", ".txt"}


    model_config = {
        "env_file": ".env",
        "extra": "ignore",  # Ignore extra fields from .env
    }


settings = Settings()

# Export for backward compatibility
SUPPORTED_EXTENSIONS = Settings.SUPPORTED_EXTENSIONS
