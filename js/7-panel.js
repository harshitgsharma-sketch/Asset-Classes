/* js/7-panel.js: Panel sections: why it moved, provisional, triggers, ranges, challengers, back-test, shared risk.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 819-942). */
/* Why it moved (scripts/why_moved.py, board upgrade B4): the month-over-month change split into indicator
   contributions (change in score x effective weight); + pushes toward sell. Display only. */
function whyLine(w){if(!w||!w.top||!w.top.length)return '';const sg=v=>(v>0?'+':'')+v.toFixed(1);
  return `<div style="white-space:normal">${w.prev} → ${w.score} <b>(${sg(w.change)})</b>: ${w.top.map(t=>`${esc(t.name)} <b>${sg(t.delta)}</b>${t.note?` <span class="tag">${esc(t.note)}</span>`:''}`).join(' · ')}${Math.abs(w.other)>=0.1?` · <span class="tag">other ${sg(w.other)}</span>`:''}</div><div class="tag" style="white-space:normal">Each indicator's change × its weight in the score; + pushes toward sell, − toward buy.</div>`}
/* Provisional: the same model at today's prices (scripts/provisional_scores.py). Never replaces the official score. */
function provLine(i,compact){const p=i.provisional;if(!p||p.score==null)return '';const d=p.score-i.score,moved=p.band!==i.band;
  const when=p.at?new Date(p.at).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'today';
  return `<div class="prov${moved?' moved':''}" title="Same model and inputs as the monthly run, with the price-driven indicators moved to today's prices. The official score changes on the next monthly run."><span>At today's prices</span> <b>${p.score.toFixed(1)}</b> ${chip(p.score)} <span class="tag">${d>0?'+':''}${d.toFixed(1)} vs official${compact?'':` · prices ${when}`}${moved?' · <b>band would change</b>':''}</span></div>`}
/* Shadow (board upgrade C7): what followed similar scores in this reading's own rebuilt history. Not a forecast. */
function oddsLine(o){const sg=v=>(v>0?'+':'')+v;
  return `<div style="white-space:normal">${o.n} months (${o.episodes} separate stretch${o.episodes>1?'es':''}, ${esc(o.from)} to ${esc(o.to)}) scored within ${o.near} points of ${o.score}: up after 12 months <b>${o.up_pct}%</b> of the time, median <b>${sg(o.median_pct)}%</b>. All months: up ${o.base_up_pct}%, median ${sg(o.base_median_pct)}%.</div><div class="tag" style="white-space:normal">Proposed evidence zone: <b>${esc(o.zone)}</b>. History, not a forecast; shadow only, the live bands are unchanged. <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/bands/README.md" target="_blank" rel="noopener">Method</a></div>`}
/* Price triggers (enhancement #4): the price at which this reading would change band if only its own price moved. */
function trigLine(i){const t=i.trigger,u=(PRICE_META[t.price_col]||[])[1]||'',fmt=v=>(+v).toLocaleString('en-IN',{maximumFractionDigits:v<100?2:0});
  const side=(x,word)=>x?`<div>${word} <b>${fmt(x.price)}</b> ${esc(u)}</div><div>${chip({'Strong buy':10,Buy:28,Accumulate:43,Hold:58,Trim:73,Exit:90}[x.band])} <span class="tag">${x.move_pct>0?'+':''}${x.move_pct}% from the run price${x.from_latest_pct!=null?`, ${x.from_latest_pct>0?'+':''}${x.from_latest_pct}% from today`:''}${x.approx?' · approximate: P/E leaves its fifth of history':''}</span></div>`:`<div>${word}</div><div><span class="tag">no band change within ${word==='Below'?t.search.down_pct:'+'+t.search.up_pct}%</span></div>`;
  const idx=t.price_col==='index';
  return `<div class="kv">${side(t.down,'Below')}${side(t.up,'Above')}</div><div class="tag" style="white-space:normal">Now <b>${esc(t.band)}</b> at ${t.run_price!=null?fmt(t.run_price):'?'} ${esc(u)} (${idx&&t.run_date?`close on ${esc(t.run_date)}, the P/E date of the monthly run`:'monthly run'}). If only this price moved and every researched input stayed as set${idx?`: P/E, returns and re-rating move with the price, earnings and the Nifty 50 stay fixed${t.pb_held?'; the P/B percentile this index is valued on is held, so the real trigger is probably nearer':''}`:''}. The official band changes on the next monthly run; alerts wait 3 points past the line. <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/scripts/price_triggers.py" target="_blank" rel="noopener">Method</a></div>`}
