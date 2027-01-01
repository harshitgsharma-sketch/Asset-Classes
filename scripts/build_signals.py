import pandas as pd, json, math, csv
import os,re,datetime
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M=os.path.join(ROOT,'models')+'/'
P=C=M
def band(s):
    if s is None or (isinstance(s,float) and math.isnan(s)): return None
    return 'Strong buy' if s<=20 else 'Buy' if s<=35 else 'Accumulate' if s<=50 else 'Hold' if s<=65 else 'Trim' if s<=80 else 'Exit'
def num(x):
    try:
        x=float(x); return None if math.isnan(x) else round(x,1)
    except: return None
def cov(x):
    if isinstance(x,str) and '/' in x:
        a,b=x.split('/'); return round(int(a)/int(b),2)
    return num(x)
items=[]
def latest(df):
    """Only the newest month of a score log that keeps one row per (month, item)."""
    return df[df.month.astype(str)==df.month.astype(str).max()] if 'month' in df else df
def add(**k):
    k['band']=band(k['score']); items.append(k)
def hist(df,col='oscillator'):
    return [[m,num(v)] for m,v in zip(df.month,df[col])]
def livem(df):
    """Months scored live (not reconstructed after the fact): the honest track record."""
    if 'source' not in df: return []
    return [m for m,src in zip(df.month,df['source']) if isinstance(src,str) and src.strip() and 'reconstructed' not in src.lower()]
def pxh(df,col):
    """Monthly price next to the score history (same months), for the price overlay and the back-test."""
    return [[m,(None if pd.isna(v) else float(v))] for m,v in zip(df.month,pd.to_numeric(df[col],errors='coerce'))]
def tier(h,c):
    if h>12: return 'A'
    return 'B' if (c is not None and c>=0.8) else 'C'
# core: gold, nifty
for key,f,nm,pc in [('GOLD','gold-score-log.csv','Gold','gold_usd'),('NIFTY50','nifty-score-log.csv','Nifty 50','nifty')]:
    d=pd.read_csv(C+f); r=d.iloc[-1]; h=hist(d)
    add(px_hist=pxh(d,pc),live_months=livem(d),id=key,name=nm,model='core',score=num(r.oscillator),signal=r.signal,buckets={'Valuation':num(r.valuation),'Timing':num(r.timing),'Filter':num(r['filter'])},history=h,coverage=num(r.coverage),tier='A',action=None,meta={'Source':r.source},flags='History before Nov-2026 reconstructed (±3 pts)')
# sectors
d=latest(pd.read_csv(C+'nifty-sectors-score-log.csv'))
for _,r in d.iterrows():
    add(id='SEC_'+r['index'],name=r['name'],model='sectors',score=num(r.absolute),signal=r.signal,buckets={'Valuation':num(r.valuation),'Sector cycle':num(r.sector_cycle),'Timing':num(r.timing),'Filter':num(r['filter']),'Relative vs Nifty':num(r.relative)},history=[],coverage=num(r.coverage),tier='B' if r.coverage>=0.8 else 'C',action=r.quadrant,meta={'PE':num(r.pe),'Core indicators':r.core_of_17+' (v1)'},flags=r['flags'] if isinstance(r['flags'],str) else '')
# factors
d=latest(pd.read_csv(P+'nifty-factors-score-log.csv'))
for _,r in d.iterrows():
    add(id='FAC_'+r['index'],name=r['name'],model='factors',score=num(r.absolute),signal=r.signal,buckets={'Valuation':num(r.valuation),'Factor cycle':num(r.factor_cycle),'Timing':num(r.timing),'Filter':num(r['filter']),'Relative vs Nifty':num(r.relative)},history=[],coverage=num(r.coverage),tier=tier(1,num(r.coverage)),action=r.quadrant,meta={'PE':num(r.pe),'Indicators':r.indicators},flags=r['flags'] if isinstance(r['flags'],str) else '')
