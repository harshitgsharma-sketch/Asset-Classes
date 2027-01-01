/* js/2-trends-notes.js: Trends view, design notes and the knowledge library.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 149-252). */
/* ---------- TRENDS ---------- */
const SERIES_ALL=[['GOLD','--s1'],['NIFTY50','--s2'],['CMD_SILVER','--s3'],['CMD_BRENT','--s4'],['BTC','--s5']];
let SERIES=SERIES_ALL;
let trendState={on:{GOLD:1,NIFTY50:1,CMD_SILVER:1,CMD_BRENT:0,BTC:0},range:36};
function viewTrends(){
  SERIES=SERIES_ALL.filter(([id])=>items.includes(byId[id]));
  if(!SERIES.length)return `<div class="card"><div class="empty">Nothing in this tab has monthly history yet. History builds after each monthly run.</div></div>`;
  if(SERIES.length<SERIES_ALL.length&&!SERIES.some(([id])=>trendState.on[id]))SERIES.forEach(([id])=>trendState.on[id]=1);
  return `<div class="card" style="margin-bottom:14px"><h2>Oscillator history with entry/exit zones</h2>
  <p class="hint">Only gold, the Nifty 50, silver, Brent and Bitcoin have monthly history, and everything before Nov-2026 is reconstructed (about ±3 points), not live. Toggle series; hover for values.</p>
  <div class="filters"><span id="stog">${SERIES.map(([id,c])=>`<button type="button" class="toggle ${trendState.on[id]?'':'off'}" data-sid="${id}" aria-pressed="${!!trendState.on[id]}" style="margin-right:6px"><span class="sw" aria-hidden="true" style="background:var(${c})"></span>${esc(byId[id].name)}</button>`).join('')}</span>
  <span class="seg" id="rseg"><button data-v="12">1 yr</button><button data-v="36">3 yr</button><button data-v="61">5 yr</button></span></div>
  <div id="tsvg"></div></div>`;
}
function drawTrends(){
  const el=document.getElementById('tsvg');if(!el)return;
  const W=el.clientWidth,H=300,L=34,R=90,T=10,B=26;
  const months=byId.GOLD.history.map(h=>h[0]).slice(-trendState.range);
  const x=k=>L+k*(W-L-R)/(months.length-1),y=v=>T+(100-v)/100*(H-T-B);
  let s=`<svg width="${W}" height="${H}" role="img" aria-label="Oscillator history">`;
  VBANDS().forEach((b,k)=>s+=`<rect x="${L}" y="${y(b[2])}" width="${W-L-R}" height="${y(b[1])-y(b[2])}" fill="var(${b[3]})" opacity="${k===3?.14:k===0||k===5?.06:.09}"/>`);
  [20,35,50,65,80].forEach(v=>s+=`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line-2)"/><text x="${L-6}" y="${y(v)+4}" text-anchor="end">${v}</text>`);
  months.forEach((m,k)=>{if(m.endsWith('-01')||k===months.length-1)s+=`<text x="${x(k)}" y="${H-8}" text-anchor="middle">${k===months.length-1?'Nov-26':m.slice(0,4)}</text>`});
  const nk=months.indexOf('2026-11');if(nk>0)s+=`<line x1="${x(nk-1)}" x2="${x(nk-1)}" y1="${T}" y2="${H-B}" stroke="var(--ink-3)" stroke-dasharray="3 3"/><text x="${x(nk-1)-4}" y="${T+10}" text-anchor="end">reconstructed ← | → live</text>`;
  const labels=[];
  SERIES.forEach(([id,c])=>{if(!trendState.on[id])return;const map=Object.fromEntries(byId[id].history);
    let d='',started=false;months.forEach((m,k)=>{const v=map[m];if(v==null){started=false;return}d+=(started?'L':'M')+x(k).toFixed(1)+','+y(v).toFixed(1);started=true});
    s+=`<path d="${d}" fill="none" stroke="var(${c})" stroke-width="2"/>`;const lv=map['2026-11'];
    s+=`<circle cx="${x(months.length-1)}" cy="${y(lv)}" r="4" fill="var(${c})" stroke="var(--surface)" stroke-width="2"/>`;labels.push([y(lv),`${byId[id].name} ${lv}`])});
  labels.sort((a,b)=>a[0]-b[0]);for(let k=1;k<labels.length;k++)if(labels[k][0]-labels[k-1][0]<13)labels[k][0]=labels[k-1][0]+13;
  labels.forEach(l=>s+=`<text x="${W-R+8}" y="${l[0]+4}" style="fill:var(--ink)">${esc(l[1])}</text>`);
  s+=`<line id="xh" x1="0" x2="0" y1="${T}" y2="${H-B}" stroke="var(--ink-2)" style="display:none"/><rect id="ov" x="${L}" y="${T}" width="${W-L-R}" height="${H-T-B}" fill="transparent"/></svg>`;
  el.innerHTML=s;
  const ov=el.querySelector('#ov'),xh=el.querySelector('#xh');
  ov.onmousemove=e=>{const r=ov.getBoundingClientRect();const k=Math.round((e.clientX-r.left)/(r.width)*(months.length-1));const m=months[Math.max(0,Math.min(months.length-1,k))];xh.setAttribute('x1',x(months.indexOf(m)));xh.setAttribute('x2',x(months.indexOf(m)));xh.style.display='';
    showTT(e,`<b>${m}</b>`+SERIES.filter(([id])=>trendState.on[id]).map(([id])=>{const v=Object.fromEntries(byId[id].history)[m];return `<br>${esc(byId[id].name)}: ${v??'n/a'}${v!=null?' · '+bandOf(v)[0]:''}`}).join(''))};
  ov.onmouseleave=()=>{xh.style.display='none';hideTT()};
}
function bindTrends(){
  document.querySelectorAll('#stog .toggle').forEach(t=>t.onclick=()=>{trendState.on[t.dataset.sid]^=1;const on=!!trendState.on[t.dataset.sid];t.classList.toggle('off',!on);t.setAttribute('aria-pressed',on);drawTrends()});
  document.querySelectorAll('#rseg button').forEach(b=>{b.classList.toggle('on',+b.dataset.v===trendState.range);b.onclick=()=>{trendState.range=+b.dataset.v;bindTrends()}});
  drawTrends();
}


