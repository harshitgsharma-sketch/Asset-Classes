/* js/6-views.js: Tab views: verdict line, setups, factors, charts, stocks vs bonds, heat maps, value picks.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 606-818). */
/* one-line read at the top of each tab: lean in (≤35) / lean out (>65), from the scores */
const shortName=n=>String(n).replace(/ \(.*\)$/,'').replace(/ Ltd\.?$/,'');
function verdictLine(t){let lin,lout,hold;
  if(t==='snapshot'){const ac=DATA.assetClasses||[];
    lin=ac.filter(a=>/^Overweight/.test(a.tilt||'')).sort((a,b)=>a.score-b.score);lout=ac.filter(a=>/^Underweight/.test(a.tilt||'')).sort((a,b)=>b.score-a.score);hold=ac.length-lin.length-lout.length}
  else{let l=inTab(t).filter(i=>i.score!=null&&!notInvestable(i)&&i.model!=='stocks');
    lin=l.filter(i=>i.score<=35).sort((a,b)=>a.score-b.score);lout=l.filter(i=>i.score>65).sort((a,b)=>b.score-a.score);hold=l.length-lin.length-lout.length}
  if(t==='snapshot'&&!SHOW_ALL){   // blue bands only: no Hold or Lean-out names
    const inv=(DATA.assetClasses||[]).filter(a=>a.score!=null&&a.score<INVEST_MAX).sort((a,b)=>a.score-b.score);
    return `<div class="verdict"><span><b>Investable:</b> ${inv.length?inv.map(a=>esc(shortName(a.name))).join(', '):'nothing in a blue band today'}</span><span class="tag">Asset classes scoring under ${INVEST_MAX} (Strong buy, Buy, Accumulate).</span></div>`}
  const nm=x=>x.slice(0,4).map(i=>byId[i.id]?`<a href="#" data-id="${esc(i.id)}" class="vlink">${esc(shortName(i.name))}</a>`:esc(shortName(i.name))).join(', ')+(x.length>4?` +${x.length-4}`:'');
  if(!SHOW_ALL)return `<div class="verdict"><span><b>Lean in:</b> ${lin.length?nm(lin):'nothing cheap enough'}</span><span class="tag">Lean in = score 35 or lower. Hold, Trim and Exit readings are hidden.</span></div>`;
  return `<div class="verdict"><span><b>Lean in:</b> ${lin.length?nm(lin):'nothing cheap enough'}</span><span><b>Hold:</b> ${hold}</span><span><b>Lean out:</b> ${lout.length?nm(lout):'nothing rich enough'}</span><span class="tag">${t==='snapshot'?'From the asset-class model\'s tilts.':'Lean in = score 35 or lower; lean out = above 65.'}</span></div>`}
let indState={heat:'score',sec:'all',stockView:'grid',uni:'n50',view:'cap',valMax:50,cell:null,dvAll:false};
try{const v=localStorage.getItem('eeb-india-view');indState.view={top:'cap',bottom:'stock'}[v]||(['cap','sector','stock'].includes(v)?v:'cap')}catch(e){}
const SIZE_IDS=['SEC_NIFTY500','SEC_NEXT50','SEC_MIDSELECT','SEC_MIDCAP150','SEC_SMALLCAP250'];
/* value setups (scripts/fetch_parabolic.py price_setup): how a stock's price got where it is */
const SETUPS=[['short','Short-term drawdown','Fell 15% or more from its 3-month high'],['long','Long-term drawdown','30% or more below its 5-year high, and that high is over a year old'],
  ['consol','Consolidation','6 months or more inside a 25% high-to-low band'],['base','Multi-year base','Price has compounded 7% a year or less (about a fixed deposit) for 5 years or more']];
const SETUP_NAME=Object.fromEntries(SETUPS.map(s=>[s[0],s[1]]));
const pc=(x,d=0)=>x==null?'—':(x>0?'+':'')+(x*100).toFixed(d)+'%';
const hasSetup=(i,k)=>!!(i.setup&&i.setup.types&&i.setup.types.includes(k));
function setupNote(i,k){const s=i.setup;if(!s)return '';
  return k==='short'?`${pc(s.dd_3m)} from 3-month high`:k==='long'?`${pc(s.dd_5y)} from 5-yr high (${s.years_below_5y_high} yrs ago)`:
    k==='consol'?`${s.consol_months} months in a ${Math.round(s.consol_range*100)}% band`:`flat ${s.flat_years} yrs · 5-yr price ${pc(s.cagr&&s.cagr['5'],1)}/yr`}
