// lists every built file and writes dist/sw.js: the whole game is stored on install, then served from the phone
import fs from 'node:fs'; import path from 'node:path'; import { createHash } from 'node:crypto';
const D = new URL('../dist/', import.meta.url).pathname, all = []; const walk = (d) => { for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); if (f.isDirectory()) walk(p); else if (f.name !== 'sw.js') all.push(p); } }; walk(D);
const files = Object.fromEntries(all.sort().map((p) => ['./' + path.relative(D, p), createHash('sha1').update(fs.readFileSync(p)).digest('hex').slice(0, 10)])); const ver = createHash('sha1').update(JSON.stringify(files)).digest('hex').slice(0, 10);
fs.writeFileSync(path.join(D, 'sw.js'), `const V='saltglass-${ver}',F=${JSON.stringify(files)};
const key=(u)=>new URL(u,self.registration.scope).href;
self.addEventListener('install',(e)=>e.waitUntil((async()=>{const c=await caches.open(V),olds=(await caches.keys()).filter(k=>k.startsWith('saltglass-')&&k!==V);const L=Object.entries(F);let i=0;
const one=async()=>{while(i<L.length){const [f,h]=L[i++],u=key(f);let r=null;for(const o of olds){const m=await(await caches.open(o)).match(u+'?h='+h);if(m){r=m;break}}if(!r){r=await fetch(u,{cache:'no-cache'});if(!r.ok)throw new Error(f)}await c.put(u+'?h='+h,r)}};await Promise.all([1,2,3,4].map(one))})()));
self.addEventListener('activate',(e)=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('saltglass-')&&k!==V)await caches.delete(k);await self.clients.claim()})()));
self.addEventListener('message',(e)=>{if(e.data==='go')self.skipWaiting()});
self.addEventListener('fetch',(e)=>{if(e.request.method!=='GET')return;const u=new URL(e.request.url),s=self.registration.scope;if(!u.href.startsWith(s))return;let f='./'+decodeURIComponent(u.href.slice(s.length).split(/[?#]/)[0]);if(f==='./')f='./index.html';if(!F[f])return;e.respondWith(caches.open(V).then(c=>c.match(key(f)+'?h='+F[f])).then(r=>r||fetch(e.request)))});
`); const mb = all.reduce((a, p) => a + fs.statSync(p).size, 0) / 1048576; console.log(`sw.js: ${all.length} files, ${mb.toFixed(1)} MB, version ${ver}`);
