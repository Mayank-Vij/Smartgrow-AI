from fastapi import APIRouter
from ..services.market_service import get_live_price
from ..services.chart_service import get_candlestick_data

router = APIRouter()

@router.get("/live-price")
def live_price(ticker: str):
    return get_live_price(ticker)

@router.get("/candlestick/{ticker}")
def candlestick_chart(ticker: str):
    return get_candlestick_data(ticker)
 