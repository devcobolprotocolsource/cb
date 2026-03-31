"""RSI indicator"""
from typing import List


def rsi(values: List[float], period: int = 14) -> float:
    if not values or len(values) < 2:
        return 50.0
    try:
        import pandas as pd
        s = pd.Series(values)
        delta = s.diff().dropna()
    except Exception:
        # fallback simple calculation
        diffs = [j - i for i, j in zip(values[:-1], values[1:])]
        ups = [d for d in diffs if d > 0]
        downs = [-d for d in diffs if d < 0]
        if not ups and not downs:
            return 50.0
        avg_up = sum(ups) / max(1, len(ups))
        avg_down = sum(downs) / max(1, len(downs))
        rs = avg_up / (avg_down or 1e-9)
        return 100 - (100 / (1 + rs))
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    try:
        ma_up = up.ewm(alpha=1/period, adjust=False).mean()
        ma_down = down.ewm(alpha=1/period, adjust=False).mean()
        rs = ma_up / (ma_down.replace(0, 1e-9))
        rsi_series = 100 - (100 / (1 + rs))
        val = float(rsi_series.iloc[-1])
        if val < 0:
            return 0.0
        if val > 100:
            return 100.0
        return val
    except Exception:
        return 50.0
