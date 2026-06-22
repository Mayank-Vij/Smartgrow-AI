"""
automation.py — SmartGrow AI Automation Router
-------------------------------------------------
Endpoints:
  GET  /automation/trending          → Top gainers/losers from NSE F&O universe
  GET  /automation/top-gainers       → Top 5 gaining stocks today
  GET  /automation/alerts            → Get user's price alerts
  POST /automation/alerts            → Set a price alert
  DELETE /automation/alerts/{ticker} → Remove an alert
  GET  /automation/notifications     → Get all notifications for user
  POST /automation/notifications/read→ Mark notifications as read
"""

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import datetime
import yfinance as yf
import pandas as pd

from ..database import SessionLocal
from ..auth import get_current_user
from ..models import User

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── NSE large-cap universe for trending scan ──────────────────────
NSE_UNIVERSE = [
    "RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK",
    "WIPRO",    "SBIN", "AXISBANK", "KOTAKBANK", "BAJFINANCE",
    "HINDUNILVR","MARUTI", "TITAN",   "ASIANPAINT","NESTLEIND",
    "TATAMOTORS","POWERGRID","NTPC",  "ONGC",      "COALINDIA",
    "SUNPHARMA", "DRREDDY", "CIPLA",  "DIVISLAB",  "APOLLOHOSP",
    "ADANIENT",  "ADANIPORTS","LT",   "ULTRACEMCO","GRASIM",
    "TATAPOWER", "TATASTEEL","JSWSTEEL","HINDALCO", "VEDL",
    "BHARTIARTL","TECHM",   "HCLTECH","MPHASIS",   "PERSISTENT",
]


