"""H4b - fixes for too-narrow ranges: (a) band range widened to the 5th-95th percentile, (b) blend = average
of band and bootstrap quantiles, (c) band quantiles with the 10-90 spread stretched by a factor k (k from 1.0 to 1.6)."""
import numpy as np,pandas as pd,lab
from h4_fans import boot_q,QS
P=lab.panel();P['t']=P.month.apply(lambda m:m.ordinal);P['r1']=P.groupby('key').tri.pct_change()
D=P.dropna(subset=['val','cum36']);recs=[]
for t in sorted(D.t.unique()):
    if t<pd.Period('2013-01','M').ordinal:continue
    tr=D[D.t+36<=t];te=D[D.t==t]
    if len(tr)<150:continue
    for _,row in te.iterrows():
        sb=tr[tr.band==row.band];sb=sb if len(sb)>=30 else tr
        b=boot_q(P[(P.key==row.key)&(P.t<=t)].r1.values)
        bq=np.quantile(sb.cum36,QS);w=np.quantile(sb.cum36,[.05,.95])
        rec=dict(y=row.cum36,w_in=w[0]<=row.cum36<=w[1])
        if b:
            m=(bq+b[0])/2;rec['blend_in80']=m[0]<=row.cum36<=m[4];rec['blend_in50']=m[1]<=row.cum36<=m[3];rec['blend_ploss']=((sb.cum36<0).mean()+b[1])/2
        for k in (1.0,1.2,1.3,1.4,1.6):
            lo=bq[2]-(bq[2]-bq[0])*k;hi=bq[2]+(bq[4]-bq[2])*k;rec[f'k{k}']=lo<=row.cum36<=hi
        recs.append(rec)
R=pd.DataFrame(recs);loss=(R.y<0)
out={'band_5_95_cover':lab.r(R.w_in.mean()),'blend_cover80':lab.r(R.blend_in80.mean()),'blend_cover50':lab.r(R.blend_in50.mean()),
 'blend_stated_loss':lab.r(R.blend_ploss.mean()),'observed_loss':lab.r(loss.mean()),'blend_brier_loss':lab.r(np.mean((R.blend_ploss-loss)**2),4),
 'stretch_cover80':{k:lab.r(R[f'k{k}'].mean()) for k in (1.0,1.2,1.3,1.4,1.6)}}
print(out);lab.save('h4b_fixes.json',out)
