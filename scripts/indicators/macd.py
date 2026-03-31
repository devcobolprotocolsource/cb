"""MACD indicator"""
from typing import List


def macd(
    values: List[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> dict:
    if not values:
        return {"value": 0.0, "signal": 0.0}
    try:
        import pandas as pd
        s = pd.Series(values)
        ema_fast = s.ewm(span=fast, adjust=False).mean()
        ema_slow = s.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        return {
            "value": float(macd_line.iloc[-1]),
            "signal": float(signal_line.iloc[-1]),
        }
    except Exception:
        # fallback simple diff
        if len(values) < slow:
            return {"value": 0.0, "signal": 0.0}
        val = sum(values[-fast:]) / fast - sum(values[-slow:]) / slow
        val = float(val)
        return {"value": val, "signal": 0.0}
