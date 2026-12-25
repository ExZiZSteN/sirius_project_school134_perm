from fastapi import APIRouter, HTTPException, status


from models import SearchQuery, SearchResponse
from vector_store import search_similar


router = APIRouter()
@router.post("/search")
def search(body: SearchQuery) -> SearchResponse:
    #TODO: Реализовать функцию поиска инцидента по запросу.
    #1. Принимает запрос от пользователя
    #2. Вызывает функцию search_similar()
    #3. Формирует результат в ответ пользователю
    pass #это потом удалить