function ovIndia(){
  const v=indState.view;
  const views=[['cap','Market cap','Nifty 50 → large, mid and small caps'],['sector','Sectors','Heat map, table, stock-by-stock check'],['stock','Stocks','Heat map with your watchlist · best value pick per sector']];
  const cur=views.find(x=>x[0]===v)||views[0];
  const sw=`<div class="vbar"><div class="vsw seg" role="tablist" aria-label="Indian equities view">${views.map(([k,t,s])=>`<button role="tab" aria-selected="${v===k}" class="${v===k?'on':''}" data-v="${k}" title="${esc(s)}">${t}</button>`).join('')}</div><span class="tag">${esc(cur[2])}</span></div>`;
  return sw+(cur[0]==='cap'?ovIndiaCap():cur[0]==='sector'?ovIndiaSector():ovStockFocus());
}
const relB=i=>(i.buckets||{})['Relative vs Nifty'];
/* Factors: which investing style is cheap. Grouped by style so the cheapest style reads at a glance. */
const FSTYLES=['Value','Quality','Low volatility','Momentum','Alpha','Equal weight'];
const fStyle=n=>/Low.?Vol/i.test(n)?'Low volatility':/Quality/.test(n)?'Quality':/Momentum/.test(n)?'Momentum':/Value/.test(n)?'Value':/Alpha/.test(n)?'Alpha':/Equal/.test(n)?'Equal weight':'Other';
function ovIndiaFactor(){
  const f=ALL_ITEMS.filter(i=>i.model==='factors'),npe=DATA.size_rotation&&DATA.size_rotation.valuation?DATA.size_rotation.valuation.large.pe:null;
  const pe=i=>(i.meta||{}).PE,b=(i,k)=>(i.buckets||{})[k];
  const tip=i=>[fStyle(i.name),`P/E ${pe(i)??'—'}${npe?` vs Nifty 50 ${npe}`:''}`,`relative to Nifty ${b(i,'Relative vs Nifty')==null?'—':Math.round(b(i,'Relative vs Nifty'))}`,`factor cycle ${b(i,'Factor cycle')==null?'—':Math.round(b(i,'Factor cycle'))}`,`timing ${b(i,'Timing')==null?'—':Math.round(b(i,'Timing'))}`].join(' · ');
  const groups=FSTYLES.concat('Other').map(st=>[st,f.filter(i=>fStyle(i.name)===st).sort((a,c)=>a.score-c.score)]).filter(g=>g[1].length).sort((a,c)=>a[1][0].score-c[1][0].score);
  OV_DRAW=[];
  if(!f.length)return `<div class="empty">No factor index is in a blue band today. ${HIDDEN_NOTE}</div>`;
  const best=groups[0],lead=`Cheapest style today: <b>${esc(best[0])}</b> (${esc(shortName(best[1][0].name))}, ${best[1][0].score.toFixed(0)}).${groups.length>1?` Next: ${groups.slice(1,3).map(g=>`${esc(g[0])} (${g[1][0].score.toFixed(0)})`).join(', ')}.`:''}`;
  if(GT.fac==='table')return tableCard('Factor indices',`${lead} Click a column to sort; click a row for the full panel.`,gtSwitch('fac'),
    sortTable('fac',[C.name,{k:'style',l:'Style',get:i=>fStyle(i.name)},C.score,{k:'rel',l:'Relative',num:1,get:relB,cell:i=>hc(relB(i))},C.b('Valuation'),C.b('Factor cycle','Cycle'),C.b('Timing'),C.b('Filter','Macro'),{k:'pe',l:'P/E',num:1,get:pe,fmt:i=>pe(i)??'—'},C.flags],f,{k:'score',dir:1,keep:['name','score','rel']}));
  return `<section class="card" style="margin-bottom:14px"><div class="cardhead"><div><h2>Factor indices by style</h2><p class="hint">${lead} Styles are ordered cheapest first; colour = band. The small figure is the P/E${npe?` (Nifty 50: ${npe})`:''}. Hover a tile for its score relative to the Nifty and its factor-cycle and timing scores; switch to Table to sort them.</p></div>${gtSwitch('fac')}</div>
    ${groups.map(([st,l])=>`<div class="grp">${esc(st)}</div><div class="heat sm">${l.map(i=>heatTile(i,pe(i)!=null?'P/E '+pe(i):'',undefined,tip(i))).join('')}</div>`).join('')}</section>`;
}
/* line chart: series [{name,col,pts:[[label,value],…]}], x = index along the longest series */
function lineChart(id,series,o={}){const el=document.getElementById(id);if(!el||el.clientWidth<80)return;
  const W=el.clientWidth,H=o.H||Math.min(300,Math.max(200,W*.42)),L=48,R=o.R??92,T=12,B=26,n=Math.max(...series.map(s=>s.pts.length));
  const all=series.flatMap(s=>s.pts.map(p=>p[1])).filter(v=>v!=null);let y0=Math.min(...all),y1=Math.max(...all);
  const f=o.log?Math.log:v=>v;if(!o.log){const d=(y1-y0)||1;y0-=d*.06;y1+=d*.06}
  const X=k=>L+k/(n-1)*(W-L-R),Y=v=>T+(f(y1)-f(v))/(f(y1)-f(y0))*(H-T-B);
  let s=`<svg width="${W}" height="${H}" role="img" aria-label="${esc(o.label||'')}">`;
  const ticks=o.ticks||(()=>{const st=(y1-y0)/4;return [0,1,2,3,4].map(k=>y0+st*k)})();
  ticks.filter(v=>v>=y0&&v<=y1).forEach(v=>s+=`<line x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L-6}" y="${Y(v)+4}" text-anchor="end">${o.yf?o.yf(v):v.toFixed(0)}</text>`);
  if(o.ref!=null&&o.ref>=y0&&o.ref<=y1)s+=`<line x1="${L}" x2="${W-R}" y1="${Y(o.ref)}" y2="${Y(o.ref)}" stroke="var(--ink-3)" stroke-dasharray="4 3"/>`;
  const lab=series[0].pts;let lastY='';lab.forEach((p,k)=>{const y=String(p[0]).slice(0,4);if(y!==lastY&&String(p[0]).slice(5,7)<='01'&&+y%(W<520?6:3)===0){s+=`<text x="${X(k)}" y="${H-8}" text-anchor="middle">${y}</text>`}lastY=y});
  const ends=[];series.forEach(se=>{const d=se.pts.map((p,k)=>p[1]==null?null:`${X(k).toFixed(1)},${Y(p[1]).toFixed(1)}`).filter(Boolean);
    s+=`<polyline points="${d.join(' ')}" fill="none" stroke="${se.col}" stroke-width="${se.w||2}" ${se.dash?'stroke-dasharray="5 4"':''}/>`;
    const lp=se.pts[se.pts.length-1];if(lp&&lp[1]!=null)ends.push({y:Y(lp[1]),t:`${se.name} ${o.ef?o.ef(lp[1]):lp[1].toFixed(0)}`,col:se.col})});
  ends.sort((a,b)=>a.y-b.y);ends.forEach((e,k)=>{if(k&&e.y-ends[k-1].y<13)e.y=ends[k-1].y+13;s+=`<text x="${W-R+6}" y="${e.y+4}" style="fill:${e.col};font-weight:600;font-size:12px">${esc(e.t)}</text>`});
  el.innerHTML=s+'</svg>'}
