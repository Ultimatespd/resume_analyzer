from fastapi import APIRouter, HTTPException

from models import PingGeminiResponse
from services import gemini_client

router = APIRouter()


# Sync handler: FastAPI runs it in a threadpool, so the blocking SDK call
# does not stall the event loop.
@router.get("/ping-gemini", response_model=PingGeminiResponse)
def ping_gemini() -> PingGeminiResponse:
    try:
        return gemini_client.ping()
    except gemini_client.GeminiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
