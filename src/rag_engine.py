import json
from pathlib import Path
from openai import OpenAI, APIConnectionError, APIError
from src.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL

client = OpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_BASE_URL,
)

def analyze_incident(incident_text: str) -> str:
    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Ты помощник технической поддержки. Проанализируй инцидент."
                },
                {
                    "role": "user",
                    "content": incident_text
                }
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content
    except APIConnectionError as e:
        raise ConnectionError(f"Ошибка соединения с API Gemini: {e}") from e
    except APIError as e:
        raise RuntimeError(f"Ошибка API ({e.status_code}): {e.message} | Детали: {e.body}") from e


if __name__ == "__main__":
    # Загружаем один инцидент из вашей части базы знаний для проверки
    kb_path = Path("data/kb_group_b.json")
    with kb_path.open("r", encoding="utf-8") as f:
        incidents = json.load(f)

    sample_incident = json.dumps(incidents[0], ensure_ascii=False, indent=2)
    print("Отправка тестового инцидента...")
    result = analyze_incident(f"Разбери инцидент:\n{sample_incident}")
    print("Ответ от Gemini:\n", result)