/* columns for signed values (calendar-year excess) */
function signBars(id,rows,o={}){const el=document.getElementById(id);if(!el||el.clientWidth<80)return;
  const W=el.clientWidth,H=o.H||170,L=36,R=8,T=10,B=22,m=Math.max(1,...rows.map(r=>Math.abs(r[1]||0)));
  const z=T+(H-T-B)/2,sc=(H-T-B)/2/m,bw=(W-L-R)/rows.length;
  let s=`<svg width="${W}" height="${H}" role="img" aria-label="${esc(o.label||'')}"><line x1="${L}" x2="${W-R}" y1="${z}" y2="${z}" stroke="var(--line-2)"/>`;
  [m,-m].forEach(v=>s+=`<text x="${L-6}" y="${z-v*sc+4}" text-anchor="end">${v>0?'+':''}${v.toFixed(0)}</text>`);
  rows.forEach((r,k)=>{const v=r[1]||0,h=Math.abs(v)*sc,x=L+k*bw+2;
    s+=`<rect x="${x.toFixed(1)}" y="${(v>0?z-h:z).toFixed(1)}" width="${Math.max(1,bw-4).toFixed(1)}" height="${Math.max(.5,h).toFixed(1)}" rx="2" fill="${v>=0?'var(--b2)':'var(--b6)'}"><title>${r[0]}: ${v>0?'+':''}${v} pts</title></rect>`;
    if(bw>22||k%2===0)s+=`<text x="${(x+(bw-4)/2).toFixed(1)}" y="${H-6}" text-anchor="middle">${String(r[0]).slice(2)}</text>`});
  el.innerHTML=s+'</svg>'}
