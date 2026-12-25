// Fractal trees, alpha-masked cards and displaced ground (user, Series 117 Part 3: "alpha masking and fractal tree and displacement mapping").
//   fractal trees   a trunk that forks into limbs, limbs into branches, branches into twigs by the same rule (5 levels). The bark is really displaced: deep ridges cut into the
//                   geometry of trunk and limbs, plus a bark texture with its own normal map. A few grown shapes per style are shared (instanced) by the whole wood.
//   alpha masking   leaves, bare twigs, hanging moss, fern fronds, ivy: pictures cut out by their alpha, thousands of cards in one draw call
//   terrain         ground with real bumps and hollows, flat where people walk; grass and ferns stand on it (groundAt)
// map.foliage: {kind: 'fractal', style: 'oak' | 'dead' | 'grim', look: 'leaf' | 'blossom' | null, colors, leaves (cards per tree), moss (strands), trees: [[x, y, z, yaw, scale, variant], ...], bark: [r,g,b]}
//              {kind: 'fern', at: [[x, y, z, scale], ...], colors}      {kind: 'ivy', wall: [x, y, z, yaw, w, h], n, colors, seed}      {kind: 'moss', at: [[x, y, z, yaw, len], ...]}
// map part {shape: 'Terrain', size: [sx, height, sz], pos, flat: [[x, z, r], ...], lanes: [[x0, z0, x1, z1, half width], ...], seed}
import * as THREE from 'three';

const rand = (seed) => { let s = (seed * 2654435761) >>> 0 || 1; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };
const lerp = (a, b, t) => a + (b - a) * t, clamp = (v) => Math.min(1, Math.max(0, v)), smooth = (t) => t * t * (3 - 2 * t);
const h2 = (x, y) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const vn = (x, y) => { const X = Math.floor(x), Y = Math.floor(y), u = smooth(x - X), v = smooth(y - Y); return lerp(lerp(h2(X, Y), h2(X + 1, Y), u), lerp(h2(X, Y + 1), h2(X + 1, Y + 1), u), v); };

