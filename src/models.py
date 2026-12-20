from typing import List, Literal, Optional

from pydantic import BaseModel, field_validator

# Допустимые значения полей
Level = Literal["LOW", "MEDIUM", "HIGH", "VERY_HIGH"]
Priority = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
Status = Literal[
    "REGISTERED", "ASSIGNED", "IN_PROGRESS", "ON_HOLD",
    "KNOWN_ERROR", "RESOLVED", "CLOSED",
]


class IncidentCard(BaseModel):
    # Обязательные поля (без значения по умолчанию)
    id: str
    ticket_type: Literal["incident", "problem"]
    summary: str
    description: str
    service: str
    impact: Level
    urgency: Level
    priority: Priority
    status: Status
    resolution_steps: List[str]
    tags: List[str]

    # Необязательные поля (можно null)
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