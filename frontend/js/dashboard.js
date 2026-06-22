function getToken() {

    return localStorage.getItem(
        "token"
    );

}

function updateGreeting() {

    const hour =
        new Date().getHours();

    let greeting =
        "Welcome";

    if (hour < 12) {

        greeting =
            "Good Morning";

    }

    else if (hour < 17) {

        greeting =
            "Good Afternoon";

    }

    else if (hour < 21) {

        greeting =
            "Good Evening";

    }

    else {

        greeting =
            "Good Night";

    }

    const username =
        getUsername();

    const welcomeText =
        document.getElementById(
            "welcomeUser"
        );

    if (welcomeText) {

        welcomeText.innerText =
            `${greeting} ${username}`;

    }
}

/* ==========================
   SEARCH STOCK
========================== */

function searchStock() {

    const ticker =
        document.getElementById("ticker")
        .value
        .trim()
        .toUpperCase();

    if (!ticker) {

        showToast(
            "Please enter a stock ticker",
            "error"
        );

        return;
    }

    const tradeTicker =
        document.getElementById(
            "tradeTickerDisplay"
        );

    if (tradeTicker)
        tradeTicker.value = ticker;

    const chartTicker =
        document.getElementById(
            "chartTicker"
        );

    if (chartTicker)
        chartTicker.innerText =
            ticker + " • NSE";

    loadChart(ticker);
    loadAISignal(ticker);
    loadLivePrice(ticker);
}
document.getElementById(
    "tradeTickerDisplay"
).value =
    ticker;

/* ==========================
   AI SIGNAL
========================== */

async function loadAISignal(ticker) {

    const aiBox =
        document.getElementById(
            "aiSignalBox"
        );

    aiBox.innerHTML = `
        <div class="signal-placeholder">
            Analyzing ${ticker}...
        </div>
    `;

    try {

        const response =
            await fetch(
                API +
                "/ai/signal?ticker=" +
                ticker
            );

        const data =
            await response.json();

        const signal =
            data.signals?.NSE ||
            Object.values(
                data.signals || {}
            )[0];

        if (!signal) {

            aiBox.innerHTML = `
                <div class="signal-placeholder">
                    No AI signal available
                </div>
            `;

            return;
        }

        document.getElementById(
            "recommendation"
        ).innerText =
            signal.recommendation +
            " (" +
            signal.confidence +
            "%)";

        const aiValue =
            document.getElementById(
                "kpiAIValue"
            );

        if (aiValue) {

            aiValue.innerText =
                signal.confidence +
                "%";

        }

        const riskElement =
    document.getElementById(
        "riskScore"
    );

if (riskElement) {

    riskElement.innerText =
        signal.risk_score ??
        "--";

}

const riskText =
    document.getElementById(
        "riskScoreText"
    );

if (
    riskText &&
    signal.risk_score !== undefined
) {

    if (
        signal.risk_score < 30
    ) {

        riskText.innerText =
            "Low Risk";

        riskText.className =
            "kpi-delta positive";

    }

    else if (
        signal.risk_score < 70
    ) {

        riskText.innerText =
            "Moderate Risk";

        riskText.className =
            "kpi-delta";

    }

    else {

        riskText.innerText =
            "High Risk";

        riskText.className =
            "kpi-delta negative";

    }
}

        renderAISignal(

            aiBox,

            ticker,

            signal.recommendation,

            signal.confidence,

            signal

        );

    } catch (err) {

        console.error(err);

        aiBox.innerHTML = `
        <div class="signal-placeholder">
            AI Signal unavailable
        </div>
        `;
    }
}

async function loadLivePrice(ticker) {

    try {

        const response =
            await fetch(
                API +
                "/market/live-price?ticker=" +
                ticker
            );

        const data =
            await response.json();

        const nse =
            data.prices?.NSE;

        if (!nse)
            return;

        const livePrice =
            document.getElementById(
                "livePrice"
            );

        if (livePrice) {

            livePrice.innerText =
                "₹" +
                nse.current_price;

        }

        const priceChange =
            document.getElementById(
                "priceChange"
            );

        if (priceChange) {

            priceChange.innerText =
                nse.change_percent +
                "%";

        }

    } catch (err) {

        console.error(err);

    }
}

/* ==========================
   PREMIUM AI CARD
========================== */

