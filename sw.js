/* My Disco hors connexion : la page s'ouvre tout de suite depuis l'iPhone, puis se met à jour derrière.
   Seules la page, les polices et les pochettes sont gardées. Jamais les réponses de l'API Spotify ni la connexion. */
const PAGES="md-page-1",IMGS="md-img-1",FONTS="md-font-1",KEEP=[PAGES,IMGS,FONTS],HOME=new URL("./",self.location).pathname,MAX=500;
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith("md-")&&!KEEP.includes(k))await caches.delete(k);await self.clients.claim()})()));
/* on ne garde qu'une vraie page My Disco, pas une erreur ni le portail d'un wifi d'hôtel */
async function pull(ms){const ac=new AbortController(),t=setTimeout(()=>ac.abort(),ms);try{const r=await fetch(HOME+"?sw="+Date.now(),{cache:"no-store",signal:ac.signal});if(!r.ok)throw 0;const b=await r.text();if(!b.includes('const VER="'))throw 0;const o=()=>new Response(b,{headers:{"content-type":"text/html; charset=utf-8"}});await(await caches.open(PAGES)).put(HOME,o());return o()}finally{clearTimeout(t)}}
async function page(e,u){const c=await(await caches.open(PAGES)).match(HOME);if(c&&!u.search){e.waitUntil(pull(15e3).catch(()=>{}));return c}try{return await pull(c?5e3:2e4)}catch{return c||fetch(e.request)}}
async function first(name,req,go,max){const C=await caches.open(name),h=await C.match(req.url);if(h)return h;const r=await go();if(r.ok&&r.type!=="opaque"){await C.put(req.url,r.clone());if(max&&Math.random()<.05){const K=await C.keys();for(const k of K.slice(0,Math.max(0,K.length-max)))await C.delete(k)}}return r}
self.addEventListener("fetch",e=>{const q=e.request;if(q.method!=="GET")return;const u=new URL(q.url);
 if(q.mode==="navigate"&&u.origin===self.location.origin&&(u.pathname===HOME||u.pathname===HOME+"index.html"))return e.respondWith(page(e,u));
 if(u.hostname==="i.scdn.co")return e.respondWith(first(IMGS,q,()=>fetch(q.url,{mode:"cors",credentials:"omit"}).catch(()=>fetch(q)),MAX));
 if(u.hostname==="fonts.googleapis.com"||u.hostname==="fonts.gstatic.com")return e.respondWith(first(FONTS,q,()=>fetch(q.url,{mode:"cors",credentials:"omit"}).catch(()=>fetch(q))))});
