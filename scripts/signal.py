"""Signal generator: combines fetching, indicators, scoring and probability."""
from typing import Dict, Any, List
import logging
from scripts.logger import info, warn
from scripts.data_fetch import fetch_ohlc
from scripts.data_sources.futures import get_funding_rate, get_open_interest
from scripts.features import feature_summary
from scripts.context import detect_market_context
from scripts.indicators.ema import ema
from scripts.indicators.rsi import rsi
from scripts.indicators.macd import macd
from scripts.indicators.volume import detect_volume_trend
from scripts.scoring import (
    trend_score,
    momentum_score,
    macd_score,
    volume_score,
    funding_score,
    oi_score,
    total_score,
)
from scripts.probability import (
    score_to_probability,
    determine_direction,
    determine_strength,
    confidence_level,
)


def generate_signal(
    symbol: str,
    timeframe: str,
    cfg: Dict[str, Any],
) -> Dict[str, Any]:
    info(f"Fetching data {symbol} {timeframe}")
    data = fetch_ohlc(symbol, timeframe)
    if not data:
        warn(f"No OHLC data for {symbol} {timeframe}")
        return {
            "direction": "NO TRADE",
            "probability": 0,
            "strength": "NO DATA",
            "score": 0,
        }

    if len(data) < 50:
        warn(
            f"Data length too short for {symbol} {timeframe}: "
            f"{len(data)} candles"
        )
        return {
            "direction": "NO TRADE",
            "probability": 0,
            "strength": "NO DATA",
            "score": 0,
        }

    for row in data:
        # reject if any zero values
        if not all(
            row.get(k) for k in ["open", "high", "low", "close", "volume"]
        ):
            warn(
                f"Invalid candle with zero value at {row.get('time')} "
                f"for {symbol} {timeframe}"
            )
            return {
                "direction": "NO TRADE",
                "probability": 0,
                "strength": "NO DATA",
                "score": 0,
            }

    closes = [d["close"] for d in data]
    volumes = [d["volume"] for d in data]

    ema_short = ema(closes, cfg.get("indicator", {}).get("ema_short", 20))
    ema_long = ema(closes, cfg.get("indicator", {}).get("ema_long", 50))
    rsi_v = rsi(closes, cfg.get("indicator", {}).get("rsi_period", 14))
    macd_res = macd(closes)
    vol_trend = detect_volume_trend(volumes)

    features = feature_summary(data)
    context = detect_market_context(features)

    fr = get_funding_rate(symbol)
    oi = get_open_interest(symbol)

    t_score = trend_score(closes[-1], ema_short, ema_long)
    m_score = momentum_score(rsi_v)
    mc_score = macd_score(
        macd_res.get("value", 0.0),
        macd_res.get("signal", 0.0),
    )
    v_score = volume_score(vol_trend)
    f_score = funding_score(fr)
    oi_s = oi_score(oi)

    comps = {
        "trend": t_score,
        "momentum": m_score,
        "macd": mc_score,
        "volume": v_score,
        "funding": f_score,
        "oi": oi_s,
    }
    total = total_score(comps, context)
    prob = score_to_probability(total, context)
    direction = determine_direction(
        total,
        cfg.get("threshold", {}).get("no_trade", 35),
    )
    strength = determine_strength(total, cfg.get("threshold", {}))

    return {
        "direction": direction,
        "probability": prob,
        "strength": strength,
        "score": total,
        "confidence": "",
        "funding_rate": fr,
        "open_interest": oi,
        "features": features,
        "context": context,
        "meta": {
            "ema_short": ema_short,
            "ema_long": ema_long,
            "rsi": rsi_v,
            "macd": macd_res,
            "volume_trend": vol_trend,
        },
    }


def multi_timeframe_signal(
    symbol: str,
    timeframes: List[str],
    cfg: Dict[str, Any],
) -> Dict[str, Any]:
    out = {}
    for tf in timeframes:
        try:
            out[tf] = generate_signal(symbol, tf, cfg)
        except Exception as e:
            logging.exception(
                "Error generating signal for %s %s: %s",
                symbol,
                tf,
                e,
            )
            out[tf] = {
                "direction": "NO TRADE",
                "probability": 0,
                "strength": "ERROR",
                "confidence": "LOW",
            }

    conf = confidence_level(out)
    for tf in out:
        out[tf]["confidence"] = conf
    return out
