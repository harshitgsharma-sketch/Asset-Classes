/* js/1-core.js: Data, freshness, live prices, signal measures and shared helpers. Loaded first.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 1-148). */
const DATA = window.__DATA__;
/* ---------- FRESHNESS + LIVE PRICES (recomputed on every load) ---------- */
const TODAY=new Date();
const fmtD=s=>new Date(s+'T00:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'});
function ageDays(s){return Math.floor((TODAY-new Date(s+'T00:00:00'))/864e5)}
function modelStatus(k){const m=(DATA.models||{})[k];if(!m||!m.asof)return {cls:'due',txt:'unknown',age:null};const a=ageDays(m.asof);return a<=m.cadence_days?{cls:'ok',txt:'Fresh',age:a}:a<=m.cadence_days+10?{cls:'due',txt:'Refresh due',age:a}:{cls:'stale',txt:'Stale',age:a}}
const PRICE_META={gold_usd:['Gold','USD/oz','Gold & Nifty 50'],silver_usd:['Silver','USD/oz','Commodities'],brent_usd:['Brent crude','USD/bbl','Commodities, Nifty 50'],copper_usd_t:['Copper','USD/t','Commodities'],btc_usd:['Bitcoin','USD','Bitcoin'],usdinr:['USD/INR','₹','Gold, global, Bitcoin, asset classes'],nifty:['Nifty 50','index','Nifty 50, sectors, factors']};
const LIVE={};
function latestPrice(k){if(LIVE[k])return LIVE[k];const v=DATA.prices&&DATA.prices.values&&DATA.prices.values[k];return v?{value:v.value,source:v.source,at:v.at}:null}
function healthHTML(){
  const keys=Object.keys(PRICE_META);
  const rows=keys.map(k=>{const run=(DATA.run_prices||{})[k],lp=latestPrice(k);const ch=run&&lp?100*(lp.value/run-1):null;
    return `<tr><td><b>${PRICE_META[k][0]}</b> <span class="tag">${PRICE_META[k][1]}</span></td><td style="text-align:right">${run??'–'}</td><td style="text-align:right">${lp?(+lp.value).toLocaleString('en-IN',{maximumFractionDigits:2}):'–'}</td><td style="text-align:right">${ch==null?'–':`<b>${ch>0?'+':''}${ch.toFixed(1)}%</b>`}</td><td>${ch!=null&&Math.abs(ch)>=5?'<span class="stat due">Big move: scores may be out of date</span>':''}</td><td class="tag">${PRICE_META[k][2]}</td><td class="tag">${lp?esc(lp.source)+(lp.at?' · '+new Date(lp.at).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):''):'not fetched yet'}</td></tr>`}).join('');
  const mrows=MODEL_ORDER.map(k=>{const m=(DATA.models||{})[k]||{},s=modelStatus(k);return `<tr><td><b>${MODELS[k]}</b></td><td style="white-space:nowrap">${m.asof?fmtD(m.asof):'–'}</td><td style="text-align:right;white-space:nowrap">${s.age==null?'–':s.age+(s.age===1?' day':' days')}</td><td><span class="stat ${s.cls}">${s.txt}</span></td><td class="tag">${esc(m.refresh||'')}</td></tr>`}).join('');
  return `<div class="grid g2" style="margin-top:14px">
  <section class="card"><h2>Prices since the last scoring run</h2><p class="hint">Checked every time the page opens. A move of 5% or more means the score was set at a different price; it updates on the next model run.</p>
  <table><thead><tr><th>Asset</th><th style="text-align:right">At scoring</th><th style="text-align:right">Latest</th><th style="text-align:right">Change</th><th></th><th>Feeds</th><th>Source</th></tr></thead><tbody>${rows}</tbody></table></section>
  <section class="card"><h2>Data freshness by model</h2><p class="hint">How old each model's inputs are today, against how often they should be refreshed.</p>
  <table><thead><tr><th>Model</th><th>Inputs as of</th><th style="text-align:right">Age</th><th>Status</th><th>Refreshed by</th></tr></thead><tbody>${mrows}</tbody></table></section></div>`;
}
function freshLine(){
  const st=MODEL_ORDER.map(modelStatus),bad=st.filter(s=>s.cls!=='ok').length;
  const built=DATA.built_at?new Date(DATA.built_at).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'–';
  const pf=DATA.prices&&DATA.prices.fetched_at?new Date(DATA.prices.fetched_at).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'not yet';
  const nx=new Date(TODAY.getFullYear(),TODAY.getMonth()+(TODAY.getDate()>3?1:0),3);
  document.getElementById('fresh').innerHTML=`Rebuilt ${built} · prices ${pf} · ${bad?`<span class="stat due">${bad} model${bad>1?'s':''} need refresh</span>`:'<span class="stat ok">all models fresh</span>'} · next model run ${nx.toLocaleDateString('en-IN',{day:'numeric',month:'short'})}`;
}
/* live prices straight from the browser where the source allows it */
async function fetchLive(){
  const ctl=new AbortController();setTimeout(()=>ctl.abort(),6000);const fetch=(u)=>window.fetch(u,{signal:ctl.signal});
  const tasks=[
    fetch('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd').then(r=>r.json()).then(j=>{LIVE.btc_usd={value:j.bitcoin.usd,source:'CoinGecko, live',at:new Date().toISOString()}}),
    fetch('https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR').then(r=>r.json()).then(j=>{LIVE.usdinr={value:j.rates.INR,source:'ECB reference, live',at:new Date().toISOString()}}),
  ];
  await Promise.allSettled(tasks);
  freshLine();if(['snapshot','commod','crypto','portfolio'].includes(CUR.tab))route()
}
const BANDS=[['Strong buy',0,20,'--b1'],['Buy',20,35,'--b2'],['Accumulate',35,50,'--b3'],['Hold',50,65,'--b4'],['Trim',65,80,'--b5'],['Exit',80,100,'--b6']];
const MODELS={core:'Gold & Nifty 50',sectors:'Nifty sectors & size',factors:'Nifty factors',stocks:'Stocks',global:'Global markets',commodities:'Commodities',crypto:'Bitcoin',bonds:'Bonds & deposits',carry:'Arbitrage & covered call',reits:'REITs & InvITs',property:'Housing by city'};
const MODEL_ORDER=['core','sectors','factors','stocks','global','commodities','crypto','bonds','carry','reits','property'];
const TIERS={A:'High: multi-year history (reconstructed), full scoring',B:'Medium: one month, most inputs live',C:'Low: one month, partial or estimated inputs'};
const TIERNAME={A:'High',B:'Medium',C:'Low'};
const bandOf=s=>s==null?null:BANDS.find(b=>s<=b[2])||BANDS[5];
const bcol=s=>{const b=bandOf(s);return b?`var(${b[3]})`:'var(--line-2)'};
/* Stock universe on the board: the Nifty 50 plus the watchlist. The pipeline still scores the
   whole Nifty 500; set STOCK_UNIVERSE to 'nifty500' to show those stocks again. */
