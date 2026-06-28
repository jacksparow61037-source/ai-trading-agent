#!/usr/bin/env python3
"""
agent.py — Core AI Trading Agent

Event-driven architecture that ingests market data, generates trading signals
via technical indicators, applies risk management, and emits trade decisions.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

from signals import SignalEngine, Signal
from risk import RiskManager

logger = logging.getLogger("ai-trading-agent")


@dataclass
class MarketSnapshot:
    """Price / volume data for one tick."""
    timestamp: float
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class TradeDecision:
    """Output of the agent's reasoning pipeline."""
    symbol: str
    action: str               # BUY | SELL | HOLD
    confidence: float          # 0.0 – 1.0
    price: float
    size: float
    reason: str
    timestamp: float = field(default_factory=lambda: __import__("time").time())


class TradingAgent:
    """Orchestrates market data → signals → risk → trade decisions."""

    def __init__(
        self,
        symbols: list[str],
        risk: Optional[RiskManager] = None,
    ) -> None:
        self.symbols = symbols
        self.risk = risk or RiskManager()
        self.signal_engine = SignalEngine()
        self._history: dict[str, list[float]] = {s: [] for s in symbols}
        self._max_history = 500
        self._decision_cb: Optional[callable] = None

    def on_decision(self, cb: callable) -> None:
        """Register async callback(trade: TradeDecision) for decisions."""
        self._decision_cb = cb

    def ingest(self, snap: MarketSnapshot) -> None:
        """Feed one market tick into the agent."""
        history = self._history.setdefault(snap.symbol, [])
        history.append(snap.close)
        if len(history) > self._max_history:
            history[:] = history[-self._max_history:]

    async def evaluate(self, symbol: str) -> TradeDecision:
        """Generate a trade decision for *symbol* given current state."""
        prices = self._history.get(symbol, [])
        price = prices[-1] if prices else 0.0

        # ── default: HOLD ──────────────────────────────────────
        decision = TradeDecision(
            symbol=symbol,
            action="HOLD",
            confidence=0.0,
            price=price,
            size=0.0,
            reason="insufficient data" if len(prices) < 50 else "no signal",
        )

        if len(prices) < 50:
            return decision

        # ── generate signals ────────────────────────────────────
        signals: list[Signal] = []
        for sig, conf in self.signal_engine.evaluate_all(np.array(prices)):
            signals.append(Signal(name=sig, confidence=conf, price=price))

        if not signals:
            return decision

        # ── pick strongest signal ───────────────────────────────
        best = max(signals, key=lambda s: s.confidence)

        # ── risk check ─────────────────────────────────────────
        size, reason = self.risk.size_for(best, available_capital=10_000.0)

        if size <= 0:
            return TradeDecision(
                symbol=symbol, action="HOLD", confidence=best.confidence,
                price=price, size=0.0, reason=reason,
            )

        decision = TradeDecision(
            symbol=symbol,
            action=best.name,
            confidence=best.confidence,
            price=price,
            size=size,
            reason=f"{best.name} signal ({best.confidence:.2f}) → {reason}",
        )

        if self._decision_cb:
            await self._decision_cb(decision)

        return decision


# ── demo ─────────────────────────────────────────────────────────
async def _demo() -> None:
    logging.basicConfig(level=logging.INFO)
    agent = TradingAgent(symbols=["BTC/USDT"])

    # simulate some fake OHLC data
    import random
    price = 60_000.0
    for i in range(200):
        bar = 300
        price += random.uniform(-bar, bar)
        snap = MarketSnapshot(
            timestamp=i, symbol="BTC/USDT",
            open=price, high=price + bar, low=price - bar,
            close=price, volume=random.uniform(100, 500),
        )
        agent.ingest(snap)
        if i % 50 == 0:
            decision = await agent.evaluate("BTC/USDT")
            print(decision)

if __name__ == "__main__":
    asyncio.run(_demo())
