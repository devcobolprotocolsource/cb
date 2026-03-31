"""EMA indicator"""
from typing import List


def ema(values: List[float], period: int) -> float:
    """Return the last EMA value for a list of prices.

    If not enough data, returns the last price.
    """
    if not values:
        return 0.0
    try:
        import pandas as pd
        s = pd.Series(values)
        e = s.ewm(span=period, adjust=False).mean()
        return float(e.iloc[-1])
    except Exception:
        return float(values[-1])