const STOCK_UNIVERSE='nifty50';
/* Factor indices (Nifty value, quality, momentum…) are still scored by the pipeline but kept off the board. */
const FULL_ITEMS=DATA.items.filter(i=>i.score!=null&&i.model!=='factors'&&!(STOCK_UNIVERSE==='nifty50'&&i.model==='stocks'&&i.meta&&i.meta.Universe==='Nifty 500'&&!i.watch));
/* Nifty 500 stocks outside the Nifty 50 are on the map, list, search and sector chart, but kept out of the headline counts and signal lanes so 450 stocks do not swamp the other models. */
FULL_ITEMS.forEach(i=>{i.wide=i.model==='stocks'&&(i.meta||{}).Universe!=='Nifty 50'});
/* Blue bands only by default: Hold, Trim and Exit readings (score 50 and up) are hidden across the
   whole board until the header switch turns them on. The choice is kept in this browser. */
const INVEST_MAX=50;   // top of Accumulate: below this a reading sits in a blue band
let SHOW_ALL=false;try{SHOW_ALL=localStorage.getItem('eeb-show-all')==='1'}catch(e){}
{const q=new URLSearchParams(location.search).get('all');if(q==='1'||q==='0')SHOW_ALL=q==='1'}
function syncAllParam(){const u=new URL(location.href);if(SHOW_ALL)u.searchParams.set('all','1');else u.searchParams.delete('all');history.replaceState(null,'',u.pathname+u.search+u.hash)}
const inBlue=s=>SHOW_ALL||(s!=null&&s<INVEST_MAX);
const VBANDS=()=>BANDS.filter(b=>SHOW_ALL||b[1]<INVEST_MAX);   // always a prefix of BANDS, so indexes match
const GTOP=()=>SHOW_ALL?100:INVEST_MAX;                          // right-hand end of gauges
const HIDDEN_NOTE='Hold, Trim and Exit readings are hidden. Use <b>Show Hold, Trim &amp; Exit</b> at the top to see them.';
let ALL_ITEMS=FULL_ITEMS.filter(i=>inBlue(i.score));
let items=ALL_ITEMS;   // narrowed to the open tab's scope by the router
const byId=Object.fromEntries(DATA.items.map(i=>[i.id,i]));
const pct=x=>Math.round(x*100)+'%';
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const notInvestable=i=>/Not investable/i.test(i.action||'');
const investable=i=>i.score!=null&&inBlue(i.score)&&!notInvestable(i);
/* ---------- SIGNAL MEASURES ---------- */
const CW={A:1,B:.8,C:.55};
const LANES={buy:['Buy now','Cheap, timing and macro not against it'],stage:['Buy in stages','Cheap, but timing or macro argues against a lump sum'],near:['On the cusp','Within 3 points of the Buy (35) or Trim (65) line'],rally:['Trim into rallies','Rich, timing not yet against it'],trimnow:['Trim now','Rich, and timing has turned']};
FULL_ITEMS.forEach(i=>{
  const s=i.score,bk=Object.entries(i.buckets||{}).filter(([k,v])=>v!=null&&!/Relative/.test(k));
  i.T=i.buckets?.Timing??i.buckets?.Momentum??null; i.V=i.buckets?.Valuation??null; i.F=i.buckets?.Filter??null;
  i.ext=Math.min(1,Math.abs(s-50)/40);
  i.agreeN=bk.filter(([k,v])=>s<50?v<50:v>50).length; i.bkN=bk.length;
  i.agree=bk.length?i.agreeN/bk.length:.5;
  i.conv=Math.round(100*i.ext*(.4+.6*i.agree)*CW[i.tier]);
  i.side=s<=50?'buy':'sell';
  if(i.history&&i.history.length>3){const h=i.history;i.d1=+(s-h[h.length-2][1]).toFixed(1);i.d3=+(s-h[h.length-4][1]).toFixed(1)}
  const a=i.action||'';
  if(s<=35)i.lane=/Park new money|Buy floating/.test(a)?'buy':(/tranche|thirds|stage|Stage/.test(a)||(i.T!=null&&i.T>55)||(i.F!=null&&i.F>65))?'stage':'buy';
  else if(s>65)i.lane=/Trim now/.test(a)?'trimnow':/rallies/.test(a)?'rally':(i.T==null||i.T>=55)?'trimnow':'rally';
  else if(s<=38||s>62)i.lane='near';
  if(notInvestable(i))i.lane=null;
});
const convWord=c=>c>=55?'Strong':c>=35?'Moderate':'Weak';
function renderChrome(){
  document.getElementById('nsig').textContent=SHOW_ALL?`${FULL_ITEMS.length} readings from ${new Set(FULL_ITEMS.map(i=>i.model)).size} models`:`${ALL_ITEMS.length} of ${FULL_ITEMS.length} readings shown (blue bands) from ${new Set(FULL_ITEMS.map(i=>i.model)).size} models`;
  const sc=document.getElementById('scale');sc.style.gridTemplateColumns=`repeat(${VBANDS().length},auto)`;
  sc.innerHTML=VBANDS().map(b=>`<div title="${b[0]}: ${b[1]===0?'1–20':b[2]===100?'81–100':(b[1]+1)+'–'+b[2]}"><span style="background:var(${b[3]})"></span><b class="lbl">${b[0]}</b><em class="rng">${b[1]===0?'1–20':b[2]===100?'81–100':(b[1]+1)+'–'+b[2]}</em></div>`).join('');
  let t=document.getElementById('showall');
  if(!t){t=document.createElement('button');t.id='showall';t.className='btn';sc.insertAdjacentElement('afterend',t);
    t.onclick=()=>{SHOW_ALL=!SHOW_ALL;try{localStorage.setItem('eeb-show-all',SHOW_ALL?'1':'0')}catch(e){}syncAllParam();
      ALL_ITEMS=FULL_ITEMS.filter(i=>inBlue(i.score));renderChrome();route()}}
  t.textContent=SHOW_ALL?'Hide Hold, Trim & Exit':'Show Hold, Trim & Exit';t.setAttribute('aria-pressed',String(SHOW_ALL));t.classList.toggle('on',SHOW_ALL);
}
renderChrome();

