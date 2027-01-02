// Flowers that really grow (story 18 "Kind Flowers"). Every flower is built petal by petal: stem, leaves with veins, sepals, petals with a curl, florets or seeds in the middle.
//   map.blooms   = [[x, y, z, yaw, size, kind, colour, t0?, t1?, pitch?, roll?], ...]   standing there from the start (t0 missing)
//   story.blooms = the same list for the story: the flower pops out of the ground at second t0 (stem up, leaves unfold, petals open one after the other) and is picked at t1
//     more: [11] shown from this second on (already grown: t0 null), [12] true = gone at t1 in one frame (a cut), [13] scene name: squares of one scene are switched on and off together
//   model part   = {shape: 'Bloom', kind, color, size, pos, rot, lod?, cut?}            one finished flower in a hand, a sack, a vase (cut: only the upper part of the stem)
//   kind: daisy | tulip | rose | sunflower | poppy | cosmos | forget | lavender      colour: [r,g,b] of the petals or null = the kind's own colours (picked by place)
// Everything happens in the vertex shader from the time alone, so any frame can be drawn on its own, and thousands cost one draw call per square.
// Every kind of petal and leaf has its own painted texture (colour + bumps, see atlas) and the close build carries a few drops of dew.
// Two builds of each kind: a close one (1500 - 5000 triangles) and a far one (90 - 260); bloomLOD picks per square and shot.
import * as THREE from 'three';
import { groundAt } from './trees.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), DEG = Math.PI / 180, GA = 2.399963;
const rand = (seed) => { let s = (seed * 2654435761) >>> 0 || 1; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };
const uT = { value: 0 }, uGlow = { value: 0 }, uWind = { value: 1 };
export const setBloomTime = (t, glow = 0, wind = 1) => { uT.value = t; uGlow.value = glow; uWind.value = wind; for (const f of FIELD) { f.on = t >= f.t0 - 0.02 && t < f.t1; show(f); } };
const show = (f) => { f.hi.visible = f.on && f.near; f.lo.visible = f.on && !f.near; if (f.gl) f.gl.visible = f.on; if (f.gh) { f.gh.visible = f.on && f.near; f.lo.castShadow = !f.far; } };
export const PALETTE = {
  daisy: [[255, 255, 252], [255, 250, 244], [255, 214, 232]], tulip: [[232, 46, 62], [255, 190, 46], [240, 96, 160], [252, 250, 244], [150, 78, 200], [250, 122, 50]], rose: [[216, 20, 44], [246, 128, 156], [255, 240, 226], [250, 178, 104], [224, 30, 50]],
  sunflower: [[255, 205, 38], [255, 194, 24]], poppy: [[238, 52, 34], [246, 84, 40], [255, 150, 120]], cosmos: [[240, 110, 176], [252, 226, 240], [206, 60, 140]], forget: [[96, 156, 250], [126, 176, 255]], lavender: [[150, 110, 226], [172, 132, 240]], turf: [[104, 164, 62], [122, 180, 74], [92, 150, 58], [134, 188, 84]],
};
const SPEED = { daisy: 0.75, tulip: 0.9, rose: 1.1, sunflower: 1.7, poppy: 0.85, cosmos: 0.85, forget: 0.75, lavender: 0.85, turf: 0.5 };   // seconds from nothing to open
const HEADS = { daisy: [0.05, 1.16, -0.06, 0.62], tulip: [0.04, 1.62, 0.03, 0.5], rose: [-0.04, 1.56, 0.03, 0.62], sunflower: [0.13, 3.5, -0.34, 1.15], poppy: [0, 1.5, 0.01, 0.6], cosmos: [-0.02, 1.58, -0.04, 0.6], forget: [0.02, 0.74, 0.02, 0.44], lavender: [0, 1.0, 0, 0.4] };   // where the shine sits: middle of the head, its radius
const G1 = [0.20, 0.42, 0.12], G2 = [0.34, 0.60, 0.20], LEAF = [0.24, 0.50, 0.15], LEAF2 = [0.42, 0.68, 0.26];

