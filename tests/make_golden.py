"""Record golden scores: freeze models/ into the fixture, run every engine on it, keep 3 months per log.

Run only when a score change is intended and reviewed:  python3 tests/make_golden.py [--refreeze]
--refreeze also replaces the frozen inputs with today's models/ (otherwise the existing fixture is used).
"""
import json, os, sys, tempfile
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine_harness as H


def pick(df, keys, log):
    months = sorted(df.month.astype(str).unique())
    chosen = sorted({months[0], months[len(months) // 2], months[-1]})
    d = df[df.month.astype(str).isin(chosen)]
    if log.startswith('nifty500-stocks'):
        d = d[d.ticker.isin(H.STOCKS)]
    return [{k: (None if pd.isna(v) else v) for k, v in r.items()} for r in d.to_dict('records')]


def main():
    if '--refreeze' in sys.argv or not os.path.exists(H.FIXTURE):
        os.makedirs(os.path.dirname(H.FIXTURE), exist_ok=True)
        H.make_fixture(os.path.join(H.ROOT, 'models'), H.FIXTURE)
    with tempfile.TemporaryDirectory() as tmp:
        H.unpack(tmp); H.run_all(tmp)
        out = {}
        for log, (keys, eng) in H.LOGS.items():
            df = pd.read_csv(os.path.join(tmp, log), dtype={'month': str})
            out[log] = {'engine': eng, 'keys': ['month'] + keys, 'rows': pick(df, keys, log)}
    json.dump(out, open(H.GOLDEN, 'w'), indent=1, default=str)
    print('golden rows:', {k: len(v['rows']) for k, v in out.items()})


if __name__ == '__main__':
    main()
