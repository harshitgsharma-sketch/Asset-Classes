/* js/4-tabs.js: Tab definitions, shared visual pieces and tab overviews.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 358-431). */
/* =====================================================================
   ASSET-CLASS TABS: seven self-contained tabs, each with its own tools
   ===================================================================== */
const TABS={
  snapshot:{t:'Snapshot',sub:'Indian equities at a glance: the Nifty 50, market mood, the cheapest and richest indices, and what moved.',scope:()=>true,
    notes:['market-legends-council-2026-11-23','market-legends','sector-investing-playbook','sector-rotation-research-evidence','board-backlog']},
  india:{t:'Indian equities',sub:'Three cuts: by market cap (Nifty 50, large, mid and small caps), by sector, and by individual stock (Nifty 50 and your watchlist).',scope:i=>i.id==='NIFTY50'||['sectors','factors','stocks'].includes(i.model),
    notes:['market-legends-council-2026-11-23','watchlist-analysis-2026-11','sector-investing-playbook','india-sector-facts-2016-2026','sector-froth-signals','valuing-cyclical-sectors','sector-rotation-7-indian-bull-runs','flat-markets-are-not-dead-markets','identifying-winning-sectors']},
  global:{t:'International',sub:'The US first, then 20 more markets, all scored for an INR investor over five years.',scope:i=>i.model==='global',
    notes:['sector-rotation-research-evidence','sector-rotation-economic-cycle-schwab']},
  commod:{t:'Commodities',sub:'Gold, silver, Brent crude, copper, aluminium, zinc, iron ore and natural gas.',scope:i=>i.id==='GOLD'||i.model==='commodities',
    notes:['valuing-cyclical-sectors','board-backlog']},
  crypto:{t:'Crypto',sub:'Bitcoin and the four largest coins after it, with the 5% portfolio cap and staging rule.',scope:i=>i.model==='crypto',notes:['board-backlog']},
  fixed:{t:'Fixed income',sub:'Bonds, deposits and cash-like carry, with yields next to scores.',scope:i=>['bonds','carry'].includes(i.model),notes:[]},
  realestate:{t:'Real estate',sub:'Listed REITs and InvITs, and housing by city.',scope:i=>['reits','property'].includes(i.model),notes:[]},
};
/* Tools shown on each tab. The other views (finder, map, alerts, changes, notes) still exist in TOOLVIEW; add them back here to show them. */
const TOOLS=[['','Overview'],['trends','Trends']];
const tabOf=i=>Object.keys(TABS).find(k=>k!=='snapshot'&&TABS[k].scope(i))||'snapshot';
const inTab=t=>ALL_ITEMS.filter(i=>!i.wide&&TABS[t].scope(i));   // headline readings only
const toolOK=(t,k)=>k!=='trends'||t==='snapshot';   // one Trends view, on the Snapshot tab
/* Grid / Table switch for cards that would otherwise show the same readings twice */
const GT={};
const gtSwitch=key=>`<span class="seg gtsw" data-key="${key}" aria-label="Show as">${[['grid','Grid'],['table','Table']].map(([v,l])=>`<button data-v="${v}" class="${(GT[key]||'grid')===v?'on':''}" aria-pressed="${(GT[key]||'grid')===v}">${l}</button>`).join('')}</span>`;

/* ---------- shared visual pieces ---------- */
const tint=(v,p=34)=>v==null?'transparent':`color-mix(in srgb, ${bcol(v)} ${p}%, var(--surface))`;
const fmtPct=(x,d=0)=>x==null?'—':(x>0?'+':'')+(x*100).toFixed(d)+'%';
const ddNow=i=>i&&i.drawdown?i.drawdown.now:null;
const ddTxt=i=>{const d=ddNow(i);return d==null?'—':d>-0.005?'at high':Math.round(d*100)+'%'};
function gauge(s,W=220,lab=false,top=GTOP()){const x=v=>2+(Math.min(v,top)-1)/(top-1)*(W-4);   // top<100 draws only the bands below it (Snapshot: blue bands)
  return `<svg class="gauge" width="${W}" height="${lab?28:16}" viewBox="0 0 ${W} ${lab?28:16}" style="max-width:100%;height:auto" aria-hidden="true">${BANDS.filter(b=>b[1]<top).map(b=>`<rect x="${x(Math.max(1,b[1]))}" y="6" width="${Math.max(1,x(b[2])-x(Math.max(1,b[1]))-1.5)}" height="6" rx="2" fill="var(${b[3]})"/>`).join('')}${s!=null?`<path d="M${x(s)-5},0 L${x(s)+5},0 L${x(s)},6 Z" fill="var(--ink)"/><rect x="${x(s)-1}" y="5" width="2" height="8" fill="var(--ink)"/>`:''}${lab?`<text x="2" y="26">1 cheap</text><text x="${W-2}" y="26" text-anchor="end">${top===100?'100 rich':top+' (top of Accumulate)'}</text>`:''}</svg>`}