// ---------------------------------------------------------------- the ground
const LAND = [];
export function clearLand() { LAND.length = 0; }
export function addLand(p) { LAND.push({ x0: p.pos[0] - p.size[0] / 2, x1: p.pos[0] + p.size[0] / 2, z0: p.pos[2] - p.size[2] / 2, z1: p.pos[2] + p.size[2] / 2, y: p.pos[1], a: p.size[1], s: p.seed || 0, valley: p.valley, flat: p.flat || [], lanes: p.lanes || [] }); }
export function groundAt(x, z) {   // how much higher the ground is here than its base (0 where nothing is set)
  for (const L of LAND) {
    if (L.valley) { if (x < L.x0 || x > L.x1 || z < L.z0 || z > L.z1) continue; const X = x - (L.x0 + L.x1) / 2, u = Math.max(0, (z - 10) / 60); return 1.2 + 7.5 * Math.pow(u, 1.2) + 2.2 * Math.sin(X * 0.11 + 1.3) * Math.cos(z * 0.09) + 1.4 * Math.sin(X * 0.05 - z * 0.07); }   // the valley of the long-ago lights (stones_set.py: valley_y)
    if (x < L.x0 || x > L.x1 || z < L.z0 || z > L.z1) continue;
    let k = Math.min(1, Math.min(x - L.x0, L.x1 - x, z - L.z0, L.z1 - z) / 4);                       // sinks to nothing at the edge
    for (const [a, b, r] of L.flat) k *= smooth(clamp((Math.hypot(x - a, z - b) - r) / 4));
    for (const [a, b, c, d, w] of L.lanes) { const ux = c - a, uz = d - b, t = clamp(((x - a) * ux + (z - b) * uz) / (ux * ux + uz * uz)); k *= smooth(clamp((Math.hypot(x - a - ux * t, z - b - uz * t) - w) / 3)); }
    if (k <= 0) return L.y;
    const n = 0.5 * vn(x * 0.11 + L.s, z * 0.11) + 0.27 * vn(x * 0.31, z * 0.31 + L.s) + 0.15 * vn(x * 0.9 + 7, z * 0.9) + 0.08 * vn(x * 2.3, z * 2.3 + 3);
    return L.y + L.a * k * n;
  }
  return 0;
}
export function terrainGeometry(p) {
  const [sx, , sz] = p.size, step = p.step || 0.5, nx = Math.ceil(sx / step), nz = Math.ceil(sz / step), g = new THREE.PlaneGeometry(sx, sz, nx, nz); g.rotateX(-Math.PI / 2);
  const P = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i) + p.pos[0], z = P.getZ(i) + p.pos[2]; P.setXYZ(i, x, groundAt(x, z), z); uv.setXY(i, x / 8, z / 8); }
  g.computeVertexNormals(); return g;
}
export function groundTexture(color, kind) {   // forest floor: earth, needles, small stones, rotten leaves. kind 'n' = its normal map
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true }), R = rand(77);
  const col = (k, a = 1) => `rgba(${color.map((v) => Math.max(0, Math.min(255, v * k | 0))).join()},${a})`, wrap = (x, y, r, f) => { for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) if (x + dx > -r && x + dx < S + r && y + dy > -r && y + dy < S + r) { g.save(); g.translate(x + dx, y + dy); f(); g.restore(); } };
  const n = kind === 'n'; g.fillStyle = n ? '#707070' : col(0.8); g.fillRect(0, 0, S, S);
  for (let i = 0; i < 260; i++) { const x = R() * S, y = R() * S, r = 14 + R() * 46, k = R(); wrap(x, y, r, () => { const q = g.createRadialGradient(0, 0, 0, 0, 0, r); q.addColorStop(0, n ? `rgba(${k > 0.5 ? '190,190,190' : '50,50,50'},0.22)` : col(k > 0.5 ? 1.25 : 0.55, 0.3)); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(-r, -r, 2 * r, 2 * r); }); }
  for (let i = 0; i < 520; i++) { const x = R() * S, y = R() * S, a = R() * 6.28, r = 2.5 + R() * 6, k = 0.7 + R() * 0.9; wrap(x, y, r, () => { g.rotate(a); g.fillStyle = n ? `rgb(${150 + R() * 100 | 0},0,0)`.replace(/(\d+),0,0/, '$1,$1,$1') : `rgb(${110 * k | 0},${106 * k | 0},${102 * k | 0})`; g.beginPath(); g.ellipse(0, 0, r, r * 0.7, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(0,0,0,0.3)'; g.beginPath(); g.ellipse(0, r * 0.35, r * 0.95, r * 0.42, 0, 0, 7); g.fill(); }); }
  for (let i = 0; i < 2600; i++) { const x = R() * S, y = R() * S, a = R() * 6.28, l = 6 + R() * 13, v = R(); wrap(x, y, l, () => { g.rotate(a); g.strokeStyle = n ? `rgba(230,230,230,0.8)` : [`rgba(120,84,50,0.75)`, `rgba(84,62,40,0.8)`, `rgba(58,46,34,0.8)`][v * 3 | 0]; g.lineWidth = 1.3; g.beginPath(); g.moveTo(-l / 2, 0); g.quadraticCurveTo(0, 2 * (v - 0.5), l / 2, 0); g.stroke(); }); }
  for (let i = 0; i < 330; i++) { const x = R() * S, y = R() * S, a = R() * 6.28, r = 7 + R() * 9, v = R(); wrap(x, y, r * 1.2, () => { g.rotate(a); g.fillStyle = n ? 'rgba(210,210,210,0.85)' : [`rgb(104,66,38)`, `rgb(82,58,36)`, `rgb(126,84,44)`, `rgb(66,56,40)`][v * 4 | 0]; g.beginPath(); g.moveTo(0, r); g.bezierCurveTo(-r * 0.7, r * 0.3, -r * 0.5, -r * 0.6, 0, -r); g.bezierCurveTo(r * 0.5, -r * 0.6, r * 0.7, r * 0.3, 0, r); g.fill(); g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 1.4; g.beginPath(); g.moveTo(0, r); g.lineTo(0, -r); g.stroke(); }); }
  if (n) return normalFrom(g.getImageData(0, 0, S, S).data, S, 2.4);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function normalFrom(d, S, k) {
  const at = (x, y) => d[(((y + S) % S) * S + ((x + S) % S)) * 4] / 255, o = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const nx = (at(x - 1, y) - at(x + 1, y)) * k, ny = (at(x, y + 1) - at(x, y - 1)) * k, l = Math.hypot(nx, ny, 1), i = (y * S + x) * 4; o[i] = (nx / l * 0.5 + 0.5) * 255; o[i + 1] = (ny / l * 0.5 + 0.5) * 255; o[i + 2] = (1 / l * 0.5 + 0.5) * 255; o[i + 3] = 255; }
  const t = new THREE.DataTexture(o, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}

// ---------------------------------------------------------------- bark: height (used three times: geometry, normal map, colour)
const barkH = (a, y, s) => {   // a = angle 0..1 round the trunk, y = studs up. Long plates split by deep cracks, twisting a little
  const w = vn(a * 9 + s, y * 0.55) * 0.9 + vn(a * 21, y * 1.4 + s) * 0.35, u = (a * 11 + 0.22 * y + w * 0.9), r = Math.abs((((u % 1) + 1) % 1) * 2 - 1);
  const plate = Math.pow(1 - Math.pow(r, 3.2), 0.8), cross = Math.abs((((y * 0.62 + Math.floor(u) * 0.37 + 0.35 * vn(a * 14, y * 0.8)) % 1) + 1) % 1 * 2 - 1);
  return clamp(plate * (0.72 + 0.28 * (1 - Math.pow(cross, 9))) - 0.12 * vn(a * 60, y * 7));
};
let _bark = null;
function barkMaps() {
  if (_bark) return _bark; const S = 512, H = new Uint8ClampedArray(S * S * 4), C = document.createElement('canvas'); C.width = C.height = S; const g = C.getContext('2d'), im = g.createImageData(S, S);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const U = x / S, V = y / S, m = smooth(clamp((V - 0.86) / 0.14)), m2 = smooth(clamp((U - 0.92) / 0.08)), f = (a, b) => barkH(a, b * 8, 3), h = lerp(lerp(f(U, V), f(U, V - 1), m), lerp(f(U - 1, V), f(U - 1, V - 1), m), m2) , i = (y * S + x) * 4;
    H[i] = h * 255; const k = 0.34 + 0.72 * h + 0.16 * (vn(U * 40, V * 40) - 0.5); im.data[i] = 255 * clamp(k); im.data[i + 1] = 250 * clamp(k); im.data[i + 2] = 242 * clamp(k); im.data[i + 3] = 255;
  }
  g.putImageData(im, 0, 0); const map = new THREE.CanvasTexture(C); map.wrapS = map.wrapT = THREE.RepeatWrapping; map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 4;
  return (_bark = { map, normal: normalFrom(H, S, 3.2) });
}

// ---------------------------------------------------------------- growing
const STYLES = {   // len: trunk; kids / ang / shrink per level; twist: how crooked; up: pull towards the light (+) or the ground (-); from: where the first limbs start; r: trunk radius
  oak: { len: 6.6, kids: [6, 4, 4, 3], ang: [0.86, 0.72, 0.7, 0.75], shrink: [0.74, 0.62, 0.58, 0.55], twist: [0.10, 0.22, 0.3, 0.35], up: [0.1, 0.05, 0.03, 0.0], from: 0.42, r: 0.62, flare: 1.75 },
  dead: { len: 9.5, kids: [7, 4, 3, 3], ang: [1.05, 0.8, 0.95, 0.9], shrink: [0.62, 0.58, 0.6, 0.62], twist: [0.2, 0.42, 0.55, 0.6], up: [0.06, 0.02, -0.1, -0.18], from: 0.36, r: 0.7, flare: 2.1 },
  grim: { len: 13.5, kids: [6, 3, 3, 3], ang: [1.2, 0.85, 0.9, 1.0], shrink: [0.5, 0.6, 0.6, 0.6], twist: [0.13, 0.4, 0.55, 0.6], up: [0.1, -0.04, -0.14, -0.2], from: 0.46, r: 0.85, flare: 2.3 },
};
function grow(style, seed, far = false) {   // far: the same tree with fewer faces, for the back rows
  const o = STYLES[style], R = rand(seed * 31 + 7), segs = [], tips = [], V = () => new THREE.Vector3(R() - 0.5, R() - 0.5, R() - 0.5), UP = new THREE.Vector3(0, 1, 0), LV = o.kids.length;
  const limb = (p, d, len, r, lv) => {
    const n = [16, 9, 6, 4, 3][lv], end = lv === LV ? r * 0.12 : r * [0.4, 0.34, 0.32, 0.3][lv], pts = [p.clone()], rad = [r], q = p.clone(), v = d.clone(), tw = o.twist[Math.min(lv, 3)], up = o.up[Math.min(lv, 3)];
    const dir = [v.clone()];
    for (let i = 1; i <= n; i++) { v.addScaledVector(V(), tw * 2.1 / Math.sqrt(n / 5)).addScaledVector(UP, up).normalize(); q.addScaledVector(v, len / n); pts.push(q.clone()); rad.push(lerp(r, end, Math.pow(i / n, 0.9))); dir.push(v.clone()); }
    segs.push({ pts, rad, lv });
    if (lv >= 2) for (let i = 1; i <= n; i++) tips.push([pts[i], dir[i], lv, i / n]);
    if (lv === LV) return;
    const K = o.kids[lv], a0 = R() * 6.28;
    for (let k = 0; k < K; k++) {
      const last = k === K - 1, u = last ? 0.97 : lerp(lv === 0 ? o.from : 0.28, 0.93, (k + 0.3 + 0.5 * R()) / (K - 0.4)), f = u * n, i = Math.min(n - 1, Math.floor(f)), b = pts[i].clone().lerp(pts[i + 1], f - i), t = dir[i + 1], br = lerp(rad[i], rad[i + 1], f - i);
      const side = new THREE.Vector3().crossVectors(t, Math.abs(t.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : UP).normalize().applyAxisAngle(t, a0 + k * 2.4 + R() * 0.7), ang = o.ang[lv] * (last ? 0.3 : 0.8 + 0.4 * R());
      limb(b, t.clone().multiplyScalar(Math.cos(ang)).addScaledVector(side, Math.sin(ang)).normalize(), len * o.shrink[lv] * (0.78 + 0.44 * R()) * (lv === 0 ? 1.12 - 0.4 * u : 1), Math.max(0.012, br * (last ? 0.92 : 0.62)), lv + 1);
    }
  };
  limb(new THREE.Vector3(0, -0.3, 0), new THREE.Vector3((R() - 0.5) * 0.16, 1, (R() - 0.5) * 0.16).normalize(), o.len, o.r, 0);
  // geometry: a tube round every limb, trunk and limbs displaced by the bark
  const pos = [], uv = [], col = [], idx = [], A = new THREE.Vector3(), B = new THREE.Vector3(), T = new THREE.Vector3();
  const roots = Array.from({ length: 7 }, (_, k) => [k / 7 * 6.283 + R() * 0.5, 0.5 + R() * 0.7]);
  for (const { pts, rad, lv } of segs) {
    if (far && lv >= 4) continue;
    const nr = (far ? [14, 7, 5, 3] : [26, 11, 7, 5, 4])[lv], sub = far ? 1 : lv === 0 ? 3 : lv === 1 ? 2 : 1, N = (pts.length - 1) * sub, base = pos.length / 3; let run = 0, prev = null;
    A.set(1, 0, 0);
    for (let j = 0; j <= N; j++) {
      const f = j / sub, i = Math.min(pts.length - 2, Math.floor(f)), w = f - i, c = pts[i].clone().lerp(pts[i + 1], w), r0 = lerp(rad[i], rad[i + 1], w); T.copy(pts[i + 1]).sub(pts[i]).normalize();
      A.addScaledVector(T, -A.dot(T)).normalize(); B.crossVectors(T, A); if (prev) run += c.distanceTo(prev); prev = c;
      for (let k = 0; k <= nr; k++) {
        const a = k / nr, th = a * 6.28318; let r = r0, h = 1;
        if (lv === 0) { const y = c.y; const fl = Math.exp(-Math.max(0, y) * 0.95) * (o.flare - 1); let rt = 0; for (const [ra, rl] of roots) { const dd = Math.abs(((th - ra + 9.4248) % 6.28318) - 3.14159); rt = Math.max(rt, rl * Math.exp(-dd * dd * 9)); } r *= 1 + fl * (0.35 + 1.15 * rt); h = barkH(a, y * 1.0, seed); r *= 1 - 0.2 * (1 - h); }
        else if (lv === 1) { h = barkH(a, run + seed, seed + 3); r *= 1 - 0.17 * (1 - h); }
        const cx = Math.cos(th), sx = Math.sin(th); pos.push(c.x + (A.x * cx + B.x * sx) * r, c.y + (A.y * cx + B.y * sx) * r, c.z + (A.z * cx + B.z * sx) * r); uv.push(a * Math.max(1, Math.round(r0 * 2.4)), run / 4);
        const s = (lv < 2 ? 0.55 + 0.5 * h : 0.92) * (lv === 0 ? 0.7 + 0.3 * clamp(c.y / 2.2) : 1); col.push(s, s, s);
      }
    }
    for (let j = 0; j < N; j++) for (let k = 0; k < nr; k++) { const a = base + j * (nr + 1) + k, b = a + nr + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
  const big = tips.filter((q) => q[2] >= 3 || q[3] > 0.4), C = new THREE.Vector3(); for (const q of big) C.add(q[0]); C.divideScalar(Math.max(1, big.length));
  return { g, tips: big, C, under: tips.filter((q) => q[2] === 2) };
}

// ---------------------------------------------------------------- pictures cut out by their alpha
const CARDS = {
  twig: (g, S, R) => {   // a bare fan of twigs, drawn by the same forking rule
    const b = (x, y, a, l, w, n) => { const x1 = x + Math.sin(a) * l, y1 = y - Math.cos(a) * l, m = (R() - 0.5) * l * 0.3, v = 60 + R() * 60 | 0; g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo((x + x1) / 2 + m, (y + y1) / 2, x1, y1); g.stroke(); if (n) for (let k = 0; k < 3; k++) b(x1 - Math.sin(a) * l * 0.28 * k, y1 + Math.cos(a) * l * 0.28 * k, a + (k - 1) * 0.55 + (R() - 0.5) * 0.7, l * (0.58 + 0.24 * R()), Math.max(2.0, w * 0.62), n - 1); };
    b(S / 2, S * 0.99, 0, S * 0.3, 9, 4);
  },
  moss: (g, S, R) => {   // beards of lichen: strands hanging from the top edge
    for (let i = 0; i < 74; i++) { const x = S * (0.08 + 0.84 * R()), l = S * (0.25 + 0.72 * R() * (1 - Math.abs(x / S - 0.5) * 1.1)), v = 120 + R() * 110 | 0; g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = 2 + R() * 3; g.beginPath(); g.moveTo(x, -2); g.bezierCurveTo(x + (R() - 0.5) * 40, l * 0.35, x + (R() - 0.5) * 46, l * 0.7, x + (R() - 0.5) * 30, l); g.stroke(); for (let k = 0; k < 6; k++) { const y = l * (0.2 + 0.7 * R()), d = (R() - 0.5) * 34; g.lineWidth = 1.8; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + d * 0.5, y + 8, x + d, y + 20 + R() * 16); g.stroke(); } }
  },
  frond: (g, S, R) => {   // a fern frond: a stem, leaflets getting smaller to the tip, each one toothed
    g.lineCap = 'round'; const M = 17; g.strokeStyle = 'rgb(150,150,150)'; g.lineWidth = 6; g.beginPath(); g.moveTo(S / 2, S); g.lineTo(S / 2, S * 0.03); g.stroke();
    for (let k = 0; k < M; k++) for (const s of [-1, 1]) { const u = (k + 0.5) / M, y = S * (0.95 - 0.9 * u), L = S * 0.47 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.16 + u * 0.84)), 0.8), a = 0.55 + 0.3 * u; for (let q = 0; q < 9; q++) { const t = (q + 0.4) / 9, x0 = S / 2 + s * L * t, y0 = y - L * t * Math.tan(a - 0.45), r = 13 * (1 - 0.72 * t) * (1 - 0.35 * u) + 2, v = 160 + 90 * R() | 0; g.fillStyle = `rgb(${v},${v},${v})`; for (const e of [-1, 1]) { g.beginPath(); g.ellipse(x0, y0 + e * r * 0.55, r * 0.95, r * 0.42, s * (e * 0.6 - 0.3), 0, 7); g.fill(); } } }
  },
  ivy: (g, S, R) => {   // ivy leaves with five points on a bit of vine
    g.strokeStyle = 'rgb(110,96,84)'; g.lineWidth = 7; g.beginPath(); g.moveTo(S * 0.1, S * 0.95); g.bezierCurveTo(S * 0.5, S * 0.7, S * 0.3, S * 0.35, S * 0.8, S * 0.05); g.stroke();
    for (let k = 0; k < 15; k++) { const x = S * (0.14 + 0.72 * R()), y = S * (0.12 + 0.76 * R()), r = 28 + R() * 20, a = (R() - 0.5) * 1.6 + Math.PI, v = 150 + R() * 100 | 0; g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = `rgb(${v},${v},${v})`; g.beginPath(); const P = [[0, -1.05], [0.3, -0.42], [0.92, -0.5], [0.55, 0.05], [0.74, 0.62], [0.14, 0.5], [0, 0.7], [-0.14, 0.5], [-0.74, 0.62], [-0.55, 0.05], [-0.92, -0.5], [-0.3, -0.42]]; P.forEach(([px, py], i) => (i ? g.lineTo(px * r, py * r) : g.moveTo(px * r, py * r))); g.closePath(); g.lineJoin = 'round'; g.lineWidth = 7; g.strokeStyle = `rgb(${v},${v},${v})`; g.fill(); g.stroke(); g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 2.4; for (const [px, py] of [[0, -0.9], [0.75, -0.42], [-0.75, -0.42]]) { g.beginPath(); g.moveTo(0, r * 0.5); g.lineTo(px * r, py * r); g.stroke(); } g.restore(); }
  },
};
const _card = {};
function cutout(look) {
  if (_card[look]) return _card[look]; const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true }); CARDS[look](g, S, rand(look.length * 13 + 5));
  const d = g.getImageData(0, 0, S, S).data; let m = 0, n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) { m += d[i]; n++; } m /= Math.max(1, n);
  for (let i = 0; i < d.length; i += 4) { const a = d[i + 3] / 255; if (a < 0.6) for (let k = 0; k < 3; k++) d[i + k] = d[i + k] * a + m * (1 - a); }                     // no dark rims round the cut
  const t = new THREE.DataTexture(new Uint8Array(d.buffer), S, S, THREE.RGBAFormat); t.colorSpace = THREE.SRGBColorSpace; t.flipY = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true;
  return (_card[look] = t);
}

