import yfinance as yf
from collections import defaultdict


def get_live_price(symbol: str):
    stock = yf.Ticker(symbol)
    info = stock.info
    return info.get("regularMarketPrice") or info.get("currentPrice")


def calculate_portfolio_metrics(orders):

    holdings = defaultdict(lambda: {
        "quantity": 0,
        "total_invested": 0
    })

    # Build holdings from BUY and SELL
    for order in orders:

        key = (order.ticker, order.exchange)

        if order.order_type == "BUY":
            holdings[key]["quantity"] += order.quantity
            holdings[key]["total_invested"] += order.quantity * order.price

        elif order.order_type == "SELL":
            holdings[key]["quantity"] -= order.quantity
            holdings[key]["total_invested"] -= order.quantity * order.price

    total_invested = 0
    total_current_value = 0
    stock_breakdown = []

    for (ticker, exchange), data in holdings.items():

        if data["quantity"] <= 0:
            continue

        if exchange == "NSE":
            symbol = f"{ticker}.NS"
        else:
            symbol = f"{ticker}.BO"

        current_price = get_live_price(symbol)

        if not current_price:
            continue

        invested_amount = data["total_invested"]
        current_value = data["quantity"] * current_price
        profit_loss = current_value - invested_amount
        return_percent = (profit_loss / invested_amount) * 100 if invested_amount else 0

        total_invested += invested_amount
        total_current_value += current_value

        stock_breakdown.append({
            "ticker": ticker,
            "exchange": exchange,
            "quantity": data["quantity"],
            "avg_buy_price": round(invested_amount / data["quantity"], 2),
            "current_price": round(current_price, 2),
            "current_value": round(current_value, 2),
            "profit_loss": round(profit_loss, 2),
            "return_percent": round(return_percent, 2)
        })

    overall_pl = total_current_value - total_invested
    overall_return = (overall_pl / total_invested) * 100 if total_invested else 0

    # Separate profit and loss
    overall_profit = overall_pl if overall_pl > 0 else 0
    overall_loss = abs(overall_pl) if overall_pl < 0 else 0

    # Portfolio status
    if overall_pl > 0:
        portfolio_status = "PROFIT"
    elif overall_pl < 0:
        portfolio_status = "LOSS"
    else:
        portfolio_status = "NEUTRAL"

    return {
        "total_invested": round(total_invested, 2),
        "current_value": round(total_current_value, 2),
        "overall_profit": round(overall_profit, 2),
        "overall_loss": round(overall_loss, 2),
        "overall_return_percent": round(overall_return, 2),
        "portfolio_status": portfolio_status,
        "stocks": stock_breakdown
    }