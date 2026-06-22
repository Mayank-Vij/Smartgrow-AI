from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine
from .models import Base
from .routers import user, market, ai, analytics, trading
from .routers import automation   # ← NEW

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartGrow AI",
    description="Indian Stock Intelligence & Automated Trading Platform",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user.router,       prefix="/auth",       tags=["Auth"])
app.include_router(market.router,     prefix="/market",     tags=["Market"])
app.include_router(ai.router,         prefix="/ai",         tags=["AI"])
app.include_router(analytics.router,  prefix="/analytics",  tags=["Analytics"])
app.include_router(trading.router,    prefix="/trading",    tags=["Trading"])
app.include_router(automation.router, prefix="/automation", tags=["Automation"])  # ← NEW


@app.get("/")
def root():
    return {
        "message": "SmartGrow AI Backend Running 🚀",
        "version": "2.0.0",
        "features": [
            "Live NSE/BSE prices",
            "AI ML signals (Random Forest)",
            "Candlestick charts (fixed MultiIndex bug)",
            "Virtual paper trading",
            "Auto trending stocks",
            "Trade notifications",
            "Price alerts",
        ],
    }