"""Nifty-to-gold ratio: the Nifty 50 against gold, both in INR (backlog #28).

An INR version of the Dow-to-gold ratio (knowledge/bravos-research-channel.md).
  ratio = Nifty 50 total return index / (gold USD/oz x USD/INR)
Each month-end is placed in its PAST-ONLY percentile (at least 60 months of history), and the
script back-tests what the Nifty did against gold 12, 36 and 60 months later, by tercile.

DISPLAY ONLY: it does not change any model score.

Data: month-end Nifty 50 TRI from models/nse-history/tri_large.csv (NSE); months after its
last row are chained on with ^NSEI price moves (so dividends are left out for those months).
Gold (GC=F) and USD/INR (INR=X) daily closes from Yahoo, last close of each month; the current
month uses the latest close. Started by fetch_prices.py. Best effort: on a failed fetch the
previous file is kept. Writes data/nifty_gold.json. Standard library only.
"""
import csv, json, math, os, statistics, urllib.request, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'nifty_gold.json')
TRI = os.path.join(ROOT, 'models', 'nse-history', 'tri_large.csv')
UA = {'User-Agent': 'Mozilla/5.0 (entry-exit-board nifty-gold ratio)'}
MIN_HIST = 60
HORIZONS = (12, 36, 60)


def month_closes(symbol):
    # explicit period: with range=max Yahoo silently thins daily data to a coarser interval
    end = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1=1072915200&period2={end}&interval=1d'
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        j = json.load(r)['chart']['result'][0]
    out, last = {}, None
    for t, c in zip(j['timestamp'], j['indicators']['quote'][0]['close']):
        if c:
            d = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%d')
            out[d[:7]] = c      # later days overwrite earlier ones: last close of the month
            last = d
    return out, last


def main():
    gold, gold_day = month_closes('GC%3DF')
    fx, fx_day = month_closes('INR%3DX')
    nsei, nsei_day = month_closes('%5ENSEI')
    tri = {r['Date'][:7]: float(r['Total Returns Index']) for r in csv.DictReader(open(TRI))}
    # chain months after the TRI file ends with the Nifty price index
    last_tri = max(tri)
    for m in sorted(nsei):
        if m > last_tri and last_tri in nsei:
            tri[m] = tri[last_tri] * nsei[m] / nsei[last_tri]
    months = sorted(m for m in tri if m in gold and m in fx)
    ratio = {m: tri[m] / (gold[m] * fx[m]) for m in months}

    hist, rows = [], []
    for i, m in enumerate(months):
        past = [ratio[x] for x in months[:i + 1]]
        pct = sum(v <= ratio[m] for v in past) / len(past) if i >= MIN_HIST else None
        fwd = {h: round(math.log(ratio[months[i + h]] / ratio[m]) * 100, 1) for h in HORIZONS if i + h < len(months)}
        hist.append([m, round(ratio[m], 4), None if pct is None else round(pct * 100)])
        if pct is not None:
            rows.append((pct, fwd))

    def bucket(lo, hi, h):
        xs = [f[h] for p, f in rows if lo < p <= hi and h in f]
        if not xs:
            return None
        return {'median': round(statistics.median(xs), 1), 'nifty_ahead': round(sum(x > 0 for x in xs) / len(xs), 2), 'n': len(xs)}

    terciles = {name: {f'{h}m': bucket(lo, hi, h) for h in HORIZONS}
                for name, lo, hi in (('cheap', -1, 1 / 3), ('middle', 1 / 3, 2 / 3), ('rich', 2 / 3, 1))}
    now_m = months[-1]
    allv = list(ratio.values())
    full_pct = sum(v <= ratio[now_m] for v in allv) / len(allv)
    past_pct = hist[-1][2]
    out = {
        'built_at': datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        'asof': min(gold_day, fx_day, nsei_day if now_m > last_tri else now_m + '-28'),
        'month': now_m,
        'ratio': round(ratio[now_m], 4),
        'pct_past': past_pct,
        'pct_full': round(full_pct * 100),
        'zone': 'Nifty cheap vs gold' if past_pct <= 33 else 'Nifty rich vs gold' if past_pct > 66 else 'Middle of the range',
        'peak': [max(ratio, key=ratio.get), round(max(allv), 4)],
        'trough': [min(ratio, key=ratio.get), round(min(allv), 4)],
        'from': months[0],
        'tri_until': last_tri,
        'change_12m': round((ratio[now_m] / ratio[months[-13]] - 1) * 100, 1) if len(months) > 12 else None,
        'terciles': terciles,
        'history': hist,
        'applies_to': ['NIFTY50', 'GLB_NIFTY50', 'GOLD'],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w'), separators=(',', ':'), allow_nan=False)
    print(f"nifty/gold: {now_m} ratio {out['ratio']} past-only pct {past_pct} ({out['zone']}); {len(months)} months from {months[0]}")


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f'WARN nifty_gold: {type(e).__name__}: {e} (keeping previous file)')
