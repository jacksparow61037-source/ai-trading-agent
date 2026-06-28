#!/usr/bin/env python3
"""signals.py — Technical indicator engine for trade signal generation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

import numpy as np


@dataclass
class Signal:
    name: str       # BUY | SELL
    confidence: float  # 0.0 – 1.0
    price: float


class SignalEngine:
    """Generates trading signals from technical indicators."""

    def __init__(self, rsi_period: int = 14, ema_short: int = 12,
                 ema_long: int = 26, macd_signal: int = 9,
                 bb_period: int = 20, bb_std: float = 2.0) -> None:
        self.rsi_period = rsi_period
        self.ema_short = ema_short
        self.ema_long = ema_long
        self.macd_signal = macd_signal
        self.bb_period = bb_period
        self.bb_std = bb_std

    # ── RSI ─────────────────────────────────────────────────────
    @staticmethod
    def rsi(prices: np.ndarray, period: int = 14) -> float:
        if len(prices) < period + 1:
            return 50.0
        deltas = np.diff(prices[-period - 1:])
        gains = np.maximum(deltas, 0)
        losses = np.abs(np.minimum(deltas, 0))
        avg_gain = gains.mean()
        avg_loss = losses.mean()
        if avg_loss < 1e-9:
            return 100.0
        rs = avg_gain / avg_loss
        return 100.0 - (100.0 / (1.0 + rs))

    # ── EMA ─────────────────────────────────────────────────────
    @staticmethod
    def ema(prices: np.ndarray, period: int) -> float:
        if len(prices) < period:
            return float(prices[-1])
        alpha = 2.0 / (period + 1)
        result = prices[0]
        for p in prices[1:]:
            result = alpha * p + (1 - alpha) * result
        return result

    # ── MACD ────────────────────────────────────────────────────
    def macd(self, prices: np.ndarray) -> tuple[float, float, float]:
        ema_s = self.ema(prices, self.ema_short)
        ema_l = self.ema(prices, self.ema_long)
        macd_line = ema_s - ema_l

        # simple signal line
        macd_prices = np.array([self.ema(prices[:i], self.ema_short)
                                - self.ema(prices[:i], self.ema_long)
                                for i in range(len(prices))])
        signal_line = self.ema(macd_prices[-self.macd_signal:],
                               self.macd_signal) if len(macd_prices) >= self.macd_signal else macd_line

        return macd_line, signal_line, macd_line - signal_line

    # ── Bollinger Bands ─────────────────────────────────────────
    def bollinger(self, prices: np.ndarray) -> tuple[float, float, float]:
        window = prices[-self.bb_period:]
        sma = window.mean()
        std = window.std()
        return sma - self.bb_std * std, sma, sma + self.bb_std * std  # low, mid, high

    # ── evaluate all ────────────────────────────────────────────
    def evaluate_all(self, prices: np.ndarray) -> Iterator[tuple[str, float]]:
        """Yield (signal_name, confidence) pairs."""
        cur = prices[-1]

        # RSI
        rsi_val = self.rsi(prices, self.rsi_period)
        if rsi_val < 30:
            yield "BUY", min(1.0, (30 - rsi_val) / 20)
        elif rsi_val > 70:
            yield "SELL", min(1.0, (rsi_val - 70) / 20)

        # MACD
        macd_l, sig_l, hist = self.macd(prices)
        if hist > 0:
            yield "BUY", min(1.0, abs(hist) / (abs(cur) * 0.01))
        elif hist < 0:
            yield "SELL", min(1.0, abs(hist) / (abs(cur) * 0.01))

        # Bollinger
        bb_low, bb_mid, bb_high = self.bollinger(prices)
        if cur < bb_low:
            yield "BUY", min(1.0, (bb_low - cur) / (cur * 0.02))
        elif cur > bb_high:
            yield "SELL", min(1.0, (cur - bb_high) / (cur * 0.02))