// ---- the pictures: one painted field for every kind of petal and leaf (colour round white, and a height field for the bumps); the foot of the petal is at the bottom
//   ridge daisy, silk tulip, velvet rose, crepe poppy, pleat cosmos, fiber sunflower, leaf (a net of veins), blade (parallel veins), plain (pollen grain)
const COLS = 4, ROWS = 3, CELLS = ['ridge', 'silk', 'velvet', 'crepe', 'pleat', 'fiber', 'leaf', 'blade', 'plain'], CELL = Object.fromEntries(CELLS.map((n, k) => [n, [(k % COLS) / COLS, 1 - (Math.floor(k / COLS) + 1) / ROWS]]));
let ATLAS = null;
function atlas() {
  if (ATLAS) return ATLAS;
  const S = 2048, W = S / COLS, H = Math.floor(S / ROWS), mk = (bg) => { const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, S, S); return [c, g]; };
  const [cc, g] = mk('#fff'), [hc, h] = mk('#808080'), R = rand(11);
  const noise = (nx, ny, lo = 0, hi = 255) => { const c = document.createElement('canvas'); c.width = nx; c.height = ny; const q = c.getContext('2d'), d = q.createImageData(nx, ny); for (let i = 0; i < nx * ny; i++) { const v = lo + (hi - lo) * R(); d.data.set([v, v, v, 255], i * 4); } q.putImageData(d, 0, 0); return c; };
  const wash = (q, c, a, mode = 'overlay') => { q.save(); q.globalAlpha = a; q.globalCompositeOperation = mode; q.imageSmoothingEnabled = true; q.imageSmoothingQuality = 'high'; q.drawImage(c, 0, 0, W, H); q.restore(); };
  const cell = (n, f) => { const k = CELLS.indexOf(n), ix = k % COLS, iy = Math.floor(k / COLS); for (const [q, t] of [[g, 0], [h, 1]]) { q.save(); q.beginPath(); q.rect(ix * W, iy * H, W, H); q.clip(); q.translate(ix * W, iy * H); f(q, t); q.restore(); } };
  const grad = (q, pts, vert = true) => { const l = vert ? q.createLinearGradient(0, H, 0, 0) : q.createLinearGradient(0, 0, W, 0); for (const [u, c] of pts) l.addColorStop(u, c); q.fillStyle = l; q.fillRect(0, 0, W, H); };
  // a line from the foot to the rim: u0 at the foot, u1 at the rim (0..1 across), wandering a little, fading out at 'end'
  const vein = (q, u0, u1, w, col, a, end = 1, wob = 0) => { const n = 22, f = R() * 9; let px = W * u0, py = H; for (let i = 1; i <= n; i++) { const t = i / n * end, x = W * (u0 + (u1 - u0) * Math.pow(t, 0.72)) + wob * Math.sin(t * 9 + f) * W * 0.02, y = H * (1 - t); q.strokeStyle = `rgba(${col},${(a * (1 - 0.75 * i / n)).toFixed(3)})`; q.lineWidth = Math.max(0.6, w * (1 - 0.6 * i / n)); q.lineCap = 'round'; q.beginPath(); q.moveTo(px, py); q.lineTo(x, y); q.stroke(); px = x; py = y; } };
  const fan = (q, n, foot, rim, w, col, a, e0, e1, wob) => { for (let i = 0; i < n; i++) { const u = (i + 0.2 + 0.6 * R()) / n - 0.5; vein(q, 0.5 + u * foot, 0.5 + u * rim, w * (0.6 + 0.8 * R()), col, a * (0.5 + 0.8 * R()), e0 + (e1 - e0) * R(), wob); } };
  const folds = (q, n, foot, rim, dark, light, a) => { for (let i = 0; i < n; i++) { const u = (i + 0.5) / n - 0.5; for (const [o, c] of [[0, dark], [0.5 / n, light]]) { for (let k = 0; k < 9; k++) { const w = W * rim / n * (0.6 - 0.06 * k), x0 = W * (0.5 + (u + o) * foot), x1 = W * (0.5 + (u + o) * rim); q.strokeStyle = `rgba(${c},${a / 9})`; q.lineWidth = Math.max(1, w); q.beginPath(); q.moveTo(x0, H); q.quadraticCurveTo(x0 * 0.35 + x1 * 0.65, H * 0.55, x1, 0); q.stroke(); } } } };
  const grain = (q, t, a) => { wash(q, noise(W >> 1, H >> 1), t ? a * 1.3 : a * 0.5); wash(q, noise(24, 32), t ? a * 0.5 : a * 0.7); wash(q, noise(7, 9), t ? 0 : a * 0.6); };
  cell('ridge', (q, t) => {   // daisy: three soft grooves along the petal, hair-fine lines, a cool shade at the foot
    if (!t) grad(q, [[0, 'rgba(196,206,176,1)'], [0.16, 'rgba(232,236,232,1)'], [0.5, 'rgba(252,252,252,1)'], [1, 'rgba(255,255,255,1)']]); folds(q, 3, 0.6, 0.9, t ? '0,0,0' : '150,160,186', '255,255,255', t ? 0.9 : 0.34); fan(q, 46, 0.7, 1, 2.2, t ? '0,0,0' : '136,140,168', t ? 0.3 : 0.2, 0.6, 1.02, 0.4); grain(q, t, 0.16);
  });
  cell('silk', (q, t) => {   // tulip: hundreds of silky streaks, a pale flame up the middle, darker sides
    if (!t) { grad(q, [[0, 'rgba(255,255,255,1)'], [0.25, 'rgba(244,236,242,1)'], [0.8, 'rgba(232,220,230,1)'], [1, 'rgba(244,236,242,1)']]); const l = q.createRadialGradient(W / 2, H, 10, W / 2, H, H * 0.86); l.addColorStop(0, 'rgba(255,255,255,0.9)'); l.addColorStop(0.5, 'rgba(255,250,252,0.55)'); l.addColorStop(1, 'rgba(255,255,255,0)'); q.save(); q.translate(W / 2, 0); q.scale(0.42, 1); q.translate(-W / 2, 0); q.fillStyle = l; q.fillRect(-W, 0, 3 * W, H); q.restore(); }
    folds(q, 5, 0.6, 1.0, t ? '0,0,0' : '120,60,110', '255,255,255', t ? 0.5 : 0.22); fan(q, 150, 0.8, 1.08, 3.0, t ? '0,0,0' : '96,36,84', t ? 0.3 : 0.3, 0.4, 1.05, 0.5); fan(q, 190, 0.8, 1.08, 2.8, '255,255,255', t ? 0.34 : 0.5, 0.3, 1.02, 0.5); vein(q, 0.5, 0.5, 12, t ? '0,0,0' : '110,50,90', t ? 0.6 : 0.34, 1, 0.2); grain(q, t, 0.15);
  });
  const fork = (q, x, y, a, l, n, w, col, al) => { const X = x + Math.sin(a) * l, Y = y - Math.cos(a) * l, mx = (x + X) / 2 + (R() - 0.5) * l * 0.16; q.strokeStyle = `rgba(${col},${al})`; q.lineWidth = Math.max(0.7, w); q.lineCap = 'round'; q.beginPath(); q.moveTo(x, y); q.quadraticCurveTo(mx, (y + Y) / 2, X, Y); q.stroke(); if (n > 0) { const s = 0.15 + 0.16 * R(); fork(q, X, Y, a * 0.9 + s, l * (0.76 + 0.14 * R()), n - 1, w * 0.72, col, al * 0.94); fork(q, X, Y, a * 0.9 - s, l * (0.76 + 0.14 * R()), n - 1, w * 0.72, col, al * 0.94); } };
  cell('velvet', (q, t) => {   // rose: velvet grain, soft clouds of darker red, fine forking veins, a darker rolled rim
    if (!t) { grad(q, [[0, 'rgba(255,246,226,1)'], [0.14, 'rgba(250,240,240,1)'], [0.7, 'rgba(244,236,240,1)'], [0.95, 'rgba(255,255,255,1)'], [1, 'rgba(216,190,200,1)']]); wash(q, noise(9, 12, 60, 255), 0.34, 'soft-light'); wash(q, noise(40, 52, 40, 255), 0.24, 'soft-light'); }
    for (let i = 0; i < 9; i++) fork(q, W * (0.5 + (i - 4) * 0.055), H * 1.01, (i - 4) * 0.1, H * 0.2, 5, t ? 3.6 : 3, t ? '0,0,0' : '120,20,56', t ? 0.3 : 0.15);
    wash(q, noise(W >> 1, H >> 1), t ? 0.34 : 0.16); wash(q, noise(W >> 2, H >> 2), t ? 0.26 : 0.1);
  });
  cell('crepe', (q, t) => {   // poppy: crumpled crepe paper: a hundred crooked folds and little cross wrinkles
    if (!t) grad(q, [[0, 'rgba(236,226,230,1)'], [0.5, 'rgba(250,244,244,1)'], [1, 'rgba(255,252,250,1)']]); folds(q, 9, 0.5, 1.1, t ? '0,0,0' : '120,30,40', '255,255,255', t ? 0.9 : 0.3); fan(q, 130, 0.5, 1.12, 4.2, t ? '0,0,0' : '110,16,30', t ? 0.3 : 0.16, 0.5, 1.05, 2.2); fan(q, 110, 0.5, 1.12, 3.4, '255,255,255', t ? 0.34 : 0.22, 0.5, 1.05, 2.2);
    for (let i = 0; i < 420; i++) { const y = H * Math.pow(R(), 0.8) * 0.9, x = W * R(), l = W * (0.02 + 0.06 * R()), a = (x / W - 0.5) * 0.9 + (R() - 0.5) * 0.7; q.strokeStyle = R() < 0.5 ? `rgba(${t ? '0,0,0' : '130,26,40'},${t ? 0.24 : 0.12})` : `rgba(255,255,255,${t ? 0.26 : 0.16})`; q.lineWidth = 1 + 2 * R(); q.beginPath(); q.moveTo(x - l * Math.cos(a), y - l * Math.sin(a)); q.quadraticCurveTo(x, y - l * 0.3, x + l * Math.cos(a), y + l * Math.sin(a)); q.stroke(); } grain(q, t, 0.16);
  });
  cell('pleat', (q, t) => {   // cosmos: pleats like a paper fan, darker lines leading the bees to the middle
    if (!t) grad(q, [[0, 'rgba(206,150,186,1)'], [0.18, 'rgba(232,206,222,1)'], [0.5, 'rgba(250,244,248,1)'], [1, 'rgba(255,255,255,1)']]); folds(q, 7, 0.42, 1.0, t ? '0,0,0' : '170,90,140', '255,255,255', t ? 1.0 : 0.4); fan(q, 70, 0.44, 1.02, 2.4, t ? '0,0,0' : '160,70,126', t ? 0.3 : 0.26, 0.35, 0.98, 0.3); grain(q, t, 0.15);
  });
  cell('fiber', (q, t) => {   // sunflower: strong fibres, two deep channels, brown-orange streaks at the foot
    if (!t) grad(q, [[0, 'rgba(214,150,96,1)'], [0.12, 'rgba(240,206,160,1)'], [0.4, 'rgba(254,246,232,1)'], [1, 'rgba(255,255,250,1)']]); folds(q, 4, 0.7, 0.9, t ? '0,0,0' : '176,96,20', '255,255,240', t ? 1.0 : 0.42); fan(q, 110, 0.8, 1, 2.8, t ? '0,0,0' : '170,90,10', t ? 0.34 : 0.24, 0.4, 1.02, 0.4); fan(q, 60, 0.8, 1, 2.2, '255,255,230', t ? 0.3 : 0.3, 0.5, 1.0, 0.4); grain(q, t, 0.16);
  });
  // a net of little cells (the skin between the veins of a leaf): bright cells, dark seams
  const net = (gx, gy) => { const w = W >> 1, hh = H >> 1, P = []; for (let y = -1; y <= gy; y++) for (let x = -1; x <= gx; x++) P.push([(x + 0.1 + 0.8 * R()) * w / gx, (y + 0.1 + 0.8 * R()) * hh / gy]); const c = document.createElement('canvas'); c.width = w; c.height = hh; const q = c.getContext('2d'), d = q.createImageData(w, hh); for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) { const cx = Math.floor(x / w * gx), cy = Math.floor(y / hh * gy); let a = 1e9, b = 1e9; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const k = (cy + j + 1) * (gx + 2) + cx + i + 1, p = P[k]; if (!p) continue; const e = Math.hypot(p[0] - x, p[1] - y); if (e < a) { b = a; a = e; } else if (e < b) b = e; } const v = 70 + 170 * Math.min(1, (b - a) / (w / gx) * 3.2); d.data.set([v, v, v, 255], (y * w + x) * 4); } q.putImageData(d, 0, 0); return c; };
  cell('leaf', (q, t) => {   // a broad leaf: midrib, arching side veins, smaller ones between them, a net of cells, a few lighter patches
    if (!t) { grad(q, [[0, 'rgba(226,240,206,1)'], [0.5, 'rgba(250,255,244,1)'], [1, 'rgba(236,246,214,1)']]); wash(q, noise(8, 11, 40, 255), 0.4, 'soft-light'); } wash(q, net(26, 34), t ? 0.5 : 0.26, t ? 'overlay' : 'multiply'); wash(q, net(64, 84), t ? 0.3 : 0.12, t ? 'overlay' : 'multiply');
    const line = (pts, w, a) => { for (const [dw, c, al] of t ? [[2.4, '0,0,0', 0.35], [1, '0,0,0', 0.8]] : [[2.8, '120,160,80', 0.2], [1, '236,250,204', 0.9]]) { q.strokeStyle = `rgba(${c},${al * a})`; q.lineWidth = w * dw; q.lineCap = 'round'; q.beginPath(); q.moveTo(...pts[0]); q.quadraticCurveTo(...pts[1], ...pts[2]); q.stroke(); } };
    line([[W / 2, H], [W / 2 + 3, H / 2], [W / 2, 0]], 13, 1); for (let i = 0; i < 10; i++) for (const s of [-1, 1]) { const y = H * (1 - (i + 0.3 + (s > 0 ? 0.25 : 0)) / 10.4); line([[W / 2, y], [W / 2 + s * W * 0.25, y - H * 0.045], [W / 2 + s * W * 0.5, y - H * 0.17]], 6, 0.9); for (let k = 1; k < 4; k++) { const u = k / 4, x = W / 2 + s * W * 0.47 * u, yy = y - H * (0.02 + 0.13 * u * u); line([[x, yy], [x + s * 8, yy - H * 0.03], [x + s * (22 - 8 * u), yy - H * 0.072]], 2.6, 0.6); } } wash(q, noise(W >> 1, H >> 1), t ? 0.16 : 0.1);
  });
  cell('blade', (q, t) => { if (!t) grad(q, [[0, 'rgba(236,246,220,1)'], [1, 'rgba(248,255,240,1)']]); folds(q, 6, 0.9, 1.0, t ? '0,0,0' : '60,110,50', '255,255,255', t ? 0.6 : 0.2); fan(q, 70, 0.96, 1, 2.6, t ? '0,0,0' : '50,100,50', t ? 0.3 : 0.2, 0.8, 1.02, 0.2); fan(q, 50, 0.96, 1, 2, '255,255,255', t ? 0.3 : 0.24, 0.8, 1.02, 0.2); vein(q, 0.5, 0.5, 12, t ? '0,0,0' : '230,250,200', t ? 0.8 : 0.8, 1, 0); grain(q, t, 0.14); });
  cell('plain', (q, t) => { grain(q, t, 0.3); wash(q, noise(60, 80), 0.3); });
  const tex = (c, srgb) => { const x = new THREE.CanvasTexture(c); if (srgb) x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; return x; };
  return (ATLAS = { map: tex(cc, true), bump: tex(hc) });
}

