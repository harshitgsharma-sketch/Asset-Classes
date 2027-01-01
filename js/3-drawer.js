/* js/3-drawer.js: The reading's side panel.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 253-357). */
/* ---------- DRAWER ---------- */
const dr=document.getElementById('drawer');
let lastFocus=null;
function nextBand(s){const b=bandOf(s),k=BANDS.indexOf(b);const dn=k>0?`${(s-b[1]).toFixed(1)} pts above ${BANDS[k-1][0]}`:'';const up=k<5?`${(b[2]-s+0.1).toFixed(1)} pts below ${BANDS[k+1][0]}`:'';return [dn,up].filter(Boolean).join(' · ')}
let drTab='sum',drRange=60;
/* score history (left axis, banded) with the price on its own right-hand axis */
function histSVG(i,n,W=360){const h=(i.history||[]).slice(-n);if(h.length<2)return '';
  const px=Object.fromEntries(i.px_hist||[]),pv=h.map(([m])=>px[m]).filter(v=>v!=null);
  const H=170,L=26,R=pv.length?50:8,T=8,B=20,X=k=>L+k*(W-L-R)/(h.length-1),Y=v=>T+(100-v)/100*(H-T-B);
  const p0=Math.min(...pv),p1=Math.max(...pv),PY=v=>T+(p1-v)/((p1-p0)||1)*(H-T-B);
  const pf=v=>v>=1e4?(v/1e3).toFixed(0)+'k':v>=100?v.toFixed(0):v>=1?v.toFixed(1):v.toFixed(2);
  let s=`<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" style="max-width:100%;height:auto" role="img" aria-label="${esc(i.name)} score${pv.length?' and price':''}, ${h[0][0]} to ${h[h.length-1][0]}">`;
  BANDS.forEach((b,k)=>s+=`<rect x="${L}" y="${Y(b[2])}" width="${W-L-R}" height="${Y(b[1])-Y(b[2])}" fill="var(${b[3]})" opacity="${k===3?.14:.1}"/>`);
  [20,35,50,65,80].forEach(v=>s+=`<text x="${L-4}" y="${Y(v)+4}" text-anchor="end" style="font-size:10px">${v}</text>`);
  if(pv.length)[p0,(p0+p1)/2,p1].forEach(v=>s+=`<text x="${W-R+4}" y="${PY(v)+4}" style="font-size:10px;fill:var(--ink-3)">${pf(v)}</text>`);
  h.forEach(([m],k)=>{if(m.endsWith('-01'))s+=`<text x="${X(k)}" y="${H-5}" text-anchor="middle" style="font-size:10px">${m.slice(0,4)}</text>`});
  if(pv.length){let d='',on=false;h.forEach(([m],k)=>{const v=px[m];if(v==null){on=false;return}d+=(on?'L':'M')+X(k).toFixed(1)+','+PY(v).toFixed(1);on=true});s+=`<path d="${d}" fill="none" stroke="var(--ink-3)" stroke-width="1.2" stroke-dasharray="3 2"/>`}
  s+=`<path d="${h.map(([,v],k)=>(k?'L':'M')+X(k).toFixed(1)+','+Y(v).toFixed(1)).join('')}" fill="none" stroke="var(--ink)" stroke-width="1.8"/>`;
  const lv=h[h.length-1][1];s+=`<circle cx="${X(h.length-1)}" cy="${Y(lv)}" r="3.5" fill="${bcol(lv)}" stroke="var(--ink)"/></svg>`;
  return s+`<div class="legend"><span><b>—</b> Score (left, 1–100)</span>${pv.length?`<span style="color:var(--ink-3)"><b>- -</b> Price (right${i.model==='core'&&i.id==='NIFTY50'?', index':', USD'})</span>`:''}</div>`}
