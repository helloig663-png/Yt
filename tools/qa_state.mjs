// usage: node tools/qa_state.mjs story.json t1,t2,...  -> scene state (actors x,z,yaw ; visible props xyz) + camera per time
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const server = http.createServer((req, res) => { const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'content-type': p.endsWith('.js') ? 'text/javascript' : p.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); fs.createReadStream(p).pipe(res); });
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 400, height: 700 } });
await page.goto(`http://127.0.0.1:${server.address().port}/preview/index.html?story=${encodeURIComponent(process.argv[2])}`);
await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 120000 });
await page.evaluate(() => { window.noDraw = true; });
for (const t of process.argv[3].split(',').map(Number)) {
  await page.evaluate((tt) => window.renderFrame(tt), t);
  const st = await page.evaluate(() => window.sceneState());
  console.log(t, JSON.stringify(st));
}
await browser.close(); server.close();
