import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


class Settings:
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    max_output_tokens: int = _int("MAX_OUTPUT_TOKENS", 300)
    max_input_chars: int = _int("MAX_INPUT_CHARS", 2000)
    max_context_products: int = _int("MAX_CONTEXT_PRODUCTS", 10)
    max_requests_per_minute: int = _int("MAX_REQUESTS_PER_MINUTE", 10)
    ai_request_timeout: float = float(os.getenv("AI_REQUEST_TIMEOUT", "30"))
    cors_origins: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5500,http://127.0.0.1:5500",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