# stocks
d=pd.read_csv(P+'nifty500-stocks-score-log.csv')
import json as _j
N50={x['ticker'] for x in _j.load(open(P+'nifty500-stocks-config.json'))['stocks']}
d=d[d.month==d.month.max()]
# growth and price-return inputs for the 5-year deep-value view (display only)
_inp=pd.read_csv(P+'nifty500-stocks-inputs-monthly.csv',dtype={'month':str})
_inp=_inp[_inp.month==_inp.month.max()].set_index('ticker')
_wl=os.path.join(P,'stock-watchlist.csv')
WATCH={x['Symbol'] for x in csv.DictReader(open(_wl,encoding='utf-8-sig'))} if os.path.exists(_wl) else set()
_c500=os.path.join(P,'nifty500-constituents.csv')
# NSE industry for every stock, so Nifty 50 names (hand-labelled sectors) group with the rest
IND={x['Symbol']:x['Industry'] for x in csv.DictReader(open(_c500,encoding='utf-8-sig'))} if os.path.exists(_c500) else {}
C500=set(IND)
if os.path.exists(_wl): IND.update({x['Symbol']:x['Industry'] for x in csv.DictReader(open(_wl,encoding='utf-8-sig')) if x['Symbol'] not in IND})
def growth(t):
    if t not in _inp.index: return None
    r=_inp.loc[t]
    if isinstance(r,pd.DataFrame): r=r.iloc[-1]
    eps=[float(x) for x in str(r.get('eps_hist','')).split() if x not in ('','nan')]
    return {'pg5':num(r.get('pg5')),'pg_ttm':num(r.get('pg_ttm')),'roe':num(r.get('roe')),'roe5':num(r.get('roe5')),
            'px1':num(r.get('px1')),'px3':num(r.get('px3')),'px5':num(r.get('px5')),'eps':eps,
            'eps_cagr':round(((eps[-1]/eps[0])**(1/(len(eps)-1))-1)*100,1) if len(eps)>=2 and eps[0]>0 and eps[-1]>0 else None}
for _,r in d.iterrows():
    c=cov(r.coverage)
    add(id='STK_'+r.ticker,name=r['name'],model='stocks',score=num(r.score) if 'NOT RATED' not in r.signal else None,signal=r.signal,buckets={'Valuation':num(r.valuation),'Quality':num(r.quality),'Momentum':num(r.momentum)},history=[],coverage=c,tier=tier(1,c),action=None,meta={'Ticker':r.ticker,'Universe':'Nifty 50' if r.ticker in N50 else ('Watchlist' if r.ticker in WATCH and C500 and r.ticker not in C500 else 'Nifty 500'),'Sector':r.sector,'Industry':IND.get(r.ticker,r.sector),'PE':num(r.pe),'Sector PE':num(r.sector_pe)},sidx=r.sector_index,flags=r['flags'] if isinstance(r['flags'],str) else '',growth=growth(r.ticker),watch=r.ticker in WATCH)
# global
d=latest(pd.read_csv(C+'global-indices-score-log.csv'))
for _,r in d.iterrows():
    nm=r['name'] if r['index']!='NIFTY50' else 'Nifty 50 (global 5-yr lens)'
    add(id='GLB_'+r['index'],name=f"{nm}" ,model='global',score=num(r.five_yr),signal=r.signal,buckets={'Valuation':num(r.valuation),'Macro':num(r.macro),'Currency':num(r.currency),'Timing':num(r.timing),'Filter':num(r['filter'])},history=[],coverage=num(r.coverage),tier=tier(1,num(r.coverage)),action=r.entry_plan,meta={'Economy':r.economy,'Exp. INR return % p.a. (net)':num(r.exp_inr_net),'Range':r.exp_inr_range if isinstance(r.exp_inr_range,str) else None,'Access':r.access},flags=r['flags'] if isinstance(r['flags'],str) else '')
# commodities
d=pd.read_csv(P+'commodities-score-log.csv')
_ccfg={c['key']:c for c in json.load(open(P+'commodities-config.json'))['commodities']}
for c,nm in [('SILVER','Silver'),('BRENT','Brent crude'),('COPPER','Copper'),('ALUMINIUM','Aluminium'),('ZINC','Zinc'),('IRONORE','Iron ore'),('NATGAS','Natural gas')]:
    s=d[d.commodity==c]
    if not len(s): continue
    r=s.iloc[-1]; h=hist(s)
    add(px_hist=pxh(s,'price_usd') if len(h)>1 else [],live_months=livem(s),id='CMD_'+c,name=nm,model='commodities',score=num(r.oscillator),signal=r.signal,buckets={'Valuation':num(r.valuation),'Timing':num(r.timing),'Filter':num(r['filter'])},history=h if len(h)>1 else [],coverage=num(r.coverage),tier=tier(len(h),num(r.coverage)),action=None,meta={'Price (USD)':num(r.price_usd),'Unit':_ccfg.get(c,{}).get('unit'),'As of':r.month,'Linked to':_ccfg.get(c,{}).get('ties'),'Indicators live':r.live},flags=('Price history: World Bank monthly averages, current month from Yahoo where it trades daily' if _ccfg.get(c,{}).get('history') else ('Month in progress; history reconstructed' if len(h)>1 else 'Only one month of history')))
