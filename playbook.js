/* Sector playbook: the enter/exit levels from knowledge/contra-value-entry-exit-2026-12.md with live prices.
   Data: data/lab.json → playbook (built by scripts/build_lab.py from knowledge/sector-playbook.json). Display only. */
(function(){
const PNOTE='#knowledge/contra-value-entry-exit-2026-12';
const PB=()=>(typeof LAB!=='undefined'&&LAB&&LAB.playbook)||null;
const n0=v=>v==null?'—':Math.round(v).toLocaleString('en-IN');
const sp=v=>v==null?'—':(v>0?'+':'')+(100*v).toFixed(1)+'%';
const SIDE={enter:'Enter',exit:'Exit',watch:'Watch'};
function pills(st){return (st||[]).map(([k,t])=>`<span class="pbs ${k}">${esc(t)}</span>`).join(' ')}
function nm(r){return `<a class="vlink" href="#" data-id="${esc(r.id)}">${esc(r.name)}</a>`}
function scoreCell(s){return s==null?'<td>—</td>':hc(s,`<b>${Math.round(s)}</b>`)}

/* a rail: buy levels (blue), sell or trim levels (red), today's price (black) */
function rail(r,w=260){const buys=(r.side==='exit'?r.buyback:r.add)||[],sells=(r.side==='exit'?r.sell:r.trim)||[],p=r.price;
  const all=[...buys,...sells,...(p?[p]:[])];if(!buys.length&&!sells.length)return '';if(all.length<2)return '';
  const lo=Math.min(...all)*0.97,hi=Math.max(...all)*1.03,x=v=>((v-lo)/(hi-lo))*w;
  const tk=(v,c,l)=>`<g><line x1="${x(v)}" x2="${x(v)}" y1="5" y2="17" stroke="${c}" stroke-width="2"/><title>${l} ${n0(v)}</title></g>`;
  const lab=['⅓','⅔','all'];
  return `<svg class="pbrail" width="${w}" height="24" viewBox="0 0 ${w} 24" role="img" aria-label="Levels for ${esc(r.name)}"><line x1="0" x2="${w}" y1="11" y2="11" stroke="var(--line-2)" stroke-width="2"/>
    ${buys.map((v,k)=>tk(v,'var(--b2)',(r.side==='exit'?'Buy back ':'Buy ')+lab[k])).join('')}${sells.map((v,k)=>tk(v,'var(--b6)',(r.side==='exit'?'Sell ':'Trim ')+lab[k])).join('')}
    ${p?`<g><circle cx="${x(p)}" cy="11" r="5" fill="var(--ink)"/><title>Today ${n0(p)}</title></g>`:''}</svg>`}

function levelsTxt(r){const f=a=>(a||[]).map(n0).join(' · ')||'—';if(!(r.add||[]).length&&!(r.trim||[]).length&&!(r.sell||[]).length)return '<div class="tag" style="white-space:normal">No index levels: rated on valuation only.</div>';
  return r.side==='exit'?`<div class="tag">Sell ${f(r.sell)}</div><div class="tag">Buy back ${f(r.buyback)}</div>`:`${(r.add||[]).length?`<div class="tag">Buy ${f(r.add)}</div>`:''}<div class="tag">Trim ${f(r.trim)}</div>`}

function table(rows,side){
  return `<div class="tscroll"><table class="st pbt"><thead><tr><th>Index</th><th style="text-align:right">Board</th><th style="text-align:right">Today</th><th>Levels</th><th>Status</th></tr></thead><tbody>
  ${rows.map(r=>`<tr><td style="min-width:170px">${nm(r)}<div class="tag"><b>${esc(r.call)}</b></div><div class="tag" style="white-space:normal">${esc(r.yardstick)}${r.pctl!=null?`: <b>${r.pctl}th</b> pct`:''}</div></td>${scoreCell(r.score)}
    <td style="text-align:right;white-space:nowrap"><b>${n0(r.price)}</b>${r.since_ref!=null?`<div class="tag">${sp(r.since_ref)} since levels</div>`:''}</td>
    <td>${rail(r,200)}${levelsTxt(r)}</td>
    <td style="white-space:normal;min-width:180px">${pills(r.status)||`<span class="tag">${r.price?'':'No daily price yet'}</span>`}${r.add_note?`<div class="tag" style="white-space:normal;margin-top:4px">${esc(r.add_note)}</div>`:''}</td></tr>`).join('')}
  </tbody></table></div>`}

function evid(E){const cl=v=>v==null?'':`background:${v>=0?'rgba(52,104,214,':'rgba(208,59,59,'}${Math.min(0.55,Math.abs(v)/30+0.06)})`;
  return `<div class="tscroll"><table class="st"><thead><tr><th>Sector (yardstick)</th>${E.buckets.map(b=>`<th style="text-align:right">${esc(b)}</th>`).join('')}<th class="mh">Verdict</th></tr></thead><tbody>
  ${E.rows.map(([n,v,t])=>`<tr><td>${esc(n)}</td>${v.map(x=>`<td style="text-align:right;${cl(x)}">${x==null?'—':(x>0?'+':'')+x.toFixed(1)}</td>`).join('')}<td class="mh tag">${esc(t)}</td></tr>`).join('')}</tbody></table></div>
  <p class="tag" style="white-space:normal;margin-top:6px">Each NSE sector index every month from about 2010: valuation percentile in its own trailing 10 years, then the next 3 years' total return minus the Nifty 50's. Blue: beat the Nifty. One or two cycles per sector and overlapping months, so treat the figures as direction, not precision.</p>
  <h3 class="lab-h3">${esc(E.confirm_title)}</h3>
  <div class="tscroll"><table class="st"><thead><tr><th>Sector</th><th style="text-align:right">Above trend</th><th style="text-align:right">Below trend</th><th>So</th></tr></thead><tbody>
  ${E.confirm.map(([n,a,b,t])=>`<tr><td>${esc(n)}</td><td style="text-align:right;${cl(a)}">${(a>0?'+':'')+a.toFixed(1)}</td><td style="text-align:right;${cl(b)}">${(b>0?'+':'')+b.toFixed(1)}</td><td class="tag">${esc(t)}</td></tr>`).join('')}</tbody></table></div>`}

function stocks(S,rows){const sec=Object.fromEntries(rows.map(r=>[r.id,r]));
  return `<div class="tscroll"><table class="st"><thead><tr><th>Stock</th><th style="text-align:right">Board</th><th class="mh">Sector call</th><th style="text-align:right">vs 150-day EMA</th><th>Ready?</th><th class="mh">Reading</th></tr></thead><tbody>
  ${S.map(s=>{const r=sec[s.sector];return `<tr><td>${nm(s)}</td>${scoreCell(s.score)}<td class="mh tag">${r?esc(shortName(r.name))+': '+esc(SIDE[r.side]):'—'}</td>
    <td style="text-align:right">${s.trend_gap==null?'—':sp(s.trend_gap)}</td>
    <td>${s.score!=null&&s.score>65?'<span class="pbs due">Rich: trim</span>':r&&r.side==='exit'?'<span class="pbs wait">Sector in sell zone</span>':s.ok?'<span class="pbs info">Yes</span>':'<span class="pbs wait">Wait for trend</span>'}</td>
    <td class="mh tag" style="white-space:normal">${esc(s.reading)}</td></tr>`}).join('')}</tbody></table></div>
  <p class="tag" style="white-space:normal;margin-top:6px">"Ready" needs the board score under 65, the sector not in its sell zone and, where the study asks for confirmation, price above the 150-day EMA. Scores and trend are live; the readings are from 12 Dec 2026.</p>`}

/* the playbook as the main body of the Snapshot (it no longer has a tab of its own) */
function dueOf(P){return P.rows.map(r=>({r,t:r.status.filter(([k])=>k==='due').map(([,t])=>t)})).filter(d=>d.t.length)}
function pbSnapshot(){const P=PB();if(!P)return [`<div class="loading">${LAB===null?'Loading the playbook…':'Playbook data not available.'}</div>`,''];
  const R=P.rows,g=(sd,gr)=>R.filter(r=>r.side===sd&&(!gr||r.group===gr)).sort((a,b)=>(a.group===b.group?0:a.group==='sector'?-1:1)||a.rank-b.rank);
  const due=dueOf(P),ex=due.filter(d=>d.r.side==='exit'),en=due.filter(d=>d.r.side!=='exit');
  const li=a=>a.map(({r,t})=>`<li><a class="vlink" href="#" data-id="${esc(r.id)}">${esc(shortName(r.name))}</a> ${t.map(x=>`<span class="pbs due">${esc(x)}</span>`).join(' ')}</li>`).join('');
  const px=((R.find(r=>r.price_at)||{}).price_at)||'';
  return [`${P.stale?`<div class="card warnbox" style="margin-bottom:14px"><b>Playbook levels are ${P.age_days} days old.</b> They were set from earnings and book value on ${fmtD(P.asof)}; earnings grow, so the levels drift up. Recompute them (study section 4) and update knowledge/sector-playbook.json.</div>`:''}
  <section class="card pbsnap" style="margin-bottom:14px"><div class="pbsh"><h2>Playbook: due now</h2><a href="${PNOTE}">Read the study →</a></div>
    <p class="hint">Enter and exit levels for Indian sector and market-cap indices. Each level is the index price where valuation reaches a percentile of its own history: buy in thirds at the 30th, 20th and 10th, trim at the 70th, 80th and 90th. Levels set ${fmtD(P.asof)} · prices ${esc(px)}. Research, not advice: nothing here changes a score.</p>
    <div class="grid g2"><div><h3 class="lab-h3">Sell or trim</h3><ul class="pbul">${li(ex)||'<li class="tag">Nothing due</li>'}</ul></div><div><h3 class="lab-h3">Buy</h3><ul class="pbul">${li(en)||'<li class="tag">Nothing due</li>'}</ul></div></div></section>`,
  `<h2 class="sech">Playbook levels</h2><section class="card" style="margin-bottom:14px"><h2>Enter</h2><p class="hint">Cheapest against their own history, weighted to sectors where valuation predicted returns. Blue ticks are buy levels, red are trim levels, the dot is today.</p>${table(g('enter','sector'),'enter')}
    <h3 class="lab-h3" style="margin-top:14px">Market-cap slices</h3><p class="hint">Nifty 50, Next 50, Midcap 150 and Smallcap 250, ranked on 5-year P/E.</p>${table(g('enter','size'),'enter')}</section>
  <section class="card" style="margin-bottom:14px"><h2>Exit</h2><p class="hint">Richest against their own history. Buy-back levels are the 30th, 20th and 10th percentile, so they may be far below today.</p>${table(g('exit'),'exit')}</section>
  <details class="more"><summary>Watch list, stocks inside these sectors, the rules and the evidence</summary>
    <section class="card" style="margin-bottom:14px"><h2>Watch</h2>${table(g('watch'),'watch')}</section>
    <section class="card" style="margin-bottom:14px"><h2>Stocks inside these sectors</h2>${stocks(P.stocks,R)}</section>
    <div class="lab-grid2"><section class="card"><h2>The rules</h2><h3 class="lab-h3">Enter</h3><ol class="lab-ol">${P.rules.enter.map(x=>`<li>${esc(x)}</li>`).join('')}</ol><h3 class="lab-h3">Exit</h3><ol class="lab-ol">${P.rules.exit.map(x=>`<li>${esc(x)}</li>`).join('')}</ol><p class="tag" style="white-space:normal"><b>Avoid:</b> ${esc(P.rules.avoid)}</p></section>
    <section class="card"><h2>Why these yardsticks</h2><p class="hint">${esc(P.evidence.title)}</p>${evid(P.evidence)}</section></div></details>`]}
function fillSnap(){const slot=document.getElementById('pbslot'),slot2=document.getElementById('pbslot2');if(!slot)return;
  const [top,rest]=pbSnapshot();slot.innerHTML=top;if(slot2)slot2.innerHTML=rest;
  [slot,slot2].forEach(el=>el&&el.querySelectorAll('.vlink').forEach(x=>x.onclick=e=>{e.preventDefault();openDrawer(x.dataset.id)}));
  const P=PB(),k=document.getElementById('pbkpi'),ks=document.getElementById('pbkpis');
  if(P&&k){const d=dueOf(P),ex=d.filter(x=>x.r.side==='exit').length;k.textContent=d.length;if(ks)ks.innerHTML=`${ex} sell or trim · ${d.length-ex} buy <span class="tag">levels set ${fmtD(P.asof)}</span>`}}

/* item panel: levels for indices, reading for stocks */
const _pbOpen=openDrawer;
openDrawer=function(id){_pbOpen(id);const P=PB();if(!P)return;
  const add=(t,html)=>{const p=dr.querySelector(`.dpane[data-t="${t}"]`);if(p&&html)p.insertAdjacentHTML('beforeend',html)};
  const r=P.rows.find(x=>x.id===id);
  if(r)add('sum',dsec('Sector playbook',`<div style="margin-bottom:6px"><b>${esc(SIDE[r.side])}</b> · ${esc(r.call)}</div><div>${rail(r,300)}</div>${levelsTxt(r)}<div style="margin-top:6px">${pills(r.status)}</div><div class="tag dnote" style="white-space:normal">${esc(r.why)}${r.break?' Exit early if: '+esc(r.break)+'.':''} Levels set ${fmtD(P.asof)} on ${esc(r.yardstick)}. <a href="#snapshot">Playbook</a></div>`));
  const s=P.stocks.find(x=>x.id===id);
  if(s)add('sum',dsec('Sector playbook',`<div class="tag" style="white-space:normal">${esc(s.reading)}${s.confirm?` Needs price above its 150-day EMA: ${s.trend_gap==null?'no reading':sp(s.trend_gap)+(s.trend_gap>0?' (yes)':' (not yet)')}.`:''} <a href="#snapshot">Playbook</a></div>`));
};

/* router: #playbook now lands on the Snapshot, which carries the playbook */
const _pbRoute=route;
route=function(){const h=(location.hash||'').slice(1),[a,b]=h.split('/');
  if(a==='playbook'){history.replaceState(null,'','#snapshot');return route()}
  _pbRoute();if((a===''||a==='snapshot')&&!b)fillSnap()};
loadLab().then(()=>{const h=(location.hash||'').slice(1);if(h===''||h==='snapshot')fillSnap()});
route();
})();
