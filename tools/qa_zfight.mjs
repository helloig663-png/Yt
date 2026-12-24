// usage: node tools/qa_zfight.mjs story.json [step=0.5]
//   Z-fighting scan: samples the story (each shot's start/middle/end + every `step` s) and lists every pair of
//   different-looking surfaces that sit in the same plane, face the same way and overlap (they flicker on screen).
//   Map parts are named from the map file; props show prop:<id>/<part name>; clothing shows actor:<id>.
//   Run it after the first video and before every delivery (user rule: never any Z-fighting).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const server = http.createServer((req, res) => { const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'content-type': p.endsWith('.js') ? 'text/javascript' : p.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); fs.createReadStream(p).pipe(res); });
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const storyPath = process.argv[2], step = Number(process.argv[3] || 0.5);
const story = JSON.parse(fs.readFileSync(path.join(ROOT, storyPath)));
const map = JSON.parse(fs.readFileSync(path.join(ROOT, 'shared', 'maps', `${story.map}.json`)));
const parts = map.parts || map;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 200, height: 350 } });
await page.goto(`http://127.0.0.1:${server.address().port}/preview/index.html?story=${encodeURIComponent(storyPath)}`);
await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 120000 });
await page.evaluate(() => { window.noDraw = true; });
const times = new Set();
for (const s of story.shots) for (const f of [0.05, 0.5, 0.95]) times.add(+(s.t + s.d * f).toFixed(2));
for (let t = 0; t < story.duration; t += step) times.add(+t.toFixed(2));
// name the map parts at a point: AABB (rotation ignored, padded) of parts with that colour
const near = (at, hex) => parts.filter((p) => p.color && hex === p.color.map((c) => c.toString(16).padStart(2, '0')).join('') &&
  p.pos.every((v, i) => Math.abs(at[i] - v) <= Math.max(...p.size) / 2 + 0.05)).map((p) => p.name || p.shape).slice(0, 3);
if (process.env.ZF_PROFILE) {   // what is in the scan at ZF_PROFILE seconds: biggest meshes, fullest buckets
  await page.evaluate((tt) => window.renderFrame(tt), Number(process.env.ZF_PROFILE));
  console.log(JSON.stringify(await page.evaluate(() => window.qaZFight(0.004, true)), null, 0)); await browser.close(); server.close(); process.exit(0);
}
const found = new Map();
const only = process.env.ZF_TIMES ? process.env.ZF_TIMES.split(',').map(Number) : null;
const T = only || [...times].sort((a, b) => a - b);
let done = 0, t0 = Date.now();
for (const t of T) {
  await page.evaluate((tt) => window.renderFrame(tt), t);
  const res = await page.evaluate(() => window.qaZFight());
  if (++done % 20 === 0 || only) process.stderr.write(`  ${done}/${T.length} samples, ${((Date.now() - t0) / 1000).toFixed(0)} s\n`);
  for (const h of res) {
    if (Math.abs(h.at[0]) > 1500 || Math.abs(h.at[2]) > 1500) continue;   // parked off stage (OFF = 2000, 2000)
    const k = h.a; const f = found.get(k) || { ...h, t0: t, t1: t, hits: 0 };
    f.t1 = t; f.hits++; f.area = Math.max(f.area, h.area); found.set(k, f);
  }
}
const out = [...found.values()].sort((a, b) => b.area - a.area);
for (const f of out) {
  const names = f.a.split(' <> ').map((side) => { const m = side.match(/^map#([0-9a-f]{6})#(\w+)/); return m ? `map[${near(f.at, m[1]).join(',') || '?'} ${m[2]}]` : side; });
  console.log(`${f.t0.toFixed(2)}-${f.t1.toFixed(2)}s  area ${f.area}  at ${JSON.stringify(f.at)} facing ${JSON.stringify(f.n)}  ${names.join('  <>  ')}`);
}
console.log(`z-fighting pairs: ${out.length}`);
await browser.close(); server.close();