function bandMix(list,h=10){const c=BANDS.map(b=>list.filter(i=>bandOf(i.score)===b).length);
  return `<div class="mix" style="height:${h}px" role="img" aria-label="${c.map((n,k)=>BANDS[k][0]+' '+n).join(', ')}">${c.map((n,k)=>n?`<i style="flex:${n};background:var(${BANDS[k][3]})" title="${BANDS[k][0]}: ${n}"></i>`:'').join('')}</div>`}
function hc(v,txt){return `<td class="hc" style="background:${tint(v,40)}">${txt??(v==null?'—':Math.round(v))}</td>`}
function flagIcon(i){const f=[];if(i.flags&&/guard/.test(i.flags))f.push('⚑');else if(i.flags)f.push('<span title="model note" style="color:var(--ink-3)">ⓘ</span>');if(i.parabolic&&i.parabolic.status!=='Normal')f.push('<span class="pill">'+i.parabolic.status+'</span>');return f.join(' ')}
function heatTile(i,sub,v,tip){const val=v===undefined?i.score:v;return `<div class="ht" data-id="${i.id}" role="button" tabindex="0" style="background:${tint(val,46)};border-color:${bcol(val)}" aria-label="${esc(i.name)} ${i.score}${tip?', '+esc(tip):''}"${tip?` title="${esc(i.name)} · ${esc(tip)}"`:''}><div class="htn">${esc(i.name.replace(/^Nifty (India )?/,'').replace(/ Ltd\.?$/,''))}</div><div class="hts"><b>${i.score.toFixed(0)}</b><span>${sub||''}</span></div></div>`}
function areaTile(t,i,label,extra,only){const list=only?inTab(t).filter(only):inTab(t);return `<a class="at" href="#${t}" style="border-top-color:${bcol(i?i.score:null)}"><div class="atl">${TABS[t].t}</div><div class="atv">${i?i.score.toFixed(0):'—'}<span>${i?chip(i.score):''}</span></div><div class="ats">${esc(label)}</div>${gauge(i?i.score:null,180)}${bandMix(list,6)}<div class="ats">${list.length} reading${list.length>1?'s':''}${extra?' · '+extra:''}</div></a>`}
/* sortable table */
const TSORT={};
function sortTable(key,cols,rows,def){const st=TSORT[key]||(TSORT[key]=def||{k:cols[1].k,dir:1});const col=cols.find(c=>c.k===st.k)||cols[0];
  const val=i=>{const v=col.get(i);return v==null||v===''?(st.dir>0?Infinity:-Infinity):v};
  const r=[...rows].sort((a,b)=>{const x=val(a),y=val(b);return (typeof x==='string'?x.localeCompare(y):x-y)*st.dir});
  const keep=new Set((def&&def.keep)||cols.slice(0,3).map(c=>c.k)),mh=c=>keep.has(c.k)?'':' class="mh"';
  const cellOf=(c,i)=>{const h=c.cell?c.cell(i):`<td${c.num?' style="text-align:right"':''}>${c.fmt?c.fmt(i):esc(c.get(i)??'—')}</td>`;return keep.has(c.k)?h:h.startsWith('<td class="')?h.replace('<td class="','<td class="mh '):h.replace('<td','<td class="mh"')};
  return `<div class="tscroll"><table class="st" data-key="${key}"><thead><tr>${cols.map(c=>`<th scope="col"${mh(c)}${c.num?' style="text-align:right"':''}><button class="btn" data-k="${c.k}" aria-sort="${st.k===c.k?(st.dir>0?'ascending':'descending'):'none'}">${c.l}${st.k===c.k?(st.dir>0?' ▲':' ▼'):''}</button></th>`).join('')}</tr></thead><tbody>${r.map(i=>`<tr class="row" data-id="${i.id}" tabindex="0" style="display:table-row">${cols.map(c=>cellOf(c,i)).join('')}</tr>`).join('')}</tbody></table></div>`}
function bindSort(root){root.querySelectorAll('table.st').forEach(t=>t.querySelectorAll('th .btn').forEach(b=>b.onclick=e=>{e.stopPropagation();const st=TSORT[t.dataset.key];st.dir=st.k===b.dataset.k?-st.dir:1;st.k=b.dataset.k;rerender()}))}
const C={name:{k:'name',l:'Name',get:i=>i.name,fmt:i=>`<b>${esc(i.name)}</b>`},
  score:{k:'score',l:'Score',num:1,get:i=>i.score,cell:i=>`<td class="hc sc" title="${bandOf(i.score)[0]}"><span class="sw" aria-hidden="true" style="background:${bcol(i.score)}"></span><b>${i.score.toFixed(1)}</b><span class="sr"> ${bandOf(i.score)[0]}</span></td>`},
  band:{k:'band',l:'Band',get:i=>i.score,fmt:i=>chip(i.score)},
  b:(k,l)=>({k:'b_'+k,l:l||k,num:1,get:i=>(i.buckets||{})[k],cell:i=>hc((i.buckets||{})[k])}),
  m:(k,l,num)=>({k:'m_'+k,l:l||k,num,get:i=>{const v=(i.meta||{})[k];return v===''?null:v}}),
  dd:{k:'dd',l:'From high',num:1,get:i=>ddNow(i),fmt:i=>ddTxt(i)},
  flags:{k:'flags',l:'Notes',get:i=>i.flags?1:0,fmt:i=>flagIcon(i)}};

