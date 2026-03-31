import pytest
from scripts.indicators.ema import ema
from scripts.indicators.rsi import rsi
from scripts.indicators.macd import macd
from scripts.indicators.volume import detect_volume_trend


def test_ema_simple():
    assert ema([1, 2, 3, 4, 5], 3) > 0


def test_rsi_range():
    val = rsi([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 8, 7, 6, 5])
    assert 0 <= val <= 100


def test_macd_values():
    res = macd([10, 11, 12, 13, 14, 15, 14, 13, 15, 16, 15, 16, 17, 18, 19, 20])
    assert isinstance(res, dict)
    assert "value" in res and "signal" in res


def test_volume_trend_up_and_down():
    assert detect_volume_trend([1, 1, 1, 1, 10], ma_period=4) == "UP"
    assert detect_volume_trend([10, 10, 10, 10, 9], ma_period=4) == "DOWN"
