// hands, arms, heads through anything (exact boxes): node tools/qa_hands.mjs story.json t 1.2,1.5 -> json lines
// (from qa_overlaps) lines "t  pairA~pairB depth ..." where bodies pass through each other
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const server = http.createServer((req, res) => { const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'content-type': p.endsWith('.js') ? 'text/javascript' : p.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); fs.createReadStream(p).pipe(res); });
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 200, height: 350 } });
page.on('console', (m) => { if (m.type() === 'error') console.error('[page]', m.text()); });
await page.goto(`http://127.0.0.1:${server.address().port}/preview/index.html?story=${encodeURIComponent(process.argv[2])}`);
await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 120000 });
await page.evaluate(() => { window.noDraw = true; });
let T = [];                                                                   // or: story.json t 1.2,1.5,...  = exactly these times
if (process.argv[3] === 't') T = process.argv[4].split(',').map(Number); else { const [t0, t1, step] = process.argv.slice(3).map(Number); for (let t = t0; t < t1; t += step) T.push(t); }
const S = JSON.parse(fs.readFileSync(path.join(ROOT, process.argv[2]))), mp = JSON.parse(fs.readFileSync(path.join(ROOT, 'shared/maps', S.map + '.json'))).parts;
await page.evaluate((m) => { window.qaMap = m; }, mp);
for (const t of T) {
  await page.evaluate((tt) => window.renderFrame(tt), t);
  for (const o of await page.evaluate(() => window.qaHands(window.qaMap))) console.log(JSON.stringify({ t, ...o }));
}
await browser.close(); server.close();
