// What is in the way?  usage: node tools/what_is.mjs <story.json> <t> [x,y ...]   (picture coordinates 0..1, default the middle)
// Shoots a ray through each point of the frame at time t and names the first things it hits (prop:<id>, actor, or the map part).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'); const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [st, t, ...pts] = process.argv.slice(2); const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await b.newPage({ viewport: { width: 400, height: 700 } });
await page.addInitScript(() => { window.noDraw = true; });
await page.goto(`http://127.0.0.1:${server.address().port}/preview/index.html?story=${encodeURIComponent(st)}`); await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 120000 });
const map = JSON.parse(fs.readFileSync(path.join(ROOT, 'shared/maps', JSON.parse(fs.readFileSync(path.join(ROOT, st))).map + '.json'))).parts;
for (const s of pts.length ? pts : ['0.5,0.5']) {
  const [x, y] = s.split(',').map(Number);
  const r = await page.evaluate(([t, x, y]) => { window.renderFrame(t); const { THREE, camera, scene } = window.__dbg; scene.updateMatrixWorld(true); camera.updateMatrixWorld(true); const R = new THREE.Raycaster(); R.setFromCamera(new THREE.Vector2(x * 2 - 1, 1 - y * 2), camera); R.layers.enableAll();
    const vis = (o) => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; }, lab = (o) => { for (let q = o; q; q = q.parent) if (q.userData && q.userData.label) return q.userData.label; return o.name || o.type; };
    return { cam: camera.position.toArray().map((v) => +v.toFixed(2)), hits: R.intersectObjects(scene.children, true).filter((h) => vis(h.object) && h.object.isMesh && !h.object.isInstancedMesh).slice(0, 5).map((h) => [lab(h.object), +h.distance.toFixed(2), h.point.toArray().map((v) => +v.toFixed(2)), h.object.material.color ? h.object.material.color.getHexString() : '']) }; }, [+t, x, y]);
  console.log(`(${x}, ${y}) from ${r.cam}`); for (const h of r.hits) { const near = h[0].startsWith('prop:') || h[0].startsWith('actor:') ? '' : map.filter((p) => p.pos.every((v, i) => Math.abs(h[2][i] - v) <= Math.max(...p.size) / 2 + 0.06)).map((p) => p.name).slice(0, 4).join(','); console.log('   ', h[1], h[0], near, JSON.stringify(h[2]), h[3]); }
}
await b.close(); server.close();
