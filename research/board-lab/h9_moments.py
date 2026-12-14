"""H9 - Time machine: what the valuation proxy and the board's own score logs said at famous turning points,
and what followed. Checks whether a replay would teach the right lesson (and records where it would not)."""
import pandas as pd, lab, os
P=lab.panel()
MOMENTS={'2018-01':'Small-cap peak','2020-03':'Covid crash','2021-10':'Post-Covid peak','2022-06':'2022 low','2024-09':'2024 peak','2025-03':'2025 correction low'}
logs={k:pd.read_csv(os.path.join(lab.ROOT,'models',f)) for k,f in (('GOLD','gold-score-log.csv'),('NIFTY_board','nifty-score-log.csv'),('BTC','btc-score-log.csv'))}
out={}
for m,label in MOMENTS.items():
    g=P[P.month.astype(str)==m].set_index('key')
    row={'label':label,'proxy':{k:dict(val=lab.r(x.val,0),band=x.band,fwd12=lab.r(x.fwd12),fwd36=lab.r(x.cum36)) for k,x in g.iterrows() if pd.notna(x.val)}}
    for k,d in logs.items():
        s=d[d.month==m]
        if len(s): row[k]=dict(score=float(s.oscillator.iloc[0]),signal=s.signal.iloc[0])
    out[m]=row
    print(m,label,{k:(v['val'],v['fwd12']) for k,v in row['proxy'].items()},{k:row[k] for k in logs if k in row})
lab.save('h9_moments.json',out)
