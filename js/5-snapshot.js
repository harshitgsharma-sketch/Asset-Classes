/* js/5-snapshot.js: Snapshot and Indian economy: economy charts, the 2027 test, highlights, mood, track record.
   Plain scripts sharing one global scope, run in order by index.html (was app.js lines 432-605). */
/* ---------- Snapshot: Indian economy (10 macro + 10 micro indicators). 100 = strong economy; NOT the board's
   valuation bands, so it uses its own green scale. Data: knowledge/india-economy-quarterly.csv via scripts/india_economy.py. */
const ecoWord=s=>s>=70?'strong':s>=55?'firm':s>=40?'mixed':s>=25?'soft':'weak';
const ecoCol=s=>`color-mix(in srgb,var(--s3) ${Math.round(20+s*.8)}%,var(--line))`;
function ecoTrend(E){const T=E.trend,W=520,H=160,pad=26,bw=(W-pad*2)/T.length;
  const y=v=>H-22-(v/100)*(H-40);
  const bars=T.map((t,j)=>{const x=pad+j*bw,last=j===T.length-1;
    return `<g><rect x="${(x+bw*.18).toFixed(1)}" y="${y(t.overall).toFixed(1)}" width="${(bw*.64).toFixed(1)}" height="${(H-22-y(t.overall)).toFixed(1)}" rx="3" fill="${ecoCol(t.overall)}"${last?' fill-opacity=".55" stroke="var(--s3)" stroke-dasharray="3 2"':''}><title>${esc(t.label)}: ${t.overall.toFixed(0)} overall · macro ${t.macro.toFixed(0)} · micro ${t.micro.toFixed(0)}</title></rect>
      <text x="${(x+bw/2).toFixed(1)}" y="${(y(t.overall)-4).toFixed(1)}" text-anchor="middle" font-size="12" font-weight="600" fill="var(--ink)">${t.overall.toFixed(0)}</text>
      <text x="${(x+bw/2).toFixed(1)}" y="${H-6}" text-anchor="middle" font-size="11" fill="var(--ink-2)">${esc(t.label.split(' (')[0])}${last?' *':''}</text></g>`}).join('');
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" style="max-width:${W}px" role="img" aria-label="Economy health score by quarter">${bars}</svg>`}
/* Macro vs micro, one 0–100 axis, two lines (series colours --s1/--s2, named at their ends and in a legend). */
function ecoMM(E){const T=E.trend,W=520,H=190,L=34,R=74,top=14,bot=26,n=T.length;
  const x=j=>L+(n<2?0:j*(W-L-R)/(n-1)),y=v=>top+(100-v)/100*(H-top-bot);
  const grid=[0,25,50,75,100].map(v=>`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)" ${v===50?'':'stroke-dasharray="2 3"'}/><text x="${L-6}" y="${y(v)+4}" text-anchor="end" font-size="11" fill="var(--ink-2)">${v}</text>`).join('');
  const xl=T.map((t,j)=>`<text x="${x(j)}" y="${H-8}" text-anchor="middle" font-size="11" fill="var(--ink-2)">${esc(t.label.split(' (')[0])}${j===n-1?' *':''}</text>`).join('');
  const ln=(k,c,name)=>{const P=T.map((t,j)=>[x(j),y(t[k])]);const solid=P.slice(0,n-1),dash=P.slice(n-2);
    const d=a=>a.map((p,j)=>(j?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' ');
    const last=T[n-1];
    return `<path d="${d(solid)}" fill="none" stroke="var(${c})" stroke-width="2" stroke-linejoin="round"/><path d="${d(dash)}" fill="none" stroke="var(${c})" stroke-width="2" stroke-dasharray="4 3"/>
      ${P.map((p,j)=>`<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="4" fill="var(${c})" stroke="var(--surface)" stroke-width="2"><title>${esc(T[j].label)}: ${name} ${T[j][k].toFixed(0)} (${T[j][k+'_n']} of 10 read)</title></circle><circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="12" fill="transparent"><title>${esc(T[j].label)}: ${name} ${T[j][k].toFixed(0)} (${T[j][k+'_n']} of 10 read)</title></circle>`).join('')}
      <text x="${W-R+8}" y="${(P[n-1][1]+4).toFixed(1)}" font-size="12" font-weight="600" fill="var(--ink)">${name} ${last[k].toFixed(0)}</text>`};
  const [a,b]=[T[n-1].macro,T[n-1].micro];
  const lab=(k,c,name)=>ln(k,c,name);
  let svg=lab('macro','--s1','Macro')+lab('micro','--s2','Micro');
  if(Math.abs(y(a)-y(b))<14){svg=svg.replace(/<text x="[\d.]+" y="([\d.]+)" font-size="12" font-weight="600" fill="var\(--ink\)">Micro/,(m,yy)=>m.replace(`y="${yy}"`,`y="${(+yy+(b<a?8:-8)).toFixed(1)}"`))}
  const aria=`Macro and micro health scores by quarter: `+T.map(t=>`${t.label.split(' (')[0]} macro ${t.macro.toFixed(0)}, micro ${t.micro.toFixed(0)}`).join('; ');
  return `<div class="legend" aria-hidden="true"><span><span class="sw" style="background:var(--s1)"></span>Macro (economy as a whole)</span><span><span class="sw" style="background:var(--s2)"></span>Micro (activity on the ground)</span></div>
  <svg viewBox="0 0 ${W} ${H}" width="100%" style="max-width:${W}px" role="img" aria-label="${esc(aria)}">${grid}${xl}${svg}</svg>`}
/* One small chart per indicator: its 0–100 score by quarter, the latest reading beside it. */
function ecoSpark(i,E){const W=200,H=54,pad=4,n=E.quarters.length,S=i.series;
  const x=j=>pad+j*(W-2*pad)/(n-1),y=v=>pad+(100-v)/100*(H-2*pad);
  const pts=S.map((c,j)=>c&&c.score!=null?[x(j),y(c.score),c,j]:null);
  let d='',open=false;pts.forEach(p=>{if(!p){open=false;return}d+=(open?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)+' ';open=true});
  const lastI=pts.map(Boolean).lastIndexOf(true),last=lastI>=0?S[lastI]:null,prev=pts.slice(0,lastI).filter(Boolean).pop();
  const ch=last&&prev?last.score-prev[2].score:null;
  const qn=q=>esc(E.labels[E.quarters.indexOf(q)]||q).split(' (')[0];
  const aria=`${i.name}: score by quarter `+S.map((c,j)=>`${E.labels[j].split(' (')[0]} ${c&&c.score!=null?c.score.toFixed(0):'not read'}`).join(', ');
  return `<div class="ecs"><div class="ecs-h"><b>${esc(i.name)}</b><span class="tag">${esc(i.unit)}</span></div>
    <div class="ecs-v"><span class="ecs-n">${last?esc(String(last.value)):'—'}</span><span class="tag">${last?qn(last.q):''}</span><span class="ecs-s">score <b>${last?last.score.toFixed(0):'—'}</b>${ch!=null&&Math.abs(ch)>=1?` <span class="tag">${ch>0?'+':''}${ch.toFixed(0)}</span>`:''}</span></div>
    <svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" preserveAspectRatio="none" role="img" aria-label="${esc(aria)}"><line x1="0" x2="${W}" y1="${y(50)}" y2="${y(50)}" stroke="var(--line)" stroke-dasharray="2 3" vector-effect="non-scaling-stroke"/><path d="${d}" fill="none" stroke="var(--s3)" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>
    <div class="ecs-dots">${S.map((c,j)=>`<span title="${esc(E.labels[j].split(' (')[0])}: ${c&&c.score!=null?esc(String(c.value))+' → score '+c.score.toFixed(0):'not read yet'}" style="background:${c&&c.score!=null?ecoCol(c.score):'transparent'};${c&&c.score!=null?'':'border:1px dashed var(--line-2)'}"></span>`).join('')}</div></div>`}
function ecoGrid(E,view){return `<div class="ecg">${E.indicators.filter(i=>i.view===view).map(i=>ecoSpark(i,E)).join('')}</div>`}
function ecoTable(E,view){const L=E.labels.map(l=>l.split(' (')[0]);
  return `<div class="tscroll"><table class="st"><thead><tr><th>Indicator</th>${L.map(l=>`<th class="num">${esc(l)}</th>`).join('')}</tr></thead><tbody>${E.indicators.filter(i=>i.view===view).map(i=>`<tr><td><b>${esc(i.name)}</b> <span class="tag">${esc(i.unit)}</span><div class="tag" style="white-space:normal">${esc(i.why)} Scale: ${esc(i.scale)}.</div></td>${i.series.map(c=>c?`<td class="num" title="${esc(c.source+(c.note?' · '+c.note:''))}"><a href="${esc(c.url.startsWith('http')?c.url:'https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/'+c.url)}" target="_blank" rel="noopener" style="color:inherit;text-decoration:none">${c.value}</a><div class="tag" style="color:var(--ink);font-weight:600">${c.score.toFixed(0)}</div></td>`:'<td class="num tag">—</td>').join('')}</tr>`).join('')}</tbody></table></div>`}
function econSection(){const E=DATA.economy;if(!E||!E.trend||!E.trend.length)return '';
  const n=E.now,mv=v=>v==null?'':` <span class="tag">${v>0?'+':''}${v.toFixed(0)} like for like</span>`;
  const kpi=(l,v,sub)=>`<div class="kpi" style="border-top-color:var(--s3)"><div class="kl">${l}</div><div class="kv2">${v.toFixed(0)}</div><div class="ks">${sub}</div></div>`;
  return `<div class="kpis k3">
    ${kpi('Economy health',n.overall,`${ecoWord(n.overall)}${mv(n.move)}`)}
    ${kpi('Macro (10 indicators)',n.macro,`${ecoWord(n.macro)}${mv(n.move_macro)} <span class="tag">${n.macro_n} read so far</span>`)}
    ${kpi('Micro (10 indicators)',n.micro,`${ecoWord(n.micro)}${mv(n.move_micro)} <span class="tag">${n.micro_n} read so far</span>`)}
  </div>
  <div class="grid g2" style="margin-bottom:14px">
  <section class="card"><h2>Health score by quarter</h2><p class="hint">0 weak · 100 strong. Not a valuation score and not a buy or sell signal. * ${esc(n.label)} is in progress (mostly October data); "like for like" compares only indicators read in both quarters.</p>${ecoTrend(E)}</section>
  <section class="card"><h2>Macro and micro, side by side</h2><p class="hint">Both on the same 0–100 scale. The dashed last step is the quarter in progress.</p>${ecoMM(E)}</section></div>
  <section class="card" style="margin-bottom:14px"><h2>Macro: 10 indicators of the economy as a whole</h2><p class="hint">Each chart is the indicator's 0–100 score by quarter (dashed line = 50); the big number is its latest reading. Squares below: one per quarter, darker = stronger, dashed = not read yet.</p>${ecoGrid(E,'macro')}</section>
  <section class="card" style="margin-bottom:14px"><h2>Micro: 10 indicators of activity on the ground</h2>${ecoGrid(E,'micro')}</section>
  <section class="card" style="margin-bottom:14px"><h2>Macro readings, quarter by quarter</h2>${ecoTable(E,'macro')}</section>
  <section class="card"><h2>Micro readings, quarter by quarter</h2>${ecoTable(E,'micro')}</section>
  <p class="tag" style="white-space:normal">Each cell: the reading, and its 0–100 score below it. Hover for the source; click to open it. Mostly from the Finance Ministry's Monthly Economic Review. <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/india-economy/README.md" target="_blank" rel="noopener">How it is scored</a></p>`}
/* Indian economy tab: everything open, nothing behind a click. */
function viewEconomy(){const body=econSection();
  return `<div class="tabhead"><div><h1 class="tabt">Indian economy</h1><p class="tabs">How strong the Indian economy is, quarter by quarter: 10 macro and 10 micro indicators on a 0–100 health scale (100 = strong). A separate scale from the board's buy and sell bands.</p></div></div>
  <div class="tabbody">${body||'<p class="hint">No economy data in this build.</p>'}</div>`}
/* ---------- Snapshot: the 2027 test, fixed in advance (research/preregistration-2027). ---------- */
function preregCard(){const P=DATA.prereg;if(!P||!P.hypotheses)return '';
  const st=v=>{const w=String(v||'').toLowerCase();return w.startsWith('pass')?['Passed','var(--b1)']:w.startsWith('fail')?['Failed','var(--b6)']:['Waiting','var(--line-2)']};
  const F=P.freeze||{},bad=(F.unexplained||[]).length,C=P.cohort;
  const fd=d=>{try{return new Date(d+'T00:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'})}catch(e){return d}};
  const rows=P.hypotheses.map(h=>{const [w,c]=st(h.verdict);return `<li class="prh"><span class="prs" style="border-color:${c}">${w}</span><span><b>${esc(h.id)} · ${esc(h.name)}</b><span class="tag" style="white-space:normal;display:block">${esc(h.verdict||'')}</span></span></li>`}).join('');
  const coh=C?`<p class="tag" style="white-space:normal;margin:10px 0 0">Interim, not a verdict: the ${esc(new Date(C.month+'-01T00:00:00').toLocaleDateString('en-GB',{month:'long',year:'numeric'}))} cohort (${C.n} readings frozen ${esc(fd(C.frozen))}) so far shows a rank correlation of ${C.rank_corr>0?'+':''}${C.rank_corr} between score and return. A pass needs it at −0.10 or lower; a month in, it means little.</p>`:'';
  return `<section class="card" style="margin-top:14px"><h2>The 2027 test, fixed in advance</h2>
  <p class="hint" style="white-space:normal">The rules, engines and pass/fail lines were frozen on ${esc(fd(P.frozen))} (fingerprint <code>${esc((P.hash||'').slice(0,12))}</code>). ${bad?`<b>${bad} rule file${bad>1?'s':''} changed without a recorded amendment.</b>`:`No unrecorded changes since${F.amendments?` (${F.amendments} recorded amendment${F.amendments>1?'s':''})`:''}.`} Checked ${esc(fd(P.updated))}.</p>
  <ul class="prl">${rows}</ul>${coh}
  <p class="tag" style="margin:8px 0 0"><a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/preregistration-2027/scoreboard.md" target="_blank" rel="noopener">Full scoreboard</a> · <a href="https://github.com/harshitgsharma-sketch/Asset-Classes/blob/main/research/preregistration-2027/README.md" target="_blank" rel="noopener">The hypotheses and how they are graded</a></p></section>`}
/* ---------- Snapshot: Indian equities first. Other asset classes keep their own tabs. ---------- */
const SNAP_SIZE=new Set(["SEC_NEXT50","SEC_MIDCAP150","SEC_SMALLCAP250","SEC_NIFTY500","SEC_MIDSELECT"]);
function hlRow(i){const p=i.prev3,d=p&&p.score!=null?i.score-p.score:null;
  return `<li class="row" data-id="${i.id}" tabindex="0"><span><b>${esc(shortName(i.name))}</b></span><span class="nw">${chip(i.score)} <b>${i.score.toFixed(0)}</b>${d!=null&&Math.abs(d)>=1?` <span class="tag">${d>0?'+':''}${d.toFixed(0)}</span>`:''}</span></li>`}
function ovSnapshot(){OV_DRAW=[];
  const IN=FULL_ITEMS.filter(i=>!i.wide&&TABS.india.scope(i)&&i.score!=null);
  const idx=IN.filter(i=>i.model==='sectors').sort((a,b)=>a.score-b.score);
  const cheap=idx.filter(i=>i.score<=50).slice(0,6),rich=idx.filter(i=>i.score>65).sort((a,b)=>b.score-a.score).slice(0,6);
  const n=byId.NIFTY50,M=DATA.mood&&DATA.mood.now,nd=n&&n.prev3&&n.prev3.score!=null?n.score-n.prev3.score:null;
  const buyN=idx.filter(i=>i.score<=35).length,accN=idx.filter(i=>i.score>35&&i.score<=50).length;
  const kpi=(l,v,sub,col,attrs='')=>`<div class="kpi" style="border-top-color:${col}"${attrs}><div class="kl">${l}</div><div class="kv2">${v}</div><div class="ks">${sub}</div></div>`;
  const list=(t,h,l,empty)=>`<section class="card"><h2>${t}</h2><p class="hint">${h}</p>${l.length?`<ul class="hlist">${l.map(hlRow).join('')}</ul>`:`<div class="empty">${empty}</div>`}</section>`;
  return `<div class="kpis k3">
    ${n?kpi('Nifty 50',n.score.toFixed(0),`${chip(n.score)}${nd!=null?` <span class="tag">${nd>0?'+':''}${nd.toFixed(1)} since ${esc(monthOf(n.prev3.asof))}</span>`:''}`,bcol(n.score),` role="button" tabindex="0" data-id="NIFTY50"`):''}
    ${M?kpi('Market mood',M.score.toFixed(0),`${moodWord(M.score)} <span class="tag">0 fearful · 100 greedy</span>`,M.score<35?'var(--b2)':M.score<65?'var(--b4)':'var(--b6)'):''}
    ${kpi('Indices in buy bands',`${buyN+accN}<span class="kof"> of ${idx.length}</span>`,`${buyN} Buy · ${accN} Accumulate`,'var(--b2)')}
  </div>
  <h2 class="sech">Indian equity highlights</h2>
  <div class="grid g2 hlgrid">
    ${list('Cheapest indices','Indices in the blue bands, cheapest first.',cheap,'Nothing in a blue band today.')}
    ${list('Richest indices','Above 65: trim territory on the board\'s scale.',rich,'Nothing above 65 today.')}
  </div>
  ${changesCard(i=>TABS.india.scope(i)&&i.model!=='stocks')}
  ${preregCard()}
  <details class="more"><summary>Market mood: how it is built and its history</summary>${moodCard()}</details>
  <p class="tag" style="white-space:normal;margin-top:14px">Playbook levels and stocks are on the Indian equities tab. International, commodities, crypto, fixed income, real estate and the <a href="#economy">Indian economy</a> are on their own tabs.</p>`;
}
/* ---------- Snapshot: what changed, where the models disagree, does the band scale work ---------- */
const BIDX=b=>BANDS.findIndex(x=>x[0]===b);
const monthOf=a=>{const m=/^(\d{4})-(\d{2})/.exec(a||'');return m?['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][+m[2]-1]+' '+m[1]:a};
function changesCard(only){
  const l=FULL_ITEMS.filter(i=>!i.wide&&i.prev3&&i.prev3.score!=null&&(!only||only(i))).map(i=>Object.assign(Object.create(i),{prev:i.prev3}));
  const moved=l.filter(i=>i.prev.band!==i.band).sort((a,b)=>Math.abs(b.score-b.prev.score)-Math.abs(a.score-a.prev.score));
  const big=l.filter(i=>i.prev.band===i.band&&Math.abs(i.score-i.prev.score)>=5).sort((a,b)=>Math.abs(b.score-b.prev.score)-Math.abs(a.score-a.prev.score)).slice(0,8);
  const row=i=>{const d=i.score-i.prev.score,dir=BIDX(i.band)<BIDX(i.prev.band)?'cheaper':'richer';
    return `<tr class="row" data-id="${i.id}" tabindex="0" style="display:table-row"><td><b>${esc(shortName(i.name))}</b> ${only?'':`<span class="tag">${esc(TABS[tabOf(i)].t)}</span>`}</td><td><span class="nw">${chip(i.prev.score)} <span class="tag">${i.prev.score}</span></span> → <span class="nw">${chip(i.score)} <span class="tag">${i.score}</span></span></td><td class="nw" style="text-align:right"><b>${d>0?'+':''}${d.toFixed(1)}</b></td><td class="tag mh">${i.prev.band!==i.band?(dir==='cheaper'?'moved toward buy':'moved toward sell'):''} · since ${esc(monthOf(i.prev.asof))}</td></tr>`};
  const n=l.length;
  return `<section class="card" style="margin-bottom:14px"><h2>What changed over the last 3 months</h2>
    <p class="hint">Each reading against its oldest score from the last 3 months: band changes first, then the largest moves within a band (5 points or more).${only?'':` ${n} readings have a previous score to compare with.`}</p>
    ${moved.length?`<div class="tscroll"><table class="st"><thead><tr><th>Reading</th><th>Was → now</th><th style="text-align:right">Change</th><th class="mh"></th></tr></thead><tbody>${moved.map(row).join('')}</tbody></table></div>`:'<div class="empty">No reading changed band in the last 3 months.</div>'}
    ${big.length?`<h3>Big moves within a band</h3><div class="tscroll"><table class="st"><tbody>${big.map(row).join('')}</tbody></table></div>`:''}</section>`}
const AC_REIT=()=>{const r=FULL_ITEMS.filter(i=>i.model==='reits').map(i=>i.score).sort((a,b)=>a-b);return r.length?r[Math.floor(r.length/2)]:null};
function disagreeCard(){
  const BK={Timing:'timing',Filter:'the macro filter',Macro:'macro',Currency:'the currency outlook'};
  const rows=(DATA.assetClasses||[]).map(a=>{const it=byId[AC_ITEM[a.id]],full=a.own!=null?a.own:a.id==='REIT'?AC_REIT():it?it.score:null;
    if(full==null||a.score==null)return null;const gap=full-a.score;
    let why='';if(it&&it.buckets){const c=Object.entries(it.buckets).filter(([k,v])=>BK[k]&&v!=null&&Math.sign(v-a.score)===Math.sign(gap)&&Math.abs(v-a.score)>=10).sort((x,y)=>Math.abs(y[1]-a.score)-Math.abs(x[1]-a.score));
      why=c.length?c.slice(0,2).map(([k,v])=>`${BK[k]} (${Math.round(v)})`).join(' and ')+` ${gap<0?'pull':'push'}${c.length>1?'':'es'.slice(gap<0?1:0)} it ${gap<0?'cheaper':'richer'}`:'the full model weighs valuation differently'}
    else if(a.id==='REIT')why=gap<0?'price-to-NAV discounts make single trusts look cheaper than yield alone':'trust-level premiums to NAV';
    return {a,it,full,gap,why}}).filter(r=>r&&Math.abs(r.gap)>=5).sort((x,y)=>Math.abs(y.gap)-Math.abs(x.gap));
  if(!rows.length)return '';
  return `<section class="card" style="margin-bottom:14px"><h2>Where the two models disagree</h2>
    <p class="hint">The asset-class model looks only at valuation over five years. Each dedicated model adds timing and macro. A big gap means value says one thing and timing another: usually a reason to stage entries rather than skip them.</p>
    <div class="tscroll"><table class="st"><thead><tr><th>Asset class</th><th style="text-align:right">Valuation only</th><th style="text-align:right">Full model</th><th style="text-align:right">Gap</th><th class="mh">Why</th></tr></thead><tbody>
    ${rows.map(r=>`<tr${r.it?` class="row" data-id="${r.it.id}" tabindex="0" style="display:table-row"`:''}><td><b>${esc(shortName(r.a.name))}</b></td>${hc(r.a.score,`<b>${r.a.score.toFixed(0)}</b>`)}${hc(r.full,`<b>${Math.round(r.full)}</b>`)}<td style="text-align:right" class="nw"><b>${r.gap>0?'+':''}${r.gap.toFixed(0)}</b></td><td class="tag mh" style="white-space:normal">${esc(r.why)}</td></tr>`).join('')}</tbody></table></div></section>`}
function btTable(by,H,noIQR){return `<table class="st"><thead><tr><th>Band that month</th><th style="text-align:right">Median return, next ${H} m</th><th style="text-align:right">Rose</th>${noIQR?'':'<th style="text-align:right" class="mh">Middle half</th>'}<th style="text-align:right">Months</th></tr></thead><tbody>
  ${by.map(r=>{const b=BANDS[BIDX(r.band)];return `<tr><td class="nw"><span class="chip"><span class="sw" aria-hidden="true" style="background:var(${b[3]})"></span>${r.band}</span></td>${r.n?`<td style="text-align:right"><b style="color:${r.median>=0?'var(--b1)':'var(--b6)'}">${fmtPct(r.median)}</b></td><td style="text-align:right">${pct(r.hit)}</td>${noIQR?'':`<td style="text-align:right" class="mh tag">${fmtPct(r.p25)} to ${fmtPct(r.p75)}</td>`}<td style="text-align:right">${r.n}${r.assets?` <span class="tag">· ${r.assets} asset${r.assets>1?'s':''}</span>`:''}</td>`:`<td colspan="${noIQR?3:4}" class="tag">no months in this band</td>`}</tr>`}).join('')}</tbody></table>`}
let btH='12';
function backtestCard(){const B=DATA.backtest;if(!B||!B.by_band)return '';
  return `<section class="card" style="margin-bottom:14px"><div class="cardhead"><div><h2>Does the scale work? Price after each band</h2>
    <p class="hint">Every month from ${esc(B.from)} to ${esc(B.to)} for the ${B.assets.length} readings with a score history (gold, Nifty 50, commodities, crypto), grouped by the band it was in, then the price change over the next ${btH} months (in USD for commodities and crypto, index points for the Nifty).</p></div>
    <span class="seg" id="btseg">${B.horizons.map(h=>`<button data-v="${h}" class="${String(h)===btH?'on':''}" aria-pressed="${String(h)===btH}">${h} months</button>`).join('')}</span></div>
    <div class="tscroll">${btTable(B.by_band[btH],btH)}</div>
    <div class="note warn" style="white-space:normal"><b>Read with care.</b> Scores before Nov 2026 were reconstructed after the fact, so this is an in-sample check, not a true out-of-sample back-test; the windows overlap, and 2021–26 is one cycle. It shows the scale points the right way; it does not prove the size of the edge. Prices only, before tax and costs.</div></section>`}
/* ---------- market mood: 0 fearful .. 100 greedy ---------- */
const moodWord=v=>v<35?'Fearful':v<50?'Cautious':v<65?'Confident':'Greedy';
function moodCard(){const M=DATA.mood;if(!M||!M.now)return '';const v=M.now.score,h=M.history||[];
  const W=260,cx=130,cy=118,r=96,ang=x=>Math.PI*(1-x/100),pt=(x,rr)=>[cx+rr*Math.cos(ang(x)),cy-rr*Math.sin(ang(x))];
  const arc=(a,b,col)=>{const [x1,y1]=pt(a,r),[x2,y2]=pt(b,r);return `<path d="M${x1.toFixed(1)},${y1.toFixed(1)} A${r},${r} 0 0 1 ${x2.toFixed(1)},${y2.toFixed(1)}" stroke="${col}" stroke-width="16" fill="none"/>`};
  const [nx,ny]=pt(v,r-24);
  let dial=`<svg viewBox="0 0 ${W} 140" style="width:100%;max-width:280px;height:auto" role="img" aria-label="Market mood ${v.toFixed(0)} of 100, ${moodWord(v)}">${arc(0,35,'var(--b2)')}${arc(35.5,49.5,'var(--b3)')}${arc(50.5,64.5,'var(--b4)')}${arc(65,100,'var(--b6)')}
    <line x1="${cx}" y1="${cy}" x2="${nx.toFixed(1)}" y2="${ny.toFixed(1)}" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"/><circle cx="${cx}" cy="${cy}" r="6" fill="var(--ink)"/>
    <text x="${cx}" y="${cy+20}" text-anchor="middle" style="font-size:22px;font-weight:600;fill:var(--ink)">${v.toFixed(0)}</text><text x="14" y="136">Fearful</text><text x="${W-14}" y="136" text-anchor="end">Greedy</text></svg>`;
  const HW=520,HH=120,L=26,T=6,B=18,X=k=>L+k*(HW-L-6)/Math.max(1,h.length-1),Y=x=>T+(100-x)/100*(HH-T-B);
  let hs=`<svg viewBox="0 0 ${HW} ${HH}" style="width:100%;height:auto" role="img" aria-label="Market mood by month since ${h.length?h[0][0]:''}"><rect x="${L}" y="${Y(100)}" width="${HW-L-6}" height="${Y(65)-Y(100)}" fill="var(--b6)" opacity=".1"/><rect x="${L}" y="${Y(35)}" width="${HW-L-6}" height="${Y(0)-Y(35)}" fill="var(--b2)" opacity=".1"/>`;
  [35,50,65].forEach(x=>hs+=`<text x="${L-4}" y="${Y(x)+4}" text-anchor="end" style="font-size:10px">${x}</text>`);
  h.forEach(([m],k)=>{if(m.endsWith('-01'))hs+=`<text x="${X(k)}" y="${HH-4}" text-anchor="middle" style="font-size:10px">${m.slice(0,4)}</text>`});
  hs+=`<path d="${h.map(([,x],k)=>(k?'L':'M')+X(k).toFixed(1)+','+Y(x).toFixed(1)).join('')}" fill="none" stroke="var(--ink)" stroke-width="1.6"/></svg>`;
  const parts=Object.entries(M.now.parts||{}).filter(([,x])=>x!=null);
  const peak=h.reduce((a,b)=>b[1]>a[1]?b:a,h[0]||['',0]),low=h.reduce((a,b)=>b[1]<a[1]?b:a,h[0]||['',0]);
  return `<section class="card" style="margin-bottom:14px"><div class="cardhead"><div><h2>Market mood: ${moodWord(v)}</h2><p class="hint">How stretched the market is, from readings the board already has: the Nifty 50's valuation score, money pouring into thematic funds, and how many readings are rich rather than cheap. 0 = fearful (usually a better time to buy), 100 = greedy. Context, not a signal on its own.</p></div></div>
    <div class="mood"><div>${dial}<div class="kv" style="margin-top:6px">${parts.map(([k,x])=>`<div>${esc(k)}</div><div><b>${Math.round(x)}</b></div>`).join('')}</div>${M.now.stretched&&M.now.stretched.length?`<div class="tag" style="white-space:normal;margin-top:6px">Stretched or parabolic now: ${esc(M.now.stretched.join(', '))}</div>`:''}</div>
    <div><div class="tag" style="margin-bottom:4px">By month since ${esc(h.length?h[0][0]:'')} · high ${Math.round(peak[1])} (${esc(peak[0])}) · low ${Math.round(low[1])} (${esc(low[0])})</div>${hs}<div class="tag" style="white-space:normal">Before Nov 2026 the scores behind it are reconstructed; thematic-fund data starts in 2019 and lags by a month.</div></div></div></section>`}
/* ---------- live track record: only scores made at the time ---------- */
function trackCard(){const T=DATA.track;if(!T||!T.rows||!T.rows.length)return '';
  const yr=T.first?`${+T.first.slice(0,4)+1}-${T.first.slice(5)}`:'';
  return `<section class="card" style="margin-bottom:14px"><h2>Live track record</h2>
    <p class="hint">Only scores recorded at the time, not rebuilt afterwards: the honest test, and it starts small. ${T.rows.length} live score${T.rows.length>1?'s':''} since ${esc(T.first)}; the first 12-month results arrive in ${esc(yr)}. Price change so far, in USD (Nifty in points).</p>
    <div class="tscroll"><table class="st"><thead><tr><th>Reading</th><th>Scored</th><th>Score then</th><th style="text-align:right" class="mh">Price then</th><th style="text-align:right" class="mh">Now</th><th style="text-align:right">Change so far</th></tr></thead><tbody>
    ${T.rows.map(r=>`<tr class="row" data-id="${r.id}" tabindex="0" style="display:table-row"><td><b>${esc(shortName(r.name))}</b></td><td class="nw">${esc(r.month)}</td><td class="nw">${chip(r.score)} <span class="tag">${r.score}</span></td><td class="mh" style="text-align:right">${(+r.px0).toLocaleString('en-IN',{maximumFractionDigits:2})}</td><td class="mh" style="text-align:right">${(+r.px1).toLocaleString('en-IN',{maximumFractionDigits:2})}</td><td style="text-align:right"><b style="color:${r.ret>=0?'var(--b1)':'var(--b6)'}">${fmtPct(r.ret,1)}</b></td></tr>`).join('')}</tbody></table></div>
    <p class="tag" style="white-space:normal;margin-top:6px">Each new monthly run adds rows. A few weeks of price moves say nothing yet; read this once rows are a year old.</p></section>`}
/* ---------- price-only check for the sectors and global models ---------- */
function proxyCard(){const P=DATA.proxy_backtest;if(!P||(!P.sectors&&!P.global))return '';
  const blk=(k,t)=>{const x=P[k];if(!x)return '';return `<div><h3 style="margin-top:6px">${t}</h3><p class="tag" style="white-space:normal">${x.indices} indices, ${x.n} months; ${esc(x.measure)}.</p><div class="tscroll">${btTable(x.by_band,12,true)}</div></div>`};
  return `<section class="card" style="margin-bottom:14px"><h2>Sectors and global markets: price-only check</h2>
    <p class="hint">These models have no score history, and their valuation inputs (P/E, CAPE) have no free 10-year record, so only the part built from prices can be tested: the same indicators, anchors and weights the models use (relative returns for sectors; moving averages, RSI and returns against world stocks for markets), on 10 years of daily prices.</p>
    <div class="grid g2">${blk('sectors','Nifty sector indices, against the Nifty 50')}${blk('global','Global indices, own return')}</div>
    <div class="note warn" style="white-space:normal"><b>What it showed in Nov 2026.</b> The sector price signals point the right way only weakly (Exit months lagged the Nifty; the cheap end beat it by a little). The global price signals do not line up with later returns at all; Trim months did about as well as Buy months. So for these two models, the valuation inputs have to carry the call; the price-based parts are not an edge on their own. Not a test of the full models.</div></section>`}
