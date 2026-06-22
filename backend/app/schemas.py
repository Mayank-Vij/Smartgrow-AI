from pydantic import BaseModel
from datetime import datetime


class UserCreate(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class InvestmentCreate(BaseModel):
    ticker: str
    quantity: int
    buy_price: float


class InvestmentResponse(BaseModel):
    id: int
    ticker: str
    quantity: int
    buy_price: float
    buy_date: datetime

    class Config:
        from_attributes = True