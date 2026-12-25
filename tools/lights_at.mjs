// Which lights burn at a moment?  usage: node tools/lights_at.mjs <story.json> <t> [t ...]   -> every lit point light: intensity, reach, colour, place, whose it is
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'); const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [st, ...ts] = process.argv.slice(2); const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await b.newPage({ viewport: { width: 400, height: 700 } });
await page.addInitScript(() => { window.noDraw = true; });
await page.goto(`http://127.0.0.1:${server.address().port}/preview/index.html?story=${encodeURIComponent(st)}`); await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 120000 });
for (const t of ts.map(Number)) {
  const r = await page.evaluate((t) => { window.renderFrame(t); const { scene, THREE } = window.__dbg, out = []; scene.updateMatrixWorld(true); scene.traverse((o) => { if (!o.isPointLight && !o.isSpotLight) return; let v = o.intensity > 0.01, who = ''; for (let q = o; q; q = q.parent) { if (!q.visible) v = false; if (q.userData && q.userData.label) who ||= q.userData.label; } if (v) { const p = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); out.push([+o.intensity.toFixed(1), o.distance, o.color.getHexString(), p.toArray().map((x) => +x.toFixed(1)).join(','), who, o.castShadow ? 'shadow' : ''].join('  ')); } }); return out; }, t);
  console.log('t', t); console.log(r.map((x) => '   ' + x).join('\n'));
}
await b.close(); server.close();