const SZC={large:'var(--b1)',mid:'var(--s4)',small:'var(--s1)'};
function splitBar(w,lbl){return `<div class="sbar" role="img" aria-label="${esc(lbl)}: large ${w[0]}%, mid ${w[1]}%, small ${w[2]}%">${['large','mid','small'].map((k,j)=>w[j]>0?`<i style="width:${w[j]}%;background:${SZC[k]}${k==='mid'?';color:#0b0b0b':''}">${w[j]>=9?`${['Large','Mid','Small'][j]} ${Math.round(w[j])}%`:''}</i>`:'').join('')}</div>`}
/* Stocks vs bonds: earnings yield (1/PE) of each size segment against the 10-yr G-sec yield. */
function erpCard(){
  const V=DATA.size_rotation&&DATA.size_rotation.valuation,g=byId.FI_GSEC_10Y,gy=g&&g.meta?+g.meta['Yield %']:null;
  if(!V||!gy)return '';
  const rows=[['Nifty 50',V.large&&V.large.pe],['Midcap 100',V.mid&&V.mid.pe],['Smallcap 100',V.small&&V.small.pe]].filter(r=>r[1]).map(([n,pe])=>({n,pe,ey:100/pe,gap:100/pe-gy}));
  const max=Math.max(gy,...rows.map(r=>r.ey))*1.15,w=v=>(100*v/max).toFixed(1);
  const n=rows[0];
  return `<section class="card" style="margin-bottom:14px"><h2>Stocks against bonds: earnings yield vs the 10-yr G-sec</h2>
    <p class="hint">Earnings yield = 1 ÷ P/E: what each rupee in the index currently earns. The dashed line is the 10-yr government bond yield (${gy.toFixed(2)}%). ${n?`The Nifty 50 earns <b>${n.ey.toFixed(1)}%</b>, ${Math.abs(n.gap).toFixed(1)} points ${n.gap<0?'below':'above'} the G-sec.`:''} The further below the line, the more future earnings growth today's prices already assume.</p>
    ${rows.map(r=>`<div class="hbr" style="cursor:default"><span class="hbn">${esc(r.n)} <span class="tag">P/E ${r.pe}</span></span><span class="hbt" style="position:relative"><i style="width:${w(r.ey)}%;background:var(--b2)"></i><em style="position:absolute;left:${w(gy)}%;top:-3px;bottom:-3px;border-left:2px dashed var(--ink)"></em></span><span class="hbv"><b>${r.ey.toFixed(1)}%</b> <span class="tag">${r.gap>0?'+':''}${r.gap.toFixed(1)} pts</span></span></div>`).join('')}
    <p class="tag" style="margin-top:8px;white-space:normal">In India this gap is usually negative, because company earnings grow with inflation while a bond's coupon is fixed. What matters is the gap against its own history, which the board does not store yet; read today's figure as a level, not a signal.</p></section>`}
