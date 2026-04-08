import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_name: str = "LLM-powered Autonomous Data Analysis Agent with Secure Code Execution"
    openai_api_key: str = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENROUTER_MODEL") or os.getenv("OPENAI_MODEL", "openai/gpt-3.5-turbo")
    uploads_dir: Path = Path(os.getenv("UPLOADS_DIR", "uploads"))
    max_retries: int = int(os.getenv("MAX_RETRIES", "2"))


settings = Settings()
