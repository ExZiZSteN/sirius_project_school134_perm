import os
from dotenv import load_dotenv

load_dotenv()

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")

def validate_config():
    required = {
        "LLM_API_KEY": LLM_API_KEY,
        "LLM_BASE_URL": LLM_BASE_URL,
        "LLM_MODEL": LLM_MODEL,
    }
    missing = [key for key, value in required.items() if not value or not value.strip()]
    if missing:
        raise ValueError(f"Отсутствуют или пустые обязательные переменные в .env: {', '.join(missing)}")

validate_config()