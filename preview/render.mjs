// Render a story to frames with headless Chromium, then mux with audio via ffmpeg.
// usage: node preview/render.mjs [--story stories/01_friend_counter/story.json] [--out renders/x.mp4] [--range a:b | --muxOnly 1]
//        [--stills 0.5,4.9,...]  (write a few JPEG stills instead of the full video)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'); // pre-installed globally

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, arr) => (a.startsWith('--') ? [...acc, [a.slice(2), arr[i + 1]]] : acc), []));
const storyRel = args.story || 'stories/01_friend_counter/story.json';
const story = JSON.parse(fs.readFileSync(path.join(ROOT, storyRel), 'utf8'));
const outFile = path.resolve(ROOT, args.out || `renders/${story.id}_preview.mp4`);
const frameDir = path.resolve(args.frames || path.join(ROOT, 'preview', '.frames', story.id));

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 400, height: 700 } });
page.on('console', (m) => { if (m.type() === 'error') console.error('[page]', m.text()); });
await page.goto(`http://127.0.0.1:${port}/preview/index.html?story=${encodeURIComponent(storyRel)}`);
await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 120000 });
const err = await page.evaluate(() => window.initError);
if (err) { console.error(err); process.exit(1); }

const save = (dataUrl, file) => fs.writeFileSync(file, Buffer.from(dataUrl.split(',')[1], 'base64'));

if (args.assets) {
  // clothing templates + face decals for Roblox Studio (upload these, paste IDs into Config)
  const assets = await page.evaluate(() => window.exportAssets());
  for (const a of assets) {
    const f = path.resolve(ROOT, args.assets, a.path);
    fs.mkdirSync(path.dirname(f), { recursive: true });
    save(a.data, f);
  }
  console.log(`${assets.length} assets ->`, args.assets);
} else if (args.stills) {
  const dir = path.resolve(args.stillsDir || path.join(ROOT, 'preview', '.stills'));
  fs.mkdirSync(dir, { recursive: true });
  // walk through time so stateful effects (dropped props) happen in order
  const times = args.stills.split(',').map(Number);
  for (const t of times) {
    const d = await page.evaluate((tt) => window.renderFrame(tt), t);
    save(d, path.join(dir, `still_${t.toFixed(2)}.jpg`));
    console.log('still', t);
  }
} else {
  // --range a:b renders only frames [a,b) into the frame dir (no wipe, no mux) so several processes can share a render;
  // --muxOnly 1 then muxes the finished frame dir.
  const fps = story.fps, n = Math.round(story.duration * fps);
  const [r0, r1] = args.list ? [0, 0] : args.range ? args.range.split(':').map(Number) : [0, n];
  if (!args.range && !args.muxOnly && !args.list) fs.rmSync(frameDir, { recursive: true, force: true });
  fs.mkdirSync(frameDir, { recursive: true });
  const t0 = Date.now();
  for (let i = r0; i < Math.min(r1, n) && !args.muxOnly; i++) {
    const d = await page.evaluate((tt) => window.renderFrame(tt), i / fps);
    save(d, path.join(frameDir, `f_${String(i).padStart(5, '0')}.jpg`));
    if (i % 30 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  // --list frames.json --part i/n: only the listed frame numbers (a fix list), split between n processes
  if (args.list) {
    const [pi, pn] = (args.part || '0/1').split('/').map(Number), L = JSON.parse(fs.readFileSync(args.list, 'utf8'));
    const mine = L.slice(Math.floor(L.length * pi / pn), Math.floor(L.length * (pi + 1) / pn));
    for (const i of mine) save(await page.evaluate((tt) => window.renderFrame(tt), i / fps), path.join(frameDir, `f_${String(i).padStart(5, '0')}.jpg`));
    console.log(`${mine.length} listed frames done`); await browser.close(); server.close(); process.exit(0);
  }
  if (args.range) { console.log(`frames ${r0}-${Math.min(r1, n)} done`); await browser.close(); server.close(); process.exit(0); }
  const audio = path.join(ROOT, 'renders', `${story.id}_audio.wav`);
  const ff = ['-y', '-framerate', String(fps), '-i', path.join(frameDir, 'f_%05d.jpg')];
  if (fs.existsSync(audio)) ff.push('-i', audio, '-c:a', 'aac', '-b:a', '192k', '-shortest');
  ff.push('-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', outFile);
  execFileSync('ffmpeg', ff, { stdio: 'inherit' });
  console.log('wrote', outFile);
}
await browser.close();
server.close();
