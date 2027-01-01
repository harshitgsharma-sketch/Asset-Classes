/* =====================================================================
   BOARD LAB: ten tools tested in knowledge/board-lab-research-2026-12.md.
   Loaded after js/1-core.js ... js/9-router.js; reads data/lab.json (scripts/build_lab.py). Display only: nothing here changes a score.
   ===================================================================== */
let LAB=null,LABP=null;
function loadLab(){if(LABP)return LABP;LABP=fetch('data/lab.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null).then(d=>(LAB=d));return LABP}
const LSEC=[['','Overview'],['ledger','Forecast ledger'],['machine','Time machine'],['twins','Historical twins'],['ranges','Outcome ranges'],['ladder','Price ladder'],['pairs','Contradictions'],['creators','Creator consensus'],['claims','Claims atlas']];
const LNOTE='#knowledge/board-lab-research-2026-12';
const pp=(x,d=0)=>x==null?'—':(x>0?'+':'')+(x*100).toFixed(d)+'%';
const VERD={held:['Held','var(--b2)'],failed:['Failed','var(--b6)'],partly:['Partly','#fab219'],untested:['Not testable yet','var(--line-2)']};
const vpill=k=>`<span class="pill" style="border-color:${VERD[k][1]}">${VERD[k][0]}</span>`;
const LIDEAS=[
  ['ledger','Forecast ledger','A band can be turned into a calibrated chance','partly','Band odds did not beat the base rate out of sample (skill −1% to −4%); the ranking held at the extremes (Strong buy beat the Nifty 83% of the time, Trim 49%).','Each month every headline reading is frozen with its score, price and odds kept close to the base rate. Graded at 12 and 36 months.'],
  ['twins','Historical twins','The most similar past months forecast the next 1–3 years','failed','No skill once a look-ahead bug was fixed (correlation with outcomes ≈ 0). When twins agree, the error is a third smaller.','The five most similar index-months and what followed, as context, with their spread as uncertainty.'],
  ['ladder','Price ladder','Each price-driven score rises steadily with its own price','held','True for all six (gold, Nifty 50, Bitcoin, silver, Brent, copper). Fixed: the Nifty\'s hand-entered P/B and forward P/E now move with price.','The price at which each band line is crossed, other inputs fixed.'],
  ['ranges','Outcome ranges','Past outcomes in the same band give an honest range','partly','Pooled history covered only 66–72% of outcomes in its "80%" range; a bootstrap 92%. The average of the two covered 85%.','A 3-year range for each reading with a return history.'],
  ['creators','Creator consensus','When creators agree, it is a contrarian sign','untested','No history of stances yet. Research: most finfluencers chase momentum and a contrarian strategy against them paid, but at horizons of days to weeks.','A stance log from the weekly notes and a crowding gauge. No score effect.'],
  ['claims','Claims atlas','Some channels are reliably right','untested','12 of 79 claims judged so far; no source has more than 2. The failures share a pattern: momentum-chasing rules.','Every backlog claim with its verdict, a source table and the queue of claims to test next.'],
  ['traps','Path-risk flag','Beaten-down cheap indices are value traps','partly','Price weakness was not a trap: cheap and falling did fine. Falling earnings or 40%+ below the high raised the chance of a 3-year loss to 19–22% and the interim fall to −16% to −21%.','A flag on cheap readings in the item panel: stage the entry, don\'t skip it.'],
  ['tax','Tax check','Selling on rich readings pays after tax','failed','Exiting at Exit and returning at Accumulate lagged holding by 2.8 pp/yr after tax (1.75 before). Trimming a third: −0.5.','A break-even check per holding in My portfolio.'],
  ['machine','Time machine','Replaying the board teaches the right lessons','held','Right at the 2018 and 2024 peaks and the 2020 low; wrong in mid-2022, when rich mid and small caps rose another 30%.','A month slider over the valuation readings since 2009 and the board\'s own scores since 2021.'],
  ['pairs','Contradictions','When two readings disagree, one side wins','held','Price ratios beat valuation gaps for Nifty vs gold, mid vs large and small vs large. Gaps close with a half-life of 12–19 months.','Three pairs, today\'s readings and each pair\'s record.'],
];
const proxyNote=`<p class="tag" style="white-space:normal">Uses the <b>valuation proxy</b>: each NSE index's P/E or P/B percentile in its own trailing 10 years, on the 1–100 scale. It is one yardstick, not the board's full score. <a href="${LNOTE}">Method and caveats</a></p>`;

/* ---------- small charts ---------- */
function rangeBar(q,W=260,lo=-0.6,hi=null){if(!q||q.some(v=>v==null))return '';hi=hi??Math.max(1.6,Math.min(q[4],4));const H=26,x=v=>4+(Math.max(lo,Math.min(hi,v))-lo)/(hi-lo)*(W-8);
  return `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Range ${pp(q[0])} to ${pp(q[4])}, median ${pp(q[2])}" style="max-width:100%;height:auto">
  <line x1="${x(0)}" y1="2" x2="${x(0)}" y2="${H-2}" stroke="var(--ink-3)" stroke-dasharray="2 2"/>
  <rect x="${x(q[0])}" y="9" width="${Math.max(1,x(q[4])-x(q[0]))}" height="8" rx="3" fill="var(--b3)"/>
  <rect x="${x(q[1])}" y="7" width="${Math.max(1,x(q[3])-x(q[1]))}" height="12" rx="3" fill="var(--b2)"/>
  <rect x="${x(q[2])-1.5}" y="4" width="3" height="18" fill="var(--ink)"/></svg>`}
function lsHead(sec){return `<div class="tabhead"><div><h1 class="tabt">Lab</h1><p class="tabs">Ten tools tested on 21 years of NSE data before they were built. Several hypotheses failed, and the tools are built around what failed. Display only: nothing here changes a score. <a href="${LNOTE}">Read the research</a></p></div></div>
  <div class="tbar" aria-label="Lab sections">${LSEC.map(([k,l])=>`<a class="${k===sec?'on':''}" href="#lab${k?'/'+k:''}" aria-current="${k===sec?'page':'false'}">${l}</a>`).join('')}</div>`}
const lcard=(t,h,b,x='')=>`<section class="card" style="margin-bottom:14px"${x}><h2>${t}</h2>${h?`<p class="hint">${h}</p>`:''}${b}</section>`;
const iname=id=>byId[id]?shortName(byId[id].name):id;
const ilink=id=>byId[id]?`<a href="#" class="vlink" data-id="${id}"><b>${esc(iname(id))}</b></a>`:`<b>${esc(id)}</b>`;

/* ---------- Overview ---------- */
function labOverview(){const L=LAB,err=Object.keys(L.errors||{});
  return `${err.length?`<div class="card warn" style="margin-bottom:14px">Some parts failed on the last build: ${esc(err.join(', '))}. The rest is current.</div>`:''}
  <div class="lab-grid">${LIDEAS.map(([k,t,h,v,res,built])=>`<a class="card lab-idea" href="${k==='traps'?LNOTE:k==='tax'?'#portfolio':'#lab/'+k}" style="border-top:4px solid ${VERD[v][1]}">
    <div class="cardhead"><h2>${t}</h2>${vpill(v)}</div><div class="tag lab-h">Hypothesis: ${esc(h)}</div><p class="lab-p">${esc(res)}</p><div class="tag lab-b"><b>Built:</b> ${esc(built)}</div></a>`).join('')}</div>
  ${lcard('Three lessons across the tests','',`<ol class="lab-ol"><li><b>The extremes inform; the levels drift.</b> Cheapest-band readings did better than richest-band ones, but the odds for any band changed between 2013–17 and 2018–23. So the board should say "cheaper than usual", not "73% likely".</li>
    <li><b>Don't sell on valuation alone.</b> Exiting at Exit lost to holding in 9 of 10 indices, before and after tax. Partial trims cost little; full exits cost a lot.</li>
    <li><b>Momentum-chasing claims fail here.</b> Every failed creator claim was a follow-the-leader rule, which fits research on finfluencers.</li></ol>`)}
  <p class="tag">Built ${esc((L.built_at||'').replace('T',' ').slice(0,16))} UTC · valuation proxy through ${esc(L.panel_asof||'')}.</p>`}

/* ---------- 1 · Forecast ledger ---------- */
let ledSort='score';
function labLedger(){const L=LAB.ledger,E=LAB.evidence||{};if(!L)return lcard('Forecast ledger','Not built yet.','');
  const la=L.latest,co=L.cohorts||[];
  const ent=la?[...la.entries].sort((a,b)=>ledSort==='name'?a.name.localeCompare(b.name):a.score-b.score):[];
  const cal=E.calibration||{},EV={beat_7pct_3y:'Beats 7% a year over 3 years',beat_nifty_3y:'Beats the Nifty 50 over 3 years',fall10_12m:'Falls 10%+ within 12 months'};
  const BO=['Strong buy','Buy','Accumulate','Hold','Trim','Exit'];
  const grade=co.filter(c=>c.graded12);
  return `${lcard('How the ledger works',`Every month, from the 5th (after the monthly model run), each headline reading is frozen with its score, band and price. Indian equity indices also get two stated chances. The entries are graded at 12 and 36 months. It is append-only, in <code>data/forecast-ledger.json</code>.`,
    `<div class="kpis" style="margin:0"><div class="card kpi"><div class="l">Cohorts</div><div class="v">${co.length}</div><div class="tag">first ${esc(co[0]?co[0].month:'—')}</div></div>
    <div class="card kpi"><div class="l">Readings frozen</div><div class="v">${co.reduce((s,c)=>s+c.n,0)}</div><div class="tag">${co.reduce((s,c)=>s+c.priced,0)} with a price to grade</div></div>
    <div class="card kpi"><div class="l">First 12-month grade</div><div class="v" style="font-size:20px">${esc(co[0]?fmtD(co[0].due12):'—')}</div></div>
    <div class="card kpi"><div class="l">First 3-year grade</div><div class="v" style="font-size:20px">${esc(co[0]?fmtD(co[0].due36):'—')}</div></div></div>
    <p class="tag" style="white-space:normal;margin-top:10px"><b>How it is graded:</b> (1) ranking: did cheaper readings do better than richer ones (rank correlation of score with the 12-month return, which should be negative; cheap-half minus rich-half median)? (2) odds: the Brier score of the stated chance of a 10% fall against what happened. The odds are kept close to the base rate on purpose: in the back-test below, odds taken straight from past bands did worse than the base rate.</p>
    ${grade.length?`<div class="tscroll"><table class="st"><thead><tr><th>Cohort</th><th style="text-align:right">Graded</th><th style="text-align:right">Rank corr. (12 m)</th><th style="text-align:right">Cheap − rich</th><th style="text-align:right">Brier, 10% fall</th></tr></thead><tbody>${grade.map(c=>`<tr><td>${c.month}</td><td style="text-align:right">${c.graded12}</td><td style="text-align:right">${c.rank_corr12??'—'}</td><td style="text-align:right">${pp(c.cheap_minus_rich12,1)}</td><td style="text-align:right">${c.brier_fall10??'—'}</td></tr>`).join('')}</tbody></table></div>`:'<div class="empty">Nothing graded yet: the first entries come due in 12 months.</div>'}`)}
  ${la?lcard(`Frozen on ${fmtD(la.frozen)} (${la.entries.length} readings)`,'Price is the latest daily close on the freeze date. Chances apply to Indian equity indices only, from the NSE valuation proxy, shrunk heavily towards the base rate.',
    `<div class="vbar"><span class="seg ledsort">${[['score','Cheapest first'],['name','A–Z']].map(([k,l])=>`<button data-v="${k}" class="${ledSort===k?'on':''}" aria-pressed="${ledSort===k}">${l}</button>`).join('')}</span></div>
    <div class="tscroll" style="max-height:520px;overflow:auto"><table class="st"><thead><tr><th>Reading</th><th style="text-align:right">Score</th><th>Band</th><th style="text-align:right">Price</th><th style="text-align:right" class="mh">Beats 7%/yr, 3 yrs</th><th style="text-align:right" class="mh">Falls 10%, 12 m</th></tr></thead><tbody>
    ${ent.map(e=>`<tr><td>${ilink(e.id)} <span class="tag">${esc(e.model==="crypto"?"Crypto":(MODELS[e.model]||e.model))}</span></td>${hc(e.score,`<b>${e.score}</b>`)}<td class="nw">${chip(e.score)}</td><td style="text-align:right" class="nw">${e.price!=null?inr(e.price):'<span class="tag">no feed</span>'}</td><td style="text-align:right" class="mh">${e.p_beat7_3y!=null?pct(e.p_beat7_3y):'—'}</td><td style="text-align:right" class="mh">${e.p_fall10_12m!=null?pct(e.p_fall10_12m):'—'}</td></tr>`).join('')}</tbody></table></div>`):''}
  ${lcard('What the back-test said (walk-forward, 2013–2026)','At each month, chances were estimated only from outcomes already known, pooled across 10 NSE indices, then compared with what happened. Skill above 0 would mean beating the plain base rate.',
    `<div class="tscroll"><table class="st"><thead><tr><th>Event</th><th style="text-align:right">Base rate</th><th style="text-align:right">Skill vs base</th><th style="text-align:right">2013–17</th><th style="text-align:right">2018–23</th></tr></thead><tbody>${Object.entries(cal).map(([k,v])=>`<tr><td>${EV[k]||k}</td><td style="text-align:right">${pct(v.base)}</td><td style="text-align:right"><b>${pp(v.skill,1)}</b></td><td style="text-align:right">${pp(v.first_half,1)}</td><td style="text-align:right">${pp(v.second_half,1)}</td></tr>`).join('')}</tbody></table></div>
    <h3 class="lab-h3">Stated vs what happened, by band</h3><div class="tscroll"><table class="st"><thead><tr><th>Event</th>${BO.map(b=>`<th style="text-align:right">${b}</th>`).join('')}</tr></thead><tbody>${Object.entries(cal).map(([k,v])=>`<tr><td>${EV[k]||k}</td>${BO.map(b=>{const x=(v.by_band||{})[b];return `<td style="text-align:right" class="nw">${x?`<b>${pct(x.observed)}</b> <span class="tag">said ${pct(x.stated)}</span>`:'—'}</td>`}).join('')}</tr>`).join('')}</tbody></table></div>
    ${E.ranking&&E.ranking.pairwise_cheap_beats_rich_3y?`<p class="tag" style="white-space:normal;margin-top:8px">Ranking power of the valuation proxy (AUC, 0.5 = coin toss): ${['beat_nifty_3y','beat_7pct_3y','fall10_12m'].map(k=>E.ranking[k]?`${EV[k]} ${E.ranking[k].auc}`:'').filter(Boolean).join(' · ')}. Pairs of indices 30+ points apart: the cheaper one beat the richer one over 3 years in ${pct(E.ranking.pairwise_cheap_beats_rich_3y.mean_hit)} of cases, from ${pct(Math.min(...Object.values(E.ranking.pairwise_cheap_beats_rich_3y.by_year)))} to ${pct(Math.max(...Object.values(E.ranking.pairwise_cheap_beats_rich_3y.by_year)))} depending on the start year.</p>`:''}${proxyNote}`)}`}

/* ---------- 9 · Time machine ---------- */
let tmI=null,tmReveal=false;
const TM_LESSON={'2018-01':'Everything read rich. Small caps then fell 28% and mid caps 14% over 12 months: right.','2020-03':'Everything read cheap. Rebounds of 70–150% followed: right.','2021-10':'Mid, small and IT read rich; the next year was flat and IT fell 15%. Pharma read cheap (8) and fell: a value trap.','2022-06':'Mid and small caps still read rich (85), and rose another 30%+. Rich can stay rich in a re-rating.','2024-09':'Mid caps, FMCG and IT read rich, Bank cheap. The rich ones fell; Bank rose: right.','2025-03':'Midcaps still rich after the fall; Bank and Pharma cheap.'};
function labMachine(){const T=LAB.timeline;if(!T)return '';const M=T.months;if(tmI==null||tmI>=M.length)tmI=Math.max(0,M.indexOf('2020-03'));const m=M[tmI];
  const tiles=Object.entries(T.indices).map(([id,x])=>{const v=x.val[tmI];if(v==null)return '';return `<div class="ht tm-t" style="background:${tint(v,46)};border-color:${bcol(v)}"><div class="htn">${esc(x.label==='Nifty 50'?x.label:x.label.replace(/^Nifty /,''))}</div><div class="hts"><b>${v}</b><span>${bandOf(v)[0]}</span></div>${tmReveal?`<div class="tm-r"><span>12 m <b>${pp(x.fwd12[tmI])}</b></span><span>3 yrs <b>${pp(x.cum36[tmI])}</b></span></div>`:''}</div>`}).join('');
  const brd=Object.entries(T.board).map(([id,x])=>{const v=x.score[tmI];return v==null?'':`<div class="ht tm-t" style="background:${tint(v,46)};border-color:${bcol(v)}"><div class="htn">${esc(x.label)}</div><div class="hts"><b>${Math.round(v)}</b><span>${x.live[tmI]?'scored live':'reconstructed'}</span></div></div>`}).join('');
  return lcard('Time machine','Pick a month to see what the readings said then. Turn on <b>Show what happened</b> to see the next 12 months and 3 years (total return). Try the six marked months first.',
    `<div class="tm-ctl"><label class="tm-sl"><span class="tag">Month</span><input type="range" id="tmr" min="0" max="${M.length-1}" value="${tmI}" aria-valuetext="${m}"></label><b class="tm-m">${new Date(m+'-01T00:00:00').toLocaleDateString('en-IN',{month:'long',year:'numeric'})}</b>
      <button class="btn" id="tmprev" aria-label="Previous month">‹</button><button class="btn" id="tmnext" aria-label="Next month">›</button>
      <button class="btn ${tmReveal?'on':''}" id="tmrev" aria-pressed="${tmReveal}">${tmReveal?'Hide':'Show'} what happened</button></div>
    <div class="tm-mo">${Object.entries(T.moments).map(([k,l])=>`<button class="btn ${k===m?'on':''}" data-m="${k}">${esc(l)} <span class="tag">${k}</span></button>`).join('')}</div>
    ${TM_LESSON[m]&&tmReveal?`<div class="dact" style="margin:10px 0"><span>Lesson</span>${esc(TM_LESSON[m])}</div>`:''}
    <h3 class="lab-h3">NSE indices (valuation proxy)</h3><div class="tm-g">${tiles||'<div class="empty">No readings this month.</div>'}</div>
    <h3 class="lab-h3">The board's own scores</h3>${brd?`<div class="tm-g">${brd}</div>`:'<div class="empty">The board\'s score logs start in Nov 2021.</div>'}
    ${proxyNote}`)}
function bindMachine(m){const r=m.querySelector('#tmr');if(!r)return;const go=i=>{tmI=Math.max(0,Math.min(LAB.timeline.months.length-1,i));route()};
  r.oninput=()=>{tmI=+r.value;const s=document.getElementById('view');route();const r2=s.querySelector('#tmr');if(r2)r2.focus()};
  m.querySelector('#tmprev').onclick=()=>go(tmI-1);m.querySelector('#tmnext').onclick=()=>go(tmI+1);
  m.querySelector('#tmrev').onclick=()=>{tmReveal=!tmReveal;route()};
  m.querySelectorAll('.tm-mo button').forEach(b=>b.onclick=()=>go(LAB.timeline.months.indexOf(b.dataset.m)))}

/* ---------- 2 · Twins ---------- */
let twK='NIFTY50';
function twinTable(x){return `<div class="tscroll"><table class="st"><thead><tr><th>Twin</th><th>Month</th><th style="text-align:right">Score then</th><th style="text-align:right">Next 12 m</th><th style="text-align:right">Next 3 yrs</th><th style="text-align:right" class="mh">vs Nifty, 3 yrs</th><th style="text-align:right" class="mh">Worst point, 3 yrs</th></tr></thead><tbody>
  ${x.twins.map(t=>`<tr><td><b>${esc(t.name)}</b></td><td>${t.month}</td>${hc(t.val,`<b>${t.val}</b>`)}<td style="text-align:right">${pp(t.fwd12)}</td><td style="text-align:right"><b>${pp(t.cum36)}</b></td><td style="text-align:right" class="mh">${t.key==='NIFTY50'?'—':pp(t.rel36,1)+'/yr'}</td><td style="text-align:right" class="mh">${t.mdd36>=0?'never below':pp(t.mdd36)}</td></tr>`).join('')}</tbody></table></div>
  <p class="tag" style="white-space:normal">The 15 closest months had a median 3-year return of <b>${pp(x.twin_median36)}</b>, with the middle half spread over <b>${pp(x.twin_spread36).replace('+','')}</b>. ${x.twin_spread36>0.3?'A wide spread: the twins disagree, so expect more uncertainty than usual.':'A narrow spread: the twins broadly agree. In testing, that came with smaller errors.'}</p>`}
function labTwins(){const I=LAB.indices||{},x=I[twK]||I[Object.keys(I)[0]],sk=(LAB.evidence||{}).twins_skill||{};if(!x)return '';
  const s=x.state;
  return lcard('Historical twins','The five past index-months most like today, from any of 10 NSE indices since 2009, matched on valuation (P/E, P/B, dividend yield), returns, drawdown and earnings growth. At most one per index per year.',
    `<div class="vbar"><span class="seg twsel">${Object.keys(I).map(k=>`<button data-v="${k}" class="${(I[twK]?twK:Object.keys(I)[0])===k?'on':''}">${esc(k==='NIFTY50'?'Nifty 50':iname(k).replace(/^Nifty /,''))}</button>`).join('')}</span></div>
    <div class="warnbox dsec" style="margin-bottom:10px"><div class="tag" style="white-space:normal"><b>Not a forecast.</b> In a walk-forward test, twins did not predict the next 1–3 years better than the plain average (correlation with outcomes between ${Math.min(...Object.values(sk).map(v=>v.ic)).toFixed(2)} and ${Math.max(...Object.values(sk).map(v=>v.ic)).toFixed(2)}, where 1 would be perfect). Use them as history and as a measure of uncertainty.</div></div>
    <div class="kv" style="margin-bottom:10px"><div>Now (${esc(x.month)})</div><div>${ilink(twK)} · valuation <b>${x.val}</b> ${chip(x.val)}</div><div>P/E · P/B</div><div>${s.pe??'—'} (${s.pe_pct??'—'}th pct) · ${s.pb??'—'} (${s.pb_pct??'—'}th pct)</div><div>12-m return · from high</div><div>${pp(s.mom12)} · ${pp(s.dd)}</div><div>Earnings, 12 m</div><div>${pp(s.eps_g12)}</div></div>
    ${twinTable(x)}${proxyNote}`)}

/* ---------- 4 · Outcome ranges ---------- */
function labRanges(){const I=LAB.indices||{},O=LAB.ranges||{},E=LAB.evidence||{},B=(E.bands||{})['36m']||{},B5=(E.bands||{})['60m']||{},cv=E.coverage||{};
  const rows=[...Object.entries(I).map(([id,x])=>({id,q:x.range36.q,pl:x.range36.p_loss,pv:x.val,how:`${x.band} band history + own returns`})),...Object.entries(O).map(([id,x])=>({id,q:x.q,pl:x.p_loss,how:`Own returns only (${x.source})`}))];
  const BO=['Strong buy','Buy','Accumulate','Hold','Trim','Exit'];
  return `${lcard('Next 3 years: the range','Total return over 3 years. Light bar: 10th–90th percentile; dark: 25th–75th; black tick: median; dashed line: zero. For NSE indices the band comes from the valuation proxy (Proxy column), which can differ from the board’s full score.',
    `<div class="tscroll"><table class="st"><thead><tr><th>Reading</th><th style="text-align:right">Board</th><th style="text-align:right" class="mh">Proxy</th><th>Range, −60% to +160%</th><th style="text-align:right">Median</th><th style="text-align:right">Chance of a loss</th><th class="mh">Built from</th></tr></thead><tbody>
    ${rows.map(r=>{const it=byId[r.id];return `<tr><td>${ilink(r.id)}</td>${it&&it.score!=null?hc(it.score,`<b>${Math.round(it.score)}</b>`):'<td>—</td>'}${r.pv!=null?hc(r.pv,`${r.pv}`).replace('<td class="hc"','<td class="hc mh"'):'<td class="mh">—</td>'}<td>${rangeBar(r.q,240)}</td><td style="text-align:right"><b>${pp(r.q[2])}</b></td><td style="text-align:right">${pct(r.pl)}</td><td class="mh tag">${esc(r.how)}</td></tr>`}).join('')}</tbody></table></div>
    <p class="tag" style="white-space:normal">Why a blend: in the walk-forward test, the "80%" range from past outcomes in the same band held only ${pct((cv.band||{}).cover80||0)} of what followed (too narrow), and a bootstrap of the index's own returns held ${pct((cv.boot||{}).cover80||0)} (too wide). Their average held ${pct((cv.blend||{}).cover80||0)}. Gold, Bitcoin and the base metals use only their own returns, so their ranges are not tied to the score.</p>`)}
  ${lcard('By band, all 10 indices (2009–2026)','What followed each band on the valuation proxy, full sample. Overlapping months: about 60–80 independent 3-year episodes in all.',
    `<div class="tscroll"><table class="st"><thead><tr><th>Band</th><th style="text-align:right">Months</th><th>3-yr range</th><th style="text-align:right">3-yr median</th><th style="text-align:right">Chance of a 3-yr loss</th><th style="text-align:right">Beat 7%/yr</th><th style="text-align:right" class="mh">Chance of a 5-yr loss</th></tr></thead><tbody>
    ${BO.filter(b=>B[b]).map(b=>`<tr><td class="nw">${chip(BANDS.find(x=>x[0]===b)[1]+1)}</td><td style="text-align:right">${B[b].n}</td><td>${rangeBar(B[b].q,220)}</td><td style="text-align:right"><b>${pp(B[b].q[2])}</b></td><td style="text-align:right">${pct(B[b].p_loss)}</td><td style="text-align:right">${pct(B[b].p_beat_debt)}</td><td style="text-align:right" class="mh">${B5[b]?pct(B5[b].p_loss):'—'}</td></tr>`).join('')}</tbody></table></div>
    <p class="tag" style="white-space:normal">Exit looks better than Trim because several indices (FMCG, Midcap) kept re-rating for years. The extremes inform; the middle bands barely differ.</p>${proxyNote}`)}`}

/* ---------- 3 · Price ladder ---------- */
const LAD_UNIT={gold_usd:['Gold in USD per ounce'],silver_usd:['Silver in USD per ounce'],brent_usd:['Brent in USD per barrel'],copper_usd_t:['Copper in USD per tonne'],nifty:['Nifty 50 index points'],btc_usd:['Bitcoin in USD']};
function ladderBlock(id,compact){const x=LAB&&LAB.ladder&&LAB.ladder[id];if(!x)return '';const lp=latestPrice(x.price_key),now=lp?lp.value:x.run_price;
  const lines=[[20,'below'],[35,'below'],[50,'below'],[65,'above'],[80,'above']];
  return `<div class="tscroll"><table class="st"><thead><tr><th>Band line</th><th style="text-align:right">Price</th><th style="text-align:right">vs today</th></tr></thead><tbody>
    ${lines.map(([l,t])=>{const p=x.lines[l];return `<tr><td class="nw">${chip(l<=50?l-1:l+1)} <span class="tag">${t}</span></td><td style="text-align:right" class="nw">${p==null?'<span class="tag">not reachable on price alone</span>':`<b>${inr(p)}</b>`}</td><td style="text-align:right">${p==null?'—':pp(p/now-1)}</td></tr>`}).join('')}</tbody></table></div>
    <div class="tag dnote">${esc(LAD_UNIT[x.price_key]?LAD_UNIT[x.price_key][0]:'')}. The model scored ${x.score_at_run} at ${inr(x.run_price)}; today ${lp?inr(now):'—'}. Every other input is held at the last monthly run, so from price alone this reading can only move between ${x.reach[0]} and ${x.reach[1]}. Lines outside that range need the researched inputs (valuations, rates, flows) to change too.</div>`}
function labLadder(){const X=LAB.ladder||{};
  return lcard('Price ladder','The price at which each reading crosses a band line, with every other input held at the last monthly run. Each score rises steadily with its own price (tested), so each line maps to one price.',
    `<div class="lab-grid2">${Object.keys(X).map(id=>`<div class="card"><div class="cardhead"><h2>${ilink(id)}</h2>${byId[id]?chip(byId[id].score):''}</div>${ladderBlock(id)}</div>`).join('')}</div>
    <p class="tag" style="white-space:normal">Fixed along the way: the provisional score now moves the Nifty's hand-entered P/B, forward P/E and earnings yield with the price, as the model's own sensitivity check already did.</p>`)}

/* ---------- 10 · Contradictions ---------- */
function labPairs(){const P=LAB.pairs||[];
  return lcard('Contradictions','Readings that should agree. When they diverge by 30+ points on opposite sides of 50, which one was right about the next 3 years (2009–2026)?',
    `<div class="lab-grid2">${P.map(p=>{const h=p.hist||{},ks=Object.keys(h);const ca=ks.find(k=>k.startsWith('corr_')&&k.includes('valuation')),cb=ks.find(k=>k.startsWith('corr_')&&!k.includes('valuation'));
      return `<div class="card" style="border-top:4px solid ${p.state==='disagree'?'#fab219':'var(--line-2)'}"><div class="cardhead"><h2>${esc(p.name)}</h2><span class="pill">${p.state==='disagree'?'Disagree':'Agree'}</span></div>
      <div class="kv"><div>${esc(p.a_label)}</div><div><b>${p.a??'—'}</b> ${p.a!=null?gauge(p.a,140,false,100):''}</div><div>${esc(p.b_label)}</div><div><b>${p.b??'—'}</b> ${p.b!=null?gauge(p.b,140,false,100):''}</div></div>
      <p class="tag" style="white-space:normal;margin-top:8px">High = the first asset is rich against the second. Record: correlation with the next 3 years' relative return, valuation gap ${h[ca]??'—'}, price ratio <b>${h[cb]??'—'}</b> (more negative = more useful). In ${h.disagree_months??0} months of disagreement the valuation side was right ${pct(h.valuation_gap_right||0)} of the time. The gap closed with a half-life of about ${h.gap_half_life_months??'—'} months.</p>
      <p class="tag" style="white-space:normal">${p.b>66?'Today the price ratio says the first is rich.':p.b<34?'Today the price ratio says the first is cheap.':'Today the price ratio is mid-range.'}</p></div>`}).join('')}</div>
    <p class="tag" style="white-space:normal">Across all three pairs the relative <b>price</b> percentile tracked what followed better than the relative <b>valuation</b> gap; between size bands the valuation gap even had the wrong sign. Few independent episodes, so it stays a display (backlog #78 asks whether the size-rotation model should lean on the price ratio).</p>${proxyNote}`)}

/* ---------- 5 · Creator consensus ---------- */
const stW=v=>v>=1.5?'Strongly bullish':v>=0.5?'Bullish':v>-0.5?'Neutral':v>-1.5?'Bearish':'Strongly bearish';
function labCreators(){const C=LAB.consensus||{assets:[]};
  return lcard('Creator consensus',`Stances taken from the channels in the weekly notes (−2 strongly bearish to +2 strongly bullish), one vote per channel (its latest) over the last ${C.window_days} days. <b>No effect on any score.</b>`,
    `<div class="warnbox dsec" style="margin-bottom:10px"><div class="tag" style="white-space:normal">Why it is only a gauge: in the best-known study, about 55% of finfluencers were "antiskilled" (following them lost about 2.3% a month) and tended to chase momentum; a contrarian strategy against them earned about 1.2% a month. Sentiment studies find reversals after extremes, at horizons of days to weeks, not years. So a crowded view (3+ channels on one side) is a prompt to check the board's own reading, not a signal. It can be tested once a year of stances exists.</div></div>
    ${C.assets.length?`<div class="tscroll"><table class="st"><thead><tr><th>Asset</th><th style="text-align:right">Board</th><th style="text-align:right">Channels</th><th>Consensus</th><th class="mh">Votes</th></tr></thead><tbody>
    ${C.assets.map(a=>`<tr><td>${ilink(a.item)}${a.crowded?' <span class="pill">crowded</span>':''}${a.against_board?' <span class="pill">against the board</span>':''}</td>${a.score!=null?hc(a.score,`<b>${Math.round(a.score)}</b>`):'<td>—</td>'}<td style="text-align:right">${a.channels}</td><td class="nw">${stW(a.mean)} <span class="tag">(${a.mean>0?'+':''}${a.mean})</span></td>
      <td class="mh tag" style="white-space:normal">${a.votes.map(v=>`${esc(v.channel)} ${v.stance>0?'+':''}${v.stance}${v.confidence==='inferred'?'*':''} (${v.date.slice(0,7)}): ${esc(v.evidence)}`).join('<br>')}</td></tr>`).join('')}</tbody></table></div>`:'<div class="empty">No stances logged yet.</div>'}
    <p class="tag" style="white-space:normal;margin-top:8px">${C.rows} stances logged, in <code>knowledge/creator-stances.csv</code>. * = inferred from the video rather than stated outright. Dates are the video's month where the day is unknown. Add a row per clear stance when a weekly note is written.</p>`)}

/* ---------- 6 · Claims atlas ---------- */
let clF='judged';
const OUTN={held:'Built or kept as a candidate',failed:'Failed',covered:'Already covered',covered_checked:'Covered (checked)',candidate:'Candidate',knowledge:'Knowledge only'};
const verdTxt=v=>v==null?'':v>=1?vpill('held'):v>0?vpill('partly'):vpill('failed');
function labClaims(){const C=LAB.claims;if(!C)return '';const S=C.sources.filter(s=>!/^Our tests/.test(s.source));
  const list=C.claims.filter(c=>clF==='all'?true:clF==='judged'?c.verdict!=null:clF==='queue'?c.outcome==='candidate':c.outcome==='knowledge');
  return `${lcard('Claims atlas',`Every idea in the <a href="#knowledge/board-backlog">board backlog</a>, with a verdict on the claim itself where it was checked against our data (separate from whether it was useful to the board). Verdicts are reviewed by hand in <code>knowledge/claim-verdicts.json</code>.`,
    `<div class="kpis" style="margin:0"><div class="card kpi"><div class="l">Claims</div><div class="v">${C.n}</div></div><div class="card kpi"><div class="l">Checked against data</div><div class="v">${C.judged}</div><div class="tag">${pct(C.judged/C.n)} of all</div></div>
    <div class="card kpi"><div class="l">Held, when checked</div><div class="v">${pct(C.truth_rate)}</div><div class="tag">partly = half</div></div><div class="card kpi"><div class="l">Already on the board</div><div class="v">${C.by_outcome.covered+C.by_outcome.covered_checked}</div><div class="tag">${pct((C.by_outcome.covered+C.by_outcome.covered_checked)/C.n)} of ideas</div></div></div>
    ${C.momentum_note&&C.momentum_note.n?`<div class="dact" style="margin:12px 0 0"><span>Pattern</span>The ${C.momentum_note.n} judged claims about following momentum or trends averaged a verdict of ${C.momentum_note.mean_verdict} (1 = held). Momentum-chasing is where creators were wrong most often on our data.</div>`:''}`)}
  ${lcard('By source','Too early to rank: no source has more than two judged claims. "Truth rate" is shrunk towards the overall rate, so one lucky claim does not top the table.',
    `<div class="tscroll"><table class="st"><thead><tr><th>Source</th><th style="text-align:right">Claims</th><th style="text-align:right">Judged</th><th style="text-align:right">Truth rate (shrunk)</th><th style="text-align:right" class="mh">Already covered</th><th style="text-align:right" class="mh">Candidates</th><th style="text-align:right" class="mh">Knowledge only</th></tr></thead><tbody>
    ${S.map(s=>`<tr><td>${s.note?`<a href="#knowledge/${esc(s.note)}"><b>${esc(s.source)}</b></a>`:`<b>${esc(s.source)}</b>`}</td><td style="text-align:right">${s.claims}</td><td style="text-align:right">${s.judged}</td><td style="text-align:right">${s.judged?`<b>${pct(s.truth_rate_shrunk)}</b>`:'<span class="tag">—</span>'}</td><td style="text-align:right" class="mh">${s.covered+s.covered_checked}</td><td style="text-align:right" class="mh">${s.candidate}</td><td style="text-align:right" class="mh">${s.knowledge}</td></tr>`).join('')}</tbody></table></div>`)}
  ${lcard('Claims','',`<div class="vbar"><span class="seg clf">${[['judged','Checked against data'],['queue','To test next'],['knowledge','Knowledge only'],['all','All']].map(([k,l])=>`<button data-v="${k}" class="${clF===k?'on':''}" aria-pressed="${clF===k}">${l}</button>`).join('')}</span></div>
    <div class="tscroll"><table class="st"><thead><tr><th>#</th><th>Claim</th><th class="mh">Source</th><th>Decision</th></tr></thead><tbody>
    ${list.map(c=>`<tr><td>${esc(c.id)}</td><td style="white-space:normal;min-width:260px">${esc(c.idea.length>220?c.idea.slice(0,217)+'…':c.idea)}${c.verdict_note?`<div class="tag" style="white-space:normal;margin-top:3px">${verdTxt(c.verdict)} ${esc(c.verdict_note.replace(/^(Held|Failed)( as [^:]+)?: /,(m,a,b)=>b?b.trim().replace(/^as/,'As')+': ':''))}</div>`:''}</td><td class="mh tag" style="white-space:normal">${esc(c.source)}</td><td class="tag" style="white-space:normal">${esc(OUTN[c.outcome]||c.outcome)}</td></tr>`).join('')}</tbody></table></div>`)}`}

/* ---------- 7 · Path risk, in the panel ---------- */
function pathRisk(i){if(!i||i.score==null||i.score>50)return [];
  const x=LAB&&LAB.indices&&LAB.indices[i.id];if(x)return x.path_risk.map(f=>f.txt);
  const f=[];const g=i.growth;
  if(g&&g.eps&&g.eps.length>=2){const a=g.eps[g.eps.length-2],b=g.eps[g.eps.length-1];if(a>0&&b/a-1<-0.10)f.push(`Earnings per share down ${Math.round((1-b/a)*100)}% in the last year`)}
  if(i.drawdown&&i.drawdown.now!=null&&i.drawdown.now<-0.40)f.push(`${Math.round(-i.drawdown.now*100)}% below its 10-year high`);
  return f}
function pathRiskBlock(i){const f=pathRisk(i);if(!f.length)return '';const T=((LAB||{}).evidence||{}).traps||{},fl=T.flags||{};
  return dsec('Path risk',`<div class="tag" style="white-space:normal"><b>${f.map(esc).join(' · ')}.</b> Among cheap index readings since 2009, these two signs lifted the chance of a 3-year loss to ${pct((fl.eps_falling||{}).loss_with||0.22)}–${pct((fl.deep_dd||{}).loss_with||0.19)} (about ${pct((fl.eps_falling||{}).loss_without||0.05)} otherwise), with a deeper fall on the way. The median end result was only modestly worse, so <b>stage the entry rather than skip it</b>. Price weakness alone (below trend, down 20%, de-rating) did not mark traps.${i.model==='stocks'?' Tested at index level only; for a single stock it is a prompt to check why earnings fell.':''} <a href="${LNOTE}">Evidence</a></div>`,'warnbox')}

/* ---------- drawer additions ---------- */
const _labOpen=openDrawer;
openDrawer=function(id){_labOpen(id);const i=byId[id];if(!i||!LAB)return;
  const add=(t,html,where='beforeend')=>{const p=dr.querySelector(`.dpane[data-t="${t}"]`);if(p&&html){const e=p.querySelector('.tag:only-child');if(e&&/Nothing more/.test(e.textContent))e.remove();p.insertAdjacentHTML(where,html)}};
  add('sum',pathRiskBlock(i));
  const cs=(LAB.consensus||{assets:[]}).assets.find(a=>a.item===id);
  if(cs)add('sum',dsec('Creator consensus',`<div class="tag" style="white-space:normal">${stW(cs.mean)} across ${cs.channels} channel${cs.channels>1?'s':''} in the last year: ${cs.votes.map(v=>`${esc(v.channel)} (${v.stance>0?'+':''}${v.stance})`).join(', ')}. A gauge only; it never changes the score. <a href="#lab/creators">Details</a></div>`));
  if(LAB.ladder&&LAB.ladder[id])add('px',dsec('Price ladder',ladderBlock(id)));
  const r=(LAB.indices&&LAB.indices[id]&&LAB.indices[id].range36)||(LAB.ranges&&LAB.ranges[id]);
  if(r)add('px',dsec('Next 3 years: the range',`<div>${rangeBar(r.q,330)}</div><div class="kv" style="margin-top:6px"><div>10th–90th pct</div><div>${pp(r.q[0])} to ${pp(r.q[4])}</div><div>Median</div><div><b>${pp(r.q[2])}</b></div><div>Chance of a loss</div><div>${pct(r.p_loss)}</div></div><div class="tag dnote">Total return over 3 years. ${r.method==='blend'?'Average of past outcomes in this band (10 NSE indices) and a bootstrap of this index\'s own returns; in testing this held 85% of outcomes in its "80%" range.':'From this asset\'s own monthly returns only ('+esc(r.source||'')+'): not tied to the score.'} <a href="#lab/ranges">More</a></div>`));
  const x=LAB.indices&&LAB.indices[id];
  if(x)add('fct',dsec('Historical twins',`<div class="tag" style="white-space:normal;margin-bottom:6px">The five past index-months most like this one. <b>Not a forecast</b>: in testing they did no better than the average.</div>${twinTable(x)}<div class="tag dnote"><a href="#lab/twins">More</a></div>`));
};

/* ---------- 8 · Tax check, in My portfolio ---------- */
let TAX={};try{TAX=JSON.parse(localStorage.getItem('eeb-tax')||'{}')||{}}catch(e){}
const TAXS=Object.assign({h:3,rd:7,slab:30},TAX._s||{});
function saveTax(){TAX._s=TAXS;try{localStorage.setItem('eeb-tax',JSON.stringify(TAX))}catch(e){}}
/* Break-even return: holding beats selling into debt only if the asset returns more than this a year over h years.
   Hold: F=V(1+r)^h, after tax F−t(F−C). Switch: P0=V−t0(V−C), grows (1+rd)^h, debt gain taxed at slab on exit. */
function breakEven(gainPct,months,h,rd,slab){const V=1,C=1/(1+gainPct/100),t0=months<12?0.20:0.125,te=0.125;
  const P0=V-t0*Math.max(0,V-C),As=P0*(1+(1-slab/100)*(Math.pow(1+rd/100,h)-1));
  const F=(As-te*C)/(1-te);return {r:Math.pow(F/V,1/h)-1,taxNow:t0*Math.max(0,V-C),t0}}
function taxCard(){const h=heldItems().filter(i=>!i.fund||true);if(!h.length)return '';
  const rows=h.sort((a,b)=>b.score-a.score).map(i=>{const k=i.id,t=TAX[k]||{},g=t.g,mo=t.m??24;const be=g!=null&&g!==''?breakEven(+g,+mo,TAXS.h,TAXS.rd,TAXS.slab):null;
    return `<tr><td><b>${esc(shortName(i.name))}</b></td>${hc(i.score,`<b>${i.score.toFixed(0)}</b>`)}<td style="text-align:right"><input class="txg" data-id="${esc(k)}" type="number" step="1" inputmode="decimal" value="${g??''}" placeholder="e.g. 60" aria-label="Gain so far on ${esc(i.name)} in %" style="width:72px"></td>
      <td style="text-align:right"><input class="txm" data-id="${esc(k)}" type="number" min="0" step="1" value="${mo}" aria-label="Months held, ${esc(i.name)}" style="width:60px"></td>
      <td style="text-align:right">${be?`<b>${pp(be.r,1)}</b>/yr`:'<span class="tag">enter gain</span>'}</td><td class="mh tag" style="white-space:normal">${be?`Tax now ${pct(be.taxNow)} of value (${be.t0===0.2?'short-term 20%':'long-term 12.5%'}). ${i.score>65?`Rich (${bandOf(i.score)[0]}): ${be.r>0.04?'selling wins only if it returns under '+pp(be.r,1).replace('+','')+' a year; in back-tests full exits lagged holding, so a partial trim is the safer test.':'the hurdle is low; a partial trim costs little.'}`:'Not rich: no reason to sell on valuation.'}`:''}</td></tr>`}).join('');
  return `<section class="card" style="margin-top:14px"><h2>Tax check: is selling worth it?</h2><p class="hint">For each holding: if you sold today and put the money in debt for ${TAXS.h} years, how much would the holding have to return a year for keeping it to come out ahead after tax? Equity gains taxed at 12.5% (20% if held under a year), debt gains at your slab. The ₹1.25 lakh yearly exemption is ignored (it helps both sides). Saved in this browser only.</p>
    <div class="pform"><label>Years ahead<input id="txh" type="number" min="1" max="10" step="1" value="${TAXS.h}"></label><label>Debt yield, %<input id="txr" type="number" min="0" max="15" step="0.25" value="${TAXS.rd}"></label><label>Your slab, %<input id="txs" type="number" min="0" max="45" step="1" value="${TAXS.slab}"></label></div>
    <div class="tscroll"><table class="st"><thead><tr><th>Holding</th><th style="text-align:right">Score</th><th style="text-align:right">Gain so far, %</th><th style="text-align:right">Months held</th><th style="text-align:right">Keep if it beats</th><th class="mh">Reading</th></tr></thead><tbody>${rows}</tbody></table></div>
    <p class="tag" style="white-space:normal;margin-top:6px">Back-test (10 NSE indices, 2009–2026): selling everything at Exit and buying back at Accumulate lagged holding by a median 1.75 pp a year before tax and 2.8 after; selling a third cost 0.2 and 0.5. Only Nifty Bank gained. <a href="${LNOTE}">Details</a></p></section>`}
const _labVP=viewPortfolio;viewPortfolio=function(){return _labVP()+taxCard()};
const _labBP=bindPortfolio;bindPortfolio=function(m){_labBP(m);
  m.querySelectorAll('.txg,.txm').forEach(x=>x.onchange=()=>{const t=TAX[x.dataset.id]=TAX[x.dataset.id]||{};if(x.classList.contains('txg'))t.g=x.value===''?null:+x.value;else t.m=+x.value||0;saveTax();route()});
  [['#txh','h'],['#txr','rd'],['#txs','slab']].forEach(([s,k])=>{const e=m.querySelector(s);if(e)e.onchange=()=>{const v=+e.value;if(!isNaN(v)){TAXS[k]=v;saveTax();route()}}})};

/* ---------- router ---------- */
const LVIEW={'':labOverview,ledger:labLedger,machine:labMachine,twins:labTwins,ranges:labRanges,ladder:labLadder,pairs:labPairs,creators:labCreators,claims:labClaims};
const _labRoute=route;
route=function(){const h=(location.hash||'').slice(1),[a,b]=h.split('/');if(a!=='lab')return _labRoute();
  const m=document.getElementById('view');hideTT();CUR={tab:'lab',tool:''};
  document.querySelectorAll('#nav a').forEach(x=>x.classList.toggle('on',x.getAttribute('href')==='#lab'));
  const sec=LVIEW[b||'']?(b||''):'';
  if(!LAB){m.innerHTML=lsHead(sec)+'<div class="loading">Loading the lab…</div>';loadLab().then(d=>{if(CUR.tab==='lab')route();if(!d)m.innerHTML=lsHead(sec)+'<div class="loading">Could not load data/lab.json.</div>'});return}
  m.innerHTML=lsHead(sec)+`<div class="tabbody">${LVIEW[sec]()}</div>`;
  m.querySelectorAll('.vlink').forEach(x=>x.onclick=e=>{e.preventDefault();openDrawer(x.dataset.id)});bindRows(m);
  m.querySelectorAll('.ledsort button').forEach(x=>x.onclick=()=>{ledSort=x.dataset.v;route()});
  m.querySelectorAll('.twsel button').forEach(x=>x.onclick=()=>{twK=x.dataset.v;route()});
  m.querySelectorAll('.clf button').forEach(x=>x.onclick=()=>{clF=x.dataset.v;route()});
  if(sec==='machine')bindMachine(m)};
/* load the lab in the background so the item panels can show it, then redraw whatever is open */
loadLab().then(()=>{if(CUR.tab==='lab'||CUR.tab==='portfolio')route();const o=dr.classList.contains('open')&&dr.querySelector('#drh');if(o){const id=[...dr.querySelectorAll('[onclick^="toggleHeld"]')].map(b=>b.getAttribute('onclick').match(/'([^']+)'/)[1])[0];if(id)openDrawer(id)}});
route();