// ---- building: every vertex knows its anchor on the stem (base), when it grows (delay, length), and a petal its hinge
class Plant {
  constructor() { Object.assign(this, { pos: [], nor: [], uv: [], col: [], base: [], grow: [], hinge: [], axis: [], mat: [], idx: [], soft: [] }); this.M = new THREE.Matrix4(); this.R = new THREE.Matrix3(); }
  frame(at, dir) { const q = new THREE.Quaternion().setFromUnitVectors(UP, dir.clone().normalize()); this.M.compose(at, q, V(1, 1, 1)); this.R.setFromMatrix4(this.M); this.at = at.clone(); return this; }
  root() { this.M.identity(); this.R.identity(); this.at = null; return this; }
  // a curved sheet: P[i][j] = Vector3 (i along, j across), C(i, j) -> [r, g, b, tint]
  sheet(P, C, o) {
    const n0 = this.pos.length / 3, NI = P.length, NJ = P[0].length, [cu, cv] = CELL[o.cell || 'plain'], a = new THREE.Vector3(), b = new THREE.Vector3(), base = o.base || this.at, hp = (o.hinge || V(0, 0, 0)).clone().applyMatrix4(this.M), ax = (o.axis || V(1, 0, 0)).clone().applyMatrix3(this.R);
    for (let i = 0; i < NI; i++) for (let j = 0; j < NJ; j++) {
      a.copy(P[Math.min(NI - 1, i + 1)][j]).sub(P[Math.max(0, i - 1)][j]); b.copy(P[i][Math.min(NJ - 1, j + 1)]).sub(P[i][Math.max(0, j - 1)]); const n = b.cross(a); if (n.lengthSq() < 1e-14) n.set(0, 1, 0); n.normalize().applyMatrix3(this.R);
      const p = P[i][j].clone().applyMatrix4(this.M), c = C(i / (NI - 1), NJ > 1 ? j / (NJ - 1) : 0.5);
      this.pos.push(p.x, p.y, p.z); this.nor.push(n.x, n.y, n.z); this.uv.push(cu + 0.006 + (1 / COLS - 0.012) * (j / (NJ - 1)), cv + 0.008 + (1 / ROWS - 0.016) * (o.vs ? o.vs[i] : i / (NI - 1))); { const q = c[3] ?? 0; for (let k = 0; k < 3; k++) this.col.push(Math.pow(Math.max(0, c[k]), 2.2) * (1 - q) + c[k] * q); }
      const B = typeof base === 'function' ? base(i, j) : base; this.base.push(B.x, B.y, B.z); this.grow.push(o.delay ?? 0, o.gl ?? 0.4); this.hinge.push(hp.x, hp.y, hp.z, (o.close || 0) * DEG); this.axis.push(ax.x, ax.y, ax.z);
      this.mat.push(c[3] ?? 0, o.rough ?? 0.6, o.trans ?? 0.5); this.soft.push((o.trans ?? 0.5) > 0.35 && i > 1 && i < NI - 2 && j > 0 && j < NJ - 1 ? 1 : 0);
    }
    for (let i = 0; i < NI - 1; i++) for (let j = 0; j < NJ - 1; j++) { const q = n0 + i * NJ + j; this.idx.push(q, q + 1, q + NJ, q + 1, q + NJ + 1, q + NJ); }
  }
  // a petal (or sepal, leaf) leaving the middle at angle a: centre line rises from e0 to e1 degrees, half width w * shape(u), edges lifted by cup, ripple at the rim
  petal(a, o, C) {
    const { len, w, r0 = 0.02, y0 = 0, e0 = 20, e1 = 0, cup = 0.3, ripple = 0, rn = 3, nu = 6, nv = 4, twist = 0, seed = 0, bow = 1, tipR = 0 } = o, sh = o.shape || ((u) => Math.pow(Math.sin(Math.PI * Math.min(1, 0.12 + u * 0.8)), 0.7)), ca = Math.cos(a), sa = Math.sin(a), P = [];
    let r = r0, y = y0;
    for (let i = 0; i <= nu; i++) {
      const U = (k) => { const q = k / nu; return tipR ? q + (Math.sin(q * Math.PI / 2) - q) * 0.75 : q; }, u = U(i), u0 = U(Math.max(0, i - 1)), um = (u + u0) / 2, th = (e0 + (e1 - e0) * Math.pow(um, bow)) * DEG; if (i) { r += Math.cos(th) * len * (u - u0); y += Math.sin(th) * len * (u - u0); }
      const capU = tipR && u > 1 - tipR ? Math.sqrt(Math.max(0, 1 - Math.pow((u - 1 + tipR) / tipR, 2))) : 1, hw = w * Math.max(0.0001, sh(u) * (0.12 + 0.88 * capU)), row = [], t2 = (e0 + (e1 - e0) * Math.pow(u, bow)) * DEG;
      for (let j = 0; j <= nv; j++) {
        const v = j / nv * 2 - 1, tip = o.notch ? -o.notch * len * Math.pow(u, 8) * (1 - Math.min(1, Math.abs(v) * 1.8)) : -(o.round ?? 0.35) * hw * v * v * Math.pow(u, 3), rp = ripple * Math.pow(u, 1.6) * (tipR ? 1 - Math.pow(u, 7) : 1) * Math.sin(v * rn * 2.2 + seed * 3.1) * Math.abs(v), lift = cup * hw * v * v + rp + twist * v * hw * u;
        const R = r - Math.sin(t2) * lift + Math.cos(t2) * tip, Y = y + Math.cos(t2) * lift + Math.sin(t2) * tip, s = hw * v; row.push(V(ca * R - sa * s, Y, sa * R + ca * s));
      }
      P.push(row);
    }
    this.sheet(P, (u, v) => C(u, v * 2 - 1), { ...o, hinge: V(ca * r0, y0, sa * r0), axis: V(sa, 0, -ca), cell: o.cell || 'ridge', vs: Array.from({ length: nu + 1 }, (_, i) => { const q = i / nu; return tipR ? q + (Math.sin(q * Math.PI / 2) - q) * 0.75 : q; }) });
  }
  tube(curve, rad, n, sides, C, o = {}) {   // the stem: anchors = its own middle line, so it grows out of the ground
    const P = [], mid = []; for (let i = 0; i <= n; i++) { const u = i / n, c = curve(u), d = curve(Math.min(1, u + 0.02)).sub(curve(Math.max(0, u - 0.02))).normalize(), x = V(1, 0, 0).addScaledVector(d, -d.x).normalize(), z = new THREE.Vector3().crossVectors(x, d), row = []; mid.push(c); for (let k = 0; k <= sides; k++) { const a = k / sides * Math.PI * 2; row.push(c.clone().addScaledVector(x, Math.cos(a) * rad(u)).addScaledVector(z, -Math.sin(a) * rad(u))); } P.push(row); }
    this.sheet(P, (u) => C(u), { base: (i) => mid[i], delay: 0, gl: 0.25, rough: 0.55, trans: 0.15, cell: 'blade', ...o });
  }
  dot(p, r, c, o = {}, dir = UP, sides = 5) {   // a floret / seed / bead: a little rounded cone
    const q = new THREE.Quaternion().setFromUnitVectors(UP, dir), P = []; for (const [k, y] of o.soft ? [[0.55, 0], [1, 0.3], [0.9, 0.62], [0.45, 0.92], [0.0001, 1.02]] : [[0.9, 0], [0.8, 0.7], [0.0001, 1.1]]) { const row = []; for (let i = 0; i <= sides; i++) { const a = i / sides * 6.2832; row.push(V(Math.cos(a) * r * k, y * r * (o.tall || 1), Math.sin(a) * r * k).applyQuaternion(q).add(p)); } P.push(row.reverse()); }
    this.sheet(P, (u) => { const s = 0.62 + 0.5 * u; return [c[0] * s, c[1] * s, c[2] * s, o.tint || 0]; }, { rough: 0.7, trans: 0.1, ...o });
  }
  disc(r, h, c0, c1, n, o = {}) {   // the middle: a dome, covered with florets in a sunflower spiral
    const N = o.hi ? 14 : 6, M = o.hi ? 4 : 2, P = []; for (let i = 0; i <= M; i++) { const u = i / M, row = []; for (let j = 0; j <= N; j++) { const a = -j / N * 6.2832, q = Math.cos(u * Math.PI / 2); row.push(V(Math.cos(a) * r * q, h * Math.sin(u * Math.PI / 2) + (o.y || 0), Math.sin(a) * r * q)); } P.push(row); }
    this.sheet(P, (u) => c0.map((v, k) => (v + (c1[k] - v) * u) * (n ? 0.55 : 1)).concat(0), { rough: 0.8, trans: 0.1, delay: o.delay ?? 0.45, gl: -0.35 });
    for (let i = 0; i < n; i++) { const q = Math.sqrt((i + 0.6) / n), a = i * GA, u = 1 - q, x = Math.cos(a) * r * q * 0.97, z = Math.sin(a) * r * q * 0.97, y = h * Math.sqrt(Math.max(0, 1 - q * q)) * 0.97 + (o.y || 0), c = c0.map((v, k) => v + (c1[k] - v) * Math.min(1, u * 1.25)); this.dot(V(x, y, z), r * (o.s || 1.25) / Math.sqrt(n), c, { delay: (o.delay ?? 0.45) + 0.18 * q, gl: -0.3, tall: o.tall || 1.1, soft: o.soft }, V(x * 1.1, r * 1.2, z * 1.1).normalize(), o.sides || 5); }
  }
  leaf(at, a, o, tint = 0) { this.M.makeTranslation(at.x, at.y, at.z); this.R.identity(); this.at = at; const d = o.dark || LEAF, b = o.light || LEAF2; this.petal(a, { cell: 'leaf', rough: 0.5, trans: 0.45, close: o.close ?? 50, cup: 0.35, round: 0, ...o }, (u, v) => { const q = 0.35 + 0.65 * u, k = 1 - 0.14 * (1 - Math.abs(v)); if (tint) { const g = 0.62 + 0.55 * u; return [g, g, g * 0.96, 1]; } return [(d[0] + (b[0] - d[0]) * q) * k, (d[1] + (b[1] - d[1]) * q) * k, (d[2] + (b[2] - d[2]) * q) * k, 0]; }); this.root(); }
  dew(n, r = 0.016, seed = 1) {   // a few drops of dew lying on petals and leaves; they move and open with them
    const Q = rand(seed), V3 = (a, i) => V(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]), N = this.pos.length / 3; let k = 0;
    for (let t = 0; t < 4000 && k < n; t++) { const i = Math.floor(Q() * N), nn = V3(this.nor, i); if (!this.soft[i]) continue; if (nn.y < 0) nn.negate(); if (nn.y < 0.35) continue; const p = V3(this.pos, i), s = r * (0.55 + 0.9 * Q()), n0 = this.pos.length / 3, q = new THREE.Quaternion().setFromUnitVectors(UP, nn); k++;
      for (const [a, y] of [[1, 0], [0.96, 0.45], [0.62, 0.86], [0.001, 1.0]]) for (let j = 0; j <= 11; j++) { const b = j / 11 * 6.2832, d = V(Math.cos(b) * a, y * 0.75, Math.sin(b) * a), m = d.clone().multiply(V(1, 1.2, 1)).normalize().applyQuaternion(q), x = d.multiplyScalar(s).applyQuaternion(q).add(p); this.pos.push(x.x, x.y, x.z); this.nor.push(m.x, m.y, m.z); this.uv.push(0.01, 0.01); this.col.push(...this.col.slice(i * 3, i * 3 + 3)); for (const [f, w] of [['base', 3], ['grow', 2], ['hinge', 4], ['axis', 3]]) for (let z = 0; z < w; z++) this[f].push(this[f][i * w + z]); this.mat.push(this.mat[i * 3], -1, 0.0); this.soft.push(0); }
      for (let a = 0; a < 3; a++) for (let j = 0; j < 11; j++) { const z = n0 + a * 12 + j; this.idx.push(z, z + 12, z + 1, z + 1, z + 12, z + 13); } }
    return this;
  }
  geo() {
    const g = new THREE.BufferGeometry(), f = (n, k, s) => g.setAttribute(n, new THREE.Float32BufferAttribute(this[k], s));
    f('position', 'pos', 3); f('normal', 'nor', 3); f('uv', 'uv', 2); f('aCol', 'col', 3); f('aBase', 'base', 3); f('aGrow', 'grow', 2); f('aHinge', 'hinge', 4); f('aAxis', 'axis', 3); f('aMat', 'mat', 3); g.setIndex(this.idx); return g;
  }
}
const mix = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u), stemC = (u) => [...mix(G1, G2, u), 0];
const LANCE = (u) => Math.pow(Math.sin(Math.PI * Math.pow(Math.max(0.03, Math.min(0.999, u)), 0.75)), 0.9), POINT = (u) => Math.pow(Math.sin(Math.PI * Math.min(0.999, 0.14 + 0.86 * u)), 0.85), SPOON = (u) => 0.22 + 0.78 * Math.pow(Math.sin(Math.PI * Math.min(0.97, 0.08 + 0.72 * u * u + 0.14 * u)), 0.9) * (u > 0.02 ? 1 : 0.3), HEART = (u) => Math.pow(1 - u, 0.72) * Math.min(1, 0.45 + u * 5) * 1.12 + 0.002;
const BUILD = {
  daisy(hi) {
    const p = new Plant(), R = rand(3), top = V(0.05, 1.12, -0.06), cv = (u) => V(0.05 * u * u + 0.05 * Math.sin(u * 3), 1.12 * u, -0.06 * u * u); top.copy(cv(1));
    p.tube(cv, (u) => 0.024 + 0.008 * (1 - u), hi ? 8 : 3, hi ? 7 : 3, stemC);
    for (let k = 0; k < (hi ? 7 : 4); k++) p.leaf(V(0, 0.02, 0), k * GA, { len: 0.42 + 0.14 * R(), w: 0.088, e0: 52 - 8 * R(), e1: -16, shape: SPOON, nu: hi ? 7 : 2, nv: hi ? 4 : 1, delay: 0.1, close: 36 });
    if (hi) p.leaf(cv(0.42), 2.2, { len: 0.24, w: 0.04, e0: 55, e1: 10, shape: LANCE, nu: 5, nv: 2, delay: 0.3, close: 30 });
    p.frame(top, V(0.12, 1, -0.42));
    for (let k = 0; k < (hi ? 12 : 0); k++) p.petal(k / 12 * 6.2832, { len: 0.16, w: 0.034, r0: 0.03, y0: -0.05, e0: 24, e1: 4, shape: POINT, nu: 3, nv: 2, delay: 0.42, close: 70, cell: 'plain' }, () => [...G2, 0]);
    const rows = hi ? [[19, 0.37, 0.05, 6, -12, 0], [17, 0.34, 0.047, 20, -2, 0.024]] : [[13, 0.36, 0.068, 10, -8, 0]];
    for (const [n, len, w, e0, e1, y0] of rows) for (let k = 0; k < n; k++) p.petal((k + y0 * 20) / n * 6.2832 + (R() - 0.5) * 0.07, { len: len * (0.93 + 0.12 * R()), w, r0: 0.085, y0, e0: e0 + 8 * R(), e1: e1 + 8 * R(), cup: 0.5, tipR: 0.16, round: 0, nu: hi ? 9 : 3, nv: hi ? 4 : 1, delay: 0.46 + 0.16 * k / n, close: 74, rough: 0.55, trans: 0.7, shape: (u) => 0.5 + 0.5 * Math.pow(Math.sin(Math.PI * (0.1 + 0.62 * u)), 0.9) }, (u) => [...mix([0.80, 0.84, 0.66], [1, 1, 1], Math.min(1, u * 2.4)), Math.min(1, 0.3 + u * 2)]);
    p.disc(0.125, 0.075, [0.98, 0.62, 0.06], [1.0, 0.82, 0.16], hi ? 85 : 0, { hi, s: 1.3, y: 0.01, sides: 8, soft: 1 });
    if (hi) p.dew(9, 0.013, 9); return p.geo();
  },
  tulip(hi) {
    const p = new Plant(), cv = (u) => V(0.06 * Math.sin(u * 2.4), 1.32 * u, 0.03 * u * u), top = cv(1);
    p.tube(cv, (u) => 0.042 - 0.006 * u, hi ? 8 : 3, hi ? 9 : 4, (u) => [...mix(G1, [0.50, 0.70, 0.34], u), 0]);
    for (const [a, len, w, e0, e1, y] of [[0.5, 1.1, 0.12, 84, 38, 0.02], [3.4, 1.0, 0.125, 82, 30, 0.06], [5.1, 0.78, 0.1, 80, 44, 0.12]].slice(0, hi ? 3 : 2)) p.leaf(V(0, y, 0), a, { len, w, r0: 0.03, e0, e1, shape: LANCE, cell: 'blade', cup: 0.75, nu: hi ? 10 : 4, nv: hi ? 6 : 2, delay: 0.06, close: 14, dark: [0.20, 0.44, 0.22], light: [0.44, 0.68, 0.40], twist: 0.25, bow: 1.6 });
    p.frame(top, V(0.08, 1, -0.1));
    if (hi) { p.disc(0.05, 0.16, [0.72, 0.78, 0.36], [0.92, 0.9, 0.5], 0, { hi, delay: 0.4 }); for (let k = 0; k < 6; k++) { const a = k * 1.0472; p.dot(V(Math.cos(a) * 0.085, 0.05, Math.sin(a) * 0.085), 0.024, [0.16, 0.12, 0.10], { tall: 6, delay: 0.4 }); } }
    const egg = (u) => Math.pow(Math.sin(Math.PI * Math.min(0.995, 0.16 + 0.84 * Math.pow(u, 0.92))), 0.62);
    for (const [row, n, len, w, e0, e1, r0, turn] of [[0, 3, 0.66, 0.235, 30, 112, 0.03, 0.5], [1, 3, 0.68, 0.265, 20, 104, 0.05, 0]]) for (let k = 0; k < n; k++) p.petal((k + turn) / 3 * 6.2832 + 0.1 * row, { len, w, r0, y0: -0.01 * row, e0, e1, bow: 0.62, cup: 0.62, ripple: 0.012, seed: k + row * 3, round: -0.25, shape: egg, cell: 'silk', nu: hi ? 12 : 4, nv: hi ? 8 : 2, delay: 0.36 + 0.05 * (k + row * 3), close: -16, rough: 0.42, trans: 0.75 }, (u, v) => { const q = Math.min(1, Math.max(0, (u - 0.04) * 4)), e = 0.86 + 0.2 * Math.abs(v) * u; return [...mix([1.0, 0.92, 0.42], [e, e, e], q), q * (1 - 0.12 * Math.pow(Math.abs(v), 4) * u)]; });
    if (hi) p.dew(12, 0.016, 12); return p.geo();
  },
  rose(hi) {
    const p = new Plant(), cv = (u) => V(0.05 * Math.sin(u * 4), 1.5 * u, 0.05 * Math.sin(u * 2.6)), top = cv(1), R = rand(9);
    p.tube(cv, (u) => 0.034 - 0.006 * u, hi ? 10 : 3, hi ? 8 : 3, (u) => [...mix([0.24, 0.30, 0.14], G2, u), 0]);
    if (hi) for (let k = 0; k < 9; k++) { const c = cv(0.1 + k * 0.085), a = k * GA, d = V(Math.cos(a), -0.35, Math.sin(a)); p.at = c; p.dot(c.clone().addScaledVector(d, 0.026), 0.016, [0.52, 0.30, 0.18], { tall: 3.2, delay: 0.25, rough: 0.35 }, d.normalize(), 4); }
    const serr = (u) => POINT(u) * (1 + 0.1 * Math.abs(Math.sin(u * 24)));
    for (const [s, a] of (hi ? [[0.3, 0.6], [0.52, 3.3], [0.7, 5.4]] : [[0.34, 0.6], [0.62, 3.5]])) { const c = cv(s), ca = Math.cos(a), sa = Math.sin(a); for (const [q, off, l] of (hi ? [[0.34, 0, 0.3], [0.28, 0.95, 0.24], [0.28, -0.95, 0.24], [0.13, 1.1, 0.19], [0.13, -1.1, 0.19]] : [[0.2, 0, 0.34], [0.12, 1.0, 0.26], [0.12, -1.0, 0.26]])) { const b = c.clone().add(V(ca * q, q * 0.45, sa * q)); p.M.makeTranslation(b.x, b.y, b.z); p.R.identity(); p.at = c; p.petal(a + off, { len: l, w: l * 0.36, r0: 0, e0: 26, e1: -22, shape: hi ? serr : POINT, cup: 0.3, round: 0, nu: hi ? 12 : 2, nv: hi ? 4 : 1, delay: 0.24 + s * 0.2, close: 30, cell: 'leaf', rough: 0.38, trans: 0.4 }, (u, v) => [...mix([0.14, 0.34, 0.12], [0.28, 0.52, 0.20], u * 0.8 + 0.2 * Math.abs(v)), 0]); } if (hi) { const P = [0, 1].map((u) => [-1, 1].map((v) => c.clone().add(V(ca * 0.36 * u - sa * 0.009 * v, 0.36 * 0.45 * u, sa * 0.36 * u + ca * 0.009 * v)))); p.M.identity(); p.R.identity(); p.sheet(P, () => [...G2, 0], { base: c, delay: 0.24, rough: 0.5 }); } }
    p.frame(top, V(0.1, 1, -0.34));
    for (let k = 0; k < 5; k++) p.petal(k * 1.2566 + 0.3, { len: 0.3, w: 0.05, r0: 0.05, y0: -0.03, e0: 10, e1: -42, shape: LANCE, nu: hi ? 6 : 2, nv: hi ? 2 : 1, delay: 0.36, close: -80, cell: 'leaf' }, () => [...G2, 0]);
    p.disc(0.075, 0.1, G2, G2, 0, { hi: false, y: -0.1, delay: 0.3 });
    const N = hi ? 32 : 9;                                                        // petals wrapped round each other in one spiral: a tight heart, then cups, then wide petals with rolled-back rims
    for (let i = 0; i < N; i++) {
      const q = i / (N - 1), a = i * GA, nu = hi ? 9 : 3, nv = hi ? 10 : 3, P = [], Rq = 0.035 + 0.275 * Math.pow(q, 1.1), span = 1.95 - 0.88 * Math.pow(q, 0.5), h = 0.46 - 0.04 * q - 0.10 * q * q * q, roll = Math.max(0, q - 0.3) / 0.7, lean = 0.24 * Math.pow(q, 1.8);
      for (let u_ = 0; u_ <= nu; u_++) { const u = 0.5 * u_ / nu + 0.5 * Math.sin(u_ / nu * Math.PI / 2), row = []; for (let j = 0; j <= nv; j++) {
        const v = j / nv * 2 - 1, edge = Math.pow(Math.abs(v), 2.6), uu = u * (1 - 0.14 * edge), belly = Math.sin(Math.PI * Math.min(0.5, uu * 0.9)), R0 = Rq * (0.22 + 0.78 * belly) + lean * Rq * uu * 1.5 + (1 - q) * -0.25 * Rq * uu * uu + roll * 0.085 * Math.pow(uu, 5) + 0.02 * v * (1 - 0.6 * q) + 0.006 * Math.sin(v * 7 + i * 2) * uu * q, al = a + v * span * (0.55 + 0.45 * Math.min(1, uu * 2.2)) * (u > 0.5 ? 0.34 + 0.66 * Math.sqrt(Math.max(0, 1 - Math.pow((u - 0.5) / 0.5, 2.6))) : 1), yy = -0.04 * q + h * uu - roll * 0.05 * Math.pow(uu, 7) - (0.05 * q) * 0;
        row.push(V(Math.cos(al) * R0, yy, Math.sin(al) * R0)); } P.push(row); }
      p.sheet(P, (u, v1) => { const v = Math.abs(v1 * 2 - 1), d = 0.64 + 0.36 * Math.pow(q, 0.6), e = Math.min(1.12, d * (0.56 + 0.5 * Math.min(1, u * 1.2)) + (u > 0.85 ? 0.14 * (u - 0.85) / 0.15 : 0) + 0.04 * v); return [e, e, e, 1]; }, { hinge: V(0, 0, 0), axis: V(Math.sin(a), 0, -Math.cos(a)), delay: 0.36 + 0.2 * q, close: 34 * q, cell: 'velvet', rough: 0.72, trans: 0.5 });
    }
    if (hi) p.dew(14, 0.014, 14); return p.geo();
  },
  sunflower(hi) {
    const p = new Plant(), R = rand(21), cv = (u) => V(0.16 * Math.sin(u * 2.2), 3.6 * u - 0.1 * Math.pow(u, 6), -0.34 * Math.pow(u, 5)), top = cv(1);
    p.tube(cv, (u) => 0.085 - 0.028 * u, hi ? 14 : 4, hi ? 10 : 4, (u) => [...mix([0.28, 0.46, 0.16], [0.44, 0.64, 0.24], u), 0]);
    for (let k = 0; k < (hi ? 7 : 4); k++) { const s = hi ? 0.14 + k * 0.105 : 0.2 + k * 0.17, a = k * GA + 0.4, c = cv(s), l = (0.82 - 0.05 * k) * (hi ? 1 : 1.05), ca = Math.cos(a), sa = Math.sin(a), b = c.clone().add(V(ca * 0.26, 0.16, sa * 0.26)); p.M.makeTranslation(b.x, b.y, b.z); p.R.identity(); p.at = c; p.petal(a, { len: l, w: l * 0.42, r0: 0, e0: 24, e1: -38, shape: HEART, cup: 0.2, round: 0, ripple: 0.05, rn: 3, seed: k, nu: hi ? 12 : 3, nv: hi ? 8 : 2, delay: 0.1 + s * 0.45, close: 58, cell: 'leaf', rough: 0.55, trans: 0.45 }, (u, v) => [...mix([0.20, 0.42, 0.14], [0.38, 0.62, 0.22], 0.3 + 0.5 * u + 0.2 * Math.abs(v)), 0]); if (hi) { const P = [0, 1].map((u) => [-1, 1].map((v) => c.clone().add(V(ca * 0.3 * u - sa * 0.022 * v, 0.17 * u, sa * 0.3 * u + ca * 0.022 * v)))); p.M.identity(); p.R.identity(); p.sheet(P, () => [0.4, 0.6, 0.22, 0], { base: c, delay: 0.1 + s * 0.45, rough: 0.5 }); } }
    p.frame(top, V(0.05, 0.42, -1));
    for (let k = 0; k < (hi ? 26 : 9); k++) p.petal(k * GA, { len: 0.34 + 0.1 * R(), w: hi ? 0.085 : 0.13, r0: 0.3, y0: -0.07, e0: 4, e1: 26, shape: POINT, nu: hi ? 5 : 1, nv: 2, delay: 0.42, close: 66, cell: 'leaf', cup: 0.3 }, () => [0.34, 0.56, 0.20, 0]);
    p.disc(0.4, -0.16, [0.36, 0.56, 0.2], [0.36, 0.56, 0.2], 0, { hi, y: -0.02, delay: 0.3 });
    for (const [n, len, w, e0, e1, y0] of (hi ? [[21, 0.66, 0.105, -2, 10, -0.01], [21, 0.6, 0.1, 14, 4, 0.02], [13, 0.5, 0.085, 30, 12, 0.045]] : [[15, 0.64, 0.14, 8, 6, 0]])) for (let k = 0; k < n; k++) p.petal((k + y0 * 12) / n * 6.2832 + (R() - 0.5) * 0.14, { len: len * (0.9 + 0.18 * R()), w: w * (0.9 + 0.2 * R()), r0: 0.36, y0, e0: e0 + 12 * (R() - 0.5), e1: e1 + 26 * (R() - 0.5), shape: POINT, cell: 'fiber', cup: 0.55, round: 0, ripple: 0.014, seed: k, twist: 0.3 * (R() - 0.5), nu: hi ? 8 : 2, nv: hi ? 4 : 2, delay: 0.5 + 0.22 * ((k * 0.382) % 1), close: 84, rough: 0.5, trans: 0.8 }, (u, v) => [...mix([0.98, 0.72, 0.35], [1.04, 1.06, 1.0], Math.min(1, u * 1.5)), 1].map((c, i) => i < 3 ? c * (0.9 + 0.12 * Math.abs(v)) : c));
    p.disc(0.4, 0.1, [0.74, 0.48, 0.14], [0.32, 0.19, 0.09], hi ? 260 : 0, { hi, s: 1.15, tall: 1.4, y: 0.01, delay: 0.42, sides: 7, soft: 1 });
    if (!hi) p.disc(0.22, 0.125, [0.16, 0.09, 0.05], [0.22, 0.13, 0.06], 0, { hi: false, y: 0.012, delay: 0.42 });
    if (hi) p.dew(16, 0.026, 16); return p.geo();
  },
  poppy(hi) {
    const p = new Plant(), R = rand(31), cv = (u) => V(0.09 * Math.sin(u * 3.2), 1.42 * u, 0.07 * u * Math.sin(u * 3)), top = cv(1);
    p.tube(cv, () => 0.02, hi ? 10 : 3, hi ? 6 : 3, stemC);
    for (let k = 0; k < (hi ? 8 : 4); k++) { const a = k * GA, l = 0.5 + 0.16 * R(); p.leaf(V(0, 0.02, 0), a, { len: l, w: 0.1, e0: 62 - 14 * R(), e1: -10, shape: (u) => LANCE(u) * (hi ? 0.45 + 0.55 * Math.abs(Math.sin(u * 15)) : 0.75), nu: hi ? 20 : 3, nv: hi ? 2 : 1, delay: 0.08, close: 30, cup: 0.2, dark: [0.26, 0.46, 0.22], light: [0.44, 0.66, 0.34] }); }
    p.frame(top, V(0.16, 1, -0.38));
    for (const [n, len, w, e0, e1, y0, turn] of [[3, 0.45, 0.31, 4, 24, 0, 0], [3, 0.41, 0.29, 20, 42, 0.015, 0.5]]) for (let k = 0; k < n; k++) p.petal((k + turn) / n * 6.2832 + R() * 0.2, { len, w, r0: 0.03, y0, e0, e1, cup: 0.42, ripple: 0.05, rn: 5, seed: k * 2 + turn, round: 0, shape: (u) => 0.16 + 0.84 * Math.pow(Math.sin(Math.PI * (0.02 + 0.62 * u)), 0.8), tipR: 0.5, nu: hi ? 14 : 4, nv: hi ? 14 : 3, delay: 0.42 + 0.06 * k, close: 66, cell: 'crepe', rough: 0.58, trans: 1.0 }, (u, v) => { const q = Math.min(1, Math.max(0, (u - 0.16 - 0.1 * (1 - v * v)) * 5)), e = 0.84 + 0.2 * u; return [...mix([0.016, 0.03, 0.05], [e, e, e], q * q), 1]; });
    p.disc(0.07, 0.12, [0.44, 0.56, 0.26], [0.62, 0.72, 0.36], 0, { hi, y: 0.01 });
    if (hi) { for (let k = 0; k < 9; k++) { const a = k / 9 * 6.2832; p.dot(V(Math.cos(a) * 0.04, 0.115, Math.sin(a) * 0.04), 0.011, [0.20, 0.16, 0.12], { tall: 1 }); } for (let k = 0; k < 42; k++) { const a = k * GA, q = 0.1 + 0.055 * R(), h = 0.05 + 0.06 * R(); p.dot(V(Math.cos(a) * q, h, Math.sin(a) * q), 0.014, [0.14, 0.09, 0.16], { tall: 1.5, delay: 0.5 }); } }
    if (hi) p.dew(11, 0.015, 11); return p.geo();
  },
  cosmos(hi) {
    const p = new Plant(), R = rand(41), cv = (u) => V(-0.07 * Math.sin(u * 2.8), 1.55 * u, 0.05 * Math.sin(u * 4)), top = cv(1);
    p.tube(cv, (u) => 0.021 - 0.004 * u, hi ? 10 : 3, hi ? 6 : 3, stemC);
    for (let k = 0; k < (hi ? 22 : 6); k++) { const s = 0.08 + 0.72 * k / (hi ? 22 : 6), a = k * GA; p.leaf(cv(s), a, { len: 0.34 * (1 - 0.35 * s) + 0.08 * R(), w: 0.014, e0: 58, e1: 6, shape: LANCE, cell: 'blade', nu: hi ? 4 : 1, nv: 1, delay: 0.1 + s * 0.3, close: 30 }); }
    p.frame(top, V(-0.14, 1, -0.46));
    if (hi) for (let k = 0; k < 8; k++) p.petal(k * 0.7854 + 0.3, { len: 0.17, w: 0.035, r0: 0.03, y0: -0.03, e0: 10, e1: -10, shape: POINT, nu: 3, nv: 2, delay: 0.4, close: 70, cell: 'plain' }, () => [...G2, 0]);
    for (let k = 0; k < 8; k++) p.petal(k * 0.7854 + (R() - 0.5) * 0.08, { len: 0.42, w: 0.155, r0: 0.05, y0: (k % 2) * 0.008, e0: 22, e1: -2 + 8 * R(), cup: 0.22, notch: hi ? 0.05 : 0, tipR: 0.24, round: 0, ripple: 0.016, seed: k, shape: (u) => 0.2 + 0.8 * Math.pow(Math.sin(Math.PI * (0.03 + 0.56 * u)), 0.85), nu: hi ? 12 : 3, nv: hi ? 8 : 2, delay: 0.44 + 0.03 * k, close: 76, cell: 'pleat', rough: 0.55, trans: 0.85 }, (u, v) => { const e = 0.72 + 0.34 * Math.min(1, u * 1.4); return [e, e * (0.8 + 0.2 * Math.min(1, u * 1.6)), e, 1]; });
    p.disc(0.085, 0.05, [0.92, 0.56, 0.06], [1.0, 0.84, 0.2], hi ? 44 : 0, { hi, s: 1.35, tall: 1.6, y: 0.01, sides: 8, soft: 1 });
    if (hi) p.dew(11, 0.014, 11); return p.geo();
  },
  forget(hi) {   // forget-me-not: a little cloud of small blue stars with a yellow eye
    const p = new Plant(), R = rand(51), n = hi ? 7 : 4, cv = (u) => V(0.03 * Math.sin(u * 3), 0.5 * u, 0.02 * u);
    p.tube(cv, () => 0.022, hi ? 5 : 2, hi ? 6 : 3, stemC);
    for (let k = 0; k < (hi ? 7 : 4); k++) p.leaf(V(0, 0.03, 0), k * GA, { len: 0.42 + 0.1 * R(), w: 0.07, e0: 58, e1: 2, shape: LANCE, nu: hi ? 7 : 2, nv: hi ? 4 : 1, delay: 0.08, close: 28 });
    for (let s = 0; s < n; s++) {
      const a = s * GA, b = cv(0.55 + 0.45 * s / n), q = 0.06 + 0.2 * Math.sqrt(s / n), e = V(Math.cos(a) * q, 0.66 + 0.2 * (1 - s / n) + 0.05 * R(), Math.sin(a) * q); p.root(); p.tube((u) => b.clone().lerp(e, u).add(V(0, 0.03 * Math.sin(u * 3.14), 0)), () => 0.011, hi ? 3 : 1, 3, stemC, { delay: 0.2 });
      for (let f = 0; f < (hi ? 4 : 2); f++) { const t = f * 1.57 + s, c = e.clone().add(f ? V(Math.cos(t) * 0.075, 0.012 * (f % 2), Math.sin(t) * 0.075) : V(0, 0.03, 0)), d = V((c.x) * 1.6, 1, (c.z) * 1.6 - 0.25); p.frame(c, d); for (let k = 0; k < 5; k++) p.petal(k * 1.2566 + t, { len: 0.072, w: 0.037, r0: 0.008, e0: 14, e1: -6, cup: 0.25, round: 0, tipR: hi ? 0.5 : 0, shape: (u) => 0.35 + 0.65 * Math.sin(Math.PI * (0.06 + 0.5 * u)), nu: hi ? 7 : 1, nv: hi ? 4 : 1, delay: 0.42 + 0.03 * (s + f), close: 70, rough: 0.55, trans: 0.7, cell: hi ? 'pleat' : 'plain' }, (u) => [1, 1, 1, hi ? Math.min(1, 0.1 + u * 3) : 0.55 + 0.45 * u]); p.disc(0.02, 0.014, [1.0, 0.78, 0.12], [1.0, 0.9, 0.3], 0, { hi: false, y: 0.008 }); }
    }
    if (hi) p.dew(6, 0.01, 6); return p.geo();
  },
  lavender(hi) {
    const p = new Plant(), R = rand(61), N = hi ? 5 : 3;
    for (let s = 0; s < N; s++) { const a = s * GA, h = 1.25 - 0.16 * (s % 3), l = 0.1 + 0.2 * Math.sqrt(s / N), cv = (u) => V(Math.cos(a) * l * u * u, h * u, Math.sin(a) * l * u * u); p.root(); p.tube(cv, () => 0.014, hi ? 6 : 2, hi ? 5 : 3, (u) => [...mix([0.30, 0.46, 0.26], [0.46, 0.62, 0.40], u), 0]); const m = hi ? 84 : 8; for (let k = 0; k < m; k++) { const u = 0.6 + 0.4 * k / (m - 1), c = cv(u), b = k * GA, r = (hi ? 0.046 : 0.05) * Math.sin(Math.PI * (0.2 + 0.72 * (u - 0.6) / 0.4)) + 0.008, d = V(Math.cos(b), 0.6, Math.sin(b)).normalize(); p.at = c; p.dot(c.clone().addScaledVector(V(Math.cos(b), 0, Math.sin(b)), r * 0.6), hi ? 0.0195 : 0.06, mix([0.72, 0.72, 0.84], [1.1, 1.06, 1.1], R()), { tall: hi ? 2.2 : 1.3, tint: 1, soft: hi, delay: 0.32 + 0.4 * (u - 0.6) / 0.4, trans: 0.5 }, d, hi ? 6 : 4); } }
    for (let k = 0; k < (hi ? 16 : 5); k++) p.leaf(V(0, 0.02, 0), k * GA, { len: 0.4 + 0.2 * R(), w: 0.022, e0: 74 - 12 * R(), e1: 40, shape: LANCE, cell: 'blade', nu: hi ? 4 : 2, nv: 1, delay: 0.06, close: 16, dark: [0.38, 0.54, 0.36], light: [0.54, 0.70, 0.50] });
    return p.geo();
  },
  // the ground a flower brings along: a tuft of grass blades and a few clover leaves, it pops up with the flower
  turf(hi) {
    const p = new Plant(), R = rand(19), n = hi ? 34 : 11;
    for (let k = 0; k < n; k++) { const q = Math.sqrt((k + 0.4) / n), a = k * GA, r = 0.5 * q, l = (0.34 + 0.34 * R()) * (1.15 - 0.5 * q); p.leaf(V(Math.cos(a) * r, -0.01, Math.sin(a) * r), a + (R() - 0.5) * 1.4, { len: l, w: hi ? 0.026 : 0.045, e0: 86 - 22 * q * R(), e1: 62 - 46 * q - 20 * R(), shape: LANCE, cell: 'blade', cup: 0.5, nu: hi ? 5 : 2, nv: 1, delay: 0.15 * q, close: 10, trans: 0.4 }, 1); }
    if (hi) for (let k = 0; k < 7; k++) { const a = k * 2.1 + 0.6, r = 0.2 + 0.3 * R(), x = Math.cos(a) * r, z = Math.sin(a) * r; for (let j = 0; j < 3; j++) p.leaf(V(x, 0.07 + 0.05 * (k % 3), z), a + j * 2.094, { len: 0.11, w: 0.05, e0: 12, e1: -6, shape: LANCE, cell: 'leaf', cup: 0.2, nu: 3, nv: 2, delay: 0.2, close: 40 }, 1); }
    return p.geo();
  },
};
export const KINDS = Object.keys(BUILD);
const GEO = {}; export const bloomGeo = (kind, hi) => (GEO[kind + (hi ? 1 : 0)] ||= BUILD[kind](hi));

