"use strict";
// This worker handles public game resources in this repo only. Never intercept
// score submissions, account data or other GitHub Pages projects on this host.
const root=self.registration.scope, absolute=file=>new URL(file,root).href;
const shell=["./static/ArchivoBlack-Regular-dd9a89a019b4849f.ttf","./static/icon-7b4828a54917365f.png","./static/pencil-9a283b285b3bc1cc.webp","./static/board-0801b9376f478d2b.css","./static/layouts-e6d97cabc027e4a7.js","./static/app-7aba3d133934ae67.js"].map(absolute), categories=["./static/animals-fd90a2322665acf9.js","./static/sports-eddcd831ad4b48c8.js","./static/games-32d0f8babc2abe91.js","./static/movies-81578d5753170bbb.js","./static/countries-c285f222f2320ab8.js","./static/instruments-c4f5e8fa8d638fa6.js","./static/pokemon-63c5317de542f827.js","./static/onepiece-906f146341591470.js","./static/foods-2d96ab33c479163e.js","./static/artists-c2cf2d84a1b81cf5.js","./static/tv-88837c28df0348ec.js","./static/people-d25f6613a5d289f8.js"].map(absolute);
const index=absolute("./index.html"), assets=new Set([...shell,...categories]);
const prefix="boardwipe:"+root+":", page=prefix+"d2c2e663b26cdf5e", shared=prefix+"static";
const pending=new Map();
async function asset(url) {
  const cache=await caches.open(shared);
  const hit=await cache.match(url);
  if(hit)return hit;
  let request=pending.get(url);
  if(!request) {
    request=(async()=>{
      const r=await fetch(url,{cache:"force-cache"});
      if(r.ok&&!r.redirected)await cache.put(url,r.clone()).catch(()=>{});
      return r;
    })().finally(()=>pending.delete(url));
    pending.set(url,request);
  }
  return (await request).clone();
}
self.addEventListener("install",event=>{
  event.waitUntil((async()=>{
    const cache=await caches.open(page);
    const [html,...files]=await Promise.all([fetch(index,{cache:"reload"}),...shell.map(asset)]);
    if(!html.ok||html.redirected||files.some(file=>!file.ok))throw Error("Incomplete release");
    const source=await html.clone().text();
    if(!shell.filter(file=>file.endsWith(".js")).every(url=>source.includes(url.split("/").pop())))throw Error("Waiting for release");
    await cache.put(index,html);
    await self.skipWaiting();
  })());
});
self.addEventListener("activate",event=>{
  event.waitUntil((async()=>{
    const keys=await caches.keys();
    await Promise.all(keys.filter(k=>k.startsWith(prefix)&&k!==shared&&k!==page).map(k=>caches.delete(k)));
    const cache=await caches.open(shared);
    await Promise.all((await cache.keys()).filter(r=>!assets.has(r.url)).map(r=>cache.delete(r)));
    await self.clients.claim();
  })());
});
self.addEventListener("message",event=>{
  const url=event.data?.asset;
  if(typeof url==="string"&&categories.includes(absolute(url)))event.waitUntil(asset(absolute(url)).catch(()=>{}));
});
async function navigate(req) {
  // Never replace the offline copy with a mixed or partially published release.
  const fallback=caches.open(page).then(cache=>cache.match(index)).catch(()=>null);
  const fresh=fetch(req).catch(()=>null);
  const response=await Promise.race([fresh,new Promise(resolve=>setTimeout(()=>resolve(null),3000))]);
  return response?.ok?response:(await fallback)||(await fresh)||Response.error();
}
self.addEventListener("fetch",event=>{
  const r=event.request;
  if(r.method!=="GET")return;
  if(assets.has(r.url))event.respondWith(asset(r.url).catch(()=>fetch(r)));
  else if(r.mode==="navigate"&&(r.url===root||r.url===index))event.respondWith(navigate(r));
});
