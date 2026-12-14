"""H1b - The ledger should grade ranking, not odds. Tests:
(1) AUC of the valuation score for each event (walk-forward not needed: no fitting, the score is point-in-time);
(2) cross-sectional pairwise test: at each month, for every pair of indices whose scores differ by >= 30 points,
    does the cheaper one beat the richer one over the next 3 years? (share of pairs, by month, then averaged);
(3) shrinkage sweep for the band-probability model (k = 20..400) to see if heavier shrinkage earns skill.
"""
import numpy as np, pandas as pd, itertools, lab
P=lab.panel()
def auc(score,y):
    s=pd.Series(score).rank().values; y=np.asarray(y); n1=y.sum(); n0=len(y)-n1
    return (s[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
out={}
D=P[P.val.notna()]
for ev,col,fn,rel in [('beat_nifty_3y','rel36',lambda x:x>0,True),('beat_7pct_3y','fwd36',lambda x:x>0.07,False),('fall10_12m','fwd12',lambda x:x<-0.10,False)]:
    E=D[D[col].notna()]; E=E[E.key!='NIFTY50'] if rel else E
    y=fn(E[col]).astype(int).values
    a=auc(-E.val.values,y) if ev!='fall10_12m' else auc(E.val.values,y)
    half=E.month.astype(str)<'2016-06'
    out[ev]={'auc':lab.r(a),'auc_pre2016_06':lab.r(auc(-E.val[half].values if ev!='fall10_12m' else E.val[half].values,y[half.values])),'auc_post':lab.r(auc(-E.val[~half].values if ev!='fall10_12m' else E.val[~half].values,y[~half.values])),'n':len(E)}
# pairwise
rows=[]
for m,g in D[D.cum36.notna()].groupby('month'):
    g=g.set_index('key'); hits=[]
    for a,b in itertools.combinations(g.index,2):
        if abs(g.val[a]-g.val[b])<30: continue
        cheap,rich=(a,b) if g.val[a]<g.val[b] else (b,a)
        hits.append(g.cum36[cheap]>g.cum36[rich])
    if hits: rows.append((str(m),np.mean(hits),len(hits)))
pw=pd.DataFrame(rows,columns=['month','hit','pairs'])
out['pairwise_cheap_beats_rich_3y']={'months':len(pw),'mean_hit':lab.r(pw.hit.mean()),'median_hit':lab.r(pw.hit.median()),'share_months_above_half':lab.r((pw.hit>0.5).mean()),
  'by_year':pw.assign(y=pw.month.str[:4]).groupby('y').hit.mean().round(2).to_dict()}
print(out)
lab.save('h1b_ranking.json',out)