# btc
d=pd.read_csv(P+'btc-score-log.csv'); r=d.iloc[-1]
add(px_hist=pxh(d,'btc_usd'),live_months=livem(d),id='BTC',name='Bitcoin',model='crypto',score=num(r.oscillator),signal=r.signal,buckets={'Valuation':num(r.valuation),'Timing':num(r.timing),'Filter':num(r['filter'])},history=hist(d),coverage=num(r.coverage),tier='A',action='Stage entries; cap at 5% of portfolio; 31.2% VDA tax, no loss set-off',meta={'Price (₹ lakh)':num(r.btc_inr_lakh)},flags='History reconstructed; macro filter high (79)')
# top coins after Bitcoin (altcoin_oscillator.py): indicative, price-and-cycle only
if os.path.exists(P+'altcoin-score-log.csv'):
    d=pd.read_csv(P+'altcoin-score-log.csv')
    for c in ['ETH','XRP','BNB','SOL']:
        s_=d[d.coin==c]
        if not len(s_): continue
        r=s_.iloc[-1]
        add(px_hist=pxh(s_,'price_usd'),id='CRY_'+c,name=r['name'],model='crypto',score=num(r.oscillator),signal=r.signal,buckets={'Valuation':num(r.valuation),'Timing':num(r.timing),'Filter':num(r['filter'])},history=hist(s_),coverage=num(r.coverage),tier='C',action='Indicative only; stage entries and keep all crypto within the 5% cap; 31.2% VDA tax, no loss set-off',meta={'Price (USD)':num(r.price_usd),'Indicators live':r.live},flags='Price-and-cycle model (no on-chain data); macro filter imported from the Bitcoin model')
# fixed income
d=latest(pd.read_csv(P+'fixed-income-score-log.csv'))
for _,r in d.iterrows():
    add(id='FI_'+r.instrument,name=r['name'],model='bonds',score=num(r.oscillator),signal=r.signal,buckets={'Valuation':num(r.valuation),'Timing':num(r.timing),'Filter':num(r['filter'])},history=[],coverage=num(r.coverage),tier=tier(1,num(r.coverage)),action=r.action,meta={'Yield %':num(r.yield_pct),'Access':r.access},flags='')
# carry
d=latest(pd.read_csv(P+'carry-score-log.csv'))
for _,r in d.iterrows():
    add(id='CRY_'+r.strategy,name=r['name'],model='carry',score=num(r.oscillator),signal=r.signal,buckets={},history=[],coverage=num(r.coverage),tier=tier(1,num(r.coverage)),action=r.action,meta={'Post-tax yield %':num(r.post_tax_yield_pct),'Edge vs liquid (pp)':num(r.edge_vs_liquid_post_tax_pp),'Tax scenario':r.tax_scenario,'Worst Nifty month since 2005':(f"{r.worst_month}: Nifty {r.worst_month_nifty_pct:.1f}%, covered call {r.worst_month_cc_pct:.1f}%" if isinstance(r.get('worst_month'),str) else None),'Best Nifty month (call caps it)':(f"{r.best_month}: Nifty +{r.best_month_nifty_pct:.1f}%, covered call +{r.best_month_cc_pct:.1f}%" if isinstance(r.get('best_month'),str) else None)},flags='Realised vol and dividend yield estimated')
# reits
d=latest(pd.read_csv(P+'real-assets-score-log.csv'))
for _,r in d.iterrows():
    c=cov(r.indicators_live)
    add(id='RE_'+r.key,name=r['name'],model='reits',score=num(r.oscillator),signal=r.signal,buckets={'Valuation':num(r.valuation),'Filter':num(r['filter']),'Timing':num(r.timing)},history=[],coverage=c,tier=tier(1,c),action=None,meta={'Type':r.family,'Distribution yield %':num(r.dist_yield_pct),'Spread vs G-sec (pp)':num(r.spread_vs_gsec_pp),'Price/NAV':num(r.price_to_nav),'Post-tax yield %':num(r.post_tax_yield_pct)},flags=r['flags'] if isinstance(r['flags'],str) else '')
# cities
d=pd.read_csv(P+'real-assets-city-log.csv')
for _,r in d.iterrows():
    add(id='CITY_'+r.city,name=r.city+' housing',model='property',score=num(r.valuation_score),signal=r.valuation_read,buckets={},history=[],coverage=None,tier='C',action='Valuation only: check the rent-vs-buy calculator on your own numbers',meta={'Rent yield %':num(r.rent_yield_pct),'Price CAGR 2019-26 %':num(r.price_cagr_2019_26_pct),'Source':r.source},flags='Valuation only, no timing; city indices lag')
# asset classes
d=latest(pd.read_csv(C+'asset-classes-score-log.csv'))
ac=[dict(id=r.asset,name=r['name'],family=r.family,score=num(r.valuation_score),read=r.valuation_read,tilt=r.tilt,own=num(r.own_model_oscillator),yield_=num(r.income_yield_pct),drivers=r.drivers,access=r.access) for _,r in d.iterrows()]
for a in ac: a['band']=band(a['score'])

