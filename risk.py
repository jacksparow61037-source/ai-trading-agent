#!/usr/bin/env python3
"""risk.py — Position sizing, drawdown protection, and circuit breakers."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskManager:
    """Controls trade sizing and enforces risk limits."""

    max_position_pct: float = 0.10     # max 10% of capital per position
    max_drawdown_pct: float = 0.20     # stop if cumulative loss > 20% 
    kelly_fraction: float = 0.25       # fractional Kelly for conservative sizing
    min_confidence: float = 0.55       # ignore signals below this threshold

    _peak_capital: float = 10_000.0
    _current_capital: float = 10_000.0

    def size_for(
        self,
        signal,
        available_capital: float,
    ) -> tuple[float, str]:
        """
        Returns (position_size, reason_string).
        size=0 means do NOT trade.
        """
        self._current_capital = available_capital

        # ── confidence gate ─────────────────────────────────
        if signal.confidence < self.min_confidence:
            return 0.0, f"confidence {signal.confidence:.2f} < {self.min_confidence}"

        # ── drawdown check ──────────────────────────────────
        if self._current_capital > self._peak_capital:
            self._peak_capital = self._current_capital

        drawdown = 1.0 - (self._current_capital / self._peak_capital)
        if drawdown > self.max_drawdown_pct:
            return 0.0, f"drawdown {drawdown:.1%} > {self.max_drawdown_pct:.0%} (circuit breaker)"

        # ── position sizing (fractional Kelly) ──────────────
        kelly_size = self.kelly_fraction * signal.confidence * self.max_position_pct
        position = available_capital * kelly_size

        return position, (f"size={position:.2f} ({kelly_size:.1%} of capital), "
                          f"conf={signal.confidence:.2f}")

    def update_pnl(self, pnl: float) -> None:
        """Update internal capital after a trade closes."""
        self._current_capital += pnl
        if self._current_capital > self._peak_capital:
            self._peak_capital = self._current_capital

    def reset(self, capital: float = 10_000.0) -> None:
        self._peak_capital = capital
        self._current_capital = capital
