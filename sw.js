// Keeps a copy of the game on the device so it also runs without a connection
const NAME='kerbline-e9a6612d07cc',FILES=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(NAME).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('kerbline-')&&n!==NAME).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
// newest copy first, the saved one when there is no signal
// a weak signal gets three seconds, then the saved game opens anyway
self.addEventListener('fetch',e=>{ if(e.request.method!=='GET'||e.request.url.includes('/sw.js')||new URL(e.request.url).origin!==location.origin) return;
  const saved=()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||(e.request.mode==='navigate'?caches.match('index.html'):undefined));
  if(!navigator.onLine) return e.respondWith(saved().then(r=>r||fetch(e.request))); // no connection at all: open the saved game at once
  const net=fetch(e.request,{cache:'no-cache'}).then(async r=>{ if(r.ok){ const c=r.clone(); e.waitUntil(caches.open(NAME).then(x=>x.put(e.request,c))); return r; } return await saved()||r; });
  const slow=new Promise(k=>setTimeout(k,3000)).then(saved).then(r=>r||net);
  e.respondWith(Promise.race([net,slow]).catch(()=>saved().then(r=>r||Response.error()))); });
