import os
from dotenv import load_dotenv

# Load variables from .env file if present
load_dotenv()

def _get_int(key: str, default: int) -> int:
    val = os.getenv(key, "")
    try:
        return int(val.strip()) if val.strip() else default
    except (ValueError, TypeError):
        return default

# ==============================================================================
# LLM Backend Settings
# Options: "ollama" (local) or "gemini" (cloud)
# ==============================================================================
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
_default_backend = "gemini" if GEMINI_API_KEY else "ollama"
LLM_BACKEND: str = os.getenv("LLM_BACKEND", _default_backend).strip().lower()

# Ollama Configuration
OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat").strip()
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "mistral").strip()

# ==============================================================================
# MySQL Database Configuration
# ==============================================================================
DATABASE_URL: str = os.getenv("DATABASE_URL", "").strip()
DB_USER: str = os.getenv("DB_USER", "root").strip()
DB_PASSWORD: str = os.getenv("DB_PASSWORD", "").strip()
DB_HOST: str = os.getenv("DB_HOST", "localhost").strip()
DB_PORT: int = _get_int("DB_PORT", 3306)
DB_NAME: str = os.getenv("DB_NAME", "customer_support").strip()

# ==============================================================================
# Redis Configuration (Session Memory)
# ==============================================================================
REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost").strip()
REDIS_PORT: int = _get_int("REDIS_PORT", 6379)
REDIS_DB: int = _get_int("REDIS_DB", 0)

# ==============================================================================
# Embeddings Model Configuration
# ==============================================================================
SENTENCE_TRANSFORMER_MODEL: str = os.getenv("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2").strip()
