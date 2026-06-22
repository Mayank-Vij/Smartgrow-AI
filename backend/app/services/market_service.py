import yfinance as yf


def get_live_price(ticker: str):

    exchanges = {
        "NSE": f"{ticker}.NS",
        "BSE": f"{ticker}.BO"
    }

    prices = {}

    company_name = None

    try:

        for exchange, symbol in exchanges.items():

            stock = yf.Ticker(symbol)

            info = stock.info

            if not company_name:
                company_name = (
                    info.get("longName")
                    or info.get("shortName")
                    or ticker
                )

            data = stock.history(period="5d")

            if data.empty:
                continue

            current_price = float(
                data["Close"].iloc[-1]
            )

            previous_price = float(
                data["Close"].iloc[-2]
            )

            change = (
                current_price -
                previous_price
            )

            change_percent = (
                (change / previous_price) * 100
            )

            prices[exchange] = {

                "current_price":
                    round(current_price, 2),

                "previous_close":
                    round(previous_price, 2),

                "change":
                    round(change, 2),

                "change_percent":
                    round(change_percent, 2),

                "market_status":
                    "OPEN"
            }

        if not prices:

            return {
                "error":
                "Invalid ticker or no data found"
            }

        return {

            "ticker": ticker,

            "company_name":
                company_name,

            "prices":
                prices
        }

    except Exception as e:

        return {
            "error": str(e)
        }