import os
import json
from scripts.scoring import total_score
from scripts.probability import score_to_probability, determine_direction, determine_strength, confidence_level


def test_total_score_clamp():
    assert total_score({"trend": 120, "momentum": 0}, context={"market_type": "RANGING"}) == 100
    assert total_score({"trend": -120, "momentum": 0}, context={"market_type": "RANGING"}) == -100


def test_probability_bounds():
    assert score_to_probability(200, context={"volatility": "HIGH"}) == 100
    assert score_to_probability(-50, context={"volatility": "LOW"}) == 50


def test_direction_strength():
    assert determine_direction(0) == "NO TRADE"
    assert determine_direction(50) == "NAIK"
    assert determine_direction(-50) == "TURUN"
    assert determine_strength(80) == "STRONG"
    assert determine_strength(50) == "MEDIUM"
    assert determine_strength(20) == "LOW"


def test_confidence_level():
    signals = {
        "10m": {"direction": "NAIK"},
        "30m": {"direction": "NAIK"},
        "1h": {"direction": "NAIK"},
    }
    assert confidence_level(signals) == "HIGH"


def test_scoring_components_and_context_weights():
    from scripts.scoring import (
        trend_score,
        momentum_score,
        macd_score,
        volume_score,
        funding_score,
        oi_score,
        total_score,
    )

    assert trend_score(110, 105, 100) == 50
    assert trend_score(90, 95, 100) == -50

    assert momentum_score(30) == 25
    assert momentum_score(70) == -25
    assert momentum_score(50) == 0

    assert macd_score(1.5, 1.0) == 20
    assert macd_score(0.5, 1.0) == -20

    assert volume_score("UP") == 15
    assert volume_score("DOWN") == -15

    assert funding_score(0.03) < 0
    assert funding_score(0.01) == 0

    assert oi_score(0) == 0
    assert oi_score(2e9) == 15
    assert oi_score(5e8) == 15  # capped by min(15, ...)

    base = {
        "trend": 30,
        "momentum": 25,
        "macd": 20,
        "volume": 15,
        "funding": 0,
        "oi": 10,
    }
    assert total_score(base) == 94
    assert total_score(base, context={"volatility": "HIGH", "market_type": "TRENDING"}) == 90


def test_score_to_probability_edge_cases():
    assert score_to_probability(None) == 0
    assert score_to_probability(0) == 0
    assert score_to_probability(50) == 50
    assert score_to_probability(150) == 100
    assert score_to_probability(50, context={"volatility": "HIGH", "market_type": "TRENDING"}) > 50


def test_determine_direction_strength_thresholds():
    assert determine_direction(0) == "NO TRADE"
    assert determine_direction(36) == "NAIK"
    assert determine_direction(-36) == "TURUN"
    assert determine_strength(10) == "LOW"
    assert determine_strength(50) == "MEDIUM"
    assert determine_strength(80) == "STRONG"
