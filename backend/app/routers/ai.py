from fastapi import APIRouter
from ..services.ai_service import generate_ai_signal

router = APIRouter()

@router.get("/signal")
def ai_signal(ticker: str):
    return generate_ai_signal(ticker)