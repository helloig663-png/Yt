// Where does the time of a frame go?  usage: node tools/bench_frame.mjs <story.json> <t1,t2,...> [frames per time = 3]
//        node tools/bench_frame.mjs story.json 1.0 3 what   -> the same frame again with one thing switched off at a time (instanced foliage, sun shadow, lamp shadows, lamps): what each one costs
// Prints the loading time, then for every time the average of a few consecutive frames, stage by stage (ms), and what is on screen.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'); const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [st, ts, n = '3'] = process.argv.slice(2); const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise((r) => server.listen(0, '127.0.0.1', r)); const T0 = Date.now();
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await b.newPage({ viewport: { width: 400, height: 700 } });
page.on('console', (m) => { if (m.type() === 'error') console.log('[page]', m.text()); });
await page.goto(`http://127.0.0.1:${server.address().port}/preview/index.html?story=${encodeURIComponent(st)}`); await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 120000 });
console.log(`loaded in ${((Date.now() - T0) / 1000).toFixed(1)} s`);
if (process.argv[5] === 'what') {
  const res = await page.evaluate(([t, n]) => {
    const D = window.__dbg, out = {}; let k = 0; const time = () => { window.renderFrame(t + k++ / 30); window.renderFrame(t + k++ / 30); const a = performance.now(); for (let i = 0; i < n; i++) window.renderFrame(t + k++ / 30); return Math.round((performance.now() - a) / n); };
    window.renderFrame(t); out.everything = time();
    const inst = []; D.scene.traverse((o) => { if (o.isInstancedMesh && o.visible) inst.push(o); }); for (const o of inst) o.layers.disableAll(); out['no instanced foliage (' + inst.length + ')'] = time(); for (const o of inst) { o.layers.enable(0); }
    const cs = []; D.scene.traverse((o) => { if (o.castShadow) cs.push(o); }); for (const o of cs) o.castShadow = false; out['nothing casts a shadow'] = time(); for (const o of cs) o.castShadow = true;
    for (const r of D.rigs) r.castShadow = false; out['no lamp shadows'] = time();
    return out; }, [Number(ts), +n]);
  console.log(JSON.stringify(res, null, 1)); await b.close(); server.close(); process.exit(0);
}
for (const t of ts.split(',').map(Number)) {
  const r = await page.evaluate(([t, n]) => { const a = performance.now(); window.renderFrame(t); const first = performance.now() - a; window.PROF = { t: performance.now() };
    for (let k = 1; k <= n; k++) window.renderFrame(t + k / 30); const P = window.PROF; window.PROF = null; delete P.t; for (const k in P) P[k] = Math.round(P[k] / n);
    const D = window.__dbg, i = D.renderer.info; return { first: Math.round(first), P, tris: i.render.triangles, calls: i.render.calls, sun: D.sun.castShadow, lamps: D.pointLights.filter((l) => l.visible && l.intensity > 0).length }; }, [t, +n]);
  console.log(`t ${t}: first ${r.first} ms, then ${Object.values(r.P).reduce((a, b) => a + b, 0)} ms a frame`, JSON.stringify(r.P), `| last pass ${r.tris} triangles, ${r.calls} calls, ${r.lamps} lamps`);
}
await b.close(); server.close();
