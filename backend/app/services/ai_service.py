import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier


def fetch_indian_stock(ticker: str):

    exchanges = [
        f"{ticker}.NS",
        f"{ticker}.BO"
    ]

    for symbol in exchanges:

        stock = yf.Ticker(symbol)

        df = stock.history(
            period="2y"
        )

        if not df.empty:

            return df, symbol

    return None, None


def build_features(df):

    df["Return_1d"] = (
        df["Close"].pct_change()
    )

    df["Return_5d"] = (
        df["Close"].pct_change(5)
    )

    df["Volatility"] = (
        df["Return_1d"]
        .rolling(10)
        .std()
    )

    df["SMA_10"] = (
        df["Close"]
        .rolling(10)
        .mean()
    )

    df["SMA_20"] = (
        df["Close"]
        .rolling(20)
        .mean()
    )

    df["RSI"] = compute_rsi(
        df["Close"]
    )

    df["Target"] = np.where(
        df["Close"].shift(-1)
        > df["Close"],
        1,
        0
    )

    df.dropna(inplace=True)

    return df


def compute_rsi(series, period=14):

    delta = series.diff()

    gain = delta.where(
        delta > 0,
        0
    )

    loss = -delta.where(
        delta < 0,
        0
    )

    avg_gain = (
        gain.rolling(period)
        .mean()
    )

    avg_loss = (
        loss.rolling(period)
        .mean()
    )

    rs = avg_gain / avg_loss

    return (
        100 -
        (100 / (1 + rs))
    )


def generate_ai_signal(ticker: str):

    exchanges = {

        "NSE":
        f"{ticker}.NS",

        "BSE":
        f"{ticker}.BO"
    }

    results = {}

    for exchange, symbol in exchanges.items():

        try:

            stock = yf.Ticker(symbol)

            df = stock.history(
                period="2y"
            )

            if df.empty:
                continue

            info = stock.info

            live_price = (

                info.get(
                    "regularMarketPrice"
                )

                or

                info.get(
                    "currentPrice"
                )

            )

            if live_price:

                current_price = float(
                    live_price
                )

            else:

                current_price = float(
                    df["Close"]
                    .iloc[-1]
                )

            df = build_features(df)

            features = [

                "Return_1d",

                "Return_5d",

                "Volatility",

                "SMA_10",

                "SMA_20",

                "RSI"
            ]

            X = df[features]

            y = df["Target"]

            split = int(
                len(df) * 0.8
            )

            model = (
                RandomForestClassifier(
                    n_estimators=200,
                    random_state=42
                )
            )

            model.fit(
                X[:split],
                y[:split]
            )

            probability_up = (

                model
                .predict_proba(
                    X.iloc[-1:]
                )[0][1]

            )

            expected_return = float(
                df["Return_1d"]
                .iloc[-1]
            )

            daily_change = float(

                df["Close"]
                .pct_change()
                .iloc[-1]

            ) * 100

            latest_rsi = float(
                df["RSI"]
                .iloc[-1]
            )

            support = round(
                float(
                    df["Low"]
                    .tail(20)
                    .min()
                ),
                2
            )

            resistance = round(
                float(
                    df["High"]
                    .tail(20)
                    .max()
                ),
                2
            )

            volatility = round(
                float(
                    df["Volatility"]
                    .iloc[-1]
                ) * 100,
                2
            )

            if probability_up > 0.65:

                recommendation = "BUY"

            elif probability_up < 0.35:

                recommendation = "SELL"

            else:

                recommendation = "HOLD"

            if latest_rsi > 70:

                sentiment = "Overbought"

            elif latest_rsi < 30:

                sentiment = "Oversold"

            else:

                sentiment = "Neutral"

            risk_score = min(
                100,
                int(volatility * 10)
            )

            trend = (

                "Bullish"

                if
                current_price >
                df["SMA_20"]
                .iloc[-1]

                else

                "Bearish"

            )

            results[exchange] = {

                "current_price":
                    round(
                        current_price,
                        2
                    ),

                "daily_change_percent":
                    round(
                        daily_change,
                        2
                    ),

                "probability_up":
                    round(
                        float(
                            probability_up
                        ),
                        2
                    ),

                "expected_return":
                    round(
                        expected_return,
                        4
                    ),

                "recommendation":
                    recommendation,

                "confidence":
                    int(
                        probability_up
                        * 100
                    ),

                "trend":
                    trend,

                "market_sentiment":
                    sentiment,

                "rsi":
                    round(
                        latest_rsi,
                        2
                    ),

                "support":
                    support,

                "resistance":
                    resistance,

                "risk_score":
                    risk_score
            }

        except Exception:

            continue

    if not results:

        return {
            "error":
            "Invalid ticker"
        }

    return {

        "ticker":
            ticker,

        "signals":
            results
    }