/* ---------- NOTES ---------- */
function viewNotes(){
  const thin=[['Gold, Nifty 50','61 months (pre-Nov reconstructed)','72–88%','No'],['Silver, Brent','61 / 49 months (reconstructed)','57–72%','No'],['Bitcoin','61 months (reconstructed)','64%','No'],['Copper','1 month','–','No'],['Nifty sectors (20)','1 month','7 of 17 core indicators','No'],['Factors (10)','1 month','12/12; PE percentile estimated','No'],['Nifty 500 stocks','1 month','9/10 per stock; Nifty 50 from screener.in, the rest from Yahoo Finance (3-yr EPS window); own-median PE not sourced','No'],['Global markets (24)','1 month','27–85%; 13 markets rest on one valuation input','No'],['Bonds (7) and carry (2)','1 month','Full; carry vol estimated','No'],['REITs & InvITs (12)','1 month','3–7 of 7; SM-REITs have no live price','No'],['Housing by city (9)','1 snapshot','Valuation only, quarterly data','No'],['Asset classes (15)','1 month','Valuation only, judgment anchors','No']];
  return `<div class="card prose">
  <h2 style="margin-top:0">The concept in one line</h2>
  <p>One page that answers, every month: <strong>what should I add to, what should I trim, what changed, and how much should I trust it?</strong> Everything sits on the same 1–100 scale, so a bond, a REIT, a sector and Bitcoin can be compared on one axis.</p>
  <h2>Information hierarchy</h2>
  <ol><li><strong>This month</strong> (the landing view): count of readings by band, band changes since last month, an "add" list and a "trim if you hold it" list, and where models disagree. This is the 2-minute read after each monthly refresh.</li>
  <li><strong>Opportunity map</strong>: every instrument as a dot on the 1–100 scale, one row per model. The pattern you look for is clusters at the edges.</li>
  <li><strong>Asset classes</strong>: the top-down allocation view. Valuation-only rank against each dedicated model's full oscillator, so you see when timing disagrees with value.</li>
  <li><strong>Drill-down</strong> (side panel from anywhere): score, band, the model's own action, bucket bars (valuation / timing / filter and model-specific ones), history, key facts, caveats and a confidence tier.</li>
  <li><strong>Trends</strong> and <strong>Alerts</strong>: history with shaded zones, a band timeline, and rules that fire on band changes, crossings, drift, staging and disagreement.</li></ol>
  <h2>How signals are measured</h2>
  <ul><li><strong>Signal strength (0–100)</strong> = distance from neutral (|score − 50| ÷ 40, capped at 1) × driver agreement (0.4 + 0.6 × share of buckets on the same side of 50) × confidence (High 1, Medium 0.8, Low 0.55). It answers "how loud and how trustworthy is this call", separately from the score itself.</li>
  <li><strong>Action lane</strong>: score ≤35 is "Buy now" unless the model says to stage, timing is above 55 or the macro filter is above 65 ("Buy in stages"). Score >65 is "Trim now" or "Trim into rallies" by the model's own wording, else by timing ≥55. Scores within 3 points of 35 or 65 are "On the cusp".</li>
  <li><strong>Drivers strip</strong>: one square per bucket, coloured by band, so you can see at a glance whether valuation, timing and macro agree.</li>
  <li><strong>Momentum</strong>: 1- and 3-month change, only for the five models with history.</li>
  <li>These weights are a starting proposal, not calibrated; they need a back-test before you lean on them.</li></ul>
  <h2>Design choices</h2>
  <ul><li><strong>One colour scale, everywhere.</strong> Blue = cheap, grey = hold, red = rich. Colour is always paired with the band name or number, never colour alone.</li>
  <li><strong>Confidence is visible, not footnoted.</strong> High (multi-year history), Medium (one month, most inputs live), Low (thin or estimated inputs), shown as three dots beside every reading. Hollow dots on the map are Low. Today ${Math.round(100*items.filter(i=>i.tier!=='A').length/items.length)}% of readings are one month old.</li>
  <li><strong>Action text comes from the models</strong> ("Enter in 3 tranches over ~6 m", "Park new money here"), not from the dashboard. The dashboard ranks and routes; the models decide.</li>
  <li><strong>Built for a ≤5-year INR holder</strong>: global scores are already INR-adjusted, carry and REIT yields are shown post-tax, and Bitcoin carries its 5% cap and VDA tax note.</li></ul>
  <h2>What it needs to become real</h2>
  <ul><li><strong>Your holdings</strong> (even a simple CSV of asset and weight). That turns "consider trimming" into "you hold Pharma at 8%, it's in Trim", and enables position-size and cap alerts. This is the single biggest upgrade.</li>
  <li><strong>A combined readings file</strong> written by the monthly refresh on the 3rd, so the board reads one file instead of eleven logs.</li>
  <li><strong>History accrues on its own</strong>: by Feb-2027 every model has three months, enough for drift alerts; by late 2027 a year, enough to trust band changes.</li></ul>
  <h2>Where the data is thin today</h2>
  <table><tr><th>Model</th><th>History</th><th>Coverage</th><th>Back-tested</th></tr>${thin.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</table>
  <p style="margin-top:10px">Mid-range scores (36–65) are close to neutral in every model; the readings are most useful at the extremes. Not investment advice: anchors are judgment-based.</p></div>`;
}