/* Score range (enhancement #2): the score if each input's cheap/rich lines and the weights were set a little differently. */
function rangeLine(i){const r=i.range;
  return `<div style="white-space:normal">If the judgment calls were set a little differently: <b>${r.lo.toFixed(0)}–${r.hi.toFixed(0)}</b> (8 in 10 tries). Stays <b>${esc(i.band||'')}</b> in ${r.same_band_pct}% of tries${r.borderline?` <span class="pill">borderline: ${r.bands.map(esc).join(' / ')}</span>`:''}.</div><div class="tag" style="white-space:normal">Cheap and rich lines moved up to 10% of their span, weights up to 1.5× either way, 1,000 tries. A narrow range means robust to those choices, not right. <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/score-ranges/README.md" target="_blank" rel="noopener">Method</a></div>`}
/* Challenger engine (enhancement #3): the same engine kept only on inputs whose record, as known at the time, points the right way. */
/* ---------- back-test grades (research/backtest): one harness, every engine. In-sample where history exists. ---------- */
const BT_URL='https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/backtest/README.md';
const TAB_ENGINES={snapshot:['asset_classes'],india:['nifty','sectors','factors','stocks'],global:['global'],commod:['gold','commodities'],crypto:['btc','altcoins'],fixed:['fixed_income','carry'],realestate:['real_assets']};
const BT_WHAT={'Evidence':'low scores came before gains more than chance explains','Some evidence':'leans the right way, not yet beyond chance','No evidence':'no reliable link between score and what followed','Wrong way':'high scores came before gains','Untested':'not enough history yet'};
const mon=m=>{if(!m)return '';const [y,mo]=m.split('-');return new Date(+y,+mo-1,1).toLocaleDateString('en-GB',{month:'short',year:'numeric'})};
function btGrade(g){return `<span class="btg">${esc(g)}</span>`}
function gradeLine(t){const G=DATA.engine_grades,E=TAB_ENGINES[t];if(!G||!E)return '';
  const parts=E.filter(e=>G[e]).map(e=>{const g=G[e];
    return `${esc(g.name)} ${btGrade(g.grade)}${g.grade==='Untested'&&g.testable_from?` <span class="tag">until ${mon(g.testable_from)}</span>`:''}${g.proxy?` <span class="tag">(valuation-only stand-in: ${esc(g.proxy.grade)})</span>`:''}`});
  if(!parts.length)return '';
  const tested=E.some(e=>G[e]&&G[e].grade!=='Untested');
  return `<div class="btline"><b>Back-test</b><span>${parts.join(' · ')}</span><span class="tag">${tested?'Graded on history the models were built with, so a best case. ':''}<a href="${BT_URL}" target="_blank" rel="noopener">How graded</a></span></div>`}
