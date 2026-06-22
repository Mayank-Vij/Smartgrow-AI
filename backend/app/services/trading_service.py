"""
trading_service.py — Updated
Wires notify_trade_executed() after every successful trade.
"""

from sqlalchemy.orm import Session
from ..models import Order, User
import yfinance as yf
import pandas as pd


def _flatten_columns(df):
    df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
    return df


def get_live_price(symbol: str):
    stock = yf.Ticker(symbol)
    info  = stock.info
    price = info.get("regularMarketPrice") or info.get("currentPrice")
    if price:
        return float(price)

    # Fallback: last close from history
    try:
        df = yf.download(symbol, period="2d", interval="1d", progress=False, auto_adjust=True)
        if not df.empty:
            df = _flatten_columns(df)
            return float(df["Close"].iloc[-1])
    except Exception:
        pass

    return None


def get_user_holdings(db: Session, user_id: int, ticker: str, exchange: str) -> int:
    orders = db.query(Order).filter(
        Order.user_id == user_id,
        Order.ticker  == ticker,
        Order.exchange == exchange,
    ).all()

    quantity = 0
    for order in orders:
        if order.order_type == "BUY":
            quantity += order.quantity
        elif order.order_type == "SELL":
            quantity -= order.quantity

    return quantity


def execute_trade(
    db        : Session,
    user_id   : int,
    ticker    : str,
    exchange  : str,
    quantity  : int,
    order_type: str,
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}

    symbol     = f"{ticker}.NS" if exchange == "NSE" else f"{ticker}.BO"
    live_price = get_live_price(symbol)

    if not live_price:
        return {"error": f"Unable to fetch live price for {ticker}"}

    total_cost = live_price * quantity

    # ── BUY ──
    if order_type == "BUY":
        if user.balance < total_cost:
            return {
                "error": (
                    f"Insufficient balance. Need ₹{total_cost:,.2f} "
                    f"but only ₹{user.balance:,.2f} available."
                )
            }
        user.balance -= total_cost

    # ── SELL ──
    elif order_type == "SELL":
        owned = get_user_holdings(db, user_id, ticker, exchange)
        if quantity > owned:
            return {
                "error": (
                    f"Cannot sell {quantity} shares — you only own {owned} shares of {ticker}."
                )
            }
        user.balance += total_cost

    else:
        return {"error": f"Invalid order_type '{order_type}'. Must be BUY or SELL."}

    # ── Save order ──
    new_order = Order(
        user_id   =user_id,
        ticker    =ticker,
        exchange  =exchange,
        quantity  =quantity,
        price     =live_price,
        order_type=order_type,
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    remaining_balance = round(user.balance, 2)

    # ── 🔔 Trade notification ──────────────────────────────────────
    try:
        from ..routers.automation import notify_trade_executed
        notify_trade_executed(
            email     =user.email,
            order_type=order_type,
            ticker    =ticker,
            exchange  =exchange,
            quantity  =quantity,
            price     =round(live_price, 2),
            balance   =remaining_balance,
        )
    except Exception as e:
        print(f"[trading_service] Notification error (non-fatal): {e}")
    # ─────────────────────────────────────────────────────────────

    return {
        "message"          : f"{order_type} executed successfully",
        "ticker"           : ticker,
        "exchange"         : exchange,
        "quantity"         : quantity,
        "price"            : round(live_price, 2),
        "total_value"      : round(total_cost, 2),
        "remaining_balance": remaining_balance,
        "order_id"         : new_order.id,
        "timestamp"        : new_order.timestamp.isoformat(),
    }