function ovIndiaCap(){
  const n=byId.NIFTY50,AM=DATA.amfi,SR=DATA.size_rotation,nShow=n&&inBlue(n.score);
  const size=SIZE_IDS.map(k=>byId[k]).filter(i=>i&&inBlue(i.score));
  const draw=[];
  let rot='';
  if(SR){const B=SR.backtest,V=SR.valuation,sc=v=>v==null?'—':(v>0?'+':'')+v.toFixed(2);
    const pos=v=>Math.max(0,Math.min(100,(v+2)/4*100));
    const pill=v=>v<=-1?'Underweight':v<-0.25?'Lean underweight':v<0.25?'Neutral':v<1?'Lean overweight':'Overweight';
    const PN={A:'Valuation gap vs Nifty',B:'Own-history valuation',C:'Relative momentum',D:'Earnings growth gap',E:'RBI rate cycle'};
    draw.push(()=>lineChart('relc',[{name:'Mid',col:SZC.mid,pts:SR.ratio.map(r=>[r[0],r[1]])},{name:'Small',col:SZC.small,pts:SR.ratio.map(r=>[r[0],r[2]])}],{label:'Midcap 150 and Smallcap 250 total return relative to Nifty 50, rebased to 100 in April 2005',ref:100,R:72}),
      ()=>lineChart('navc',[{name:'Model',col:'var(--b1)',w:2.4,pts:B.nav.map(r=>[r[0],r[1]])},{name:'Fixed',col:'var(--ink-3)',dash:1,pts:B.nav.map(r=>[r[0],r[2]])}],{label:'Growth of one rupee: rotation model versus fixed 55/28/17 split',log:1,ticks:[0.5,1,2,4,8],yf:v=>'₹'+v,ef:v=>'₹'+v.toFixed(1)}),
      ()=>lineChart('wtc',[{name:'Large',col:SZC.large,pts:B.weights.map(r=>[r[0],r[1]])},{name:'Mid',col:SZC.mid,pts:B.weights.map(r=>[r[0],r[2]])},{name:'Small',col:SZC.small,pts:B.weights.map(r=>[r[0],r[3]])}],{label:'Model weights over time',H:180,ticks:[0,25,50,75,100],yf:v=>v+'%',ef:v=>v.toFixed(0)+'%'}),
      ()=>signBars('yrc',B.years,{label:'Model minus fixed split, by calendar year'}));
    rot=`<h3 class="step"><span>2</span>Large, mid or small: the rotation model</h3>
    <div class="grid g2" style="margin-bottom:14px">
      <section class="card"><h2>Where the model stands, ${esc(SR.asof)}</h2>
        <p class="hint">Scores run from −2 (favour large caps) to +2 (favour the smaller segment). Valuation is P/B against the Nifty 50, using each segment's own 10-year history.</p>
        ${['mid','small'].map(k=>`<div class="rotrow"><div class="rotl"><b>${k==='mid'?'Midcaps':'Smallcaps'}</b><span class="tag">${pill(SR.scores[k])}</span></div>
          <div class="rots"><div class="rotbar"><i style="left:${pos(SR.scores[k])}%"></i></div><div class="tag rotax"><span>−2 large</span><span>0</span><span>+2 ${k}</span></div></div><b class="rotv">${sc(SR.scores[k])}</b></div>`).join('')}
        <div class="kv" style="margin-top:10px">${Object.keys(PN).map(p=>`<div>${PN[p]}</div><div>mid ${sc(SR.pillars.mid[p])} · small ${sc(SR.pillars.small[p])}</div>`).join('')}</div>
        <h3 style="margin:14px 0 6px;font-size:14px">Split within equity</h3>
        <div class="tag" style="margin-bottom:4px">Model now (moves a third of the way each month)</div>${splitBar(SR.holding||SR.target,'Model now')}
        <div class="tag" style="margin:8px 0 4px">Where it is heading (full target)</div>${splitBar(SR.target,'Target')}
        <div class="tag" style="margin:8px 0 4px">Strategic base</div>${splitBar(SR.base,'Base')}</section>
      <section class="card"><h2>Why: valuation against history</h2>
        <p class="hint">P/B of the midcap and smallcap proxies compared with the Nifty 50. The model leans against a premium that is far above its norm.</p>
        <div class="tscroll"><table class="st"><thead><tr><th scope="col">Segment</th><th scope="col">P/B</th><th scope="col">P/E</th><th scope="col">P/B vs Nifty now</th><th scope="col">10-yr median</th></tr></thead><tbody>
          <tr><td>Nifty 50</td><td>${V.large.pb}</td><td>${V.large.pe}</td><td>—</td><td>—</td></tr>
          <tr><td>Midcap 100</td><td>${V.mid.pb}</td><td>${V.mid.pe}</td><td><b>${V.mid.pb_premium>0?'+':''}${V.mid.pb_premium}%</b></td><td>${V.mid.pb_premium_med10>0?'+':''}${V.mid.pb_premium_med10}%</td></tr>
          <tr><td>Smallcap 100</td><td>${V.small.pb}</td><td>${V.small.pe}</td><td><b>${V.small.pb_premium>0?'+':''}${V.small.pb_premium}%</b></td><td>${V.small.pb_premium_med10>0?'+':''}${V.small.pb_premium_med10}%</td></tr></tbody></table></div>
        <h3 style="margin:14px 0 4px;font-size:14px">Who has led since 2005</h3>
        <p class="hint">Midcap 150 and Smallcap 250 total return divided by the Nifty 50's, rebased to 100. Rising = the smaller segment is winning.</p><div id="relc"></div></section></div>
    <section class="card" style="margin-bottom:14px"><div class="cardhead"><div><h2>Back-test, ${esc(B.period[0])} to ${esc(B.period[1])}</h2>
      <p class="hint">Rebuilt month by month from NSE data using only what was known at each month-end, against a fixed 55/28/17 split rebalanced monthly. 0.1% cost per unit of turnover; no taxes. The first back-tested model on this board.</p></div>
      <a class="btn" href="${esc(SR.research)}" target="_blank" rel="noopener">Full research and method</a></div>
      <div class="tiles3" style="margin-bottom:12px">
        <div class="at"><div class="atl">Return a year</div><div class="atv">${B.model.cagr}%</div><div class="ats">Fixed split ${B.fixed.cagr}% · Nifty 50 ${B.singles['Nifty 50'].cagr}% · Midcap 150 ${B.singles['Midcap 150'].cagr}%</div></div>
        <div class="at"><div class="atl">Worst fall</div><div class="atv">${B.model.mdd}%</div><div class="ats">Fixed split ${B.fixed.mdd}%. It did not cushion 2008 or 2020.</div></div>
        <div class="at"><div class="atl">Signal strength</div><div class="atv">+${B.corr12.mid}</div><div class="ats">Midcap score vs next-12-month midcap-minus-Nifty return (smallcaps +${B.corr12.small})</div></div></div>
      <div class="grid g2"><div><h3 style="margin:0 0 4px;font-size:14px">Growth of ₹1 (log scale)</h3><div id="navc"></div></div>
        <div><h3 style="margin:0 0 4px;font-size:14px">Model weights</h3><div id="wtc"></div>
          <h3 style="margin:10px 0 4px;font-size:14px">Model minus fixed split, by year (points)</h3><div id="yrc"></div></div></div>
      <div class="tscroll" style="margin-top:10px"><table class="st"><thead><tr><th scope="col">Period</th><th scope="col">Model</th><th scope="col">Fixed split</th><th scope="col">Difference</th><th scope="col">Worst fall, model / fixed</th></tr></thead><tbody>
        ${Object.entries(B.halves).map(([k,h])=>`<tr><td>${k}</td><td>${h.model_cagr}%</td><td>${h.fixed_cagr}%</td><td>${h.excess>0?'+':''}${h.excess} pts</td><td>${h.model_mdd}% / ${h.fixed_mdd}%</td></tr>`).join('')}</tbody></table></div>
      <div class="note" style="margin-top:10px">The valuation signal is real, but turning it into extra return is hard. The model cut small and midcaps before the 2018 top and bought them after the 2009 and 2013 lows, then lagged through the 2021–24 boom while they stayed expensive. Read it as a risk dial that leans against extremes, not a timing engine. ${SR.notes.map(esc).join(' ')}</div></section>`}
  OV_DRAW=draw;
  return `<h3 class="step"><span>1</span>The market and its size bands</h3><div style="margin-bottom:14px">
    ${!nShow?(n?pinnedCard(n,'the benchmark the rest of this tab is measured against'):''):`<section class="card hero" style="border-top-color:${bcol(n.score)}"><h2>Nifty 50</h2><div class="herorow"><div class="big">${n.score}</div><div>${chip(n.score)}<div class="tag">${esc(n.signal)}</div></div></div>${gauge(n.score,320,true)}
      <div class="bk">${Object.entries(n.buckets).filter(([k,v])=>v!=null).map(([k,v])=>`<div style="background:${tint(v,40)}"><span>${k==='Filter'?'Macro':k}</span><b>${Math.round(v)}</b></div>`).join('')}<div style="background:${tint(ddNow(n)==null?null:50)}"><span>From high</span><b>${ddTxt(n)}</b></div>${AM?`<div style="background:${tint(AM.froth,40)}"><span>Fund froth</span><b>${AM.froth}</b></div>`:''}</div>
      <button class="btn" data-id="NIFTY50" style="margin-top:10px">Open Nifty 50 details</button></section>`}
</div>
  ${erpCard()}
  ${nShow||size.length?heatBlock('Size indices: heat-map','Large to small caps, cheapest first. Colour by score or by distance from the high.',[...(nShow?[n]:[]),...size],['score','dd']):`<div class="empty" style="margin-bottom:14px">No size index is in a blue band today. ${HIDDEN_NOTE}</div>`}
  ${rot}`;
}
/* Heat-map block shared by the Market cap, Sectors and Stocks views. modes: which "colour by" options to offer. */
const HEAT_MODES={score:['Score',i=>i.score,i=>chip(i.score).replace(/<span class="sw"[^>]*><\/span>/,'')],
  rel:['Relative to Nifty',relB,i=>'rel '+(relB(i)==null?'—':Math.round(relB(i)))],
  val:['Valuation',i=>(i.buckets||{}).Valuation,i=>'val '+((i.buckets||{}).Valuation==null?'—':Math.round((i.buckets||{}).Valuation))],
  dd:['Distance from high',i=>{const d=ddNow(i);return d==null?null:Math.max(1,Math.min(100,100+d*200))},i=>ddTxt(i)]};