def _flatten_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Universal MultiIndex fix for yfinance ≥ 0.2.x"""
    df.columns = [
        col[0] if isinstance(col, tuple) else col
        for col in df.columns
    ]
    return df


def _get_change(ticker: str) -> dict | None:
    """Fetch 1-day price change for a ticker. Returns None on failure."""
    try:
        df = yf.download(
            f"{ticker}.NS",
            period="5d",
            interval="1d",
            progress=False,
            auto_adjust=True,
        )
        if df.empty:
            return None

        df = _flatten_columns(df)
        df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
        df.dropna(subset=["Close"], inplace=True)

        if len(df) < 2:
            return None

        prev  = float(df["Close"].iloc[-2])
        curr  = float(df["Close"].iloc[-1])
        chg   = ((curr - prev) / prev) * 100

        return {
            "ticker"        : ticker,
            "exchange"      : "NSE",
            "current_price" : round(curr, 2),
            "prev_close"    : round(prev, 2),
            "change_percent": round(chg, 2),
        }
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────────
#  TRENDING / TOP GAINERS & LOSERS
# ─────────────────────────────────────────────────────────────────

@router.get("/trending")
def get_trending_stocks():
    """
    Scan NSE universe and return top 5 gainers + top 5 losers.
    Caches implicitly via yfinance local cache (~15 min stale on free tier).
    """
    import concurrent.futures

    results = []
    # Fetch in parallel (max 10 workers to avoid rate limiting)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(_get_change, t): t for t in NSE_UNIVERSE}
        for future in concurrent.futures.as_completed(futures):
            data = future.result()
            if data:
                results.append(data)

    if not results:
        return {"error": "Could not fetch market data"}

    results.sort(key=lambda x: x["change_percent"], reverse=True)

    gainers = [r for r in results if r["change_percent"] > 0][:5]
    losers  = [r for r in reversed(results) if r["change_percent"] < 0][:5]

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "gainers"  : gainers,
        "losers"   : losers,
        "scanned"  : len(results),
    }


@router.get("/top-gainers")
def get_top_gainers():
    """Quick endpoint — top 5 gainers only, faster scan (20 stocks)."""
    import concurrent.futures

    quick_universe = NSE_UNIVERSE[:20]
    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(_get_change, t): t for t in quick_universe}
        for future in concurrent.futures.as_completed(futures):
            data = future.result()
            if data and data["change_percent"] > 0:
                results.append(data)

    results.sort(key=lambda x: x["change_percent"], reverse=True)
    return {"gainers": results[:5], "timestamp": datetime.utcnow().isoformat()}


# ─────────────────────────────────────────────────────────────────
#  IN-MEMORY STORES  (replace with DB tables in production)
# ─────────────────────────────────────────────────────────────────

# { user_email: [ {ticker, target_price, direction, created_at}, ... ] }
_price_alerts: dict[str, list] = {}

# { user_email: [ {id, type, message, ticker, created_at, read}, ... ] }
_notifications: dict[str, list] = {}
_notif_counter = 0


def _add_notification(email: str, ntype: str, message: str, ticker: str = ""):
    global _notif_counter
    _notif_counter += 1
    _notifications.setdefault(email, []).append({
        "id"        : _notif_counter,
        "type"      : ntype,   # trade | alert | system
        "message"   : message,
        "ticker"    : ticker,
        "created_at": datetime.utcnow().isoformat(),
        "read"      : False,
    })


# ─────────────────────────────────────────────────────────────────
#  PRICE ALERTS
# ─────────────────────────────────────────────────────────────────

@router.get("/alerts")
def get_alerts(current_user: User = Depends(get_current_user)):
    return {
        "alerts": _price_alerts.get(current_user.email, [])
    }


@router.post("/alerts")
def set_alert(
    ticker   : str,
    target   : float,
    direction: str = "above",   # "above" or "below"
    current_user: User = Depends(get_current_user),
):
    """
    direction="above" → alert when price crosses above target
    direction="below" → alert when price drops below target
    """
    if direction not in ("above", "below"):
        return {"error": "direction must be 'above' or 'below'"}

    alerts = _price_alerts.setdefault(current_user.email, [])

    # Remove existing alert for same ticker+direction
    alerts[:] = [a for a in alerts if not (a["ticker"] == ticker and a["direction"] == direction)]

    alerts.append({
        "ticker"      : ticker.upper(),
        "target_price": round(target, 2),
        "direction"   : direction,
        "created_at"  : datetime.utcnow().isoformat(),
        "triggered"   : False,
    })

    _price_alerts[current_user.email] = alerts

    return {
        "message"  : f"Alert set: {ticker.upper()} {direction} ₹{target}",
        "alert_count": len(alerts),
    }


@router.delete("/alerts/{ticker}")
def delete_alert(
    ticker: str,
    current_user: User = Depends(get_current_user),
):
    alerts = _price_alerts.get(current_user.email, [])
    before = len(alerts)
    alerts[:] = [a for a in alerts if a["ticker"] != ticker.upper()]
    _price_alerts[current_user.email] = alerts
    removed = before - len(alerts)
    return {"message": f"Removed {removed} alert(s) for {ticker.upper()}"}


@router.get("/alerts/check")
def check_alerts(current_user: User = Depends(get_current_user)):
    """
    Check all user alerts against live prices and trigger notifications.
    Call this endpoint periodically (frontend polls every 60s).
    """
    alerts    = _price_alerts.get(current_user.email, [])
    triggered = []

    for alert in alerts:
        if alert["triggered"]:
            continue
        try:
            stock = yf.Ticker(f"{alert['ticker']}.NS")
            info  = stock.info
            price = info.get("regularMarketPrice") or info.get("currentPrice")
            if not price:
                continue
            price = float(price)

            hit = (
                (alert["direction"] == "above" and price >= alert["target_price"]) or
                (alert["direction"] == "below" and price <= alert["target_price"])
            )

            if hit:
                alert["triggered"]      = True
                alert["triggered_at"]   = datetime.utcnow().isoformat()
                alert["triggered_price"]= round(price, 2)

                msg = (
                    f"🔔 {alert['ticker']} has crossed {alert['direction']} "
                    f"₹{alert['target_price']} — now at ₹{price:.2f}"
                )
                _add_notification(current_user.email, "alert", msg, alert["ticker"])
                triggered.append(alert)

        except Exception:
            continue

    return {
        "triggered"      : triggered,
        "triggered_count": len(triggered),
        "checked"        : len(alerts),
    }


# ─────────────────────────────────────────────────────────────────
#  TRADE NOTIFICATION HOOK
#  Call this from trading_service after a trade executes.
# ─────────────────────────────────────────────────────────────────

def notify_trade_executed(
    email     : str,
    order_type: str,
    ticker    : str,
    exchange  : str,
    quantity  : int,
    price     : float,
    balance   : float,
):
    """Adds a trade notification to the user's inbox."""
    total = price * quantity
    emoji = "🟢" if order_type == "BUY" else "🔴"
    msg   = (
        f"{emoji} {order_type} executed: {quantity}× {ticker} ({exchange}) "
        f"@ ₹{price:.2f} — Total ₹{total:,.2f} — Balance ₹{balance:,.2f}"
    )
    _add_notification(email, "trade", msg, ticker)


# ─────────────────────────────────────────────────────────────────
#  NOTIFICATIONS
# ─────────────────────────────────────────────────────────────────

@router.get("/notifications")
def get_notifications(current_user: User = Depends(get_current_user)):
    notifs = _notifications.get(current_user.email, [])
    unread = sum(1 for n in notifs if not n["read"])
    return {
        "notifications": list(reversed(notifs)),  # newest first
        "unread_count" : unread,
        "total"        : len(notifs),
    }


@router.post("/notifications/read")
def mark_all_read(current_user: User = Depends(get_current_user)):
    for n in _notifications.get(current_user.email, []):
        n["read"] = True
    return {"message": "All notifications marked as read"}


@router.post("/notifications/read/{notif_id}")
def mark_one_read(
    notif_id    : int,
    current_user: User = Depends(get_current_user),
):
    for n in _notifications.get(current_user.email, []):
        if n["id"] == notif_id:
            n["read"] = True
            return {"message": "Notification marked as read"}
    return {"error": "Notification not found"}