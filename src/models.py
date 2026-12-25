from typing import List, Literal, Optional, Dict

from pydantic import BaseModel, field_validator, Field


TICKET_TYPE = Literal["incident", "problem"]
LEVEL = Literal["LOW", "MEDIUM", "HIGH", "VERY_HIGH"]
PRIORITY = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
STATUS = Literal[
    "REGISTERED", "ASSIGNED", "IN_PROGRESS", "ON_HOLD",
    "KNOWN_ERROR", "RESOLVED", "CLOSED",
]

TICKET_TYPE_RU: Dict[TICKET_TYPE, str] = {
    "incident": "Инцидент",
    "problem": "Проблема",
}

IMPACT_RU: Dict[LEVEL, str] = {
    "LOW": "Низкое",
    "MEDIUM": "Среднее",
    "HIGH": "Высокое",
    "VERY_HIGH": "Очень высокое",
}

URGENCY_RU: Dict[LEVEL, str] = {
    "LOW": "Низкая",
    "MEDIUM": "Средняя",
    "HIGH": "Высокая",
    "VERY_HIGH": "Очень высокая",
}

PRIORITY_RU: Dict[PRIORITY, str] = {
    "LOW": "Низкий",
    "MEDIUM": "Средний",
    "HIGH": "Высокий",
    "CRITICAL": "Критичный",
}

STATUS_RU: Dict[STATUS, str] = {
    "REGISTERED": "Зарегистрирована",
    "ASSIGNED": "Назначена",
    "IN_PROGRESS": "В работе",
    "ON_HOLD": "Отложена",
    "KNOWN_ERROR": "Известная ошибка",
    "RESOLVED": "Решена",
    "CLOSED": "Закрыта",
}

class IncidentCard(BaseModel):
    id: str
    ticket_type: TICKET_TYPE
    summary: str
    description: str
    service: str
    impact: LEVEL
    urgency: LEVEL
    priority: PRIORITY
    status: STATUS
    resolution_steps: List[str]
    tags: List[str]

    workaround: Optional[str] = None
    root_cause: Optional[str] = None
    permanent_fix: Optional[str] = None
    problem_id: Optional[str] = None

    @field_validator("id")
    @classmethod
    def check_id(cls, value):
        if not (value.startswith("INC-") or value.startswith("PRB-")):
            raise ValueError("id должен начинаться с INC- или PRB-")
        return value

    @field_validator("resolution_steps")
    @classmethod
    def check_steps(cls, value):
        if len(value) == 0:
            raise ValueError("нужен хотя бы один шаг решения")
        return value



class SearchQuery(BaseModel):
    #TODO: Нужно описать модель поискового запроса
    # Подсказка, нужно добавить query_text и top_k (top_k опциональный параметр, поумолчнаию = 3)
    pass #это потом удалить

class SearchResultItem(BaseModel):
    #TODO: Описать модель Ициндиента, как его нашли через векторный поиск
    # Подсказка модель должна содержать в себе:
    # 1. id карточки (str)
    # 2. similarity_pct - схожесть в пороцентах напмоню что она в лежит в [0.0; 100.0] (float)
    # 3. summary карточки (str)
    # 4. workaround карточки (Optional[str])
    pass #это потом удалить

class SearchResponse(BaseModel):
    #TODO: Описать модель овтета от enpoint /api/search
    # Подсказка, нужно добавить два параметра один из которых это запрос пользователяm,
    # а второй это список, что нашли по запросу (list[SearchResultItem])
    pass #это потом удалить