"""Feature engineering for market metrics."""
from typing import List, Dict


def trend_strength(
    close: List[float],
    short: int = 20,
    long: int = 50,
) -> float:
    if not close or len(close) < long:
        return 0.0
    if len(close) >= short:
        sma_short = sum(close[-short:]) / short
    else:
        sma_short = sum(close) / len(close)
    if len(close) >= long:
        sma_long = sum(close[-long:]) / long
    else:
        sma_long = sum(close) / len(close)
    if sma_long == 0:
        return 0.0
    return (sma_short - sma_long) / sma_long


def volatility(
    close: List[float],
    high: List[float],
    low: List[float],
    period: int = 14,
) -> float:
    if not close or len(close) < period:
        return 0.0
    ranges = []
    for h, l, c in zip(high[-period:], low[-period:], close[-period:]):
        ranges.append(max(h - l, abs(h - c), abs(l - c)))
    return sum(ranges) / len(ranges) if ranges else 0.0


def momentum_strength(close: List[float], period: int = 14) -> float:
    if not close or len(close) < period + 1:
        return 0.0
    delta = close[-1] - close[-period]
    return delta / close[-period] if close[-period] != 0 else 0.0


def volume_strength(volume: List[float], period: int = 14) -> float:
    if not volume or len(volume) < period:
        return 0.0
    avg = sum(volume[-period:]) / period
    return (volume[-1] - avg) / avg if avg != 0 else 0.0


def feature_summary(data: List[Dict]) -> Dict:
    if not data:
        return {
            "trend_strength": 0.0,
            "volatility": 0.0,
            "momentum_strength": 0.0,
            "volume_strength": 0.0,
        }

    closes = [d["close"] for d in data]
    highs = [d["high"] for d in data]
    lows = [d["low"] for d in data]
    volumes = [d["volume"] for d in data]

    return {
        "trend_strength": trend_strength(closes),
        "volatility": volatility(closes, highs, lows),
        "momentum_strength": momentum_strength(closes),
        "volume_strength": volume_strength(volumes),
    }
