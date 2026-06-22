from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import Order
from ..services.portfolio_analytics import calculate_portfolio_metrics
from ..auth import get_current_user
from ..models import User

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/portfolio-summary")
def portfolio_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    orders = db.query(Order).filter(Order.user_id == current_user.id).all()
    return calculate_portfolio_metrics(orders)