// ---- the shader: growing, opening, picked, wind
const HEAD = `
attribute vec3 aCol, aBase, aAxis, aMat; attribute vec2 aGrow; attribute vec4 aHinge; uniform float uT, uWind;
#ifdef USE_INSTANCING
attribute vec4 aLife; attribute vec3 aTint;
#else
uniform vec4 aLife; uniform vec3 aTint;
#endif
varying vec3 vBC; varying vec2 vBM; varying float vSh;
vec3 rotA(vec3 v, vec3 k, float a) { float c = cos(a), s = sin(a); return v * c + cross(k, v) * s + k * dot(k, v) * (1.0 - c); }
float backOut(float x) { x = clamp(x, 0.0, 1.0); float q = x - 1.0; return 1.0 + 2.3 * q * q * q + 1.3 * q * q; }
void bloomAt(out vec3 P, inout vec3 N) {
  float g = clamp((uT - aLife.x) / abs(aLife.z), 0.0, 1.0), away = aLife.z < 0.0 ? step(0.0, uT - aLife.y) : smoothstep(0.0, 0.22, uT - aLife.y); if (uT < aLife.w) away = 1.0;
  float st = 1.0 - pow(1.0 - clamp(g / 0.62, 0.0, 1.0), 2.6), ls = backOut((g - aGrow.x * 0.35) / (abs(aGrow.y) * 0.55 + aGrow.x * 0.75)), op = smoothstep(0.0, 1.0, clamp((g - aGrow.x - 0.02) / 0.36, 0.0, 1.0));   // the closed bud rides up on the stem, then opens
  if (aGrow.y < 0.0) ls *= 0.4 + 0.6 * op;   // (the middle stays small while the bud is closed)
  vec3 L = position - aBase; float ang = aHinge.w * (1.0 - op);
  if (abs(ang) > 0.001) { vec3 h = aHinge.xyz - aBase; L = h + rotA(L - h, aAxis, -ang); N = rotA(N, aAxis, -ang); }
  P = (aBase * st + L * ls) * (1.0 - away);
}
`;
const WIND = `
  #ifdef USE_INSTANCING
  { float gy = max(0.0, transformed.y), ph = dot(instanceMatrix[3].xz, vec2(0.7, 0.53)), wv = sin(dot(instanceMatrix[3].xz, vec2(0.075, 0.05)) - uT * 1.25); vec2 bd = (vec2(0.86, 0.5) * (0.03 + 0.06 * pow(0.5 + 0.5 * wv, 3.0)) + 0.03 * vec2(sin(uT * 2.1 + ph), cos(uT * 1.7 + ph * 1.3))) * uWind;
    vec2 X = normalize(instanceMatrix[0].xz + vec2(1e-5)); mat2 rb = mat2(X.x, -X.y, X.y, X.x); transformed.xz += (rb * bd) * gy * (0.35 + 0.65 * min(1.0, gy)) * (gy > 1.5 ? 1.5 / gy : 1.0); }
  #endif
`;
function inject(mat, life, tint, depth) {
  const old = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uT; sh.uniforms.uWind = uWind; sh.uniforms.uGlow = uGlow; if (life) { sh.uniforms.aLife = { value: life }; sh.uniforms.aTint = { value: tint }; }
    sh.vertexShader = HEAD + sh.vertexShader;
    if (depth) { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `vec3 transformed, bN_ = vec3(0.0, 1.0, 0.0); bloomAt(transformed, bN_); ${WIND}`); return; }
    sh.vertexShader = sh.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal; vec3 bP_; bloomAt(bP_, objectNormal);').replace('#include <begin_vertex>', `vec3 transformed = bP_; ${WIND} vBC = mix(aCol, aCol * aTint, aMat.x); vBM = aMat.yz;
    { vec3 wp = transformed;
      #ifdef USE_INSTANCING
      wp = (instanceMatrix * vec4(transformed, 1.0)).xyz;
      #endif
      vSh = dot((modelMatrix * vec4(wp, 1.0)).xyz, vec3(0.42, 0.9, 0.34)); }`);
    sh.fragmentShader = 'varying vec3 vBC; varying vec2 vBM; varying float vSh; uniform float uGlow, uT;\n' + sh.fragmentShader.replace('#include <color_fragment>', 'if (vBM.x < 0.0) diffuseColor.rgb = vec3(0.62); diffuseColor.rgb *= vBC;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vBM.x < 0.0 ? 0.04 : vBM.x;')
      // light that comes THROUGH a petal: bright from behind, like stained glass; and the soft glow of a kind deed at night (uGlow)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        #if NUM_DIR_LIGHTS > 0
        { float bk = max(0.0, dot(-normal, directionalLights[0].direction)); totalEmissiveRadiance += diffuseColor.rgb * diffuseColor.rgb * directionalLights[0].color * bk * 0.11 * vBM.y; }
        #endif
        #if NUM_DIR_LIGHTS > 0
        { float fr = pow(1.0 - abs(dot(normal, normalize(vViewPosition))), 2.6); if (vBM.x < 0.0) { float far = 0.5 - 0.5 * dot(normal, directionalLights[0].direction); totalEmissiveRadiance += directionalLights[0].color * (diffuseColor.rgb * far * far * 0.9 + vec3(0.05) * fr); }
          else totalEmissiveRadiance += diffuseColor.rgb * directionalLights[0].color * fr * 0.085 * vBM.y; }
        #endif
        { float wv = pow(0.5 + 0.5 * sin(vSh * 1.5 - uT * 2.1), 7.0), pet = smoothstep(0.3, 0.5, vBM.y); totalEmissiveRadiance += (diffuseColor.rgb * 0.8 + vec3(0.10, 0.09, 0.06)) * wv * 0.2 * pet + diffuseColor.rgb * 0.03 * pet; }      // magic: a soft shine that wanders over the petals
        totalEmissiveRadiance += diffuseColor.rgb * uGlow * vBM.y;`);
  };
  mat.customProgramCacheKey = () => `bloom${life ? 1 : 0}${depth ? 1 : 0}`; return mat;
}
const bloomMat = (life, tint) => { const A = atlas(); return inject(new THREE.MeshStandardMaterial({ map: A.map, bumpMap: A.bump, bumpScale: 1.5, roughness: 0.6, side: THREE.DoubleSide }), life, tint, false); };
let SH = null;
const shade = (mesh, life, tint) => { if (!life && SH) { [mesh.customDepthMaterial, mesh.customDistanceMaterial] = SH; mesh.castShadow = mesh.receiveShadow = true; return mesh; } mesh.customDepthMaterial = inject(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), life, tint, true); mesh.customDistanceMaterial = inject(new THREE.MeshDistanceMaterial({ side: THREE.DoubleSide }), life, tint, true); if (!life) SH = [mesh.customDepthMaterial, mesh.customDistanceMaterial]; mesh.castShadow = mesh.receiveShadow = true; return mesh; };
const tintOf = (kind, color, k = 0) => { const P = PALETTE[kind], c = color || P[Math.floor(k * P.length) % P.length]; return new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace); };

