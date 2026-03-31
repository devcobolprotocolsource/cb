"""Main orchestrator: runs pipeline and writes /data/signal.json"""
import json
import logging
import sys
from pathlib import Path
from pathlib import Path as _Path
import yaml

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def get_multi_timeframe_signal():
    from scripts.signal import multi_timeframe_signal

    return multi_timeframe_signal


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def ensure_data_dir():
    p = Path("data")
    p.mkdir(parents=True, exist_ok=True)


def run():
    logging.basicConfig(level=logging.INFO)
    cfg = load_config("config.yaml")
    symbol = cfg.get("symbol", "BTCUSDT")
    timeframes = cfg.get(
        "timeframes",
        ["10m", "30m", "1h", "1d"],
    )
    multi_timeframe_signal = get_multi_timeframe_signal()
    ensure_data_dir()
    logging.info("Generating signals for %s %s", symbol, timeframes)
    timeframe_signals = multi_timeframe_signal(symbol, timeframes, cfg)
    market_context = {
        "type": "UNKNOWN",
        "volatility": "UNKNOWN",
        "liquidity": "UNKNOWN",
    }
    if timeframe_signals:
        first = next(iter(timeframe_signals.values()))
        if isinstance(first, dict):
            market_context = first.get("context", market_context)

    results = {
        symbol: timeframe_signals,
        "market_context": market_context,
        "last_update": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        ).isoformat(),
    }

    out_path = Path("data") / "signal.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    logging.info("Wrote %s", out_path)


def run_safe():
    try:
        run()
    except Exception as exc:
        logging.error("Main pipeline failed: %s", exc, exc_info=True)
        ensure_data_dir()
        fallback = {"status": "ERROR", "message": "fallback due to failure"}
        out_path = Path("data") / "signal.json"
        with open(out_path, "w") as f:
            json.dump(fallback, f, indent=2)
        logging.info("Wrote fallback JSON to %s", out_path)


if __name__ == "__main__":
    run_safe()