/* ---------- KNOWLEDGE ---------- */
let KNOW=null,MARKED=null;
function loadMarked(){if(MARKED)return MARKED;MARKED=new Promise((ok,no)=>{const s=document.createElement('script');s.src='https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js';s.onload=()=>ok(window.marked);s.onerror=()=>{MARKED=null;no(new Error('could not load the Markdown renderer'))};document.head.appendChild(s)});return MARKED}
function viewKnowledge(){return `<div class="know"><div class="card klist" id="klist"><h2>Notes</h2><p class="hint">Loading…</p></div><div class="card prose kbody" id="kbody"><p class="hint">Loading…</p></div></div>`}
async function drawKnowledge(){
  const list=document.getElementById('klist'),body=document.getElementById('kbody');
  const slug=decodeURIComponent((location.hash.split('/')[1])||'');
  try{
    if(!KNOW){const r=await fetch('knowledge/index.json',{cache:'no-cache'});if(!r.ok)throw new Error('index '+r.status);KNOW=((await r.json()).notes||[]).sort((a,b)=>(!!b.pinned-!!a.pinned)||(b.added||'').localeCompare(a.added||''))}
    const cur=KNOW.find(n=>n.slug===slug)||KNOW[0];
    list.innerHTML=`<h2>Notes</h2><p class="hint">${KNOW.length} note${KNOW.length===1?'':'s'} · backlog first, then newest</p>${KNOW.map(n=>`<a class="kitem${cur&&n.slug===cur.slug?' on':''}" href="#knowledge/${encodeURIComponent(n.slug)}"${cur&&n.slug===cur.slug?' aria-current="page"':''}><span class="kt">${esc(n.title)}</span><span class="km">${esc(n.source||'')} · ${esc(n.added||'')}</span></a>`).join('')}`;
    if(!cur){body.innerHTML='<p class="hint">No notes yet. Add one to the knowledge/ folder.</p>';return}
    const [md,mk]=await Promise.all([fetch('knowledge/'+cur.file,{cache:'no-cache'}).then(r=>{if(!r.ok)throw new Error('note '+r.status);return r.text()}),loadMarked()]);
    body.innerHTML=mk.parse(md);
    // Relative links resolve against the note's own folder (notes may live in subfolders of knowledge/).
    const GH='https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/',dir='knowledge/'+cur.file.replace(/[^/]*$/,'');
    const res=p=>{const o=[];for(const s of (dir+p).split('/')){if(s==='..')o.pop();else if(s&&s!=='.')o.push(s)}return o.join('/')};
    body.querySelectorAll('a[href]').forEach(a=>{const h=a.getAttribute('href');
      if(/^https?:/.test(h)){a.target='_blank';a.rel='noopener';return}
      if(/^(?:[a-z]+:|#|\/)/i.test(h))return;
      const [p,frag]=h.split('#'),path=res(p),n=/\.md$/.test(path)&&KNOW.find(k=>'knowledge/'+k.file===path);
      if(n){a.href='#knowledge/'+encodeURIComponent(n.slug);return}
      a.href=GH+path+(frag?'#'+frag:'');a.target='_blank';a.rel='noopener'});
    window.scrollTo(0,0);
  }catch(e){body.innerHTML=`<p class="hint">Could not load the knowledge notes (${esc(e.message)}). If you opened the file directly, serve the folder instead.</p>`}
}
