/* Faheem AI Studio service worker: app offline khulti hai, naya version online milte hi aa jata hai */
const CACHE='faheem-studio-v8'; /* v2026.12.31: Kimi Chat, deep links, fonts */
const SHELL=['./','./index.html','./classic.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./maskable-512.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin) return; // APIs (Kimi, Gemini, Pollinations) seedha network par
  e.respondWith(fetch(e.request).then(r=>{ if(r.ok&&!u.search){ /* ?prompt=... wale URL cache nahi (niji text) */const c=r.clone(); caches.open(CACHE).then(x=>x.put(e.request,c));} return r; })
    .catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('./index.html'))));
});
