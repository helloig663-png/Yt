// Face chart: node tools/face_chart.mjs preview <out.png> '[["Name","style",[r,g,b]],...]'
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const root = process.argv[2], out = process.argv[3], rows = process.argv[4];
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : 'text/html' }); r.end(fs.readFileSync(f)); }).listen(8791);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('http://localhost:8791/faces.html?rows=' + encodeURIComponent(rows));
await p.waitForFunction(() => window.done);
await (await p.$('#c')).screenshot({ path: out });
await b.close(); srv.close();