const time = { value: 0 }; export const setTreeTime = (t) => { time.value = t; };
function swaying(mat, code) {
  mat.onBeforeCompile = (sh) => { sh.uniforms.uT = time; sh.vertexShader = 'uniform float uT;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n float ph = dot(instanceMatrix[3].xyz, vec3(0.7, 0.31, 0.53)); ${code}`); };
  return mat;
}

// put(look, x, z, item) = foliage.js: leaves go into its bins
export function buildTrees(scene, list, put, srgb) {
  const shapes = new Map(), inst = [], mk = (g, m, items, label, shadow = true) => { const im = new THREE.InstancedMesh(g, m, items.length); items.forEach(([M, c], i) => { im.setMatrixAt(i, M); im.setColorAt(i, c); }); im.computeBoundingSphere(); im.castShadow = shadow; im.receiveShadow = true; im.userData.label = 'foliage:' + label; scene.add(im); inst.push(im); return im; };
  const wood = new Map(), Zp = new THREE.Vector3(0, 0, 1), Yp = new THREE.Vector3(0, 1, 0);
  const cell = (x, z) => `${Math.floor(x / 60)}|${Math.floor(z / 60)}`, bag = {}, drop = (look, x, z, it) => { const k = look + '|' + cell(x, z); (bag[k] ||= []).push(it); };
  for (const f of list) {
    if (f.kind === 'fractal') {
      const bark = srgb(f.bark || [110, 84, 62]);
      f.trees.forEach(([x, y, z, yaw, s, vr = 0], ti) => {
        const key = f.style + vr; if (!shapes.has(key)) shapes.set(key, grow(f.style, vr % 10 + 1, vr >= 10)); const T = shapes.get(key), R = rand(Math.round(x * 13 + z * 7) + ti + 3);
        const gy = y + groundAt(x, z) * 0.6, M = new THREE.Matrix4().compose(new THREE.Vector3(x, gy, z), new THREE.Quaternion().setFromAxisAngle(Yp, yaw * Math.PI / 180), new THREE.Vector3(s, s, s));
        const wk = key + '|' + cell(x, z); if (!wood.has(wk)) wood.set(wk, { g: T.g, items: [] }); wood.get(wk).items.push([M, bark.clone().multiplyScalar(0.86 + 0.26 * R())]);
        const n = f.leaves || 0, C = T.C.clone().applyMatrix4(M), p = new THREE.Vector3();
        for (let i = 0; i < n && f.look; i++) {
          const [tp, td] = T.tips[Math.floor(R() * T.tips.length)]; p.copy(tp).add(new THREE.Vector3(R() - 0.5, R() - 0.5, R() - 0.5).multiplyScalar(1.15)).applyMatrix4(M);
          const out = p.clone().sub(C).normalize(), nrm = out.clone().multiplyScalar(0.9).add(new THREE.Vector3(0, 0.25, 0)).normalize(), face = out.add(new THREE.Vector3(R() - 0.5, R() - 0.35, R() - 0.5).multiplyScalar(1.6)).normalize(), q = (f.size || 1.25) * Math.sqrt(s) * (0.75 + 0.5 * R());
          put(f.look, p.x, p.z, { M: new THREE.Matrix4().compose(p.clone(), new THREE.Quaternion().setFromUnitVectors(Zp, face).multiply(new THREE.Quaternion().setFromAxisAngle(Zp, R() * 6.283)), new THREE.Vector3(q, q, q)), nrm, c: srgb(f.colors[Math.floor(R() * f.colors.length)], 0.78 + 0.26 * clamp((nrm.y + 1) / 2) + (R() - 0.5) * 0.12) });
        }
        for (let i = 0; i < (f.twigs || 0); i++) {   // fine twigs at the ends: alpha cards growing the way the branch points
          const [tp, td] = T.tips[Math.floor(R() * T.tips.length)], d = td.clone().transformDirection(M), q = s * (1.5 + 1.3 * R()), roll = new THREE.Quaternion().setFromAxisAngle(Yp, R() * 6.28);
          drop('twig', x, z, [new THREE.Matrix4().compose(tp.clone().applyMatrix4(M), new THREE.Quaternion().setFromUnitVectors(Yp, d).multiply(roll), new THREE.Vector3(q, q, q)), bark.clone().multiplyScalar(0.8)]);
        }
        for (let i = 0; i < (f.moss || 0) && T.under.length; i++) { const [tp] = T.under[Math.floor(R() * T.under.length)], w = 0.9 + R() * 1.1, l = 1.6 + 3.2 * R(); drop('moss', x, z, [new THREE.Matrix4().compose(tp.clone().applyMatrix4(M), new THREE.Quaternion().setFromAxisAngle(Yp, R() * 6.28), new THREE.Vector3(w, l, w)), srgb(f.mossColor || [84, 98, 84], 0.8 + 0.3 * R())]); }
      });
    } else if (f.kind === 'fern') {
      f.at.forEach(([x, y, z, s], i) => { const R = rand(i * 17 + Math.round(x * 5)), n = 7 + (R() * 4 | 0); for (let k = 0; k < n; k++) { const a = k / n * 6.283 + R() * 0.5, w = s * (0.62 + 0.2 * R()), l = s * (1.25 + 0.6 * R()); drop('frond', x, z, [new THREE.Matrix4().compose(new THREE.Vector3(x, y + groundAt(x, z), z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.12 + 0.22 * R(), a, 0, 'YXZ')), new THREE.Vector3(w, l, l)), srgb(f.colors[k % f.colors.length], 0.8 + 0.3 * R())]); } });
    } else if (f.kind === 'moss') {
      f.at.forEach(([x, y, z, yaw, l], i) => { const R = rand(i * 5 + 3); drop('moss', x, z, [new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(Yp, yaw * Math.PI / 180), new THREE.Vector3(l * 0.55, l, l * 0.55)), srgb(f.color || [84, 98, 84], 0.8 + 0.3 * R())]); });
    } else if (f.kind === 'ivy') {   // climbs a wall: thick at the foot, running out in tongues
      const [x, y, z, yaw, w, h] = f.wall, R = rand(f.seed || 5), th = yaw * Math.PI / 180, rx = Math.cos(th), rz = -Math.sin(th), nx = -Math.sin(th), nz = -Math.cos(th);
      const face = new THREE.Vector3(nx, 0, nz);
      for (let i = 0; i < f.n; i++) {
        const v = Math.pow(R(), 1.35), half = w / 2 * (1 - 0.72 * v) * (0.55 + 0.75 * vn(v * 5 + (f.seed || 0), 2.5)), mid = w * 0.28 * Math.sin(v * 4.2 + (f.seed || 0)), u = mid + (R() * 2 - 1) * half, q = 1.15 * (0.7 + 0.6 * R()) * (1 - 0.25 * v), off = 0.1 + 0.32 * R() * (1 - 0.5 * v);
        const d = face.clone().add(new THREE.Vector3((R() - 0.5) * 0.9, 0.15 + (R() - 0.5) * 0.7, (R() - 0.5) * 0.9)).normalize();
        drop('ivy', x, z, [new THREE.Matrix4().compose(new THREE.Vector3(x + rx * u + nx * off, y + v * h, z + rz * u + nz * off), new THREE.Quaternion().setFromUnitVectors(Zp, d).multiply(new THREE.Quaternion().setFromAxisAngle(Zp, (R() - 0.5) * 1.6)), new THREE.Vector3(q, q, q)), srgb(f.colors[Math.floor(R() * f.colors.length)], 0.72 + 0.4 * R())]);
      }
    }
  }
  if (wood.size) { const b = barkMaps(), m = new THREE.MeshStandardMaterial({ map: b.map, normalMap: b.normal, normalScale: new THREE.Vector2(1.1, 1.1), vertexColors: true, roughness: 0.95 }); for (const { g, items } of wood.values()) mk(g, m, items, 'wood').layers.enable(1); }
  const geo = {}, mats = {};
  const shapeOf = (look) => (geo[look] ||= (() => {
    if (look === 'ivy') { const g = new THREE.PlaneGeometry(1, 1, 2, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, 0.22 * (0.5 - p.getX(i) ** 2 - p.getY(i) ** 2)); g.computeVertexNormals(); return g; }
    const g = new THREE.PlaneGeometry(1, 1, 2, look === 'frond' ? 6 : 3), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = p.getY(i) + 0.5, x = p.getX(i); if (look === 'frond') { const a = 1.15 - 1.35 * v; p.setXYZ(i, x, 0.9 * Math.sin(Math.min(1.3, 0.25 + v * 1.35)) * v - 0.42 * v * v, 0.86 * v + 0 * a); p.setY(i, p.getY(i) - 0.1 * Math.abs(x)); } else if (look === 'moss') p.setXYZ(i, x, v - 1, 0.1 * Math.sin(x * 5)); else p.setXYZ(i, x, v, 0.16 * Math.sin(v * 3 + x * 4)); }
    g.computeVertexNormals(); if (look !== 'frond' && look !== 'twig') return g;
    const h = g.clone().rotateY(Math.PI / 2), G = new THREE.BufferGeometry(); if (look === 'frond') return g;                                     // twigs: two crossed cards
    for (const k of ['position', 'normal', 'uv']) { const a = g.attributes[k], b = h.attributes[k], arr = new Float32Array(a.array.length + b.array.length); arr.set(a.array); arr.set(b.array, a.array.length); G.setAttribute(k, new THREE.BufferAttribute(arr, a.itemSize)); }
    const n = g.attributes.position.count; G.setIndex([...g.index.array, ...Array.from(h.index.array, (q) => q + n)]); return G;
  })());
  const matOf = (look) => (mats[look] ||= swaying(new THREE.MeshStandardMaterial({ map: cutout(look), alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.9 }), look === 'moss' ? 'transformed.x += sin(uT * 0.9 + ph) * 0.05 * transformed.y;' : look === 'frond' ? 'transformed.y += sin(uT * 1.2 + ph) * 0.03 * transformed.z;' : look === 'ivy' ? 'transformed.z += sin(uT * 1.7 + ph) * 0.03;' : ''));
  for (const [k, items] of Object.entries(bag)) { const look = k.split('|')[0]; mk(shapeOf(look), matOf(look), items, look); }
  return inst;
}
