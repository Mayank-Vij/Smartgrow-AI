<div align="center">

# 📈 SmartGrow AI

### AI-Powered Indian Stock Trading & Intelligence Platform

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Latest-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Plotly](https://img.shields.io/badge/Plotly-Charts-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com)

**SmartGrow AI** is a full-stack paper trading platform for Indian stock markets (NSE & BSE)
featuring a Random Forest ML signal engine, live candlestick charts, automated trending scanners,
real-time portfolio analytics, and a price alert system — all in a single-page dark-themed UI.

[Features](#-features) · [Tech Stack](#-tech-stack) · [Setup](#-setup) · [API Docs](#-api-reference) · [Project Structure](#-project-structure)

---

![SmartGrow AI Dashboard](https://via.placeholder.com/900x480/050816/2563EB?text=SmartGrow+AI+Dashboard)

</div>

---

## ✨ Features

### 🤖 AI Signal Engine
- **Random Forest Classifier** (200 estimators) trained on 2 years of price history per stock
- 6 engineered features: 1-day return, 5-day return, volatility, SMA-10, SMA-20, RSI(14)
- Signals: **BUY** (P > 65%), **SELL** (P < 35%), **HOLD** (otherwise)
- Per-stock metrics: confidence score, trend direction, market sentiment, support & resistance, risk score

### 📊 Live Market Data
- Real-time NSE & BSE prices via Yahoo Finance
- 6-month candlestick charts with **MA20**, **MA50**, **Volume** subplot, and **RSI(14)** subplot
- Automatic NSE → BSE fallback on every data fetch
- Universal fix for yfinance MultiIndex column bug (v0.2.x+)

### ⚡ Paper Trading Engine
- ₹1,00,000 virtual starting capital per account
- Buy & sell on NSE or BSE with live prices
- Prevents overselling (validates holdings before SELL)
- Insufficient balance guard on BUY orders

### 💼 Portfolio Analytics
- Live market-to-market P&L per position
- Overall return %, portfolio status (PROFIT / LOSS / NEUTRAL)
- Holdings heatmap by return %
- Portfolio allocation donut chart (Plotly)
- Trade volume bar chart over time

### 🔥 Automation
- **Trending Scanner** — scans 40 NSE large-caps in parallel using `ThreadPoolExecutor`, returns top 5 gainers & losers
- **Price Alerts** — set above/below target alerts, checked every 60 seconds
- **Trade Notifications** — every executed trade fires a notification into your inbox
- **Auto-Watchlist** — add trending stocks to watchlist with one click

### 🔔 Notification System
- Bell icon with unread badge count
- Notification types: trade confirmations, price alert triggers, system messages
- Mark individual or all notifications as read
- Polled every 60 seconds silently in the background

### 🔐 Authentication
- JWT-based auth (python-jose)
- Password hashing with pbkdf2_sha256 (passlib)
- Protected routes via FastAPI `Depends()` injection
- Token stored in `localStorage`, auto-logout on 401

---

## 🛠 Tech Stack

### Backend
| Layer | Technology | Purpose |
|---|---|---|
| Framework | FastAPI 0.110 | REST API, routing, dependency injection |
| ORM | SQLAlchemy 2.0 | Database models, queries, sessions |
| Database | PostgreSQL | Persistent storage for users & orders |
| Auth | python-jose + passlib | JWT tokens + password hashing |
| ML | scikit-learn | Random Forest signal classifier |
| Data | yfinance + pandas + numpy | Market data fetching & feature engineering |
| Charts | Plotly | Interactive candlestick charts returned as JSON |
| Server | Uvicorn | ASGI server |

### Frontend
| Layer | Technology | Purpose |
|---|---|---|
| Architecture | Vanilla JS SPA | Single-page app, no framework |
| Charts | Plotly.js CDN | Candlestick + subplot rendering |
| Fonts | Google Fonts (Space Grotesk + Inter + JetBrains Mono) | Typography |
| State | localStorage | Token, watchlist, user preferences |
| Styling | Pure CSS (CSS variables, glassmorphism) | Dark theme UI |

---

## 📁 Project Structure

```
smartgrow-ai/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app, router registration, CORS
│   │   ├── database.py               # SQLAlchemy engine, SessionLocal, Base
│   │   ├── models.py                 # User, Order ORM models
│   │   ├── schemas.py                # Pydantic request/response schemas
│   │   ├── auth.py                   # JWT creation, password hashing, get_current_user
│   │   │
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── user.py               # POST /auth/signup, POST /auth/login
│   │   │   ├── market.py             # GET /market/live-price, /market/candlestick
│   │   │   ├── ai.py                 # GET /ai/signal
│   │   │   ├── analytics.py          # GET /analytics/portfolio-summary
│   │   │   ├── trading.py            # POST /trading/trade, GET /trading/history
│   │   │   └── automation.py         # Trending, alerts, notifications
│   │   │
│   │   └── services/
│   │       ├── ai_service.py         # Random Forest ML pipeline
│   │       ├── chart_service.py      # Plotly candlestick builder (MultiIndex fixed)
│   │       ├── market_service.py     # Live price fetcher
│   │       ├── portfolio_analytics.py# P&L calculator
│   │       ├── portfolio_service.py  # Holdings aggregator
│   │       └── trading_service.py    # Trade executor + notification hook
│   │
│   ├── requirements.txt
│   ├── .env                          # ← NOT committed (see .gitignore)
│   ├── .env.example                  # ← Template (safe to commit)
│   └── .gitignore
│
├── frontend/
│   └── index.html                    # Complete SPA (2800+ lines)
│
└── README.md
```

---

## 🚀 Setup

### Prerequisites
- Python 3.10+
- PostgreSQL (running locally or remote)
- Git

---

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/smartgrow-ai.git
cd smartgrow-ai
```

---

### 2. Backend setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

# Install dependencies
pip install -r requirements.txt
```

---

### 3. Environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

Open `.env` and set:

```env
DATABASE_URL=your_postgresql_connection_string
SECRET_KEY=your_generated_secret_key
ALGORITHM=HS256
```

**Generate a secure SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**DATABASE_URL format:**
```
postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME
```

> ⚠️ Never commit your `.env` file. It is already listed in `.gitignore`.

---

### 4. Create the database

Make sure PostgreSQL is running, then create your database:

```sql
CREATE DATABASE smartgrow;
```

SQLAlchemy will auto-create the tables (`users`, `orders`) on first run via:
```python
Base.metadata.create_all(bind=engine)
```

---

### 5. Run the backend

```bash
uvicorn app.main:app --reload
```

Server starts at **http://localhost:8000**  
Interactive API docs at **http://localhost:8000/docs**

---

### 6. Run the frontend

Open `frontend/index.html` directly in your browser, or use VS Code Live Server extension.

Make sure the `API` constant in `index.html` matches your backend:
```javascript
const API = 'http://localhost:8000';  // line ~820 in index.html
```

---

## 📡 API Reference

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/signup` | Register new user, returns JWT |
| POST | `/auth/login` | Login with email + password, returns JWT |

### Market
| Method | Endpoint | Description |
|---|---|---|
| GET | `/market/live-price?ticker=RELIANCE` | Live NSE & BSE prices |
| GET | `/market/candlestick/{ticker}` | 6-month OHLC + MA20 + MA50 + Volume + RSI |

### AI
| Method | Endpoint | Description |
|---|---|---|
| GET | `/ai/signal?ticker=INFY` | Random Forest buy/sell signal + all metrics |

### Trading *(requires auth)*
| Method | Endpoint | Description |
|---|---|---|
| POST | `/trading/trade?ticker=TCS&exchange=NSE&quantity=10&order_type=BUY` | Execute trade |
| GET | `/trading/history` | All orders for current user |

### Analytics *(requires auth)*
| Method | Endpoint | Description |
|---|---|---|
| GET | `/analytics/portfolio-summary` | Live P&L, holdings, overall return |

### Automation *(requires auth)*
| Method | Endpoint | Description |
|---|---|---|
| GET | `/automation/trending` | Top 5 gainers + losers (40-stock scan) |
| GET | `/automation/top-gainers` | Quick top 5 gainers (20-stock scan) |
| GET | `/automation/alerts` | Get user's price alerts |
| POST | `/automation/alerts?ticker=RELIANCE&target=1600&direction=above` | Set price alert |
| DELETE | `/automation/alerts/{ticker}` | Remove alert |
| GET | `/automation/alerts/check` | Check alerts against live prices |
| GET | `/automation/notifications` | Get all notifications |
| POST | `/automation/notifications/read` | Mark all as read |
| POST | `/automation/notifications/read/{id}` | Mark one as read |

---

## 🔐 Security

- Passwords are **never stored in plain text** — hashed with `pbkdf2_sha256` via passlib
- JWTs expire after **60 minutes**
- All trading & analytics endpoints require a valid Bearer token
- `SECRET_KEY` is loaded from environment variables only — never hardcoded
- CORS configured (set `allow_origins` to your domain in production)

---

## ⚠️ Known Limitations & Improvements Roadmap

### Current limitations
| Issue | Status |
|---|---|
| AI model retrains on every API call (slow) | Should be pre-trained & cached with `joblib` |
| Price alerts stored in memory (lost on restart) | Should be moved to a DB table |
| Notifications in memory only | Should be persisted in DB |
| No real money / real orders | Paper trading only by design |
| Simple 80/20 split (not time-series CV) | Should use `TimeSeriesSplit` |

### Planned features
- [ ] Stop-loss automation (auto-sell when loss exceeds X%)
- [ ] Email / WhatsApp alerts via SendGrid / Twilio
- [ ] MACD + Bollinger Bands on charts
- [ ] Sector-wise portfolio breakdown
- [ ] Backtesting engine for strategy testing
- [ ] Docker + deployment guide (Railway / Render)
- [ ] Model caching with `joblib`
- [ ] WebSocket for real-time price streaming

---

## 🧠 ML Model Details

```
Algorithm     :  Random Forest Classifier
Estimators    :  200 trees
Training data :  2 years of daily OHLCV (NSE preferred, BSE fallback)
Train/test    :  80% train / 20% test (chronological split)
Prediction    :  P(price up tomorrow)

Features used :
  Return_1d   →  1-day percentage return
  Return_5d   →  5-day percentage return
  Volatility  →  10-day rolling std of daily returns
  SMA_10      →  10-day simple moving average
  SMA_20      →  20-day simple moving average
  RSI         →  14-period Relative Strength Index

Signal rules  :
  P > 0.65    →  BUY
  P < 0.35    →  SELL
  otherwise   →  HOLD
```

> ⚠️ **Disclaimer:** This platform is for educational and portfolio demonstration purposes only.
> Signals are not financial advice. Do not use for real trading decisions.

---

## 📦 Dependencies

```
fastapi==0.110.0          # Web framework
uvicorn[standard]==0.29.0 # ASGI server
SQLAlchemy==2.0.29        # ORM
psycopg2-binary==2.9.9    # PostgreSQL driver
python-dotenv==1.0.1      # .env loader
passlib[bcrypt]==1.7.4    # Password hashing
python-jose[cryptography] # JWT tokens
pydantic==2.6.4           # Data validation
email-validator==2.1.1    # Email format validation
yfinance                  # Yahoo Finance market data
scikit-learn              # Random Forest ML
pandas                    # Data manipulation
numpy                     # Numerical computing
plotly                    # Interactive charts
```

---

## 👤 Author

- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [your-linkedin](https://linkedin.com/in/yourprofile)

---

## 📄 License

This project is licensed under the MIT License.

---

<div align="center">
  <sub>Built with FastAPI · scikit-learn · Plotly · PostgreSQL · Vanilla JS</sub>
</div>