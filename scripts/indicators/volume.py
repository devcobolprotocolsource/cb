"""Volume trend detection"""
from typing import List


def detect_volume_trend(volumes: List[float], ma_period: int = 20) -> str:
    """Return 'UP' if last volume > ma*1.2 else 'DOWN'.

    If insufficient data, returns 'DOWN'.
    """
    if not volumes:
        return "DOWN"
    if len(volumes) < 2:
        return "DOWN"
    import statistics
    if len(volumes) < ma_period:
        ma = statistics.mean(volumes[:-1]) if len(volumes) > 1 else volumes[-1]
    else:
        ma = statistics.mean(volumes[-ma_period:-1])
    last = volumes[-1]
    # Define significant as 1.2x moving average
    if ma == 0:
        return "UP" if last > 0 else "DOWN"
    if last >= 1.2 * ma:
        return "UP"
    return "DOWN"
