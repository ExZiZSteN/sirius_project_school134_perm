import os
from dotenv import load_dotenv

load_dotenv()

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")
KB_FILE_PATH = os.getenv("KB_FILE_PATH")

def validate_config():
    required = {
        "LLM_API_KEY": LLM_API_KEY,
        "LLM_BASE_URL": LLM_BASE_URL,
        "LLM_MODEL": LLM_MODEL,
        "KB_FILE_PATH": KB_FILE_PATH
    }
    missing = [key for key, value in required.items() if not value or not value.strip()]
    if missing:
        raise ValueError(f"Отсутствуют или пустые обязательные переменные в .env: {', '.join(missing)}")
    else:
        return "OK"

if __name__ == "__main__":
    print(validate_config())