// one flower as part of a prop model
export function bloomPart(p) {
  const life = new THREE.Vector4(-1e6, 1e9, 1, 0), c = tintOf(p.kind, p.color), m = shade(new THREE.Mesh(bloomGeo(p.kind, p.lod !== 0), bloomMat(life, V(c.r, c.g, c.b))), life, V(c.r, c.g, c.b)), s = p.s ?? 1;
  m.position.set(...(p.pos || [0, 0, 0])); m.rotation.set(...(p.rot || [0, 0, 0]).map((d) => d * DEG)); m.scale.setScalar(s); if (p.drop) m.translateY(-p.drop * s); m.frustumCulled = false; m.userData.label = 'bloom:' + p.kind; return m;
}

// the shine round every flower: a soft halo in its own colour and, now and then, a little star that flashes on a petal
const GLINT = () => new THREE.ShaderMaterial({ uniforms: { uT, uGlow }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  vertexShader: `attribute vec4 iP, aLife; attribute vec3 aTint; attribute vec4 iR; uniform float uT; varying vec2 vP; varying vec3 vC; varying float vA, vTw; varying vec2 vO;
    void main() { float g = clamp((uT - aLife.x) / abs(aLife.z), 0.0, 1.0), away = aLife.z < 0.0 ? step(0.0, uT - aLife.y) : smoothstep(0.0, 0.22, uT - aLife.y); if (uT < aLife.w) away = 1.0;
      float st = 1.0 - pow(1.0 - clamp(g / 0.62, 0.0, 1.0), 2.6), op = smoothstep(0.35, 1.0, g) * (1.0 - away), born = exp(-pow((uT - aLife.x - abs(aLife.z)) * 2.4, 2.0));
      vec3 w = vec3(iP.x, iR.w + (iP.y - iR.w) * st, iP.z); vec4 mv = viewMatrix * vec4(w, 1.0); float k = iP.w * 2.1 * (0.9 + 0.1 * sin(uT * 2.0 + iR.x * 6.28)) * (1.0 + 0.5 * born); mv.xy += position.xy * 2.0 * k; mv.z += iP.w * 0.55; gl_Position = projectionMatrix * mv;
      vP = position.xy * 2.0; vC = aTint; float ph = uT * (0.55 + 0.35 * iR.y) + iR.x * 7.0, c = floor(ph), f = fract(ph); vTw = max(pow(sin(3.14159 * clamp(f * 2.6, 0.0, 1.0)), 3.0), born); vO = 0.27 * vec2(sin(c * 12.9 + iR.x * 40.0), cos(c * 7.7 + iR.z * 50.0)); vA = op * smoothstep(0.6, 2.2, -mv.z); }`,
  fragmentShader: `uniform float uGlow; varying vec2 vP, vO; varying vec3 vC; varying float vA, vTw;
    void main() { float r = length(vP); if (r > 1.0 || vA < 0.004) discard; float h = exp(-r * r * 4.2) * (1.0 - r * r) * (0.07 + 0.1 * uGlow); vec2 q = abs(vP - vO); float e = max(0.0, 1.0 - r * r), s = (exp(-q.x * 85.0 - q.y * 11.0) + exp(-q.y * 85.0 - q.x * 11.0) + 0.7 * exp(-dot(q, q) * 900.0)) * vTw * e;
      gl_FragColor = vec4((mix(vC, vec3(1.0, 0.95, 0.8), 0.25) * h + vec3(1.0, 0.95, 0.78) * s * 0.85) * vA, 1.0); }` });

