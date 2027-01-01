/* js/8-portfolio.js: My portfolio, staged entry plans, funds, export and import (this browser only).
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 943-1041). */
/* ---------- MY PORTFOLIO: held readings with weights, kept in this browser only ---------- */
let WEIGHTS={};try{WEIGHTS=JSON.parse(localStorage.getItem('eeb-weights')||'{}')||{}}catch(e){}
function saveWeights(){try{localStorage.setItem('eeb-weights',JSON.stringify(WEIGHTS))}catch(e){}}
const fundHeld=id=>{const [,iid,...nm]=id.split('|'),i=byId[iid];return i&&i.score!=null?{...i,id,via:i,name:nm.join('|'),fund:true}:null};
const heldItems=()=>[...HELD].map(id=>id.startsWith('F|')?fundHeld(id):byId[id]).filter(i=>i&&i.score!=null);
const realId=i=>i.via?i.via.id:i.id;
/* ---------- staged entry plans (this browser only) ---------- */
let PLANS=[];try{PLANS=JSON.parse(localStorage.getItem('eeb-plans')||'[]')||[]}catch(e){}
function savePlans(){try{localStorage.setItem('eeb-plans',JSON.stringify(PLANS))}catch(e){}}
const addMonths=(d,n)=>{const x=new Date(d+'T00:00:00');x.setMonth(x.getMonth()+n);return x.toISOString().slice(0,10)};
const todayISO=()=>new Date().toISOString().slice(0,10);
function planTranches(p){return Array.from({length:p.n},(_,k)=>({k,due:addMonths(p.start,k*p.every),amt:p.amount/p.n,done:!!(p.done||[])[k]}))}
function plansDue(){return PLANS.flatMap(p=>planTranches(p).filter(t=>!t.done&&t.due<=todayISO()).map(t=>({p,t})))}
function planButton(i){if(i.score==null)return '';const has=PLANS.filter(p=>p.item===i.id);
  return dsec('Staged entry',`${has.length?`<div class="tag" style="white-space:normal;margin-bottom:6px">${has.length} plan${has.length>1?'s':''} running for this reading.</div>`:''}
    <details class="planf"><summary class="btn">Plan a staged entry</summary><div class="pform">
      <label>Total amount, ₹<input type="number" min="0" step="1000" class="pf-amt" inputmode="numeric" placeholder="e.g. 300000"></label>
      <label>Tranches<input type="number" min="2" max="12" value="3" class="pf-n" inputmode="numeric"></label>
      <label>Every (months)<input type="number" min="1" max="12" value="2" class="pf-ev" inputmode="numeric"></label>
      <label>First tranche<input type="date" class="pf-st" value="${todayISO()}"></label>
      <button class="btn on pf-go" data-id="${i.id}">Save plan</button></div>
      <div class="tag" style="white-space:normal">Saved in this browser only. The board shows each tranche when it falls due, and warns if the score has left the blue bands.</div></details>`)}
function bindPlanForm(root){root.querySelectorAll('.pf-go').forEach(b=>b.onclick=()=>{const f=b.closest('.pform'),g=c=>f.querySelector(c).value;
  const amount=parseFloat(g('.pf-amt')),n=parseInt(g('.pf-n')),every=parseInt(g('.pf-ev')),start=g('.pf-st')||todayISO();
  if(!(amount>0)||!(n>=2)||!(every>=1)){f.querySelector('.pf-amt').focus();return}
  const i=byId[b.dataset.id];PLANS.push({id:Date.now().toString(36),item:i.id,name:i.name,amount,n,every,start,score0:i.score,done:[]});savePlans();
  if(!HELD.has(i.id)){HELD.add(i.id);saveHeld()}openDrawer(i.id);route()})}
function plansCard(){if(!PLANS.length)return '';const today=todayISO();
  return `<section class="card" style="margin-bottom:14px"><h2>Staged entries</h2><p class="hint">Tick a tranche once you have bought it. A tranche whose reading has left the blue bands (score 50 or more) is flagged: the plan assumed it was cheap.</p>
    ${PLANS.map(p=>{const i=byId[p.item],tr=planTranches(p),left=tr.filter(t=>!t.done).length,warn=i&&i.score>=INVEST_MAX;
      return `<div class="plan"><div class="pmh"><b><a href="#" class="vlink" data-id="${esc(p.item)}">${esc(shortName(p.name))}</a></b><span class="tag">₹${Math.round(p.amount).toLocaleString('en-IN')} in ${p.n} tranches, every ${p.every} month${p.every>1?'s':''} · score at start ${p.score0}${i?`, now <b>${i.score}</b> ${bandOf(i.score)[0]}`:''}</span><button class="btn pl-del" data-p="${p.id}">Delete</button></div>
        ${warn?`<div class="note warn" style="white-space:normal">Score is now ${i.score} (${bandOf(i.score)[0]}): consider pausing the remaining ${left} tranche${left>1?'s':''}.</div>`:''}
        <div class="tranches">${tr.map(t=>`<label class="tr ${t.done?'done':t.due<=today?'due':''}"><input type="checkbox" class="pl-t" data-p="${p.id}" data-k="${t.k}" ${t.done?'checked':''}> <b>${new Date(t.due+'T00:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'2-digit'})}</b> ₹${Math.round(t.amt).toLocaleString('en-IN')}${!t.done&&t.due<=today?' <span class="stat due">due</span>':''}</label>`).join('')}</div></div>`}).join('')}</section>`}
