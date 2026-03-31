"""Data fetcher for Binance Klines (OHLCV)
"""
import requests
import time
from typing import List, Dict

BINANCE_BASE = "https://api.binance.com"


def _map_timeframe(tf: str) -> str:
    mapping = {
        "10m": "10m",
        "30m": "30m",
        "1h": "1h",
        "1d": "1d",
    }
    return mapping.get(tf, tf)


def fetch_ohlc(symbol: str, timeframe: str, limit: int = 500) -> List[Dict]:
    """Fetch OHLCV from Binance and return normalized list of dicts.

    Each item has fields:
      - time (ISO8601)
      - open, high, low, close, volume (float)
    """
    interval = _map_timeframe(timeframe)
    url = f"{BINANCE_BASE}/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    for attempt in range(2):
        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            raw = resp.json()
            if not isinstance(raw, list) or len(raw) == 0:
                continue
            out = []
            for k in raw:
                if len(k) < 6:
                    continue
                ts = int(k[0]) // 1000
                try:
                    item = {
                        "time": time.strftime(
                            '%Y-%m-%dT%H:%M:%SZ', time.gmtime(ts)
                        ),
                        "open": float(k[1]),
                        "high": float(k[2]),
                        "low": float(k[3]),
                        "close": float(k[4]),
                        "volume": float(k[5]),
                    }
                except (ValueError, TypeError):
                    continue
                out.append(item)
            if out:
                return out
        except Exception:
            continue
    return []
