"""Tuning script for scoring thresholds and signal characteristics."""
import sys
from pathlib import Path as _Path

import yaml


def get_multi_timeframe_signal():
    root = _Path(__file__).resolve().parents[1]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from scripts.signal import multi_timeframe_signal

    return multi_timeframe_signal


def load_config(path='config.yaml'):
    with open(path, 'r') as f:
        return yaml.safe_load(f)


def run_tuning():
    base = load_config()
    symbol = base.get('symbol', 'BTCUSDT')
    tfs = base.get('timeframes', ['10m', '30m', '1h', '1d'])
    multi_timeframe_signal = get_multi_timeframe_signal()

    tries = [
        {'weak': 30, 'strong': 60},
        {'weak': 40, 'strong': 70},
        {'weak': 50, 'strong': 80},
        {'weak': 35, 'strong': 65},
    ]

    results = []
    for i, thr in enumerate(tries, 1):
        cfg = base.copy()
        cfg['threshold'] = thr
        print(
            "\nIteration {}: thresholds weak={}, strong={}"
            .format(i, thr.get('weak'), thr.get('strong'))
        )
        out = multi_timeframe_signal(symbol, tfs, cfg)
        for tf, val in out.items():
            print(
                " {tf:>3} -> dir={direction:<7} prob={prob:>3} "
                "strength={strength:<7} score={score:>4}"
                .format(
                    tf=tf,
                    direction=val.get('direction', 'NO TRADE'),
                    prob=val.get('probability', 0),
                    strength=val.get('strength', 'NO TRADE'),
                    score=val.get('score', 0),
                )
            )
        results.append({'threshold': thr, 'signal': out})

    # Save summary w/ prefix
    out_path = _Path('data') / 'signal_tuning.json'
    out_path.parent.mkdir(exist_ok=True)
    with open(out_path, 'w') as f:
        import json
        json.dump({'symbol': symbol, 'results': results}, f, indent=2)
    print(f'\nWrote tuning summary to {out_path}')


if __name__ == '__main__':
    run_tuning()