# ---- freshness metadata: latest date mentioned in each model's log 'source' text, else month end
MON={m:i for i,m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'],1)}
CITATION_SOURCE_LOGS={'real-assets-score-log.csv','fixed-income-score-log.csv','asset-classes-score-log.csv','altcoin-score-log.csv'}
def latest_date(path,month_col='month'):
    d=pd.read_csv(M+path)
    # These four logs gained a 'source' column of citations in the provenance audit (board upgrade A2); its dates
    # are when sources were read, not the data date, so they must not move a model's as-of date. 'pulls' (why it
    # moved, B4) holds no dates either. Logs whose 'source' column predates A2 keep using it, as before.
    skip=['pulls']+(['source'] if path in CITATION_SOURCE_LOGS else [])
    txt=' '.join(str(x) for x in d.drop(columns=[c for c in skip if c in d]).astype(str).values.ravel())
    best=None
    for dd,mm,yy in re.findall(r'(\d{1,2})[- ]([A-Za-z]{3})[a-z]*[- ](\d{2,4})',txt):
        if mm.lower() not in MON: continue
        y=int(yy); y=y+2000 if y<100 else y
        try: dt=datetime.date(y,MON[mm.lower()],int(dd))
        except ValueError: continue
        if dt<=datetime.date.today() and (best is None or dt>best): best=dt
    if best is None and month_col in d:
        y,m=map(int,str(d[month_col].max()).split('-')); best=datetime.date(y,m,1)  # conservative: start of the scored month
    return best.isoformat() if best else None
MODELS={ # key: (log file, expected refresh cadence in days, how it is refreshed)
 'core':('nifty-score-log.csv',35,'monthly Claude run (3rd)'),
 'sectors':('nifty-sectors-score-log.csv',35,'monthly Claude run (3rd)'),
 'factors':('nifty-factors-score-log.csv',35,'monthly Claude run (3rd)'),
 'stocks':('nifty500-stocks-score-log.csv',35,'monthly Claude run (3rd)'),
 'global':('global-indices-score-log.csv',35,'monthly Claude run (3rd)'),
 'commodities':('commodities-score-log.csv',35,'monthly Claude run (3rd)'),
 'crypto':('btc-score-log.csv',35,'monthly Claude run (3rd)'),
 'bonds':('fixed-income-score-log.csv',35,'monthly Claude run (3rd)'),
 'carry':('carry-score-log.csv',35,'monthly Claude run (3rd)'),
 'reits':('real-assets-score-log.csv',35,'monthly Claude run (3rd)'),
 'property':('real-assets-city-log.csv',100,'quarterly (housing data is quarterly)'),
}
meta={k:{'asof':latest_date(f,'month' if k!='property' else 'x'),'cadence_days':c,'refresh':h} for k,(f,c,h) in MODELS.items()}
if meta['property']['asof'] is None: meta['property']['asof']=meta['reits']['asof']
# prices used by the last scoring run (for drift vs live prices on the page)
def last(path,col):
    d=pd.read_csv(M+path); return num(d[col].iloc[-1])
cm=pd.read_csv(M+'commodities-inputs-monthly.csv').iloc[-1]
run_prices={'gold_usd':last('gold-inputs-monthly.csv','gold_usd'),'silver_usd':num(cm.silver_usd),'brent_usd':num(cm.brent_usd),
 'copper_usd_t':num(cm.copper_usd_t),'btc_usd':last('btc-inputs-monthly.csv','btc_usd'),'usdinr':last('gold-inputs-monthly.csv','usdinr'),
 'nifty':last('nifty-inputs-monthly.csv','nifty')}
prices=None
pp=os.path.join(ROOT,'data','prices.json')
if os.path.exists(pp):
    try: prices=json.load(open(pp))
    except Exception: prices=None
# parabolic-move flag (scripts/fetch_parabolic.py): shown on the board, never changes a score
parabolic=None
pq=os.path.join(ROOT,'data','parabolic.json')
if os.path.exists(pq):
    try:
        pj=json.load(open(pq))
        for it in items:
            p=pj['items'].get(it['id'])
            if p and 'gap' in p:
                eps=p.get('episodes',[])
                it['parabolic']={'gap':p['gap'],'status':p['status'],'asof':p['asof'],'max_gap_1y':p['max_gap_1y'],
                    'from':p.get('history_from'),'episodes':len(eps),'last_episode':eps[-1] if eps else None,
                    'stale':bool(p.get('note'))}
                if p.get('drawdown'): it['drawdown']=dict(p['drawdown'],asof=p['asof'],stale=bool(p.get('note')))
                if p.get('setup'): it['setup']=dict(p['setup'],asof=p['asof'],stale=bool(p.get('note')))
        parabolic={'built_at':pj['built_at'],'rule':pj['rule'],'summary':pj['summary'],'setup_rule':pj.get('setup_rule')}
    except Exception as e:
        print('WARN parabolic.json unreadable:',e)
# thematic-fund froth (sectors model S4): latest reading + history for the board
amfi=None
aq=os.path.join(M,'amfi-thematic-monthly.csv')
if os.path.exists(aq):
    try:
        import sys; sys.path.insert(0,M)
        cwd=os.getcwd(); os.chdir(M)
        import sector_oscillator as so
        fr=so.amfi_froth(); os.chdir(cwd)
        ad=pd.read_csv(aq,dtype={'month':str})
        last=ad.iloc[-1]
        amfi={'month':last.month,'froth':fr.get(last.month),'history':[[m,fr[m]] for m in sorted(fr)],
              'them_net_cr':float(last.them_net_cr),'flow_3m_pct_aum':float(last.flow_3m_pct_aum),'share_3m':float(last.share_3m),
              'new_schemes_6m':int(last.new_schemes_6m),'aum_share':float(last.aum_share),
              'peak':(lambda r:[r.month,fr.get(r.month)])(ad.loc[ad.flow_3m_pct_aum.idxmax()]),
              'applies_to':['SEC_NEXT50','SEC_MIDSELECT','SEC_MIDCAP150','SEC_SMALLCAP250','SEC_NIFTY500','SEC_CPSE','SEC_DEFENCE','SEC_INFRA']}
    except Exception as e:
        print('WARN amfi froth:',e)
# Nifty-to-gold ratio (scripts/fetch_nifty_gold.py, backlog #28): display only, never changes a score
nifty_gold=None
nq=os.path.join(ROOT,'data','nifty_gold.json')
if os.path.exists(nq):
    try:
        nifty_gold=json.load(open(nq)); nifty_gold['history']=[[h[0],h[2]] for h in nifty_gold['history'] if h[2] is not None]
    except Exception as e: print('WARN nifty_gold.json unreadable:',e)
watchlist=[{'ticker':x['Symbol'],'name':x['Company Name'],'industry':x['Industry']} for x in csv.DictReader(open(_wl,encoding='utf-8-sig'))] if os.path.exists(_wl) else []
# market-cap rotation (scripts/size_rotation.py): Indian equities "Market cap" view, never changes a score
size_rotation=None
sq=os.path.join(ROOT,'data','size_rotation.json')
if os.path.exists(sq):
    try: size_rotation=json.load(open(sq))
    except Exception as e: print('WARN size_rotation.json unreadable:',e)
# ---- band back-test (display only): forward price return after each month, grouped by that month's band.
# Uses the 61-month score histories, most of them reconstructed, so it is a sanity check, not proof.
BANDS=['Strong buy','Buy','Accumulate','Hold','Trim','Exit']
def backtest(horizons=(12,24)):
    obs={H:[] for H in horizons}
    for it in items:
        h=it.get('history') or []; px=dict(it.get('px_hist') or [])
        if len(h)<13 or not px: continue
        months=[m for m,_ in h]
        for k,(m,sc) in enumerate(h):
            if sc is None or not px.get(m): continue
            for H in horizons:
                if k+H<len(months) and px.get(months[k+H]):
                    obs[H].append((band(sc),px[months[k+H]]/px[m]-1,it['id']))
    def summ(rows):
        out=[]
        for b in BANDS:
            r=sorted(x[1] for x in rows if x[0]==b); n=len(r)
            if not n: out.append({'band':b,'n':0}); continue
            med=r[n//2] if n%2 else (r[n//2-1]+r[n//2])/2
            out.append({'band':b,'n':n,'assets':len({x[2] for x in rows if x[0]==b}),'median':round(med,4),
                        'hit':round(sum(1 for x in r if x>0)/n,3),'p25':round(r[int(n*.25)],4),'p75':round(r[min(n-1,int(n*.75))],4)})
        return out
    ids=sorted({x[2] for H in horizons for x in obs[H]})
    ms=[m for it in items if it['id'] in ids for m,_ in it['history']]
    return {'horizons':list(horizons),'n':{str(H):len(obs[H]) for H in horizons},'assets':ids,
            'from':min(ms) if ms else None,'to':max(ms) if ms else None,
            'by_band':{str(H):summ(obs[H]) for H in horizons},
            'per_asset':{i:{str(H):summ([x for x in obs[H] if x[2]==i]) for H in horizons} for i in ids}}
bt=backtest()

# ---- score snapshots per model run, so the board can show what changed since the previous run.
# data/score-snapshots.json: {model: {asof: {id: score}}}; the current run overwrites its own key.
snp=os.path.join(ROOT,'data','score-snapshots.json')
try: snaps=json.load(open(snp))
except Exception: snaps={}
for k,m in meta.items():
    if not m['asof']: continue
    snaps.setdefault(k,{})[m['asof']]={it['id']:it['score'] for it in items if it['model']==k and it['score'] is not None}
    snaps[k]={a:snaps[k][a] for a in sorted(snaps[k])[-24:]}
for it in items:
    k=it['model']; cur=meta.get(k,{}).get('asof'); prev=None
    older=[a for a in sorted(snaps.get(k,{})) if cur and a<cur]
    if older and it['id'] in snaps[k][older[-1]]:
        prev={'score':snaps[k][older[-1]][it['id']],'asof':older[-1],'source':'previous run'}
    elif it.get('history') and len(it['history'])>1 and it['history'][-2][1] is not None:
        prev={'score':it['history'][-2][1],'asof':it['history'][-2][0],'source':'score history'}
    if prev: prev['band']=band(prev['score']); it['prev']=prev
    # prev3: the oldest reading within the last 3 months, so the Snapshot shows a quarter's drift, not every monthly wiggle
    try: cut=(datetime.date.fromisoformat(str(cur)[:10])-datetime.timedelta(days=92)).isoformat()
    except Exception: cut=None
    p3=None
    if cut:
        win=[a for a in older if a>=cut and it['id'] in snaps[k][a]]
        hw=[h for h in (it.get('history') or []) if h[1] is not None and cut[:7]<=str(h[0])[:7]<str(cur)[:7]]
        cands=[(a,snaps[k][a][it['id']]) for a in win]+[(str(h[0]),h[1]) for h in hw]
        if cands: a,sc=min(cands); p3={'score':sc,'asof':a,'band':band(sc)}
    if p3: it['prev3']=p3
    elif prev: it['prev3']=prev
os.makedirs(os.path.join(ROOT,'data'),exist_ok=True)
json.dump(snaps,open(snp,'w'),separators=(',',':'))

# ---- provisional scores at today's prices (scripts/provisional_scores.py): display only
provisional=None
try:
    provisional=json.load(open(os.path.join(ROOT,'data','provisional.json')))
    for it in items:
        p=provisional['items'].get(it['id'])
        if p: it['provisional']=dict(p,band=band(p['score']),at=provisional.get('prices_at'))
except Exception as e: print('WARN provisional.json:',e)
# ---- price triggers (enhancement #4, scripts/price_triggers.py): the price at which the reading would change band if only
# its own price moved. Shown only while the trigger file is for the reading's current month. Display only.
try:
    _tg=json.load(open(os.path.join(ROOT,'data','triggers.json')))['items']
    for it in items:
        t=_tg.get(it['id'])
        if t and it.get('score') is not None and abs(t['score']-it['score'])<0.06: it['trigger']=t
except Exception as e: print('WARN data/triggers.json:',e)

# ---- why it moved (scripts/why_moved.py, board upgrade B4): month-over-month change split into indicator contributions
try:
    import sys as _sys; _sys.path.insert(0,os.path.join(ROOT,'scripts')); import why_moved
    _why=why_moved.explain()
    for it in items:
        if it['id'] in _why: it['why']=_why[it['id']]
except Exception as e: print('WARN why_moved:',e)
# ---- shadow band history (board upgrade C7, research/bands): what followed similar scores in the reading's
# rebuilt history. Display only; the bands themselves are unchanged.
try:
    _od=json.load(open(os.path.join(ROOT,'research','bands','odds.json')))
    for it in items:
        o=_od['odds'].get(it['id'])
        if o and o.get('n',0)>=6: it['odds']=dict(o,near=_od.get('near_points'))
except Exception as e: print('WARN research/bands/odds.json:',e)
# ---- score ranges (enhancement #2, scripts/score_ranges.py): the score if the anchors and weights were set a little
# differently. Display only.
try:
    import score_ranges
    _rg=score_ranges.ranges()
    for it in items:
        g=_rg.get(it['id'])
        if g and it.get('score') is not None and abs(g['score']-it['score'])<0.06:
            it['range']={k:g[k] for k in ('lo','hi','same_band_pct','borderline','bands')}
except Exception as e: print('WARN score_ranges:',e)
# ---- challenger engines (enhancement #3, research/challengers): slimmer engines kept only on inputs with a record.
# Shadow only; on the published scale (published score + the challenger's difference from the rebuilt live score).
try:
    _ch=json.load(open(os.path.join(ROOT,'research','challengers','results.json')))
    for it in items:
        c=next((x for x in _ch['readings'] if x['id']==it['id']),None)
        if not c or it.get('score') is None: continue
        lt=c['latest']; g=c.get('grades') or {}
        cl=lambda v:None if v is None else round(min(100,max(1,it['score']+v-lt['live'])),1)
        it['challenger']=dict(month=c['month'],walk_forward=cl(lt['walk_forward']),court_strict=cl(lt['court_strict']),
            dropped=sum(x['walk_forward']==0 for x in c['inputs_today']),inputs=len(c['inputs_today']),graded=c['graded_months'],
            rho_live=(g.get('live') or {}).get('rho'),rho_wf=(g.get('walk_forward') or {}).get('rho'))
except Exception as e: print('WARN research/challengers/results.json:',e)
# ---- one back-test for all 13 engines (enhancement #6, research/backtest): each engine's grade, and this reading's
# own walk-forward numbers where its score history exists. In-sample; display only.
engine_grades=None
try:
    _bt=json.load(open(os.path.join(ROOT,'research','backtest','results.json')))
    engine_grades={}
    for c in _bt['cards']:
        sm=c['summary']; px=(c.get('proxy') or {}).get('summary')
        engine_grades[c['engine']]={k:v for k,v in dict(name=c['name'],grade=sm['grade'],ic=sm.get('ic'),p=sm.get('p'),
            n=sm.get('months_with_outcome'),med_cheap=sm.get('med_cheap'),med_rich=sm.get('med_rich'),
            timing=f"{sm['timing_beats']} of {sm['timing_of']}" if sm.get('timing_of') else None,
            first_outcome=c.get('first_outcome'),testable_from=c.get('testable_from'),
            proxy=dict(grade=px['grade'],ic=px.get('ic'),p=px.get('p'),n=px.get('months_with_outcome')) if px else None).items() if v is not None}
    _rd={r['id']:r for c in _bt['cards'] for r in c['readings']}
    _eng={'sectors':'sectors','factors':'factors','stocks':'stocks','global':'global','commodities':'commodities',
          'bonds':'fixed_income','carry':'carry','reits':'real_assets','property':'real_assets'}
    for it in items:
        m=it.get('model')
        e={'GOLD':'gold','NIFTY50':'nifty','BTC':'btc'}.get(it['id']) or ('altcoins' if m=='crypto' else _eng.get(m))
        if not e or e not in engine_grades: continue
        it['bt']={'engine':e}
        r=_rd.get(it['id']) if m in ('core','crypto','commodities') else None
        if r and 'ic' in r:
            it['bt']['reading']={k:r.get(k) for k in ('n','ic','halves','med_cheap','med_rich','up_cheap','up_rich','n_cheap','n_rich','from','to')}
            if r.get('timing'): it['bt']['reading']['timing']=r['timing']
except Exception as e: print('WARN research/backtest/results.json:',e)
# ---- shared risk (board upgrade D9, research/independent-bets): which readings move together, and what a USD/INR,
# repo or Brent shock would do to this one. Display only.
try:
    _ib=json.load(open(os.path.join(ROOT,'research','independent-bets','results.json')))
    _nm={it['id']:it['name'] for it in items}
    for it in items:
        grp=next((g for g in _ib.get('groups',[]) if it['id'] in g),None)
        sh=[x for x in _ib.get('per_reading',{}).get(it['id'],[]) if abs(x['score']-x['from'])>=1]
        if (grp and len(grp)>1) or sh:
            it['risk']=dict(n_eff=_ib.get('n_eff'),n=len(_ib.get('readings',[])),
                            group=[_nm.get(g,g) for g in (grp or []) if g!=it['id']],shocks=sh)
except Exception as e: print('WARN research/independent-bets/results.json:',e)

# ---- live track record: months scored at the time (not reconstructed), and the price change since
LIVEKEY={'GOLD':'gold_usd','NIFTY50':'nifty','BTC':'btc_usd','CMD_SILVER':'silver_usd','CMD_BRENT':'brent_usd','CMD_COPPER':'copper_usd_t'}
pv=(prices or {}).get('values',{})
track_rows=[]
for it in items:
    px=dict(it.get('px_hist') or []); hs=dict(it.get('history') or [])
    for m in it.get('live_months') or []:
        p0=px.get(m); sc=hs.get(m)
        if not p0 or sc is None: continue
        k=LIVEKEY.get(it['id']); p1=pv.get(k,{}).get('value') if k else None
        later=[(mm,v) for mm,v in it['px_hist'] if mm>m and v]
        if p1 is None and later: p1=later[-1][1]
        if not p1: continue
        track_rows.append({'id':it['id'],'name':it['name'],'month':m,'score':sc,'band':band(sc),'px0':p0,'px1':p1,'ret':round(p1/p0-1,4)})
track={'rows':sorted(track_rows,key=lambda r:(r['month'],r['score'])),'first':min([r['month'] for r in track_rows],default=None)}
track['by_band']=[{'band':b,'n':len(r),'median':(round(sorted(r)[len(r)//2] if len(r)%2 else (sorted(r)[len(r)//2-1]+sorted(r)[len(r)//2])/2,4) if r else None)}
                  for b in BANDS for r in [[x['ret'] for x in track_rows if x['band']==b]]]

# ---- price-proxy back-test for sectors and global (scripts/proxy_backtest.py via fetch_parabolic.py)
proxy=None
try: proxy=json.load(open(os.path.join(ROOT,'data','proxy_backtest.json')))
except Exception as e: print('WARN proxy_backtest.json:',e)

# ---- market mood: 0 fearful .. 100 greedy, monthly since the score histories start
def mood():
    nv=pd.read_csv(C+'nifty-score-log.csv'); nval=dict(zip(nv.month,nv.valuation))
    frh=sorted((amfi or {}).get('history') or [])
    def fr_at(m):   # AMFI data lags a month: carry the latest reading forward up to 2 months
        c=[(mm,v) for mm,v in frh if mm<=m and v is not None]
        if not c: return None
        y,mo=map(int,m.split('-')); y2,mo2=map(int,c[-1][0].split('-'))
        return c[-1][1] if (y*12+mo)-(y2*12+mo2)<=2 else None
    hist_items=[it for it in items if len(it.get('history') or [])>12]
    months=sorted({m for it in hist_items for m,_ in it['history']})
    out=[]
    for m in months:
        sc=[v for it in hist_items for mm,v in it['history'] if mm==m and v is not None]
        breadth=50+50*(sum(v>65 for v in sc)-sum(v<=35 for v in sc))/len(sc) if sc else None
        parts={'Nifty 50 valuation':num(nval.get(m)),'Thematic-fund froth':num(fr_at(m)),'Rich minus cheap readings':None if breadth is None else round(breadth,1)}
        have=[v for v in parts.values() if v is not None]
        if len(have)>=2: out.append({'month':m,'score':round(sum(have)/len(have),1),'parts':parts})
    if not out: return None
    cur=dict(out[-1]); para=[it['name'] for it in items if it['model']!='stocks' and (it.get('parabolic') or {}).get('status') in ('Parabolic','Stretched')]
    cur['stretched']=para
    return {'now':cur,'history':[[x['month'],x['score']] for x in out]}
mood_=mood()

# ---- Indian economy: 10 macro + 10 micro indicators, 0-100 health score by quarter (knowledge/india-economy-quarterly.csv).
# 100 = strong economy; not the board's valuation scale. Display only.
economy=None
try:
    sys.path.insert(0,os.path.join(ROOT,'scripts')); import india_economy; economy=india_economy.build(ROOT)
except Exception as e: print('WARN india economy:',e)

# ---- 2027 pre-registration: verdicts, freeze status and the latest cohort (research/preregistration-2027). Display only.
prereg=None
try:
    PR=os.path.join(ROOT,'research','preregistration-2027')
    sb=json.load(open(os.path.join(PR,'scoreboard.json'))); man=json.load(open(os.path.join(PR,'manifest.json')))
    prereg={'updated':sb.get('updated'),'hash':man.get('combined_sha256'),'frozen':man.get('frozen'),'freeze':sb.get('freeze'),
            'hypotheses':[{'id':h['id'],'name':h['name'],'pass':h.get('pass'),'verdict':(sb.get('verdicts') or {}).get(h['id'])} for h in man.get('hypotheses',[])],
            'cohort':(sb.get('cohorts') or [None])[-1],'cohorts':len(sb.get('cohorts') or []),'challenger_months':len((sb.get('challenger_ledger') or {}).get('months') or [])}
except Exception as e: print('WARN prereg:',e)

out={'engine_grades':engine_grades,'prereg':prereg,'economy':economy,'mood':mood_,'proxy_backtest':proxy,'track':track,'backtest':bt,'built_at':datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),'models':meta,'run_prices':run_prices,'prices':prices,'items':items,'assetClasses':ac,'parabolic':parabolic,'amfi':amfi,'nifty_gold':nifty_gold,'watchlist':watchlist,'size_rotation':size_rotation}
os.makedirs(os.path.join(ROOT,'data'),exist_ok=True)
json.dump(out,open(os.path.join(ROOT,'data','signals.json'),'w'),separators=(',',':'),allow_nan=False)
print('signals.json:',len(items),'items;',{k:v['asof'] for k,v in meta.items()})

# Board lab (data/lab.json, data/forecast-ledger.json): display only, never changes a score.
# Run from here because the refresh workflow file cannot be edited with the push token.
try:
    import subprocess, sys
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'build_lab.py')], timeout=900)
except Exception as e:
    print('board lab failed:', type(e).__name__, e)

# Do-nothing benchmark (data/benchmark.json): public index levels for the local dashboard.
try:
    import subprocess, sys
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'build_benchmark.py')], timeout=120)
except Exception as e:
    print('benchmark failed:', type(e).__name__, e)
