/* Entry/Exit Board service worker: network first, so the board is always current when online;
   the last good copy of the page, script and data is served when offline. Same-origin GETs only. */
const CACHE='eeb-v4';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(CACHE).then(c=>c.addAll(['./','index.html','js/1-core.js','js/2-trends-notes.js','js/3-drawer.js','js/4-tabs.js','js/5-snapshot.js','js/6-views.js','js/7-panel.js','js/8-portfolio.js','js/9-router.js','lab.js','playbook.js','data/signals.json','data/lab.json','icon.svg','manifest.webmanifest']).catch(()=>{})))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith(fetch(r).then(res=>{
    if(res.ok){const copy=res.clone();const key=u.origin+u.pathname;caches.open(CACHE).then(c=>c.put(key,copy))}
    return res}).catch(()=>caches.match(u.origin+u.pathname).then(m=>m||caches.match(r,{ignoreSearch:true}))))});
