"""Market context detection."""
from typing import Dict


def detect_market_context(features: Dict) -> Dict:
    vol = features.get("volatility", 0.0)
    trend = features.get("trend_strength", 0.0)
    volume = features.get("volume_strength", 0.0)

    market_type = "RANGING"
    if abs(trend) > 0.02:
        market_type = "TRENDING"

    volatility = "LOW"
    if vol > 100:
        volatility = "HIGH"
    elif vol > 30:
        volatility = "MEDIUM"

    liquidity = "LOW"
    if volume > 0.2:
        liquidity = "HIGH"
    elif volume > 0.05:
        liquidity = "MEDIUM"

    return {
        "market_type": market_type,
        "volatility": volatility,
        "liquidity": liquidity,
    }