function renderAISignal(
    container,
    ticker,
    recommendation,
    confidence,
    raw
) {

    const config = {

        BUY: {
            color: "#10B981",
            icon: "↗"
        },

        SELL: {
            color: "#EF4444",
            icon: "↘"
        },

        HOLD: {
            color: "#F59E0B",
            icon: "●"
        }
    };

    const current =
        config[recommendation] ||
        config.HOLD;

    const expectedReturn =
    raw.expected_return || 0;

const risk =
    raw.risk_score || 0;

const trend =
    raw.trend || "-";

const sentiment =
    raw.market_sentiment || "-";

const support =
    raw.support || "-";

const resistance =
    raw.resistance || "-";

    container.innerHTML = `

    <div class="premium-ai-card">

        <div class="ai-top">

            <div>

                <div class="ai-ticker">
                    ${ticker}
                </div>

                <div class="ai-subtitle">
                    AI Market Analysis
                </div>

            </div>

            <div
            class="signal-badge"
            style="
                color:${current.color};
                background:${current.color}22;
            ">

            ${current.icon}
            ${recommendation}

            </div>

        </div>

        <div class="confidence-section">

            <div class="gauge-wrapper">

                <svg width="180"
                     height="180">

                    <circle
                    cx="90"
                    cy="90"
                    r="70"
                    stroke="#1F2937"
                    stroke-width="12"
                    fill="none"/>

                    <circle
                    id="confidenceCircle"
                    cx="90"
                    cy="90"
                    r="70"
                    stroke="${current.color}"
                    stroke-width="12"
                    fill="none"
                    stroke-linecap="round"
                    stroke-dasharray="440"
                    stroke-dashoffset="440"
                    transform="rotate(-90 90 90)"
                    />

                </svg>

                <div class="gauge-center">

                    <h2 id="confidenceNumber">
                    0%
                    </h2>

                    <span>
                    Confidence
                    </span>

                </div>

            </div>

        </div>

        <div class="prediction-grid">

            <div class="metric-card">

                <span>
                Expected Return
                </span>

                <strong class="positive">
                +${expectedReturn}%
                </strong>

            </div>

            <div class="metric-card">

                <span>
                Risk Level
                </span>

                <strong>
                ${risk}
                </strong>

            </div>

        </div>

        <div class="ai-summary">

            <h4>
            AI Insights
            </h4>

            <ul>

                <li>
                Momentum trend detected
                </li>

                <li>
                Volume accumulation
                </li>

                <li>
                Technical indicators aligned
                </li>

                <li>
                Confidence score generated
                </li>

            </ul>

        </div>

    </div>
    `;

    animateConfidenceGauge(
        confidence
    );
}

/* ==========================
   CONFIDENCE ANIMATION
========================== */

function animateConfidenceGauge(
    confidence
) {

    const circle =
        document.getElementById(
            "confidenceCircle"
        );

    const number =
        document.getElementById(
            "confidenceNumber"
        );

    if (!circle || !number)
        return;

    const circumference = 440;

    let current = 0;

    const timer =
        setInterval(() => {

        current++;

        circle.style.strokeDashoffset =
            circumference -
            (current / 100) *
            circumference;

        number.innerText =
            current + "%";

        if (
            current >= confidence
        ) {

            clearInterval(
                timer
            );

        }

    }, 15);
}

/* ==========================
   EXECUTE TRADE
========================== */

async function executeTrade() {

    const ticker =
        document.getElementById(
            "ticker"
        ).value;

    const quantity =
        document.getElementById(
            "quantity"
        ).value;

    const orderType =
        document.getElementById(
            "orderType"
        ).value;

    try {

        await fetch(

            API +
            "/trading/trade?ticker=" +
            ticker +
            "&exchange=NSE" +
            "&quantity=" +
            quantity +
            "&order_type=" +
            orderType,

            {
                method: "POST",

                headers: {
                    Authorization:
                        "Bearer " +
                        getToken()
                }
            }

        );

        showToast(
            "Trade Executed",
            "success"
        );

        loadPortfolio();
        loadHistory();

    } catch {

        showToast(
            "Trade Failed",
            "error"
        );

    }
}

/* ==========================
   PORTFOLIO
========================== */

async function loadPortfolio() {

    const response =
        await fetch(
            API +
            "/analytics/portfolio-summary",
            {
                headers: {
                    Authorization:
                    "Bearer " +
                    getToken()
                }
            }
        );

    const data =
        await response.json();

    const table =
        document.getElementById(
            "portfolioTable"
        );

    table.innerHTML = `
    <thead>
        <tr>
            <th>Ticker</th>
            <th>Qty</th>
            <th>Value</th>
            <th>P&L</th>
        </tr>
    </thead>
    <tbody>
    `;

    if (data.stocks) {

        data.stocks.forEach(stock => {

            table.innerHTML += `
            <tr>

                <td>${stock.ticker}</td>

                <td>${stock.quantity}</td>

                <td>
                ₹${stock.current_value}
                </td>

                <td class="${
                    stock.profit_loss >= 0
                    ? "positive"
                    : "negative"
                }">

                ₹${stock.profit_loss}

                </td>

            </tr>
            `;
        });

    }

    table.innerHTML +=
        "</tbody>";

    const portfolioKPI =
        document.getElementById(
            "kpiPortfolioValue"
        );

    if (portfolioKPI) {

        portfolioKPI.innerText =
            "₹" +
            (
                data.current_value || 0
            ).toLocaleString();

    }

    const totalPortfolio =
        document.getElementById(
            "totalPortfolioValue"
        );

    if (totalPortfolio) {

        totalPortfolio.innerText =
            "₹" +
            (
                data.current_value || 0
            ).toLocaleString();

    }

    const pnl =
        document.getElementById(
            "kpiPnLValue"
        );

    if (pnl) {

        pnl.innerText =
            "₹" +
            (
                (data.overall_profit || 0)
                -
                (data.overall_loss || 0)
            )
            .toLocaleString();

    }
}
/* ==========================
   ONLOAD
========================== */

window.onload = function() {

    checkAuth();

    updateGreeting();

    loadPortfolio();

    loadHistory();

};