// all flowers of the map and the story, in squares
const FIELD = [], _c = new THREE.Vector3();
export function buildBlooms(scene, list, chunk = 14) {
  FIELD.length = 0; if (!list || !list.length) return 0;
  const bins = new Map(), mat = bloomMat(null), glint = GLINT(), ghost = bloomMat(null), q = new THREE.Quaternion(), e = new THREE.Euler();
  ghost.colorWrite = ghost.depthWrite = false;
  list.forEach((b, i) => { const k = `${b[5]}|${Math.floor(b[0] / chunk)}|${Math.floor(b[2] / chunk)}|${b[13] ?? ''}`; if (!bins.has(k)) bins.set(k, []); bins.get(k).push([b, i]); });
  for (const [key, L] of bins) {
    const kind = key.split('|')[0], n = L.length, life = new Float32Array(n * 4), tint = new Float32Array(n * 3), Ms = [];
    L.forEach(([b, i], j) => { const r = rand(i * 7 + 5), k = r(); q.setFromEuler(e.set((b[9] || 0) * DEG, (b[3] || 0) * DEG, (b[10] || 0) * DEG, 'YXZ')); Ms.push(new THREE.Matrix4().compose(V(b[0], b[1] + groundAt(b[0], b[2]), b[2]), q, V(b[4], b[4], b[4]))); const c = tintOf(kind, b[6], k), v = 0.94 + 0.12 * r(); tint.set([c.r * v, c.g * v, c.b * v], j * 3); life.set([b[7] ?? -1e6, b[8] ?? 1e9, SPEED[kind] * (0.9 + 0.25 * r()) * (b[12] ? -1 : 1), b[11] ?? -1e6], j * 4); });
    const pair = [1, 0, 0].map((hi, w) => {
      const src = bloomGeo(kind, hi), g = new THREE.BufferGeometry(); for (const k of Object.keys(src.attributes)) g.setAttribute(k, src.attributes[k]); g.setIndex(src.index); if (!src.boundingSphere) src.computeBoundingSphere(); g.boundingSphere = src.boundingSphere.clone(); g.setAttribute('aLife', new THREE.InstancedBufferAttribute(life, 4)); g.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3));
      const im = shade(new THREE.InstancedMesh(g, mat, n)); Ms.forEach((M, j) => im.setMatrixAt(j, M)); im.computeBoundingSphere(); im.userData.label = 'bloom:' + kind; im.visible = false; if (hi || kind === 'turf') im.castShadow = false; if (w === 2) { im.material = ghost; im.receiveShadow = false; im.userData.label = 'ghost'; } if (w === 2 && kind === 'turf') return null; scene.add(im); return im;
    });
    let gl = null;
    if (HEADS[kind]) {
      const hd = HEADS[kind], q4 = new THREE.PlaneGeometry(1, 1), ig = new THREE.InstancedBufferGeometry(), iP = new Float32Array(n * 4), iR = new Float32Array(n * 4); ig.index = q4.index; ig.setAttribute('position', q4.attributes.position); ig.instanceCount = n;
      L.forEach(([b, i], j) => { const r = rand(i * 13 + 3), v = V(hd[0], hd[1], hd[2]).applyMatrix4(Ms[j]); iP.set([v.x, v.y, v.z, hd[3] * b[4]], j * 4); iR.set([r(), r(), r(), b[1]], j * 4); });
      ig.setAttribute('iP', new THREE.InstancedBufferAttribute(iP, 4)); ig.setAttribute('iR', new THREE.InstancedBufferAttribute(iR, 4)); ig.setAttribute('aLife', new THREE.InstancedBufferAttribute(life, 4)); ig.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3)); ig.boundingSphere = pair[0].boundingSphere.clone(); ig.boundingSphere.radius += 2;
      gl = new THREE.Mesh(ig, glint); gl.renderOrder = 5; gl.userData.label = 'glint'; gl.visible = false; scene.add(gl);
    }
    FIELD.push({ size: Math.max(1, ...L.map(([b]) => (b[4] > 1.7 ? b[4] * 1.6 : 1))), gl, gh: pair[2], far: false, hi: pair[0], lo: pair[1], on: true, near: false, t0: Math.min(...L.map(([b]) => Math.max(b[7] ?? -1e6, b[11] ?? -1e6))), t1: Math.max(...L.map(([b]) => (b[8] ?? 1e9) + (b[12] ? 0 : 0.25))) });
  }
  return list.length;
}
// once per shot: squares near one of the camera's places show the close build (near = studs to the edge of the square)
export function bloomLOD(cams, near = 6.5) { for (const f of FIELD) { const s = f.hi.boundingSphere; _c.copy(s.center); const d = Math.min(...cams.map((c) => c.distanceTo(_c))) - s.radius; f.near = d < near * f.size; f.far = d > 42; show(f); } }
