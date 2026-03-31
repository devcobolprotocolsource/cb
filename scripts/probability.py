"""Probability and direction determination"""
from typing import Dict


def score_to_probability(score: int, context: Dict[str, str] = None) -> int:
    try:
        s = float(score)
    except (TypeError, ValueError):
        s = 0.0
    max_score = 100
    normalized = max(0.0, min(1.0, abs(s) / max_score))
    context_weight = 1.0
    if context:
        vol = context.get("volatility", "LOW")
        if vol == "HIGH":
            context_weight += 0.05
        if context.get("market_type") == "TRENDING":
            context_weight += 0.1
        if context.get("liquidity") == "LOW":
            context_weight -= 0.1
    prob = normalized * context_weight * 100
    if prob != prob:  # NaN guard
        prob = 0.0
    prob = max(0, min(100, prob))
    return int(prob)


def determine_direction(score: int, no_trade_threshold: int = 35) -> str:
    if abs(score) <= no_trade_threshold:
        return "NO TRADE"
    return "NAIK" if score > 0 else "TURUN"


def determine_strength(score: int, thresholds: dict = None) -> str:
    if thresholds is None:
        thresholds = {"strong": 70, "medium": 45}
    a = abs(score)
    if a >= thresholds.get("strong", 70):
        return "STRONG"
    if a >= thresholds.get("medium", 45):
        return "MEDIUM"
    return "LOW"


def confidence_level(timeframe_signals: Dict[str, Dict]) -> str:
    dirs = [v.get("direction") for v in timeframe_signals.values()]
    counts = {"NAIK": dirs.count("NAIK"), "TURUN": dirs.count("TURUN")}
    if counts["NAIK"] == len(dirs) or counts["TURUN"] == len(dirs):
        return "HIGH"
    if max(counts.values()) >= len(dirs) - 1:
        return "MEDIUM"
    return "LOW"