function bindPlans(m){m.querySelectorAll('.pl-t').forEach(x=>x.onchange=()=>{const p=PLANS.find(q=>q.id===x.dataset.p);if(!p)return;p.done=p.done||[];p.done[+x.dataset.k]=x.checked;savePlans();route()});
  m.querySelectorAll('.pl-del').forEach(x=>x.onclick=()=>{if(!confirm('Delete this staged-entry plan?'))return;PLANS=PLANS.filter(q=>q.id!==x.dataset.p);savePlans();route()})}
/* ---------- funds (data/funds.json, from AMFI): loaded when My portfolio opens ---------- */
let FUNDS=null;
function loadFunds(){if(FUNDS)return Promise.resolve(FUNDS);return fetch('data/funds.json',{cache:'no-cache'}).then(r=>r.ok?r.json():[]).catch(()=>[]).then(f=>(FUNDS=f))}
/* ---------- export / import of everything kept in this browser ---------- */
function exportPortfolio(){const blob=new Blob([JSON.stringify({app:'entry-exit-board',version:1,exported:new Date().toISOString(),held:[...HELD],weights:WEIGHTS,plans:PLANS},null,1)],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=`my-portfolio-${todayISO()}.json`;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}
function importPortfolio(file){const r=new FileReader();r.onload=()=>{try{const d=JSON.parse(r.result);if(d.app!=='entry-exit-board'||!Array.isArray(d.held))throw new Error('not a portfolio file from this board');
    if(!confirm(`Replace what this browser holds with ${d.held.length} holdings and ${(d.plans||[]).length} plans from the file?`))return;
    HELD=new Set(d.held);WEIGHTS=d.weights||{};PLANS=d.plans||[];saveHeld();saveWeights();savePlans();route()}catch(e){alert('Could not import: '+e.message)}};r.readAsText(file)}
function heldAlert(){const r=heldItems().filter(i=>i.score>65).sort((a,b)=>b.score-a.score),due=plansDue();if(!r.length&&!due.length)return '';
  return `<div class="note warn" style="margin:0 0 14px;white-space:normal">${r.length?`<b>You hold ${r.length} reading${r.length>1?'s':''} in Trim or Exit:</b> ${r.map(i=>`<a href="#" class="vlink" data-id="${realId(i)}">${esc(shortName(i.name))} ${i.score.toFixed(0)}</a>`).join(', ')}. `:''}${due.length?`<b>${due.length} staged-entry tranche${due.length>1?'s':''} due:</b> ${due.slice(0,4).map(({p,t})=>`${esc(shortName(p.name))} ₹${Math.round(t.amt).toLocaleString('en-IN')}`).join(', ')}. `:''}<a href="#portfolio">Open My portfolio</a></div>`}
function viewPortfolio(){
  const h=heldItems(),w=i=>Math.max(0,+WEIGHTS[i.id]||0),tot=h.reduce((s,i)=>s+w(i),0);
  const opts=DATA.items.filter(i=>i.score!=null&&!HELD.has(i.id)).sort((a,b)=>a.name.localeCompare(b.name)).map(i=>`<option value="${esc(i.name)} · ${esc(MODELS[i.model])}"></option>`).join('')
    +(FUNDS||[]).map(f=>`<option value="${esc(f[0])} · fund (${esc(f[2])})"></option>`).join('');
  const tools=`<span class="pio"><button class="btn" id="pexp">Export</button><label class="btn" style="cursor:pointer">Import<input type="file" id="pimp" accept="application/json,.json" class="sr"></label></span>`;
  const add=`<div class="filters"><input id="padd" list="pall" placeholder="${FUNDS?`Add a holding: a mutual fund or ETF (${FUNDS.length.toLocaleString('en-IN')} listed), an index, gold, a stock…`:'Add a holding: type a name (loading the fund list…)'}" aria-label="Add a holding" style="flex:1 1 320px;padding:7px 10px;border:1px solid var(--line-2);border-radius:6px;background:var(--surface);color:var(--ink)"><datalist id="pall">${opts}</datalist>${tools}</div>`;
  if(!h.length)return `<div class="card"><h2>My portfolio</h2><p class="hint">Mark what you own and how much of your portfolio each holding is. The board then shows your blended score, how your mix compares with the asset-class tilts, and flags any holding that reaches Trim or Exit. Saved in this browser only; nothing is sent anywhere.</p>${add}<div class="empty">No holdings yet. Add one above, or open any reading and press <b>I hold this</b>.</div></div>${plansCard()}`;
  const wavg=tot?h.reduce((s,i)=>s+w(i)*i.score,0)/tot:null;
  const tabs=Object.keys(TABS).filter(t=>t!=='snapshot');
  const mix=tabs.map(t=>{const l=h.filter(i=>tabOf(i)===t),wt=l.reduce((s,i)=>s+w(i),0);return {t,l,wt,sc:wt?l.reduce((s,i)=>s+w(i)*i.score,0)/wt:null}}).filter(x=>x.l.length);
  const tilts=t=>(DATA.assetClasses||[]).filter(a=>(AC_TAB[a.family]||'')===t).map(a=>`${esc(shortName(a.name))}: ${esc(String(a.tilt||'').replace(/\s*\(.*\)$/,''))}`).join(' · ');
  const rich=h.filter(i=>i.score>65),cheap=h.filter(i=>i.score<=35);
  const lane=i=>i.lane?LANES[i.lane][0]:i.score>50?'Hold':'Accumulate';
  return `<div class="kpis"><div class="card kpi"><div class="l">Holdings</div><div class="v">${h.length}</div></div>
    <div class="card kpi"><div class="l">Blended score${tot?'':' (add weights)'}</div><div class="v">${wavg==null?'—':wavg.toFixed(0)}</div>${wavg!=null?chip(wavg):''}</div>
    <div class="card kpi"><div class="l">In Trim or Exit</div><div class="v" style="${rich.length?'color:var(--b6)':''}">${rich.length}</div><div class="tag">${tot?pct(rich.reduce((s,i)=>s+w(i),0)/tot)+' of weight':''}</div></div>
    <div class="card kpi"><div class="l">In Buy or Strong buy</div><div class="v">${cheap.length}</div><div class="tag">${tot?pct(cheap.reduce((s,i)=>s+w(i),0)/tot)+' of weight':''}</div></div></div>
  <section class="card" style="margin-bottom:14px"><h2>Holdings</h2><p class="hint">Weight = your share of the portfolio in %. ${tot?`Weights add up to <b>${+tot.toFixed(1)}%</b>${Math.abs(tot-100)>0.5?' (they do not need to reach 100; shares are taken of the total entered)':''}.`:'Enter weights to get a blended score and mix.'} Saved in this browser only.</p>${add}
    <div class="tscroll"><table class="st"><thead><tr><th>Holding</th><th style="text-align:right">Score</th><th>Band</th><th class="mh">Today</th><th class="mh">Since last run</th><th class="mh">Lane</th><th style="text-align:right">Weight %</th><th></th></tr></thead><tbody>
    ${h.sort((a,b)=>b.score-a.score).map(i=>`<tr><td><a href="#" class="vlink" data-id="${realId(i)}"><b>${esc(shortName(i.name))}</b></a> <span class="tag">${i.fund?`fund · scored as ${esc(shortName(i.via.name))}`:esc(TABS[tabOf(i)].t)}</span></td>${hc(i.score,`<b>${i.score.toFixed(1)}</b>`)}<td class="nw">${chip(i.score)}</td>
      <td class="mh nw">${i.provisional?`<b>${i.provisional.score.toFixed(1)}</b>${i.provisional.band!==i.band?' <span class="stat due">band</span>':''}`:'<span class="tag">—</span>'}</td>
      <td class="mh tag nw">${i.prev?`${i.prev.score} → ${i.score}${i.prev.band!==i.band?' · <b>band changed</b>':''}`:'—'}</td><td class="mh">${esc(lane(i))}</td>
      <td style="text-align:right"><input class="pw" data-id="${esc(i.id)}" type="number" min="0" max="100" step="0.5" inputmode="decimal" value="${WEIGHTS[i.id]??''}" aria-label="Weight of ${esc(i.name)} in %" style="width:72px;padding:4px 6px;border:1px solid var(--line-2);border-radius:6px;background:var(--surface);color:var(--ink);text-align:right"></td>
      <td><button class="btn prm" data-id="${esc(i.id)}" aria-label="Remove ${esc(i.name)}">Remove</button></td></tr>`).join('')}</tbody></table></div>
    <p class="tag" style="white-space:normal;margin-top:6px">A fund is scored as the index its name or SEBI category points to (a flexi-cap fund as the Nifty 500, a mid-cap fund as the Midcap 150, a gilt fund as the 10-yr G-sec). That is an approximation: an active fund can hold quite different stocks. "Today" is the same model at today's prices, where the board has a daily price.</p></section>
  ${plansCard()}
  <section class="card"><h2>Your mix by asset class</h2><p class="hint">Share of the weight you entered, coloured by the weighted score of what you hold there. The line below each bar is what the asset-class model suggests for that area.</p>
    ${mix.map(x=>`<div class="pmix"><div class="pmh"><b>${TABS[x.t].t}</b><span class="tag">${x.l.length} holding${x.l.length>1?'s':''}${x.sc!=null?` · score ${x.sc.toFixed(0)} ${bandOf(x.sc)[0]}`:''}</span><b>${tot?pct(x.wt/tot):'—'}</b></div>
      <div class="ddbar" style="height:10px"><i style="width:${tot?100*x.wt/tot:0}%;background:${bcol(x.sc)}"></i></div><span class="sr">${bandOf(x.sc)[0]}</span>${tilts(x.t)?`<div class="tag" style="white-space:normal;margin-top:3px">${tilts(x.t)}</div>`:''}</div>`).join('')}</section>`}
function bindPortfolio(m){
  m.querySelectorAll('.pw').forEach(x=>x.onchange=()=>{const v=parseFloat(x.value);if(isNaN(v)||v<=0)delete WEIGHTS[x.dataset.id];else WEIGHTS[x.dataset.id]=Math.min(100,v);saveWeights();route()});
  m.querySelectorAll('.prm').forEach(x=>x.onclick=()=>{HELD.delete(x.dataset.id);delete WEIGHTS[x.dataset.id];saveHeld();saveWeights();route()});
  const a=m.querySelector('#padd');if(a)a.onchange=()=>{const v=a.value.trim().toLowerCase();let id=null;
    const i=DATA.items.find(x=>x.score!=null&&`${x.name} · ${MODELS[x.model]}`.toLowerCase()===v);
    if(i)id=i.id;else{const f=(FUNDS||[]).find(f=>`${f[0]} · fund (${f[2]})`.toLowerCase()===v)||(FUNDS||[]).find(f=>f[0].toLowerCase()===v.split(' · ')[0]);
      if(f&&byId[f[3]])id=`F|${f[3]}|${f[0]}`;else{const j=DATA.items.find(x=>x.score!=null&&x.name.toLowerCase()===v.split(' · ')[0]);if(j)id=j.id}}
    if(id){HELD.add(id);saveHeld();route();setTimeout(()=>{const f=[...document.querySelectorAll('.pw')].find(x=>x.dataset.id===id);if(f)f.focus()},0)}};
  const ex=m.querySelector('#pexp');if(ex)ex.onclick=exportPortfolio;
  const im=m.querySelector('#pimp');if(im)im.onchange=()=>{if(im.files[0])importPortfolio(im.files[0])};
  bindPlans(m);
}
function viewHealth(){return `<div class="card"><h2>Data health</h2><p class="hint">Live prices against the prices each model was scored at, and how fresh each model's inputs are.</p></div>${healthHTML()}`}

/* ---------- per-item tools in the side panel ---------- */
const _openDrawer=openDrawer;
openDrawer=function(id){_openDrawer(id);const i=byId[id];if(!i)return;const t=tabOf(i);
  const tools=[];
  if(i.history&&i.history.length>1)tools.unshift([`#snapshot/trends`,'Trend',()=>{SERIES_ALL.forEach(([k])=>trendState.on[k]=k===i.id?1:0)}]);
  if(!tools.length)return;
  const bar=document.createElement('div');bar.className='dtools';bar.innerHTML=`<span class="tag">Open in ${TABS[t].t}:</span>`+tools.map((x,k)=>`<a class="btn" href="${x[0]}" data-k="${k}">${x[1]}</a>`).join('');
  bar.querySelectorAll('a').forEach(a=>a.onclick=()=>{const f=tools[+a.dataset.k][2];if(f)f();closeDrawer()});
  const h=dr.querySelector('.dtabs')||dr.querySelector('#drh');h.insertAdjacentElement('beforebegin',bar)};