function histBlock(i){const n=(i.history||[]).length;if(n<2)return '';
  const opts=[[24,'2 yrs'],[60,'5 yrs'],[999,'All']].filter(([k],j)=>j===0||n>[24,66][j-1]);
  return `<div class="seg drr" style="margin-bottom:6px">${opts.map(([k,l])=>`<button data-v="${k}" class="${k===drRange?'on':''}" aria-pressed="${k===drRange}">${l}</button>`).join('')}</div><div class="drh">${histSVG(i,drRange)}</div>
    <div class="tag dnote">Shaded by band. Before Nov 2026 the score is reconstructed. ${n} months on file.</div>`}
const DTABS=[['sum','Summary'],['drv','Drivers'],['px','Price'],['fct','Facts']];
function dsec(title,body,extra){return body?`<section class="dsec${extra?' '+extra:''}">${title?`<h4>${title}</h4>`:''}${body}</section>`:''}
function openDrawer(id){
  const i=byId[id];if(!i)return;
  if(!dr.classList.contains('open'))lastFocus=document.activeElement;
  const W=360,x=v=>4+(v-1)/99*(W-8);
  const gauge=`<svg width="${W}" height="30" viewBox="0 0 ${W} 30" style="max-width:100%;height:auto">${BANDS.map(b=>`<rect x="${x(Math.max(1,b[1]))}" y="8" width="${x(b[2])-x(Math.max(1,b[1]))-2}" height="10" rx="2" fill="var(${b[3]})"/>`).join('')}${i.score!=null?`<path d="M${x(i.score)-6},2 L${x(i.score)+6},2 L${x(i.score)},10 Z" fill="var(--ink)"/>`:''}<text x="4" y="29">1 cheap</text><text x="${W-4}" y="29" text-anchor="end">100 rich</text></svg>`;
  const bk=Object.entries(i.buckets||{}).filter(([k,v])=>v!=null);
  const filt=bk.find(b=>b[0]==='Filter');
  const bars=bk.length?`<svg width="${W}" height="${bk.length*28}" style="max-width:100%">${bk.map(([k,v],r)=>`<text x="0" y="${r*28+16}" style="fill:var(--ink)">${k==='Filter'?'Macro filter':k}</text><rect x="130" y="${r*28+6}" width="${W-172}" height="12" rx="3" fill="var(--surface-2)"/><rect x="130" y="${r*28+6}" width="${(W-172)*v/100}" height="12" rx="3" fill="${bcol(v)}"/><text x="${W}" y="${r*28+16}" text-anchor="end" style="fill:var(--ink);font-weight:600">${v}</text>`).join('')}</svg><div class="tag dnote">Each bucket is on 1–100: low supports buying, high argues against it.${filt&&filt[1]>65?' <b>Macro filter is high:</b> stage entries rather than a lump sum.':''}</div>`:'';
  const meta=Object.entries(i.meta||{}).filter(([k,v])=>v!=null&&v!=='');
  const P=i.parabolic,PE=P&&P.last_episode,DD=i.drawdown,A=DATA.amfi,NG=DATA.nifty_gold;
  const ddWord=d=>d.now>-0.05?'near its high':d.share_of_days_deeper<=0.1?'one of its deepest falls of the decade':d.share_of_days_deeper<=0.3?'deeper than usual':'within its normal range';
  const kv=rows=>`<div class="kv">${rows.filter(Boolean).map(([a,b])=>`<div>${a}</div><div>${b}</div>`).join('')}</div>`;
  const stat=(l,v,s)=>`<div class="mstat"><span>${l}</span><b>${v}</b>${s?`<em>${s}</em>`:''}</div>`;
  // ---- Summary
  const sum=[
    i.action?dsec('',`<div class="dact"><span>Model's action</span>${esc(i.action)}</div>`,'plain'):'',
    i.provisional?dsec('Between monthly runs',provLine(i)):'',
    i.trigger&&(i.trigger.down||i.trigger.up)?dsec('Price triggers',trigLine(i)):'',
    i.why&&i.why.top&&i.why.top.length?dsec(`Why it moved, ${esc(monthOf(i.why.from))} → ${esc(monthOf(i.why.to))}`,whyLine(i.why)):'',
    i.odds&&i.odds.up_pct!=null?dsec('History at similar scores (shadow)',oddsLine(i.odds)):'',
    i.range?dsec('Score range (shadow)',rangeLine(i)):'',
    i.challenger?dsec('Challenger engine (shadow)',challLine(i)):'',
    i.bt?dsec('Back-test',btLine(i)):'',
    i.risk?dsec('Shared risk',riskLine(i.risk)):'',
    '',   // staged-entry plans lived on the My portfolio tab, now removed
    i.score!=null?dsec('Signal',`<div class="dsig"><b>${i.conv}</b><span class="cbar" style="width:140px;height:8px"><i style="width:${i.conv}%;background:${i.side==='buy'?'var(--b2)':'var(--b6)'}"></i></span><span>${convWord(i.conv)} ${i.side} signal</span></div>
      <div class="mstats">${stat('Drivers agreeing',i.bkN?`${i.agreeN} of ${i.bkN}`:'—',i.bkN?'point the same way':'single score')}${stat('Momentum',i.d1!=null?`${i.d1>0?'+':''}${i.d1} / ${i.d3>0?'+':''}${i.d3}`:'—',i.d1!=null?'1 month / 3 months':'one month of history')}${stat('From high',DD?(DD.now>-0.0005?'At high':pct(DD.now)):'—',DD?(DD.now<=-0.0005?ddWord(DD):'10-year window'):'no price history')}${stat('Confidence',TIERNAME[i.tier],`weight ×${CW[i.tier]}`)}</div>`):'',
    i.flags?dsec('Model notes',`<div class="tag" style="white-space:normal">${esc(i.flags)}</div>`,'warnbox'):''
  ].join('');
  // ---- Drivers
  const drv=[
    dsec('What drives the score',bars||'<div class="tag">Single score, no buckets.</div>'),
    i.score!=null?dsec('Signal detail',kv([['Distance from neutral',`${Math.abs(i.score-50).toFixed(1)} pts (${Math.round(i.ext*100)}% of full scale)`],['Drivers agreeing',i.bkN?`${i.agreeN} of ${i.bkN} point the same way`:'Single score'],['Confidence weight',`${TIERNAME[i.tier]} (×${CW[i.tier]})`],i.lane?['Action lane',`<b>${LANES[i.lane][0]}</b>`]:null])):'',
    A&&A.froth!=null&&A.applies_to.includes(i.id)?dsec('Thematic-fund froth (S4)',kv([['Reading',`<b>${A.froth}</b> / 100 · ${A.froth>=80?'High':A.froth>=50?'Moderate':'Low'} (peak ${A.peak[1]} in ${A.peak[0]})`],['Sector/thematic inflow',`₹${Math.round(A.them_net_cr).toLocaleString('en-IN')} cr in ${A.month}${A.share_3m!=null?'; '+pct(A.share_3m)+' of equity inflows (3 m)':''}`],['New schemes, 6 m',A.new_schemes_6m]])+`<div class="tag dnote">AMFI data since 2019; part of the Sector cycle bucket. <a href="#knowledge/sector-froth-signals">Why</a></div>`):''
  ].join('');
  // ---- Price
  const px=[
    dsec('Score and price history',i.history&&i.history.length>1?histBlock(i):'<div class="tag">One month so far; the trend starts after the next monthly run.</div>'),
    DD?dsec('Distance from high',kv([['Now vs 10-yr high',`<b>${DD.now>-0.0005?'At high':pct(DD.now)}</b>${DD.now<=-0.0005?` · ${DD.years_below_high<0.1?'set recently':DD.years_below_high.toFixed(1)+' yrs since the high'} (${DD.high_date})`:''}`],['How unusual',DD.now<=-0.0005?(DD.share_of_days_deeper<0.005?`<b>Deepest point since ${DD.window_from.slice(0,4)}</b>`:`${pct(DD.share_of_days_deeper)} of days since ${DD.window_from.slice(0,4)} were deeper: ${ddWord(DD)}`):'—'],['Worst fall',`${pct(DD.worst)} (${DD.worst_date})`],['Longest below a high',`${DD.longest_below_high_years.toFixed(1)} yrs`]])+`<div class="tag dnote">Daily closes since ${DD.window_from.slice(0,4)}, ${DD.asof}${DD.stale?' (latest fetch failed)':''}. Context only.</div>`):'',
    NG&&NG.applies_to.includes(i.id)?dsec('Nifty vs gold',(()=>{const isG=i.id==='GOLD',T=NG.terciles,c=(t,h)=>t&&t[h]?`${t[h].median>0?'+':''}${Math.round(t[h].median)}% <span class="tag">(${pct(t[h].nifty_ahead)})</span>`:'—';
      const zone=NG.pct_past<=33?(isG?'Gold rich vs Nifty':'Nifty cheap vs gold'):NG.pct_past>66?(isG?'Gold cheap vs Nifty':'Nifty rich vs gold'):'Middle of the range';
      return kv([['Ratio percentile',`<b>${NG.pct_past}</b> / 100 · ${zone}`],['Ratio, last 12 months',NG.change_12m==null?'—':`${NG.change_12m>0?'+':''}${NG.change_12m}% (${NG.change_12m>0?'Nifty':'gold'} ahead)`],['Range since '+NG.from.slice(0,4),`high ${NG.peak[0]} · low ${NG.trough[0]}`]])
      +`<div style="margin:8px 0 2px">${spark(NG.history,300,56)}</div><div class="tag dnote">Percentile of Nifty TRI ÷ gold in INR against its own past (low = Nifty cheap, gold rich).</div>`
      +`<div class="tscroll"><table class="st" style="margin-top:8px"><thead><tr><th scope="col">When the ratio was in its…</th><th scope="col" style="text-align:right">12 m</th><th scope="col" style="text-align:right">3 yrs</th><th scope="col" style="text-align:right">5 yrs</th></tr></thead><tbody>${[['Bottom third',T.cheap],['Middle third',T.middle],['Top third',T.rich]].map(([l,t])=>`<tr><td>${l}</td><td style="text-align:right">${c(t,'12m')}</td><td style="text-align:right">${c(t,'36m')}</td><td style="text-align:right">${c(t,'60m')}</td></tr>`).join('')}</tbody></table></div>`
      +`<div class="tag dnote">Median Nifty return minus gold return afterwards (share of months the Nifty came out ahead), monthly since ${NG.from.slice(0,4)}. About two cycles with overlapping windows. Updated ${NG.asof}. Context only: it does not change the score. <a href="#knowledge/bravos-research-channel">Why</a></div>`})()):'',
    P?dsec('Parabolic check',kv([['Above 150-day EMA',`<b>${P.gap>0?'+':''}${pct(P.gap)}</b> · ${P.status==='Normal'?'Normal (flags at +70%)':`<span class="pill">${P.status}</span>`}`],['Highest in the last year',`${P.max_gap_1y>0?'+':''}${pct(P.max_gap_1y)}`],['Past episodes above +70%',P.episodes?`${P.episodes} since ${P.from.slice(0,4)}; last ${PE.start} (peak +${pct(PE.peak_gap)})${PE.ret_after['6m']!=null?`, then ${PE.ret_after['6m']>0?'+':''}${pct(PE.ret_after['6m'])} over 6 m`:''}`:`None since ${P.from.slice(0,4)}`]])+`<div class="tag dnote">Daily, ${P.asof}. Flag only: it does not change the score.</div>`):'',
    (typeof priceLine==='function'&&priceLine(i))?dsec('Live price',priceLine(i)):''
  ].join('');
  // ---- Facts
  const fct=[
    meta.length?dsec('Key facts',kv(meta.map(([k,v])=>[esc(k),esc(v)]))):'',
    dsec('Confidence',kv([['Level',`${tierTag(i.tier)} ${TIERS[i.tier]}`],i.coverage!=null?['Indicator coverage',`${Math.round(i.coverage*100)}%`]:null,['Back-tested',i.bt&&i.bt.reading?`Yes, in-sample: engine ${esc((DATA.engine_grades[i.bt.engine]||{}).grade||'')} (see Back-test)`:DATA.backtest&&DATA.backtest.per_asset&&DATA.backtest.per_asset[i.id]?'Band check below (in-sample)':i.bt?'Not yet (see Back-test)':'No']])),
    (()=>{const P=DATA.proxy_backtest,k=i.model==='sectors'?'sectors':i.model==='global'?'global':null,x=k&&P&&P[k];if(!x||!x.per_item[i.id])return '';
      const r=x.per_item[i.id].filter(y=>y.n),now=x.proxy_now[i.id];
      return dsec('Price-only check',kv([now!=null?['Price-only score now',`<b>${now}</b> ${chip(now)}`]:null,...r.map(y=>[`${y.band} <span class="tag">(${y.n} m)</span>`,`<b>${fmtPct(y.median)}</b> median${k==='sectors'?' vs Nifty':''} · ${pct(y.hit)} positive`])])+`<div class="tag dnote">Only the price-based part of the model, on 10 years of daily prices: ${esc(x.measure)}. Not the full score.</div>`)})(),
    (()=>{const pa=DATA.backtest&&DATA.backtest.per_asset&&DATA.backtest.per_asset[i.id];if(!pa)return '';const r=(pa['12']||[]).filter(x=>x.n);
      return dsec('Price 12 months after each band',kv(r.map(x=>[`${x.band} <span class="tag">(${x.n} m)</span>`,`<b>${fmtPct(x.median)}</b> median · rose ${pct(x.hit)} of the time`]))+`<div class="tag dnote">This asset's own months since ${esc(DATA.backtest.from)}. Reconstructed scores and overlapping windows: a sanity check, not proof.</div>`)})()
  ].join('');
  const panes={sum,drv,px,fct};
  if(!panes[drTab])drTab='sum';
  dr.innerHTML=`<div class="dhead"><button class="x" onclick="closeDrawer()" aria-label="Close">✕</button>
    <div class="tag">${esc(MODELS[i.model])}</div>
    <h2 id="drh">${esc(i.name)}</h2>
    <div class="dscore"><div class="big">${i.score??'–'}</div><div>${i.score!=null?chip(i.score):''}<div class="tag">Model signal: ${esc(i.signal)}</div>${i.score!=null?`<div class="tag">${nextBand(i.score)}</div>`:''}</div></div>
    ${gauge}
    <div class="dtabs" role="tablist" aria-label="Details">${DTABS.map(([k,l])=>`<button role="tab" data-t="${k}" aria-selected="${k===drTab}" class="${k===drTab?'on':''}">${l}</button>`).join('')}</div></div>
  <div class="dbody">${DTABS.map(([k])=>`<div class="dpane" data-t="${k}" role="tabpanel" ${k===drTab?'':'hidden'}>${panes[k]||'<div class="tag">Nothing more for this reading.</div>'}</div>`).join('')}</div>`;
  bindPlanForm(dr);
  dr.querySelectorAll('.drr button').forEach(b=>b.onclick=()=>{drRange=+b.dataset.v;dr.querySelector('.drh').innerHTML=histSVG(i,drRange);dr.querySelectorAll('.drr button').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)})});
  dr.querySelectorAll('.dtabs button').forEach(b=>b.onclick=()=>{drTab=b.dataset.t;dr.querySelectorAll('.dtabs button').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-selected',on)});dr.querySelectorAll('.dpane').forEach(p=>p.hidden=p.dataset.t!==drTab);dr.scrollTop=0});
  const wasOpen=dr.classList.contains('open');
  dr.classList.add('open');document.body.classList.add('dopen');dr.querySelector('.x').focus();
  if(!wasOpen)reflowAfterDrawer();
}
function reflowAfterDrawer(){clearTimeout(reflowAfterDrawer.t);reflowAfterDrawer.t=setTimeout(()=>dispatchEvent(new Event('resize')),240)}
function closeDrawer(){if(!dr.classList.contains('open'))return;dr.classList.remove('open');document.body.classList.remove('dopen');reflowAfterDrawer();if(lastFocus&&document.contains(lastFocus))lastFocus.focus()}
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeDrawer()});