function btLine(i){const G=DATA.engine_grades,b=i.bt;if(!G||!b||!G[b.engine])return '';const g=G[b.engine],r=b.reading;
  let h=`<p style="margin:0 0 6px">${esc(g.name)} engine: ${btGrade(g.grade)} <span class="tag" style="white-space:normal">${esc(BT_WHAT[g.grade]||'')}</span></p>`;
  if(g.grade==='Untested'){h+=`<p class="tag" style="white-space:normal;margin:0">${g.first_outcome?`Its scores start in ${mon(g.first_outcome.replace(/^(\d+)/,y=>y-1))}: the first 12-month result arrives in ${mon(g.first_outcome)}, and 48 months of results (enough to grade) in ${mon(g.testable_from)}.`:''}${g.proxy?` Stand-in: ten NSE indices scored on valuation alone, 2005–2026, grade ${esc(g.proxy.grade)} (rank correlation ${g.proxy.ic>0?'+':''}${g.proxy.ic.toFixed(2)}).`:''}</p>`;return h}
  if(r){const t=r.timing,p=v=>v==null?'—':(v>0?'+':'')+v.toFixed(1)+'%';
    h+=`<div class="kv"><div>This reading</div><div>${r.n} months, ${mon(r.from)} to ${mon(r.to)}</div>
      <div>Rank correlation</div><div>${r.ic>0?'+':''}${r.ic.toFixed(2)} <span class="tag">(negative = cheap came before gains)</span></div>
      <div>After a score ≤35</div><div>${p(r.med_cheap)} median over 12 months${r.n_cheap?`, rose ${r.up_cheap}% of ${r.n_cheap} times`:''}</div>
      <div>After a score >65</div><div>${p(r.med_rich)} median${r.n_rich?`, rose ${r.up_rich}% of ${r.n_rich} times`:''}</div>
      ${t?`<div>Holding by band</div><div>${p(t.cagr)} a year vs ${p(t.cagr_const)} holding ${Math.round(t.avg_exposure*100)}% throughout; worst fall ${t.maxdd}% vs ${t.maxdd_const}%</div>`:''}</div>`}
  else h+=`<p class="tag" style="white-space:normal;margin:0">This reading has too little price history to test on its own; the grade is for the engine.</p>`;
  return h+`<p class="tag" style="white-space:normal;margin:6px 0 0">Graded on history the engine's lines were set with, so a best case; no costs. <a href="${BT_URL}" target="_blank" rel="noopener">Method</a></p>`}
function challLine(i){const c=i.challenger,sg=v=>(v>0?'+':'')+v.toFixed(1),cs=c.court_strict;
  const wf=c.walk_forward!=null?`Slimmer engine (${c.inputs-c.dropped} of ${c.inputs} inputs at full or half weight): <b>${c.walk_forward.toFixed(1)}</b> ${chip(c.walk_forward)} <span class="tag">(${sg(c.walk_forward-i.score)} vs live)</span>`:'';
  const ct=cs!=null?` · model court's pick: <b>${cs.toFixed(1)}</b> <span class="tag">(chosen with hindsight)</span>`:'';
  const g=c.rho_live!=null&&c.rho_wf!=null?`Back-test, ${c.graded} months: the slimmer engine ranked the next 12 months ${c.rho_wf<c.rho_live-0.02?'<b>better</b> than':c.rho_wf>c.rho_live+0.02?'<b>worse</b> than':'about <b>the same</b> as'} live (rank correlation ${c.rho_wf.toFixed(2)} vs ${c.rho_live.toFixed(2)}; more negative is better). `:'Too little history to back-test yet. ';
  return `<div style="white-space:normal">${wf}${ct}</div><div class="tag" style="white-space:normal">${g}Recorded monthly for a forward contest; no live score changes. <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/challengers/README.md" target="_blank" rel="noopener">Method</a></div>`}
/* Shared risk (board upgrade D9): readings that move with this one, and shocks to shared inputs. Report only. */
function riskLine(r){const sg=v=>(v>0?'+':'')+v.toFixed(1);
  const g=r.group&&r.group.length?`<div style="white-space:normal">Moves with: <b>${r.group.map(esc).join(', ')}</b> <span class="tag">(monthly score changes; the ${r.n} readings with history behave like ${r.n_eff} independent bets)</span></div>`:'';
  const s=r.shocks&&r.shocks.length?`<div style="white-space:normal">If one input moves: ${r.shocks.map(x=>`${esc(x.shock)} → <b>${x.score.toFixed(1)}</b> (${sg(x.score-x.from)})${x.flip?` <span class="pill">${esc(x.band)}</span>`:''}`).join(' · ')}</div>`:'';
  return g+s+`<div class="tag" style="white-space:normal">Latest month, other inputs fixed. <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/independent-bets/README.md" target="_blank" rel="noopener">Method</a></div>`}