function heatBlock(title,hint,list,modes,o={}){
  const m=modes.includes(indState.heat)?indState.heat:modes[0],[,hv,hsub]=HEAT_MODES[m];
  const l=[...list].sort((a,b)=>(hv(a)??999)-(hv(b)??999));
  return `<section class="card" style="margin-bottom:14px"><div class="cardhead"><div><h2>${title}</h2><p class="hint">${hint}</p></div>
    <div class="filters" style="margin:0">${modes.length>1?`<span class="seg heatseg" aria-label="Colour by">${modes.map(k=>`<button data-v="${k}" class="${k===m?'on':''}">${HEAT_MODES[k][0]}</button>`).join('')}</span>`:''}${o.sw||''}</div></div>
    <div class="heat${o.cls?' '+o.cls:''}">${l.map(i=>heatTile(i,(o.star&&i.watch?'★ ':'')+(o.sub?o.sub(i):hsub(i))+(i.flags&&/guard/.test(i.flags)?' ⚑':''),hv(i),o.tip?o.tip(i):'')).join('')}</div>
    ${m==='dd'?'<div class="tag" style="margin-top:6px">Distance from high: blue = far below its 10-year high, red = at or near it. Grey tiles have no daily price history.</div>':''}</section>`}
function tableCard(title,hint,sw,table){return `<section class="card" style="margin-bottom:14px"><div class="cardhead"><div><h2>${title}</h2><p class="hint">${hint}</p></div>${sw}</div>${table}</section>`}
function ovIndiaSector(){
  const sectors=ALL_ITEMS.filter(i=>i.model==='sectors'&&!SIZE_IDS.includes(i.id));
  OV_DRAW=[];
  return `${GT.sec==='table'?tableCard('Sectors','Click a column to sort; click a row for the full panel. ⚑ = peak-earnings guard on; ⓘ = model note.',gtSwitch('sec'),
      sortTable('sec',[C.name,C.score,C.b('Valuation'),C.b('Sector cycle','Cycle'),C.b('Timing'),C.b('Filter','Macro'),C.dd,C.flags],sectors,{k:'score',dir:1,keep:['name','score','rel']}))
    :heatBlock('Sectors','Cheapest to richest. Colour shows the band of what you colour by. Switch to Table for the valuation, cycle, timing and macro scores.',sectors,['score','dd'],{sw:gtSwitch('sec')})}
  <h3 class="step">Hand-off to stocks</h3>
  <section class="card"><h2>Does the sector call hold stock by stock?</h2><p class="hint">Big dot: the sector index's score. Small dots: its Nifty 50 and watchlist stocks. Diamond: their median. Right-hand column: <b>gap</b> = stock median minus the index score (negative: the stocks are cheaper than the index suggests; ⚑ when 10 or more points apart) · <b>spread</b> = richest stock minus cheapest (wide: pick stocks, don't buy the whole sector). Sectors with the biggest gap come first. Open the Stocks view for the names.</p><div id="sxsvg"></div></section>`;
}
/* Value picks: Nifty 50 only, score 50 or lower, at least one price setup, no falling-knife veto.
   Best one per NSE sector; a second only when it scores PICK_SECOND or lower. Capped at PICK_MAX. */
