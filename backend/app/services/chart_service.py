"""
chart_service.py — Fixed & Enhanced
------------------------------------
Root cause of MA20=MA50=candlestick bug:
  yfinance ≥ 0.2.x returns MultiIndex columns: ('Close', 'INFY.NS')
  Accessing df["Close"] silently returns the whole DataFrame → all traces identical.

Fix: flatten ALL column tuples before any access.
"""

import json
import yfinance as yf
import plotly.graph_objs as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np


def _flatten_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Universal fix for yfinance MultiIndex columns.
    ('Close', 'INFY.NS') → 'Close'  works for any yfinance version.
    """
    df.columns = [
        col[0] if isinstance(col, tuple) else col
        for col in df.columns
    ]
    return df


def _compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain  = delta.clip(lower=0).rolling(period).mean()
    loss  = (-delta.clip(upper=0)).rolling(period).mean()
    rs    = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def get_candlestick_data(ticker: str):
    """
    Returns Plotly JSON with:
      - Candlestick (OHLC)
      - MA20 (orange)  ← was broken, now fixed
      - MA50 (purple)
      - Volume bar subplot
      - RSI subplot
    Falls back NSE → BSE automatically.
    """

    for suffix in [".NS", ".BO"]:
        symbol = f"{ticker}{suffix}"
        exchange_label = "NSE" if suffix == ".NS" else "BSE"

        try:
            df = yf.download(
                symbol,
                period="6mo",
                interval="1d",
                progress=False,
                auto_adjust=True,
            )

            if df.empty:
                continue

            # ── UNIVERSAL MULTIINDEX FIX ──────────────────────────────
            df = _flatten_columns(df)
            # ─────────────────────────────────────────────────────────

            # Validate columns exist
            required = {"Open", "High", "Low", "Close", "Volume"}
            if not required.issubset(set(df.columns)):
                continue

            # Cast to numeric (safety net)
            for col in ["Open", "High", "Low", "Close", "Volume"]:
                df[col] = pd.to_numeric(df[col], errors="coerce")

            df.dropna(subset=["Open", "High", "Low", "Close"], inplace=True)

            if len(df) < 10:
                continue

            # ── Indicators ──────────────────────────────────────────
            df["MA20"] = df["Close"].rolling(20).mean()
            df["MA50"] = df["Close"].rolling(50).mean()
            df["RSI"]  = _compute_rsi(df["Close"])

            # ── Build 3-row subplot: Price+MA | Volume | RSI ────────
            fig = make_subplots(
                rows=3, cols=1,
                shared_xaxes=True,
                row_heights=[0.60, 0.20, 0.20],
                vertical_spacing=0.03,
                subplot_titles=(
                    f"{ticker} ({exchange_label}) — 6 Month",
                    "Volume",
                    "RSI (14)",
                ),
            )

            # Row 1 — Candlestick
            fig.add_trace(
                go.Candlestick(
                    x=df.index,
                    open=df["Open"],
                    high=df["High"],
                    low=df["Low"],
                    close=df["Close"],
                    name="Price",
                    increasing_line_color="#10B981",
                    decreasing_line_color="#EF4444",
                    increasing_fillcolor="rgba(16,185,129,.75)",
                    decreasing_fillcolor="rgba(239,68,68,.75)",
                    whiskerwidth=0.3,
                ),
                row=1, col=1,
            )

            # Row 1 — MA20
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df["MA20"],
                    mode="lines",
                    name="MA20",
                    line=dict(color="#F59E0B", width=1.8),
                ),
                row=1, col=1,
            )

            # Row 1 — MA50
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df["MA50"],
                    mode="lines",
                    name="MA50",
                    line=dict(color="#8B5CF6", width=1.8),
                ),
                row=1, col=1,
            )

            # Row 2 — Volume bars (green up, red down)
            colors = [
                "#10B981" if c >= o else "#EF4444"
                for c, o in zip(df["Close"], df["Open"])
            ]
            fig.add_trace(
                go.Bar(
                    x=df.index,
                    y=df["Volume"],
                    name="Volume",
                    marker_color=colors,
                    opacity=0.7,
                    showlegend=False,
                ),
                row=2, col=1,
            )

            # Row 3 — RSI
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df["RSI"],
                    mode="lines",
                    name="RSI",
                    line=dict(color="#38BDF8", width=1.5),
                    showlegend=False,
                ),
                row=3, col=1,
            )
            # RSI reference lines
            for level, color in [(70, "rgba(239,68,68,.4)"), (30, "rgba(16,185,129,.4)")]:
                fig.add_hline(
                    y=level, line_dash="dot",
                    line_color=color, line_width=1,
                    row=3, col=1,
                )

            fig.update_layout(
                title=f"{ticker} Stock Analysis ({exchange_label})",
                xaxis_rangeslider_visible=False,
                template="plotly_dark",
                hovermode="x unified",
                height=700,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(size=12),
                ),
                margin=dict(l=50, r=30, t=80, b=40),
            )

            # Style y-axes
            fig.update_yaxes(
                gridcolor="rgba(255,255,255,.05)",
                zeroline=False,
                tickprefix="₹",
                row=1, col=1,
            )
            fig.update_yaxes(
                gridcolor="rgba(255,255,255,.05)",
                zeroline=False,
                row=2, col=1,
                tickprefix="",
            )
            fig.update_yaxes(
                gridcolor="rgba(255,255,255,.05)",
                zeroline=False,
                range=[0, 100],
                row=3, col=1,
            )
            fig.update_xaxes(
                gridcolor="rgba(255,255,255,.05)",
                zeroline=False,
            )

            return json.loads(fig.to_json())

        except Exception as e:
            print(f"[chart_service] {symbol} error: {e}")
            continue

    return {"error": f"No chart data found for {ticker} on NSE or BSE"}