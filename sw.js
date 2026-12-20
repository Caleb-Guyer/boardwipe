"use strict";
// This worker handles public game resources in this repo only. Never intercept
// score submissions, account data or other GitHub Pages projects on this host.
const root=self.registration.scope, absolute=file=>new URL(file,root).href;
const shell=["./static/ArchivoBlack-Regular-dd9a89a019b4849f.ttf","./static/icon-7b4828a54917365f.png","./static/pencil-9a283b285b3bc1cc.webp","./static/touch-a7d11bc79346c35a.png","./static/boardwipe-192-any-fbdeaff8a7b26f7c.png","./static/boardwipe-512-any-9d82d250300122dd.png","./static/boardwipe-512-maskable-cbf445587ab39d6e.png","./manifest.webmanifest","./static/board-1402ad8d9952e48d.css","./static/layouts-258961996cf86cae.js","./static/app-ebec442e60211b75.js"].map(absolute), categories=["./static/animals-fd90a2322665acf9.js","./static/sports-eddcd831ad4b48c8.js","./static/games-32d0f8babc2abe91.js","./static/movies-81578d5753170bbb.js","./static/countries-c285f222f2320ab8.js","./static/instruments-c4f5e8fa8d638fa6.js","./static/pokemon-63c5317de542f827.js","./static/onepiece-6cb479ef81e70622.js","./static/foods-2d96ab33c479163e.js","./static/artists-c2cf2d84a1b81cf5.js","./static/tv-88837c28df0348ec.js","./static/people-d25f6613a5d289f8.js"].map(absolute);
const index=absolute("./index.html"), assets=new Set([...shell,...categories]);
const release="47888352df53d07c";
const prefix="boardwipe:"+root+":", page=prefix+release, shared=prefix+"static";
const manifest=absolute("./manifest.webmanifest");
const pending=new Map();
const keyFor=url=>url.replace(/-[a-f0-9]{16}\.js$/,".js");
async function asset(url) {
  const cache=await caches.open(url===manifest?page:shared);
  const hit=await cache.match(url);
  if(hit)return hit;
  let request=pending.get(url);
  if(!request) {
    request=(async()=>{
      const r=await fetch(url,{cache:url===manifest?"reload":"force-cache"});
      if(r.ok&&!r.redirected)await cache.put(url,r.clone());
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
    if(!source.includes('id="boardwipe-release" content="'+release+'"') ||
       !shell.filter(file=>file.endsWith(".js")).every(url=>source.includes(url.split("/").pop())))throw Error("Waiting for release");
    const meta=await files[shell.indexOf(manifest)].clone().json();
    if(!meta.icons?.every(icon=>assets.has(absolute(icon.src))))throw Error("Waiting for app icons");
    // Only refresh packs already saved on this device. If the upgrade is
    // interrupted, keep the previous working offline release in control.
    const stored=new Set((await (await caches.open(shared)).keys()).map(r=>keyFor(r.url)));
    for(const url of categories){
      if(!stored.has(keyFor(url)))continue;
      const r=await asset(url);
      if(!r.ok||r.redirected)throw Error("Waiting for category update");
    }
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
  const port=event.ports?.[0];
  if(port && event.data?.type==="boardwipe-release"){
    port.postMessage({release});
    return;
  }
  if(port && event.data?.type==="boardwipe-offline"){
    // Only expose the current public category assets to the requesting app.
    event.waitUntil((async()=>{
      const cache=await caches.open(shared);
      const file=event.data.file;
      if(file!==undefined){
        const url=absolute(file);
        if(!categories.includes(url))throw Error("Unknown pack");
        const r=await asset(url);
        if(!r.ok||r.redirected)throw Error("Pack unavailable");
      }
      const saved=new Set((await cache.keys()).map(r=>r.url));
      port.postMessage({files:categories,saved:categories.filter(url=>saved.has(url))});
    })().catch(()=>port.postMessage({failed:true})));
    return;
  }
  const url=event.data?.asset;
  if(typeof url==="string"&&categories.includes(absolute(url)))event.waitUntil(asset(absolute(url)).catch(()=>{}));
});
async function navigate(req) {
  // An installed release contains the verified HTML and its matching assets.
  // The browser updates the worker separately. No connection timeout on launch.
  const saved=await caches.open(page).then(cache=>cache.match(index)).catch(()=>null);
  return saved || fetch(req);
}
self.addEventListener("fetch",event=>{
  const r=event.request;
  if(r.method!=="GET")return;
  if(assets.has(r.url))event.respondWith(asset(r.url).catch(()=>fetch(r)));
  else if(r.mode==="navigate"){
    // A reload can include the current board or invite in the fragment.
    // Resolve only the two known page paths and never cache the fragment.
    const path=r.url.split("#",1)[0];
    if(path===root||path===index)event.respondWith(navigate(r));
  }
});