/* tooltip */
const tt=document.getElementById('tt');
function showTT(e,html){tt.innerHTML=html;tt.style.display='block';const x=Math.min(e.clientX+14,innerWidth-300),y=Math.min(e.clientY+14,innerHeight-tt.offsetHeight-10);tt.style.left=x+'px';tt.style.top=y+'px'}
function hideTT(){tt.style.display='none'}
function chip(s){const b=bandOf(s);return `<span class="chip"><span class="sw" aria-hidden="true" style="background:var(${b[3]})"></span>${b[0]}</span>`}
function tierTag(t){const n={A:3,B:2,C:1}[t];return `<span class="conf" title="Confidence ${TIERS[t]}" aria-label="Confidence ${TIERNAME[t]}">${[0,1,2].map(k=>`<i class="${k<n?'':'o'}"></i>`).join('')}</span>`}

function bindRows(root){root.querySelectorAll('[data-id]').forEach(el=>{el.onclick=()=>openDrawer(el.dataset.id);el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();openDrawer(el.dataset.id)}}})}

/* holdings: one viewer's convenience, kept in this browser only */
let HELD=new Set();try{HELD=new Set(JSON.parse(localStorage.getItem('eeb-held')||'[]'))}catch(e){}
function saveHeld(){try{localStorage.setItem('eeb-held',JSON.stringify([...HELD]))}catch(e){}}
function toggleHeld(id){HELD.has(id)?HELD.delete(id):HELD.add(id);saveHeld();openDrawer(id);route(true)}