/* Rupee terms: the unit an Indian buyer pays in, and how much of a move came from the rupee itself */
const OZ=31.1035;
const INR_UNIT={gold_usd:[10/OZ,'₹/10 g'],silver_usd:[1000/OZ,'₹/kg'],brent_usd:[1,'₹/bbl'],copper_usd_t:[1,'₹/t'],btc_usd:[1e-5,'₹ lakh']};
const inr=v=>v>=1e5?(+v).toLocaleString('en-IN',{maximumFractionDigits:0}):(+v).toLocaleString('en-IN',{maximumFractionDigits:v<100?2:0});
function priceLine(i){const k=PKEY[i.id];if(!k)return '';const run=(DATA.run_prices||{})[k],lp=latestPrice(k);if(!run||!lp)return '';const ch=lp.value/run-1;
  const fx0=(DATA.run_prices||{}).usdinr,fxl=latestPrice('usdinr'),u=INR_UNIT[k];
  const fx=fx0&&fxl&&u?{a:run*fx0*u[0],b:lp.value*fxl.value*u[0],f:fxl.value/fx0-1}:null;
  const chI=fx?fx.b/fx.a-1:null;
  return `<div class="kv"><div>Price at scoring</div><div>${(+run).toLocaleString('en-IN')} ${PRICE_META[k][1]}${fx?` <span class="tag">· ${inr(fx.a)} ${u[1]}</span>`:''}</div><div>Latest</div><div>${(+lp.value).toLocaleString('en-IN',{maximumFractionDigits:2})} <b>${fmtPct(ch,1)}</b>${Math.abs(ch)>=.05?' <span class="stat due">big move</span>':''}</div>
  ${fx?`<div>In rupees</div><div>${inr(fx.b)} ${u[1]} <b>${fmtPct(chI,1)}</b> <span class="tag" style="white-space:normal">= price ${fmtPct(ch,1)}, rupee ${fx.f>=0?'weaker':'stronger'} ${fmtPct(Math.abs(fx.f),1).replace('+','')} (₹${(+fxl.value).toFixed(2)}/$)</span></div>`:''}</div>`}
/* "Linked to" names the Indian sector index and stocks a commodity drives; show their scores so a cheap commodity points to an equity idea. */
function linkFind(nm){const q=nm.trim().toLowerCase();if(!q)return null;
  const c=DATA.items.filter(x=>x.score!=null&&(x.model==='sectors'||x.model==='stocks')&&(x.name.toLowerCase()===q||x.name.toLowerCase().startsWith(q+' ')||x.name.toLowerCase().startsWith(q+'.')||(x.model==='stocks'&&x.name.toLowerCase().startsWith(q))));
  return c.sort((a,b)=>(a.model==='sectors'?0:1)-(b.model==='sectors'?0:1)||a.name.length-b.name.length)[0]||null}
function linkedBlock(i){const raw=(i.meta||{})['Linked to'];if(!raw)return '';
  const names=raw.split(/[;,]/).map(x=>x.trim()).filter(Boolean),found=names.map(n=>[n,linkFind(n)]);
  const shown=found.filter(([,x])=>x&&inBlue(x.score)),hidden=found.filter(([,x])=>x&&!inBlue(x.score)).length,plain=found.filter(([,x])=>!x).map(([n])=>n);
  return `<div class="note" style="margin-top:8px"><b>In Indian equities:</b> ${shown.length?shown.map(([,x])=>`<a href="#" class="vlink" data-id="${esc(x.id)}"><span class="sw" aria-hidden="true" style="background:${bcol(x.score)}"></span>${esc(shortName(x.name))} ${x.score.toFixed(0)}<span class="sr"> ${bandOf(x.score)[0]}</span></a>`).join(' · '):'none in a blue band'}${hidden?` <span class="tag">+${hidden} not in a blue band</span>`:''}${plain.length?` <span class="tag">Also: ${esc(plain.join(', '))}</span>`:''}</div>`}
