import json
from pathlib import Path

from scripts import tune
from scripts.indicators.volume import detect_volume_trend


def test_run_tuning_writes_output_file(monkeypatch, tmp_path):
    created = tmp_path / "data"
    created.mkdir()

    sample_cfg = {
        "symbol": "TESTUSDT",
        "timeframes": ["1m", "5m"],
        "threshold": {"weak": 30, "strong": 60},
    }

    def fake_load_config(path="config.yaml"):
        return sample_cfg

    def fake_multi_timeframe_signal(symbol, tfs, cfg):
        return {tf: {"direction": "BUY", "probability": 90, "strength": "STRONG", "score": 75} for tf in tfs}

    monkeypatch.setattr(tune, "load_config", fake_load_config)
    monkeypatch.setattr(tune, "get_multi_timeframe_signal", lambda: fake_multi_timeframe_signal)

    # Ensure working directory for data output uses tmp_path
    monkeypatch.chdir(tmp_path)

    tune.run_tuning()

    output_file = tmp_path / "data" / "signal_tuning.json"
    assert output_file.exists(), "Tuning output file should be created"

    payload = json.loads(output_file.read_text())
    assert payload["symbol"] == "TESTUSDT"
    assert "results" in payload
    assert len(payload["results"]) == 4


def test_volume_detect_trend_with_zero_ma():
    # by design if historical average is zero, positive last => UP
    assert detect_volume_trend([0, 0, 0, 0, 5], ma_period=4) == "UP"