/* sparkline */
function spark(h,w,ht){
  if(!h||h.length<2)return '';
  const xs=k=>k*(w-4)/(h.length-1)+2, ys=v=>ht-2-(v/100)*(ht-4);
  const d=h.map((p,k)=>(k?'L':'M')+xs(k).toFixed(1)+','+ys(p[1]).toFixed(1)).join('');
  const last=h[h.length-1][1];
  return `<svg width="${w}" height="${ht}" viewBox="0 0 ${w} ${ht}" style="max-width:100%;height:auto" aria-hidden="true"><rect x="0" y="${ys(35)}" width="${w}" height="${ys(0)-ys(35)}" fill="var(--b3)" opacity=".35"/><rect x="0" y="${ys(100)}" width="${w}" height="${ys(65)-ys(100)}" fill="var(--b5)" opacity=".3"/><path d="${d}" fill="none" stroke="var(--ink)" stroke-width="1.5"/><circle cx="${xs(h.length-1)}" cy="${ys(last)}" r="3" fill="${bcol(last)}" stroke="var(--ink)" stroke-width="1"/></svg>`;
}

function bindDots(el){el.querySelectorAll('.dot').forEach(g=>{const i=byId[g.dataset.id];
  const tip=`<b>${esc(i.name)}</b><br>Score ${i.score} · ${bandOf(i.score)[0]}<br>Valuation ${i.V??'–'} · Timing ${i.T??'–'}${i.F!=null?' · Macro '+i.F:''}<br>Signal strength ${i.conv} (${convWord(i.conv)}) · confidence ${TIERNAME[i.tier]}`;
  g.onmousemove=e=>showTT(e,tip);g.onmouseleave=hideTT;g.onclick=()=>{hideTT();openDrawer(i.id)};
  g.onfocus=()=>{const r=g.getBoundingClientRect();showTT({clientX:r.right,clientY:r.top},tip)};g.onblur=hideTT;
  g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();hideTT();openDrawer(i.id)}}})}
