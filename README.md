# 🤖 AI Trading Agent

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![CCXT](https://img.shields.io/badge/CCXT-powered-blue?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Autonomous AI-powered trading agent with technical analysis, risk management, and multi-strategy execution.**

</div>

---

## ✨ Features

- 📈 **Signal Engine** — RSI, MACD, Bollinger Bands, MA crossovers
- 🛡️ **Risk Manager** — Kelly sizing, drawdown protection, circuit breakers
- 🔄 **Async Architecture** — non-blocking market data ingestion
- 📊 **Backtesting** — replay historical data for strategy validation
- 🔌 **Extensible** — plug in your own signal generators
- 💱 **Multi-exchange** — CCXT-powered exchange connectivity

## 🏗️ Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Market Feed  │────▶│ TradingAgent │────▶│  RiskManager │
│  (CCXT/ws)    │     │ (agent.py)   │     │  (risk.py)   │
└──────────────┘     └──────────────┘     └──────────────┘
                           │
                           ▼
                  ┌──────────────┐
                  │ SignalEngine │
                  │ (signals.py) │
                  └──────────────┘
```

## 📦 Installation

```bash
git clone https://github.com/jacksparow61037-source/ai-trading-agent.git
cd ai-trading-agent
pip install -r requirements.txt
cp .env.example .env   # fill in your API keys
```

## 🚀 Quick Start

```python
from agent import TradingAgent, MarketSnapshot

agent = TradingAgent(symbols=["BTC/USDT"])

# Feed market data
snap = MarketSnapshot(
    timestamp=1234567890,
    symbol="BTC/USDT",
    open=60000, high=61000, low=59000,
    close=60500, volume=350.5,
)
agent.ingest(snap)

# Get trade decision
decision = await agent.evaluate("BTC/USDT")
print(f"{decision.action} → confidence {decision.confidence:.2f}")
```

## 🔧 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `BINANCE_API_KEY` | - | Exchange API key |
| `BINANCE_SECRET` | - | Exchange secret |
| `MAX_POSITION_PCT` | 0.10 | Max capital per position |
| `MAX_DRAWDOWN_PCT` | 0.20 | Circuit breaker threshold |
| `MIN_CONFIDENCE` | 0.55 | Minimum signal confidence |

## 🧪 Backtesting

```bash
python agent.py  # runs demo with simulated BTC data
```

## 📄 License

MIT