const PICK_MAX=10,PICK_SECOND=25;
function valuePicks(all){
  const IN=i=>i.meta.Industry||i.meta.Sector;
  const ok=all.filter(i=>i.meta.Universe==='Nifty 50'&&i.score<=50&&i.setup&&(i.setup.types||[]).length&&!/^BUY VETOED/.test(i.signal||'')).sort((a,b)=>a.score-b.score);
  const n={},out=[];
  ok.forEach(i=>{const s=IN(i),k=n[s]||0;if(k===0||(k===1&&i.score<=PICK_SECOND)){out.push(i);n[s]=k+1}});
  return out.slice(0,PICK_MAX);
}
function ovStockFocus(){
  const all=ALL_ITEMS.filter(i=>i.model==='stocks'&&i.score!=null);
  const watch=ALL_ITEMS.filter(i=>i.watch).sort((a,b)=>(a.score??999)-(b.score??999));
  const watchMissing=(DATA.watchlist||[]).filter(w=>!byId['STK_'+w.ticker]);
  const IN=i=>i.meta.Industry||i.meta.Sector;
  const picks=valuePicks(all);
  const nm=i=>`${i.watch?'★ ':''}<b>${esc(i.name.replace(/ Ltd\.?$/,''))}</b>`;
  const pe={k:'pe',l:'P/E vs sector',num:1,get:i=>i.meta.PE,fmt:i=>`${i.meta.PE??'—'} <span class="tag">/ ${i.meta['Sector PE']??'—'}</span>`};
  const eps={k:'eps',l:'EPS growth',num:1,get:i=>(i.growth||{}).eps_cagr,fmt:i=>{const g=i.growth||{};return g.eps_cagr==null?'—':(g.eps_cagr>0?'+':'')+g.eps_cagr+'%/yr'}};
  const why={k:'why',l:'Why it is cheap now',get:i=>i.setup?i.setup.types.length:0,fmt:i=>i.setup&&i.setup.types.length?i.setup.types.map(t=>`<span class="pill sp" title="${esc(setupNote(i,t))}">${SETUP_NAME[t]}</span>`).join(' '):'—'};
  const asof=all.find(i=>i.setup&&i.setup.asof);
  const top=all.filter(i=>!/^(BUY VETOED|NOT RATED)/.test(i.signal||'')).sort((a,b)=>a.score-b.score).slice(0,10);
  const short=all.filter(i=>hasSetup(i,'short')&&!/^BUY VETOED/.test(i.signal||'')).sort((a,b)=>a.score-b.score).slice(0,10);
  // the watchlist table's details now ride on each heat-map tile (hover, or the screen-reader label)
  const tip=i=>{const g=i.growth||{},m=i.meta||{};return [IN(i),`score ${i.score.toFixed(1)}`,`P/E ${m.PE??'—'} vs sector ${m['Sector PE']??'—'}`,
    `EPS growth ${g.eps_cagr==null?'—':(g.eps_cagr>0?'+':'')+g.eps_cagr+'%/yr'}`,`ROE 5-yr ${g.roe5!=null?g.roe5+'%':'—'}`,
    `from 3-mo high ${i.setup?pc(i.setup.dd_3m):'—'}`,i.setup&&i.setup.types.length?'cheap now: '+i.setup.types.map(t=>SETUP_NAME[t]).join(', '):''].filter(Boolean).join(' · ')};
  return `${heatBlock('Top 10 stocks','The 10 best-scored stocks on the board (Nifty 50 and your watchlist), cheapest first; vetoed falling knives and unrated names are left out. ★ = on your watchlist. Hover a tile for sector, P/E vs sector, EPS growth, 5-year ROE, distance from the 3-month high and why it is cheap; click it for the full panel.',top,['score','val','dd'],{cls:'sm',star:1,tip})}
  <h3 class="step">Value opportunities: the best in each sector</h3>
  <section class="card"><p class="hint">From the Nifty 50: stocks scoring 50 or lower that show a value setup now, best one per sector (a second only if it scores ${PICK_SECOND} or lower), cheapest first. Falling knives the model vetoes are left out. Hover a setup for the detail.${asof?` Prices to ${esc(String(asof.setup.asof).slice(0,10))}.`:''}</p>
    ${picks.length?sortTable('vp',[{k:'name',l:'Name',get:i=>i.name,fmt:nm},{k:'ind',l:'Sector',get:IN},C.score,pe,eps,why],picks,{k:'score',dir:1,keep:['name','score','why']})
      :'<div class="empty">The value setups come from the daily price check and appear after its next run.</div>'}
    ${short.length?`<details style="margin-top:10px"><summary class="tag xnote">Note: top 10 on short-term reasons (fell 15%+ from the 3-month high)</summary><div class="tag" style="white-space:normal;margin-top:6px">${short.map((i,k)=>`${k+1}. ${esc(i.name.replace(/ Ltd\.?$/,''))} (${i.score.toFixed(0)}, ${pc(i.setup.dd_3m)})`).join(' · ')}</div></details>`:''}</section>`;
}
const REGION={'United States':'Americas',Canada:'Americas',Brazil:'Americas',Mexico:'Americas','United Kingdom':'Europe',France:'Europe',Germany:'Europe',Netherlands:'Europe',Italy:'Europe',Spain:'Europe',Poland:'Europe',Turkey:'Europe & Middle East',Russia:'Europe & Middle East','Saudi Arabia':'Europe & Middle East',Japan:'Asia-Pacific',Australia:'Asia-Pacific','South Korea':'Asia-Pacific',China:'Asia-Pacific',India:'Asia-Pacific',Indonesia:'Asia-Pacific',World:'World'};
function ovGlobal(){
  const g=ALL_ITEMS.filter(i=>i.model==='global');
  const er=i=>{const v=(i.meta||{})['Exp. INR return % p.a. (net)'];return v===''||v==null?null:+v};
  const regions=['Americas','Europe','Europe & Middle East','Asia-Pacific','World'].map(r=>[r,g.filter(i=>(REGION[i.meta.Economy]||'Asia-Pacific')===r).sort((a,b)=>a.score-b.score)]).filter(r=>r[1].length);
  OV_DRAW=[];
  const tip=i=>[i.meta.Economy,`expected ${er(i)==null?'—':er(i)+'%'} a year in INR${i.meta.Range?' ('+i.meta.Range+')':''}`,i.meta.Access?'how to buy: '+i.meta.Access:'',i.action||'',`from high ${ddTxt(i)}`].filter(Boolean).join(' · ');
  const acc=i=>String(i.meta.Access||''),route_=i=>/^Not investable/i.test(acc(i))?'Not investable':/NSE/.test(acc(i))?'NSE-listed':/LRS/.test(acc(i))?'Overseas (LRS)':acc(i)?'Other':'—';
  if(GT.glb==='table')return tableCard('Markets','Click a column to sort. Expected return is net, in INR, a year over five years.',gtSwitch('glb'),
    sortTable('glb',[C.m('Economy'),C.name,C.score,C.b('Valuation'),C.b('Macro'),C.b('Currency'),C.b('Timing'),{k:'er',l:'Exp. INR %/yr',num:1,get:er,fmt:i=>er(i)==null?'—':er(i).toFixed(1)},C.dd,{k:'acc',l:'How to buy',get:acc,fmt:i=>`<span title="${esc(acc(i))}">${esc(route_(i))}</span>`}],g,{k:'score',dir:1,keep:['m_Economy','name','score','er','acc']}));
  return `<section class="card" style="margin-bottom:14px"><div class="cardhead"><div><h2>Markets by region</h2><p class="hint">Cheapest first within each region. Colour = band; the small figure is the expected return a year in INR over five years. Hover a tile for its range, the model's action and distance from high; click it to open it. Switch to Table for the valuation, macro, currency and timing scores.</p></div>${gtSwitch('glb')}</div>${regions.map(([r,l])=>`<div class="grp">${r}</div><div class="heat sm">${l.map(i=>heatTile(i,(er(i)!=null?er(i)+'%/yr':'')+(route_(i)==='NSE-listed'?' · NSE':route_(i)==='Overseas (LRS)'?' · LRS':''),undefined,tip(i))).join('')}</div>`).join('')}
    <div class="tag" style="margin-top:6px;white-space:normal">NSE = an India-listed ETF or fund exists; LRS = only through the overseas remittance route (TCS and foreign-asset reporting apply). Hover a tile for the exact route.</div></section>`;
}
const PKEY={GOLD:'gold_usd',CMD_SILVER:'silver_usd',CMD_BRENT:'brent_usd',CMD_COPPER:'copper_usd_t',BTC:'btc_usd'};
