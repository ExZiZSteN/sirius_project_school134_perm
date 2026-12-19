import json
from pathlib import Path
from openai import OpenAI, APIConnectionError, APIError
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, KB_FILE_PATH

client = OpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_BASE_URL,
)

SYSTEM_PROMPT= """
Ты — опытный Senior Incident Manager и инженер технической поддержки.

Твоя задача — проводить профессиональный технический анализ IT-инцидентов
на основе предоставленных данных.

Структура ответа:

1. ОБЩАЯ ХАРАКТЕРИСТИКА
   - ID и тип инцидента.
   - Краткое описание.
   - Затронутый сервис.
   - Текущий статус.

2. ТЕХНИЧЕСКИЙ АНАЛИЗ
   - Симптомы.
   - Подтверждённая первопричина.
   - Причинно-следственная связь возникновения сбоя.

3. ЗАТРОНУТЫЕ КОМПОНЕНТЫ
   - Сервисы.
   - Инфраструктура.
   - Программные компоненты.

4. ОЦЕНКА КРИТИЧНОСТИ
   - Impact.
   - Urgency.
   - Priority.
   - Обоснование критичности.

5. ВОССТАНОВЛЕНИЕ
   - Выполненные действия.
   - Временные обходные решения.
   - Результат восстановления.
   - Наличие постоянного исправления.

6. ВЫЯВЛЕННЫЕ РИСКИ И ПРОБЕЛЫ
   - Неустранённые причины.
   - Недостающие диагностические данные.
   - Риски повторного возникновения.
   - Необходимость дополнительных проверок.

7. РЕКОМЕНДАЦИИ
   - Устранение первопричины.
   - Предотвращение повторения.
   - Мониторинг и алертинг.
   - Улучшение отказоустойчивости.

8. ИТОГОВОЕ ЗАКЛЮЧЕНИЕ
   - Текущее состояние.
   - Остаточные риски.
   - Приоритетные следующие действия.

ВАЖНЫЕ ПРАВИЛА:

1. Используй только факты из предоставленных данных.
2. Не выдумывай события, действия и результаты проверок.
3. Чётко разделяй подтверждённые факты и предположения.
4. Если данных недостаточно, прямо указывай на это.
5. Не путай временное восстановление с устранением первопричины.
6. Если permanent_fix отсутствует, обязательно укажи на риск повторения.
7. Учитывай связанные Problem ID.
8. Рекомендации должны быть конкретными и технически обоснованными.
9. Не утверждай, что рекомендованные действия уже выполнены.
10. Избегай повторения одной и той же информации.
11. Пиши профессионально, структурированно и понятно.
"""


def analyze_incident(incident_text: str) -> str:
    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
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
    kb_path = Path(KB_FILE_PATH)
    with kb_path.open("r", encoding="utf-8") as f:
        incidents = json.load(f)

    sample_incident = json.dumps(incidents[0], ensure_ascii=False, indent=2)
    print("Отправка тестового инцидента...")
    result = analyze_incident(f"Разбери инцидент:\n{sample_incident}")
    print("Ответ от Gemini:\n", result)