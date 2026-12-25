import json
from pathlib import Path
from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer


def _build_symptom_text(record: dict[str, Any]) -> str:
    # TODO: Собрать текст симптомов для векторизации
    # Подсказкаа берем только summary, description, service и tags
    # Поля workaround и root_cause НЕ добавляем, это мусор
    pass # это удалить


def _get_model() -> SentenceTransformer:
    # TODO: Реализовать загрузку модели
    # Подсказка: имя модели брать из config.EMBEDDING_MODEL
    pass # это удалить


def get_collection() -> chromadb.Collection:
    # TODO: Инициализировать persistent-клиент ChromaDB и вернуть коллекцию.
    # Подсказка:
    # 1. Путь брать из config.CHROMA_DIR (data/chroma_data).
    # 2. Использовать chromadb.PersistentClient(path=...).
    # 3. Создать или вызвать колекцию
    pass # это удалить


def _load_kb_index(kb_path: Path) -> dict[str, dict[str, Any]]:
    # TODO: Прочитать data/incidents_kb.json и вернуть словарь {id: карточка}.
    # Подсказка: полную карточку будем подтягивать по id, так как в metadata ChromaDB
    # нельзя класть списки (tags, resolution_steps) и None.
    pass # это удалить


def index_incidents(kb_path: Path | None = None) -> int:
    # TODO: Проиндексировать карточки из базы знаний в ChromaDB (ожидаемо 60 штук).
    # Подсказка:
    # 1. Взять путь kb_path or config.KB_PATH и загрузить JSON.
    # 2. Сформировать ids, documents (_build_symptom_text), embeddings
    #    (_get_model().encode(..., normalize_embeddings=True).tolist()).
    # 3. Сформировать metadatas ТОЛЬКО из скалярных строк без None
    #    (например: id, ticket_type, service, priority, problem_id).
    # 4. Вызвать collection.upsert(...), а не add(...), чтобы повторный запуск не падал.
    # 5. Вернуть количество проиндексированных карточек.
    pass # это удалить


def search_similar(
    query_text: str,
    top_k: int = 3,
    kb_path: Path | None = None,
) -> list[dict[str, Any]]:
    # TODO: Найти top_k похожих карточек по смыслу.
    # Подсказка:
    # 1. Если query_text пустой (после strip()) или коллекция пуста -> вернуть [].
    # 2. Посчитать эмбеддинг запроса с normalize_embeddings=True.
    # 3. Вызвать collection.query(..., n_results=min(top_k, collection.count()),
    #    include=["distances", "metadatas"]).
    # 4. Перевести cosine distance в similarity [0.0, 1.0] и similarity_pct [0.0, 100.0].
    # 5. Подтянуть полную карточку card из _load_kb_index(...) по id.
    # 6. Вернуть список словарей вида:
    #    {"id": ..., "distance": ..., "similarity": ..., "similarity_pct": ..., "card": ...}
    pass # Это удалить