function assetCard(i,wide){const P=i.parabolic;return `<section class="card hero" style="border-top-color:${bcol(i.score)}"><div class="cardhead"><h2>${esc(i.name)}</h2>${tierTag(i.tier)}</div>
  <div class="herorow"><div class="big">${i.score}</div><div>${chip(i.score)}<div class="tag">${esc(i.signal)}</div></div></div>${gauge(i.score,wide?420:280,true)}
  <div class="bk">${Object.entries(i.buckets||{}).filter(([k,v])=>v!=null).map(([k,v])=>`<div style="background:${tint(v,40)}"><span>${k==='Filter'?'Macro':k}</span><b>${Math.round(v)}</b></div>`).join('')}
   <div style="background:${tint(ddNow(i)==null?null:Math.max(1,Math.min(100,100+ddNow(i)*200)),30)}"><span>From high</span><b>${ddTxt(i)}</b></div>${P?`<div style="background:${tint(Math.max(1,Math.min(100,50+P.gap*70)),30)}"><span>vs 150-day avg</span><b>${fmtPct(P.gap)}</b></div>`:''}</div>
  ${i.history&&i.history.length>2?`<div class="tag" style="margin-top:8px">Score, last ${Math.min(24,i.history.length)} months</div>${spark(i.history.slice(-24),wide?560:300,wide?110:60)}`:''}
  ${provLine(i)}${priceLine(i)}${i.action?`<div class="note"><b>Model's action:</b> ${esc(i.action)}</div>`:''}${linkedBlock(i)}
  <button class="btn" data-id="${i.id}" style="margin-top:8px">Open full details</button></section>`}
function pinnedCard(i,what){return `<section class="card pinned" style="border-top:4px solid ${bcol(i.score)}"><div class="cardhead"><h2>${esc(i.name)}</h2>${tierTag(i.tier)}</div>
  <div class="herorow"><div class="big">${i.score}</div><div>${chip(i.score)}<div class="tag">${esc(i.signal)}</div></div></div>${gauge(i.score,280,true,100)}
  <p class="tag" style="white-space:normal;margin:6px 0 0">Kept on the page because it is ${what||'this tab\'s headline asset'}; it sits in <b>${bandOf(i.score)[0]}</b>, outside the blue bands, so it is not a buy today.${i.prev&&i.prev.band!==i.band?` Moved from ${esc(i.prev.band)} (${i.prev.score}) since ${esc(i.prev.asof)}.`:''}</p>
  ${provLine(i)}${priceLine(i)}<button class="btn" data-id="${i.id}" style="margin-top:8px">Open full details</button></section>`}
function ovCommod(){const l=['GOLD','CMD_SILVER','CMD_BRENT','CMD_COPPER','CMD_ALUMINIUM','CMD_ZINC','CMD_IRONORE','CMD_NATGAS'].map(k=>byId[k]).filter(i=>i&&i.score!=null&&inBlue(i.score));
  OV_DRAW=[];const g=byId.GOLD,pin=g&&g.score!=null&&!inBlue(g.score);
  return `${SHOW_ALL?'':`<p class="hint" style="margin-bottom:10px">${HIDDEN_NOTE}</p>`}<div class="grid g2">${pin?pinnedCard(g,'the main commodity most Indian portfolios hold'):''}${l.map(i=>assetCard(i)).join('')}</div>`}
function ovCrypto(){const b=byId.BTC,coins=ALL_ITEMS.filter(i=>i.model==='crypto');
  return `<div class="grid g2" style="margin-bottom:14px"><div>${inBlue(b.score)?assetCard(b,true):pinnedCard(b)}</div><section class="card"><h2>Rules that come with it</h2>
  <ul class="rules"><li><b>Cap all crypto together at 5% of the portfolio.</b> Bitcoin's falls have reached ${b.drawdown?pct(b.drawdown.worst):'−80%'} in the last decade; the other coins fall further.</li><li><b>Stage entries</b> when the macro filter is high (now ${b.buckets.Filter}).</li><li><b>Tax:</b> 31.2% on gains (VDA), no loss set-off.</li><li>Score history before Nov 2026 is reconstructed for Bitcoin (±3 points).</li></ul>
  <div class="tag" style="margin-top:8px">Bitcoin's distance from high</div>${b.drawdown?`<div class="ddbar"><i style="width:${Math.min(100,-b.drawdown.now*100)}%"></i></div><div class="tag" style="white-space:normal">${pct(b.drawdown.now)} from its ${b.drawdown.high_date} high · worst ${pct(b.drawdown.worst)} (${b.drawdown.worst_date})</div>`:''}</section></div>
  <section class="card"><h2>All coins</h2><p class="hint">Bitcoin and the four largest coins after it (stablecoins excluded). Only Bitcoin has a full model; the others are price-and-cycle readings with Bitcoin's macro filter. Click a column to sort; click a row for the full panel.</p>${sortTable('cry',[C.name,C.score,C.b('Valuation'),C.b('Timing'),C.b('Filter','Macro'),C.dd],coins,{k:'score',dir:1,keep:['name','score','dd']})}</section>`}
/* Yields by tenor and credit, from the bond model's own inputs (market data, so every instrument is plotted). */
const FI_TENOR={FI_SHORT_1Y:[1,'1-yr AAA / CD','c'],FI_CREDIT_AA_3Y:[3,'AA credit 3-yr','c'],FI_GSEC_5Y:[5,'G-sec 5-yr','g'],FI_CORP_AAA_5Y:[5,'AAA 5-yr','c'],FI_BANK_FD_5Y:[5,'Bank FD 5-yr','d'],FI_FRSB:[7,'RBI FRSB 7-yr','g'],FI_GSEC_10Y:[10,'G-sec 10-yr','g']};
function yieldCurve(){
  const pts=Object.entries(FI_TENOR).map(([id,[t,l,k]])=>{const i=byId[id],y=i&&i.meta?+i.meta['Yield %']:NaN;return isNaN(y)?null:{id,t,l,k,y}}).filter(Boolean);
  if(pts.length<3)return '';
  const W=640,H=250,L=44,R=120,T=14,B=34,ys=pts.map(p=>p.y),y0=Math.floor((Math.min(...ys)-.3)*2)/2,y1=Math.ceil((Math.max(...ys)+.3)*2)/2;
  const X=t=>L+t/11*(W-L-R),Y=v=>T+(y1-v)/(y1-y0)*(H-T-B),g=id=>(pts.find(p=>p.id===id)||{}).y;
  let s=`<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;max-width:760px" role="img" aria-label="Yields by tenor: ${pts.map(p=>p.l+' '+p.y+'%').join(', ')}">`;
  for(let v=y0;v<=y1+1e-9;v+=.5)s+=`<line x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L-6}" y="${Y(v)+4}" text-anchor="end">${v.toFixed(1)}%</text>`;
  [0,1,3,5,7,10].forEach(t=>s+=`<text x="${X(t)}" y="${H-B+16}" text-anchor="middle">${t}y</text>`);
  s+=`<text x="${(L+W-R)/2}" y="${H-4}" text-anchor="middle">Tenor (years)</text>`;
  const line=(ids,dash)=>{const q=ids.map(id=>pts.find(p=>p.id===id)).filter(Boolean);if(q.length>1)s+=`<path d="${q.map((p,k)=>(k?'L':'M')+X(p.t)+','+Y(p.y)).join('')}" fill="none" stroke="var(--ink-2)" stroke-width="1.6" ${dash?'stroke-dasharray="5 4"':''}/>`};
  line(['FI_GSEC_5Y','FI_GSEC_10Y']);line(['FI_SHORT_1Y','FI_CREDIT_AA_3Y','FI_CORP_AAA_5Y'],1);
  pts.forEach(p=>{const fill=p.k==='g'?'var(--ink)':p.k==='d'?'var(--surface)':'var(--ink-3)';
    s+=`<circle cx="${X(p.t)}" cy="${Y(p.y)}" r="5" fill="${fill}" stroke="var(--ink)" stroke-width="1.5"/><text x="${X(p.t)+9}" y="${Y(p.y)+4}" style="fill:var(--ink);font-size:12px;paint-order:stroke;stroke:var(--surface);stroke-width:4px;stroke-linejoin:round">${esc(p.l)} ${p.y.toFixed(2)}%</text>`});
  s+='</svg>';
  const sp=[['AAA 5-yr over G-sec 5-yr','FI_CORP_AAA_5Y','FI_GSEC_5Y','the extra yield for top-rated corporate credit'],
    ['AA 3-yr over G-sec 5-yr','FI_CREDIT_AA_3Y','FI_GSEC_5Y','pay for default and liquidity risk (tenors differ)'],
    ['Bank FD 5-yr over G-sec 5-yr','FI_BANK_FD_5Y','FI_GSEC_5Y','negative = a gilt fund pays more than the FD, before tax'],
    ['1-yr AAA / CD over G-sec 10-yr','FI_SHORT_1Y','FI_GSEC_10Y','positive = the short end pays more than the long end, so extending duration earns nothing extra today']]
    .filter(r=>g(r[1])!=null&&g(r[2])!=null).map(r=>[r[0],g(r[1])-g(r[2]),r[3]]);
  return `<section class="card" style="margin-bottom:14px"><h2>Yield curve and spreads</h2><p class="hint">Every instrument the bond model scores, by tenor. Solid line: government bonds. Dashed: corporate credit. Hollow dot: bank FD. Yields are pre-tax.</p>${s}
    <div class="kv" style="margin-top:8px">${sp.map(([l,v,n])=>`<div>${esc(l)}</div><div><b>${v>0?'+':''}${v.toFixed(2)} pts</b> <span class="tag" style="white-space:normal">${esc(n)}</span></div>`).join('')}</div></section>`}
function ovFixed(){const bonds=ALL_ITEMS.filter(i=>i.model==='bonds'),carry=ALL_ITEMS.filter(i=>i.model==='carry');
  const y=i=>+((i.meta||{})['Yield %']||0);
  return `${yieldCurve()}<section class="card" style="margin-bottom:14px"><h2>Bonds and deposits</h2>${sortTable('fi',[C.name,C.score,{k:'y',l:'Yield %',num:1,get:y,fmt:i=>y(i).toFixed(2)},C.b('Valuation'),C.b('Timing'),C.b('Filter','Macro'),{k:'act',l:"Model's action",get:i=>i.action||''},{k:'acc',l:'How to buy',get:i=>(i.meta||{}).Access||'',fmt:i=>`<span style="color:var(--ink-2)">${esc((i.meta||{}).Access||'—')}</span>`}],bonds,{k:'score',dir:1,keep:['name','score','y']})}</section>
  <section class="card"><h2>Cash-like carry</h2><div class="grid g2">${carry.map(i=>`<div class="at" data-id="${i.id}" role="button" tabindex="0" style="border-top-color:${bcol(i.score)}"><div class="atl">${esc(i.name)}</div><div class="atv">${i.score.toFixed(0)}<span>${chip(i.score)}</span></div>${gauge(i.score,200)}<div class="ats">Post-tax ${esc(i.meta['Post-tax yield %'])}% · edge vs liquid ${esc(i.meta['Edge vs liquid (pp)'])} pp</div><div class="ats">${esc(i.action||'')}</div></div>`).join('')}</div></section>`}
function ovRE(){const r=ALL_ITEMS.filter(i=>i.model==='reits'),c=ALL_ITEMS.filter(i=>i.model==='property');const m=(i,k)=>{const v=(i.meta||{})[k];return v===''||v==null?null:+v};
  OV_DRAW=[];
  return `${GT.re!=='table'?heatBlock('Listed REITs and InvITs','Cheapest to richest. The small figure is the post-tax distribution yield. Switch to Table for yield, spread over the G-sec and price-to-NAV. Click a tile for the full panel.',r,['score','dd'],{sub:i=>m(i,'Post-tax yield %')!=null?`${m(i,'Post-tax yield %')}% post-tax`:'—',sw:gtSwitch('re')})
    :tableCard('Listed REITs and InvITs','Click a column to sort; click a row for the full panel.',gtSwitch('re'),sortTable('re',[C.name,C.m('Type'),C.score,{k:'y',l:'Yield %',num:1,get:i=>m(i,'Distribution yield %'),fmt:i=>m(i,'Distribution yield %')??'—'},{k:'pty',l:'Post-tax %',num:1,get:i=>m(i,'Post-tax yield %'),fmt:i=>m(i,'Post-tax yield %')??'—'},{k:'sp',l:'Spread vs G-sec',num:1,get:i=>m(i,'Spread vs G-sec (pp)'),fmt:i=>m(i,'Spread vs G-sec (pp)')??'—'},{k:'pn',l:'P/NAV',num:1,get:i=>m(i,'Price/NAV'),fmt:i=>m(i,'Price/NAV')??'—'},C.dd],r,{k:'score',dir:1,keep:['name','score','pty']}))}
  <section class="card"><h2>Housing by city</h2><p class="hint">Valuation only; colour = band. Use the rent-vs-buy calculator on your own numbers.</p><div class="heat">${c.sort((a,b)=>a.score-b.score).map(i=>heatTile(i,`rent ${m(i,'Rent yield %')}%`)).join('')}</div></section>`}
const OVERVIEW={snapshot:ovSnapshot,india:ovIndia,global:ovGlobal,commod:ovCommod,crypto:ovCrypto,fixed:ovFixed,realestate:ovRE};
