const fs=require('node:fs/promises');const assert=require('node:assert/strict');const path=require('node:path');
const {Miniflare,Response,convertV4MiniflareOptions}=require(process.env.MINIFLARE_MODULE || 'miniflare');
(async()=>{
const root=process.argv[2]; const plan=JSON.parse(await fs.readFile(process.argv[3],'utf8')); const key='a'.repeat(64);
const mf=new Miniflare(convertV4MiniflareOptions({host:'127.0.0.1',modules:true,scriptPath:path.join(__dirname,'worker-candidat.mjs'),compatibilityDate:process.env.WORKERD_COMPAT_DATE || '2026-12-06',bindings:{REVIEW_KEY:key,REVIEW_SHARE_KEY:'b'.repeat(64)},serviceBindings:{async ASSETS(req){const p=new URL(req.url).pathname;if(p.startsWith('/__candidat/')){try{return new Response(req.method==='HEAD'?null:await fs.readFile(path.join(root,p.slice('/__candidat/'.length))))}catch{return new Response(null,{status:404})}} return new Response('public baseline',{status:200,headers:{'content-type':'text/html'}})}}}));
try{
 let count=0;
 for(const c of Object.keys(plan.assets)){
  const file=c.slice('/__candidat/'.length),route=file==='index.html'?'/':'/'+file;
  const r=await mf.dispatchFetch('https://review.example'+route,{headers:{Cookie:'__Host-lamalice-review='+key}});
  assert.equal(r.status,200,route);assert.equal(r.headers.get('x-robots-tag'),'noindex, nofollow');assert.equal(r.headers.get('cache-control'),'private, no-store');
  assert.deepEqual(Buffer.from(await r.arrayBuffer()),await fs.readFile(path.join(root,file)),route);count++;
 }
 for(const route of ['/__candidat/index.html','/assets/img/formats-revue/cabaret.webp','/assets/img/hatcast/052777e3-4d6d-4301-920b-f2476d054601.jpg']) assert.equal((await mf.dispatchFetch('https://review.example'+route)).status,404,route);
 const res=await mf.dispatchFetch('https://review.example/revue',{method:'POST',headers:{Origin:'https://review.example'},body:key});assert.equal(res.status,204);assert.match(res.headers.get('set-cookie'),/Secure; HttpOnly; SameSite=Lax/);
 console.log('PASS workerd:',count,'routes exactes, accès anonyme refusé, authentification');
}finally{await mf.dispose()}
})().catch(err=>{console.error(err);process.exitCode=1});