/* ---------- tab overviews ---------- */
let OV_DRAW=[];   // charts drawn after the HTML is in place (and again on resize)
/* Snapshot opens with a heat map of the asset-class model: one tile per asset class, linking to its tab. */
const AC_TAB={'Indian equity':'india','Foreign equity':'global','Indian bonds':'fixed','Foreign bonds':'fixed','Cash':'fixed','Precious metals':'commod','Real estate':'realestate','Crypto':'crypto'};
function acTile(a){const t=AC_TAB[a.family]||'snapshot',tilt=String(a.tilt||'').replace(/\s*\(.*\)$/,'');
  return `<a class="ht" href="#${t}" style="background:${tint(a.score,46)};border-color:${bcol(a.score)};text-decoration:none;color:var(--ink)" aria-label="${esc(a.name)}, score ${a.score}, ${bandOf(a.score)[0]}" title="${esc(a.name)}${a.drivers?' · '+esc(a.drivers):''}">
    <div class="htn">${esc(String(a.name).replace(/\s*\(.*\)$/,''))}</div><div class="hts"><b>${Math.round(a.score)}</b><span>${bandOf(a.score)[0]}</span></div>
    <div class="tag" style="white-space:normal">${esc(tilt)}${a.yield_?` · yield ${a.yield_}%`:''}${a.own!=null?` · full model ${Math.round(a.own)}`:''}</div></a>`}
/* asset class -> the dedicated model's reading, for its worst fall and a click-through */
const AC_ITEM={SHORT_DEBT:'FI_SHORT_1Y',GSEC_LONG:'FI_GSEC_10Y',SILVER:'CMD_SILVER',CREDIT_AA:'FI_CREDIT_AA_3Y',CORP_AAA:'FI_CORP_AAA_5Y',MIDCAP:'SEC_MIDCAP150',NIFTY50:'NIFTY50',GOLD:'GOLD',GLOBAL_EQ:'GLB_ACWI',SMALLCAP:'SEC_SMALLCAP250',US_EQ:'GLB_SP500'};
/* One table to compare asset classes on the same terms: score, yield, the full model's view, how far it has fallen before, and how to buy it. */
function acTable(ac){
  const worst=a=>{const i=byId[AC_ITEM[a.id]];return i&&i.drawdown&&i.drawdown.worst!=null?i.drawdown:null};
  return `<div class="tscroll"><table class="st"><thead><tr><th scope="col">Asset class</th><th scope="col" style="text-align:right">Score</th><th scope="col">Read</th><th scope="col" style="text-align:right">Yield</th><th scope="col" style="text-align:right">Full model</th><th scope="col" style="text-align:right">Worst fall, 10 yrs</th><th scope="col">Model tilt</th><th scope="col">How to buy</th></tr></thead><tbody>
    ${ac.map(a=>{const t=AC_TAB[a.family]||'snapshot',w=worst(a);return `<tr><td><a href="#${t}"><b>${esc(String(a.name).replace(/\s*\(.*\)$/,''))}</b></a></td>${hc(a.score,`<b>${a.score.toFixed(1)}</b>`)}<td>${esc(a.read||'')}</td>
      <td style="text-align:right">${a.yield_?a.yield_+'%':'—'}</td><td style="text-align:right">${(()=>{const i=byId[AC_ITEM[a.id]],v=a.own!=null?a.own:i?i.score:null;return v==null?'—':i?`<a href="#" class="vlink" data-id="${esc(i.id)}">${Math.round(v)}</a>`:Math.round(v)})()}</td>
      <td style="text-align:right" title="${w?'Deepest fall from a high since '+esc(w.window_from||'')+', reached '+esc(w.worst_date||''):'No daily price history (bonds and cash are priced off yields)'}">${w?pct(w.worst):'—'}</td>
      <td>${esc(a.tilt||'')}</td><td style="color:var(--ink-2)">${esc(a.access||'')}</td></tr>`}).join('')}</tbody></table></div>
    <p class="tag" style="margin-top:6px;white-space:normal">Yield: the income the asset-class model credits (earnings yield for equities, rent for housing, none for metals). Full model: the dedicated model's score with timing and macro. Worst fall: the deepest drop from a high in the dedicated model's daily prices over the last ten years.</p>`}
