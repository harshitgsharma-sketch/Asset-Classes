/* js/9-router.js: Router and start-up. Loaded last: it runs the first render.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 1042-1087). */
/* ---------- router ---------- */
const LEGACY={portfolio:'snapshot',playbook:'india',month:'snapshot',signals:'snapshot',map:'snapshot',classes:'snapshot',trends:'snapshot/trends',alerts:'snapshot'};
const TOOLVIEW={trends:[viewTrends,bindTrends]};
let CUR={tab:'snapshot',tool:''};
function rerender(){route()}
function route(){
  let h=(location.hash||'#snapshot').slice(1);
  if(LEGACY[h.split('/')[0]]&&!TABS[h.split('/')[0]]){history.replaceState(null,'','#'+LEGACY[h.split('/')[0]]);h=LEGACY[h.split('/')[0]]}
  const [a,b]=h.split('/');const m=document.getElementById('view');hideTT();
  document.querySelectorAll('#nav a').forEach(x=>x.classList.toggle('on',x.getAttribute('href')==='#'+(TABS[a]||a==='portfolio'||a==='economy'?a:'')));
  OV_DRAW=[];
  if(a==='portfolio'){items=ALL_ITEMS;CUR={tab:a,tool:''};
    m.innerHTML=`<div class="tabhead"><div><h1 class="tabt">My portfolio</h1><p class="tabs">What you hold, scored on the same 1–100 scale. Every reading counts here, whatever the Hold/Trim/Exit switch says.</p></div></div>`+viewPortfolio();
    m.querySelectorAll('.vlink').forEach(x=>x.onclick=e=>{e.preventDefault();openDrawer(x.dataset.id)});bindPortfolio(m);
    if(!FUNDS)loadFunds().then(()=>{if(CUR.tab==='portfolio')route()});return}
  if(a==='economy'){items=ALL_ITEMS;CUR={tab:a,tool:''};m.innerHTML=viewEconomy();bindRows(m);return}
  if(a==='knowledge'||a==='notes'||a==='health'){items=ALL_ITEMS;CUR={tab:a,tool:''};
    m.innerHTML=a==='knowledge'?viewKnowledge():a==='notes'?viewNotes():viewHealth();bindRows(m);if(a==='knowledge')drawKnowledge();return}
  const t=TABS[a]?a:'snapshot',tool=TOOLVIEW[b]&&TOOLS.some(x=>x[0]===b)&&toolOK(t,b)?b:'';CUR={tab:t,tool};
  items=ALL_ITEMS.filter(TABS[t].scope);
  const tl=TOOLS.filter(([k])=>!k||toolOK(t,k));   // a bar with only "Overview" in it is left out
  const bar=`<div class="tabhead"><div><h1 class="tabt">${TABS[t].t}</h1><p class="tabs">${TABS[t].sub}</p></div></div>
    ${tl.length>1?`<div class="tbar" aria-label="Views for ${TABS[t].t}">${tl.map(([k,l])=>`<a class="${k===tool?'on':''}" href="#${t}${k?'/'+k:''}" aria-current="${k===tool?'page':'false'}">${l}</a>`).join('')}</div>`:''}
    ${!tool&&t!=='snapshot'?verdictLine(t):''}${!tool?gradeLine(t):''}`;
  let body,after=null;
  if(!tool){body=OVERVIEW[t]();after=()=>{OV_DRAW.forEach(f=>f());if(t==='india')drawSX()}}
  else{body=TOOLVIEW[tool][0]();after=TOOLVIEW[tool][1]}
  let introOff=false;try{introOff=localStorage.getItem('eeb-intro-off')==='1'}catch(e){}
  const intro=t==='snapshot'&&!tool&&!introOff?`<div class="card intro" id="intro" style="margin-bottom:14px"><b>How to read this board</b>
    <p style="margin:6px 0">Every investment gets a score from <b>1 (cheap, on sale)</b> to <b>100 (pricey)</b>, like a price thermometer. The colours are the six bands, from Strong buy to Exit.</p>
    <p style="margin:6px 0">Start with the cheapest and priciest lists below, then open a reading to see which clues moved it. Not investment advice.</p>
    <p style="margin:6px 0 0"><a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/docs/story/README.md" target="_blank" rel="noopener">The story in 9 short chapters</a> · <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/docs/glossary.md" target="_blank" rel="noopener">Glossary</a> · <button type="button" id="introok">Got it, hide this</button></p></div>`:'';
  m.innerHTML=bar+intro+`<div class="tabbody">${body}</div>`;bindRows(m);bindSort(m);
  const ok=m.querySelector('#introok');if(ok)ok.onclick=()=>{try{localStorage.setItem('eeb-intro-off','1')}catch(e){}const c=m.querySelector('#intro');if(c)c.remove()};
  m.querySelectorAll('.vlink').forEach(x=>x.onclick=e=>{e.preventDefault();openDrawer(x.dataset.id)});
  m.querySelectorAll('.at[href]').forEach(x=>x.onclick=null);
  if(after)after();
  m.querySelectorAll('.heatseg button').forEach(x=>{x.onclick=()=>{indState.heat=x.dataset.v;rerender()}});
  m.querySelectorAll('#btseg button').forEach(x=>{x.onclick=()=>{btH=x.dataset.v;rerender()}});
  m.querySelectorAll('.gtsw button').forEach(x=>{x.onclick=()=>{GT[x.parentElement.dataset.key]=x.dataset.v;rerender()}});
  if(t==='india'&&!tool)m.querySelectorAll('.vsw button').forEach(x=>x.onclick=()=>{indState.view=x.dataset.v;try{localStorage.setItem('eeb-india-view',x.dataset.v)}catch(e){}rerender()});
}
addEventListener('hashchange',()=>{route();window.scrollTo(0,0)});
let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>{if(!CUR.tool&&TABS[CUR.tab]){OV_DRAW.forEach(f=>f());if(CUR.tab==='india')drawSX()}else if(CUR.tool==='trends')drawTrends()},150)});
freshLine();route();fetchLive();