function drawSX(){
  const el=document.getElementById('sxsvg');if(!el)return;
  const stocks=items.filter(i=>i.model==='stocks'&&i.sidx&&byId['SEC_'+i.sidx]&&inBlue(byId['SEC_'+i.sidx].score));
  const rows=[...new Set(stocks.map(i=>i.sidx))].filter(k=>stocks.filter(i=>i.sidx===k).length>=2).map(k=>{const st=stocks.filter(i=>i.sidx===k).sort((a,b)=>a.score-b.score);const med=st.length%2?st[(st.length-1)/2].score:(st[st.length/2-1].score+st[st.length/2].score)/2;return {sec:byId['SEC_'+k],st,med:+med.toFixed(1)}}).sort((a,b)=>Math.abs(b.sec.score-b.med)-Math.abs(a.sec.score-a.med));
  const W=el.clientWidth,L=190,R=150,rh=34,T=22;const x=v=>L+(v-1)/99*(W-L-R);
  let s=`<svg width="${W}" height="${T+rows.length*rh+20}" role="group" aria-label="Sector scores against their stocks">`;
  VBANDS().forEach((b,k)=>s+=`<rect x="${x(Math.max(1,b[1]))}" y="${T-4}" width="${x(b[2])-x(Math.max(1,b[1]))}" height="${rows.length*rh}" fill="var(${b[3]})" opacity="${k===3?.14:k===0||k===5?.06:.09}"/><text x="${(x(Math.max(1,b[1]))+x(b[2]))/2}" y="12" text-anchor="middle">${b[0]}</text>`);
  s+=`<text x="${W-R+12}" y="12">Gap · spread</text>`;
  rows.forEach((r,k)=>{const cy=T+k*rh+rh/2-4,gap=r.med-r.sec.score,spread=(r.st[r.st.length-1].score-r.st[0].score).toFixed(0);
    s+=`<line x1="0" x2="${W}" y1="${cy+rh/2}" y2="${cy+rh/2}" stroke="var(--line)"/><text x="0" y="${cy+4}" style="fill:var(--ink);font-size:12px">${esc(r.sec.name)} <tspan style="fill:var(--ink-3)">(${r.st.length})</tspan></text>`;
    s+=`<line x1="${x(r.st[0].score)}" x2="${x(r.st[r.st.length-1].score)}" y1="${cy}" y2="${cy}" stroke="var(--ink-3)" stroke-width="1"/>`;
    r.st.forEach(i=>s+=`<g class="dot" data-id="${i.id}" tabindex="0" role="button" aria-label="${esc(i.name)} ${i.score}"><circle cx="${x(i.score)}" cy="${cy}" r="9" fill="transparent"/><circle cx="${x(i.score)}" cy="${cy}" r="4" fill="${bcol(i.score)}" stroke="var(--surface)" stroke-width="1"/></g>`);
    s+=`<path d="M${x(r.med)},${cy-6} l6,6 l-6,6 l-6,-6 z" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>`;
    s+=`<g class="dot" data-id="${r.sec.id}" tabindex="0" role="button" aria-label="${esc(r.sec.name)} index ${r.sec.score}"><circle cx="${x(r.sec.score)}" cy="${cy}" r="10" fill="transparent"/><circle cx="${x(r.sec.score)}" cy="${cy}" r="7" fill="${bcol(r.sec.score)}" stroke="var(--ink)" stroke-width="1.6"/></g>`;
    s+=`<text x="${W-R+12}" y="${cy+4}" style="fill:var(--ink)">${gap>0?'+':''}${gap.toFixed(1)} · ${spread} pts ${Math.abs(gap)>=10?'⚑':''}</text>`});
  s+='</svg>';el.innerHTML=s;bindDots(el);
}


