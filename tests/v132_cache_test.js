const fs=require('fs'),vm=require('vm'),{webcrypto}=require('crypto');
global.crypto=webcrypto;
class Bucket{
 constructor(){this.data=new Map()}
 async match(key){const r=this.data.get(typeof key==='string'?key:key.url);return r?.clone()}
 async put(key,r){const k=typeof key==='string'?key:key.url;this.data.set(k,new Response(await r.arrayBuffer(),{headers:r.headers,status:r.status}))}
 async keys(){return [...this.data.keys()].map(url=>new Request(url))}
 async delete(key){return this.data.delete(typeof key==='string'?key:key.url)}
}
const buckets=new Map();
global.caches={open:async n=>{if(!buckets.has(n))buckets.set(n,new Bucket());return buckets.get(n)},keys:async()=>[...buckets.keys()],delete:async n=>buckets.delete(n)};
vm.runInThisContext(fs.readFileSync('web/resource_cache.js','utf8'));
const P=global.PWResourceCache,root='https://test.invalid/Painted-Worlds/';
const assert=(ok,msg)=>{if(!ok)throw Error(msg);console.log("PASS",msg)};
let seed=42;const bytes=new Uint8Array(4500000);for(let i=0;i<bytes.length;i++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;bytes[i]=seed>>>24}
async function make(data,version){
 const name='game-v'+version+'.pck',chunks=[],files=new Map();
 for(const [a,b] of P.ranges(data)){const part=data.subarray(a,b),hash=await P.digest(part);chunks.push({hash,size:part.length});files.set(root+"chunks/"+hash+".bin",part)}
 const cfg={root,game:"painted-worlds-game-"+version,runtime:"painted-worlds-engine-4.8-test",engine:["engine.wasm"],assets:[name],manifest:{name,size:data.length,hash:await P.digest(data),chunks}};
 files.set(root+name,data);files.set(root+"engine.wasm",new Uint8Array([0,97,115,109]));
 return{cfg,files};
}
(async()=>{
 const x=await make(bytes,1);let draws=0,network=async r=>{const f=x.files.get(typeof r==="string"?r:r.url);if(!f)return new Response("",{status:404});draws+=f.length;return new Response(f)};
 let r=await P.get(root+x.cfg.manifest.name,x.cfg,network);assert((await P.digest(new Uint8Array(await r.arrayBuffer())))===x.cfg.manifest.hash,"cold pack reconstructed exactly");
 assert(draws===bytes.length,"cold fetch downloads actual pack bytes once");
 await (await P.get(root+"engine.wasm",x.cfg,network)).arrayBuffer();
 let before=draws;r=await P.get(root+x.cfg.manifest.name+"?v=1",x.cfg,network);await r.arrayBuffer();
 assert(draws===before,"hot reload downloads zero PCK bytes");
 const updated=bytes.slice();updated.fill(73,1300000,1300200);
 const y=await make(updated,2);draws=0;network=async r=>{const f=y.files.get(typeof r==="string"?r:r.url);if(!f)return new Response("",{status:404});draws+=f.length;return new Response(f)};
 r=await P.get(root+y.cfg.manifest.name,y.cfg,network);assert((await P.digest(new Uint8Array(await r.arrayBuffer())))===y.cfg.manifest.hash,"updated pack reconstructed exactly");
 assert(draws<updated.length/2,"incremental update reuses unchanged bytes "+draws+" / "+updated.length);
 before=draws;await(await P.get(root+"engine.wasm",y.cfg,network)).arrayBuffer();assert(before===draws,"shared engine not downloaded again");
 assert(await P.cleanup(y.cfg),"cleanup only after full valid pack and engine");
 const z=await make(bytes,3);await caches.delete("painted-worlds-game-2");await caches.delete("painted-worlds-game-1");for(const n of await caches.keys())if(n.startsWith("painted-worlds-chunks-v1-"))await caches.delete(n);let fallback=false;
 r=await P.get(root+z.cfg.manifest.name,z.cfg,async url=>{if(String(url).includes("/chunks/"))return new Response("bad",{status:404});fallback=true;return new Response(bytes)});
 assert(fallback&&await P.digest(new Uint8Array(await r.arrayBuffer()))===z.cfg.manifest.hash,"missing chunk safely falls back to full pack");
 const q=await make(updated,4);for(const n of await caches.keys())if(n.startsWith("painted-worlds-game-"))await caches.delete(n);
 let wire=0;const bad=root+"chunks/"+q.cfg.manifest.chunks[0].hash+".bin";
 r=await P.get(root+q.cfg.manifest.name,q.cfg,async url=>{const k=String(url);if(k===bad||k.endsWith(".pck"))return new Response("",{status:503});const data=q.files.get(k);wire+=data.length;return new Response(data)});
 assert(r.status===503,"interrupted download reports failure rather than a corrupt pack");
 wire=0;r=await P.get(root+q.cfg.manifest.name,q.cfg,async url=>{const data=q.files.get(String(url));wire+=data.length;return new Response(data)});
 assert(await P.digest(new Uint8Array(await r.arrayBuffer()))===q.cfg.manifest.hash&&wire<updated.length,"retry reuses already downloaded chunks");
})().catch(e=>{console.error(e);process.exitCode=1})
