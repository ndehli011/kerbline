// Keeps a copy of the game on the device so it also runs without a connection
const NAME='kerbline-000000000000',FILES=['./','index.html',/*BUILT*/'manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(NAME).then(c=>Promise.all(FILES.map(async f=>{ const fixed=/\?v=|^fonts/.test(f),had=fixed&&await caches.match(f); return had?c.put(f,had):c.add(new Request(f,{cache:fixed?'default':'reload'})); }))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n==='models-kerbline'||n.startsWith('kerbline-')&&n!==NAME).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
// files with a version in their name never change, so the saved copy is used at once. For the rest: newest copy first,
// but a weak signal gets three seconds and no signal none at all, then the saved game opens anyway
self.addEventListener('fetch',e=>{ const q=e.request; if(q.method!=='GET'||q.url.includes('/sw.js')||new URL(q.url).origin!==location.origin) return;
  const keep=r=>{ if(r.ok){ const c=r.clone(); e.waitUntil(caches.open(NAME).then(x=>x.put(q,c))); } return r; };
  if(/\?v=|\/fonts\//.test(q.url)) return e.respondWith(caches.match(q).then(r=>r||fetch(q).then(keep)));
  const saved=()=>caches.match(q,{ignoreSearch:true}).then(r=>r||(q.mode==='navigate'?caches.match('index.html'):undefined));
  if(!navigator.onLine) return e.respondWith(saved().then(r=>r||fetch(q)));
  const net=fetch(q,{cache:'no-cache'}).then(async r=>r.ok?keep(r):await saved()||r), slow=new Promise(k=>setTimeout(k,3000)).then(saved).then(r=>r||net);
  e.respondWith(Promise.race([net,slow]).catch(()=>saved().then(r=>r||Response.error()))); });
