import { readFile } from 'node:fs/promises';
import { timingSafeEqual } from 'node:crypto';
import assert from 'node:assert/strict';
import worker from './worker-candidat.mjs';

// Cloudflare supplies timingSafeEqual on SubtleCrypto; Node's equivalent is used in this test.
crypto.subtle.timingSafeEqual = (a, b) => timingSafeEqual(Buffer.from(a), Buffer.from(b));
const [root, planPath] = process.argv.slice(2);
const plan = JSON.parse(await readFile(planPath, 'utf8'));
const key = 'a'.repeat(64);
const baseline = new Map([['/favicon.png', Buffer.from('public favicon')],
  ['/assets/img/accueil-briscous.webp', Buffer.from('public image')]]);
const env = { REVIEW_KEY: key, REVIEW_SHARE_KEY: 'b'.repeat(64), ASSETS: { async fetch(req) {
  const path = new URL(req.url).pathname;
  if (path.startsWith('/__candidat/')) {
    const relative = path.slice('/__candidat/'.length);
    try { return new Response(req.method === 'HEAD' ? null : await readFile(`${root}/${relative}`), {status:200}); }
    catch { return new Response(null, {status:404}); }
  }
  return baseline.has(path) ? new Response(req.method === 'HEAD' ? null : baseline.get(path), {status:200}) : new Response(null, {status:404});
}}};
const origin = 'https://review.example';
const ask = (path, opts={}) => worker.fetch(new Request(origin+path,opts),env);
const cookie = `__Host-lamalice-review=${key}`;
let checked=0;
for (const [cloudPath, info] of Object.entries(plan.assets)) {
  const local = cloudPath.slice('/__candidat/'.length);
  const route = local === 'index.html' ? '/' : '/'+local;
  const response = await ask(route,{headers:{Cookie:cookie}});
  assert.equal(response.status,200,route);
  assert.equal(response.headers.get('x-robots-tag'),'noindex, nofollow');
  assert.equal(response.headers.get('cache-control'),'private, no-store');
  assert.deepEqual(Buffer.from(await response.arrayBuffer()),await readFile(`${root}/${local}`),route);
  const head = await ask(route,{method:'HEAD',headers:{Cookie:cookie}});
  assert.equal(head.status,200,route);
  assert.equal((await head.arrayBuffer()).byteLength,0,route);
  checked++;
}
for (const path of ['/__candidat/index.html','/__candidat/assets/img/formats-revue/cabaret.webp',
 '/assets/img/formats-revue/cabaret.webp','/assets/img/hatcast/052777e3-4d6d-4301-920b-f2476d054601.jpg', '/CNAME','/.nojekyll']) {
  const res=await ask(path); assert.equal(res.status,404,path);
}
const pub = await ask('/assets/img/accueil-briscous.webp');
assert.equal(await pub.text(),'public image');
assert.equal((await ask('/revue',{method:'POST',headers:{Origin:origin},body:'bad'})).status,403);
assert.equal((await ask('/revue',{method:'POST',headers:{Origin:'https://other.example'},body:key})).status,403);
const login=await ask('/revue',{method:'POST',headers:{Origin:origin},body:key});
assert.equal(login.status,204); assert.match(login.headers.get('set-cookie'),/Secure; HttpOnly; SameSite=Lax/);
console.log(`PASS: ${checked} routes du paquet en GET et HEAD, protection et séparation anonymes`);
