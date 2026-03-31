"""Futures-related data sources"""
import requests


def get_funding_rate(
    symbol: str,
    retries: int = 2,
    timeout: int = 10,
) -> float:
    url = "https://fapi.binance.com/fapi/v1/fundingRate"
    params = {"symbol": symbol, "limit": 1}
    for _ in range(retries):
        try:
            resp = requests.get(url, params=params, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            if not data:
                continue
            val = float(data[-1].get("fundingRate", 0.0))
            return val
        except Exception:
            continue
    return 0.0


def get_open_interest(
    symbol: str,
    retries: int = 2,
    timeout: int = 10,
) -> float:
    url = "https://fapi.binance.com/fapi/v1/openInterest"
    params = {"symbol": symbol}
    for _ in range(retries):
        try:
            resp = requests.get(url, params=params, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            return float(data.get("openInterest", 0.0))
        except Exception:
            continue
    return 0.0
