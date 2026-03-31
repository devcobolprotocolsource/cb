import json
from pathlib import Path
from scripts import main


def test_run_safe_creates_json(tmp_path, monkeypatch):
    calls = []

    def fake_multi(symbol, timeframes, cfg):
        calls.append((symbol, timeframes))
        return {"10m": {"direction": "NAIK", "probability": 80, "strength": "STRONG", "confidence": "HIGH"}}

    monkeypatch.setattr(main, "get_multi_timeframe_signal", lambda: fake_multi)
    monkeypatch.setattr(main, "load_config", lambda path="config.yaml": {"symbol": "BTCUSDT", "timeframes": ["10m"]})
    monkeypatch.chdir(tmp_path)

    main.run_safe()
    out_file = tmp_path / "data" / "signal.json"
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["BTCUSDT"]["10m"]["direction"] == "NAIK"
