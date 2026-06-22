from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..services.trading_service import execute_trade
from ..auth import get_current_user
from ..models import User, Order


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/trade")
def trade(
    ticker: str,
    exchange: str,
    quantity: int,
    order_type: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return execute_trade(
        db,
        current_user.id,
        ticker,
        exchange,
        quantity,
        order_type
    )
@router.get("/history")
def trade_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).order_by(Order.id.desc()).all()

    return orders
