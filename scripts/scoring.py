"""Scoring engine based on adaptive signal logic."""
from typing import Dict


def trend_score(price: float, ema20: float, ema50: float) -> float:
    score = 0.0
    if price > ema50:
        score += 30.0
    else:
        score -= 30.0
    if ema20 > ema50:
        score += 20.0
    else:
        score -= 20.0
    return score


def momentum_score(rsi_value: float) -> float:
    if rsi_value < 35:
        return 25.0
    if rsi_value > 65:
        return -25.0
    return 0.0


def macd_score(macd_val: float, macd_signal: float) -> float:
    if macd_val > macd_signal:
        return 20.0
    return -20.0


def volume_score(volume_trend: str) -> float:
    if volume_trend == "UP":
        return 15.0
    return -15.0


def funding_score(funding_rate: float) -> float:
    # extreme funding: sign of potential overheat
    if abs(funding_rate) > 0.02:
        return -20.0 * (abs(funding_rate) / 0.05)
    return 0.0


def oi_score(open_interest: float) -> float:
    if open_interest <= 0:
        return 0.0
    return min(15.0, (open_interest / 1e9) * 50.0)


def total_score(
    components: Dict[str, float],
    context: Dict[str, str] = None,
) -> int:
    s = 0.0
    weights = {
        "trend": 1.0,
        "momentum": 1.0,
        "macd": 1.0,
        "volume": 1.0,
        "funding": 1.0,
        "oi": 0.4,
    }

    if context:
        if context.get("volatility") == "HIGH":
            weights["momentum"] = 0.6
        if context.get("market_type") == "TRENDING":
            weights["trend"] = 1.2

    for k, v in components.items():
        s += v * weights.get(k, 1.0)

    if s > 100:
        s = 100.0
    if s < -100:
        s = -100.0
    return int(s)
