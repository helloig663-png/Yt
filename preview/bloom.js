// Flowers that really grow (story 18 "Kind Flowers"). Every flower is built petal by petal: stem, leaves with veins, sepals, petals with a curl, florets or seeds in the middle.
//   map.blooms   = [[x, y, z, yaw, size, kind, colour, t0?, t1?, pitch?, roll?], ...]   standing there from the start (t0 missing)
//   story.blooms = the same list for the story: the flower pops out of the ground at second t0 (stem up, leaves unfold, petals open one after the other) and is picked at t1
//   model part   = {shape: 'Bloom', kind, color, size, pos, rot, lod?, cut?}            one finished flower in a hand, a sack, a vase (cut: only the upper part of the stem)
//   kind: daisy | tulip | rose | sunflower | poppy | cosmos | forget | lavender      colour: [r,g,b] of the petals or null = the kind's own colours (picked by place)
// Everything happens in the vertex shader from the time alone, so any frame can be drawn on its own, and thousands cost one draw call per square.
// Two builds of each kind: a close one (1500 - 5000 triangles) and a far one (90 - 260); bloomLOD picks per square and shot.
import * as THREE from 'three';
import { groundAt } from './trees.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), DEG = Math.PI / 180, GA = 2.399963;
const rand = (seed) => { let s = (seed * 2654435761) >>> 0 || 1; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };
const uT = { value: 0 }, uGlow = { value: 0 }, uWind = { value: 1 };
export const setBloomTime = (t, glow = 0, wind = 1) => { uT.value = t; uGlow.value = glow; uWind.value = wind; };
export const PALETTE = {
  daisy: [[255, 255, 252], [255, 250, 244], [255, 214, 232]], tulip: [[232, 46, 62], [255, 190, 46], [240, 96, 160], [252, 250, 244], [150, 78, 200], [250, 122, 50]], rose: [[216, 20, 44], [246, 128, 156], [255, 240, 226], [250, 178, 104], [224, 30, 50]],
  sunflower: [[255, 205, 38], [255, 194, 24]], poppy: [[238, 52, 34], [246, 84, 40], [255, 150, 120]], cosmos: [[240, 110, 176], [252, 226, 240], [206, 60, 140]], forget: [[96, 156, 250], [126, 176, 255]], lavender: [[150, 110, 226], [172, 132, 240]],
};
const SPEED = { daisy: 0.75, tulip: 0.9, rose: 1.1, sunflower: 1.7, poppy: 0.85, cosmos: 0.85, forget: 0.75, lavender: 0.85 };   // seconds from nothing to open
const G1 = [0.20, 0.42, 0.12], G2 = [0.34, 0.60, 0.20], LEAF = [0.24, 0.50, 0.15], LEAF2 = [0.42, 0.68, 0.26];

// ---- the pictures: four fields in one texture (petal veins, leaf veins, crinkled petal, plain). Colour field around white, and a height field
let ATLAS = null;
function atlas() {
  if (ATLAS) return ATLAS;
  const S = 1024, H = S / 2, mk = (bg) => { const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, S, S); return [c, g]; };
  const [cc, g] = mk('#fff'), [hc, h] = mk('#808080'), R = rand(11);
  const cell = (ix, iy, f) => { for (const [q, k] of [[g, 0], [h, 1]]) { q.save(); q.beginPath(); q.rect(ix * H, iy * H, H, H); q.clip(); q.translate(ix * H, iy * H); f(q, k); q.restore(); } };
  cell(0, 0, (q, k) => {   // 0,0: fine veins from the foot of the petal (bottom) fanning out to its edge (top)
    for (let i = 0; i < 46; i++) { const u = (i + 0.5) / 46, x0 = H * (0.5 + (u - 0.5) * 0.35), x1 = H * (0.5 + (u - 0.5) * 1.04), a = i % 4 === 0 ? 0.17 : 0.1; q.strokeStyle = k ? `rgba(30,30,30,${a * 2})` : `rgba(150,120,140,${a})`; q.lineWidth = i % 4 === 0 ? 4 : 2.2; q.beginPath(); q.moveTo(x0, H); q.bezierCurveTo(x0, H * 0.66, x1, H * 0.45, x1 + Math.sin(i * 7) * 7, 0); q.stroke(); }
  });
  cell(1, 0, (q, k) => {   // 1,0: a leaf: pale midrib, side veins, little cells
    for (let i = 0; i < 900; i++) { const v = R(); q.fillStyle = k ? `rgba(${v < 0.5 ? 0 : 255},${v < 0.5 ? 0 : 255},${v < 0.5 ? 0 : 255},0.10)` : v < 0.5 ? 'rgba(40,70,20,0.10)' : 'rgba(230,255,190,0.12)'; const r = 5 + R() * 10; q.beginPath(); q.ellipse(R() * H, R() * H, r, r * 0.7, R() * 3, 0, 7); q.fill(); }
    for (const [w, c, d] of [[7, 'rgba(226,246,190,0.75)', 0], [3, 'rgba(226,246,190,0.5)', 1]]) for (let i = 0; i < (d ? 11 : 1); i++) for (const s of d ? [-1, 1] : [0]) { q.strokeStyle = k ? `rgba(20,20,20,${d ? 0.55 : 0.8})` : c; q.lineWidth = d ? w : w + 4; q.beginPath(); const y = H * (1 - (i + 0.4) / 11.5); if (d) { q.moveTo(H / 2, y); q.quadraticCurveTo(H / 2 + s * H * 0.24, y - H * 0.05, H / 2 + s * H * 0.49, y - H * 0.19); } else { q.moveTo(H / 2, H); q.lineTo(H / 2, 0); } q.stroke(); }
  });
  cell(0, 1, (q, k) => {   // 0,1: silky, crinkled petal (poppy, rose): soft folds and forking veins
    for (let i = 0; i < 26; i++) { const x = H * (i + 0.5) / 26, gr = q.createLinearGradient(x - 12, 0, x + 12, 0), a = 0.16 + 0.12 * R(); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.5, k ? `rgba(0,0,0,${a * 1.6})` : `rgba(90,20,40,${a * 0.6})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); q.fillStyle = gr; q.fillRect(x - 12, 0, 24, H); }
    const fork = (x, y, a, l, n) => { const X = x + Math.sin(a) * l, Y = y - Math.cos(a) * l; q.strokeStyle = k ? 'rgba(20,20,20,0.16)' : 'rgba(110,30,60,0.08)'; q.lineWidth = 0.8 + n * 0.45; q.beginPath(); q.moveTo(x, y); q.lineTo(X, Y); q.stroke(); if (n > 0) { fork(X, Y, a + 0.16 + R() * 0.12, l * 0.86, n - 1); fork(X, Y, a - 0.16 - R() * 0.12, l * 0.86, n - 1); } };
    for (let i = 0; i < 9; i++) fork(H * (0.5 + (i - 4) * 0.04), H, (i - 4) * 0.13, H * 0.24, 4);
  });
  const tex = (c, srgb) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  return (ATLAS = { map: tex(cc, true), bump: tex(hc) });
}
const CELL = { petal: [0, 0.5], leaf: [0.5, 0.5], silk: [0, 0], plain: [0.5, 0] };   // (texture v runs upwards)

// ---- building: every vertex knows its anchor on the stem (base), when it grows (delay, length), and a petal its hinge
class Plant {
  constructor() { Object.assign(this, { pos: [], nor: [], uv: [], col: [], base: [], grow: [], hinge: [], axis: [], mat: [], idx: [] }); this.M = new THREE.Matrix4(); this.R = new THREE.Matrix3(); }
  frame(at, dir) { const q = new THREE.Quaternion().setFromUnitVectors(UP, dir.clone().normalize()); this.M.compose(at, q, V(1, 1, 1)); this.R.setFromMatrix4(this.M); this.at = at.clone(); return this; }
  root() { this.M.identity(); this.R.identity(); this.at = null; return this; }
  // a curved sheet: P[i][j] = Vector3 (i along, j across), C(i, j) -> [r, g, b, tint]
  sheet(P, C, o) {
    const n0 = this.pos.length / 3, NI = P.length, NJ = P[0].length, [cu, cv] = CELL[o.cell || 'plain'], a = new THREE.Vector3(), b = new THREE.Vector3(), base = o.base || this.at, hp = (o.hinge || V(0, 0, 0)).clone().applyMatrix4(this.M), ax = (o.axis || V(1, 0, 0)).clone().applyMatrix3(this.R);
    for (let i = 0; i < NI; i++) for (let j = 0; j < NJ; j++) {
      a.copy(P[Math.min(NI - 1, i + 1)][j]).sub(P[Math.max(0, i - 1)][j]); b.copy(P[i][Math.min(NJ - 1, j + 1)]).sub(P[i][Math.max(0, j - 1)]); const n = b.cross(a); if (n.lengthSq() < 1e-14) n.set(0, 1, 0); n.normalize().applyMatrix3(this.R);
      const p = P[i][j].clone().applyMatrix4(this.M), c = C(i / (NI - 1), NJ > 1 ? j / (NJ - 1) : 0.5);
      this.pos.push(p.x, p.y, p.z); this.nor.push(n.x, n.y, n.z); this.uv.push(cu + 0.012 + 0.476 * (j / (NJ - 1)), cv + 0.012 + 0.476 * (i / (NI - 1))); { const q = c[3] ?? 0; for (let k = 0; k < 3; k++) this.col.push(Math.pow(Math.max(0, c[k]), 2.2) * (1 - q) + c[k] * q); }
      const B = typeof base === 'function' ? base(i, j) : base; this.base.push(B.x, B.y, B.z); this.grow.push(o.delay ?? 0, o.gl ?? 0.4); this.hinge.push(hp.x, hp.y, hp.z, (o.close || 0) * DEG); this.axis.push(ax.x, ax.y, ax.z);
      this.mat.push(c[3] ?? 0, o.rough ?? 0.6, o.trans ?? 0.5);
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
    this.sheet(P, (u, v) => C(u, v * 2 - 1), { ...o, hinge: V(ca * r0, y0, sa * r0), axis: V(sa, 0, -ca), cell: o.cell || 'petal' });
  }
  tube(curve, rad, n, sides, C, o = {}) {   // the stem: anchors = its own middle line, so it grows out of the ground
    const P = [], mid = []; for (let i = 0; i <= n; i++) { const u = i / n, c = curve(u), d = curve(Math.min(1, u + 0.02)).sub(curve(Math.max(0, u - 0.02))).normalize(), x = V(1, 0, 0).addScaledVector(d, -d.x).normalize(), z = new THREE.Vector3().crossVectors(x, d), row = []; mid.push(c); for (let k = 0; k <= sides; k++) { const a = k / sides * Math.PI * 2; row.push(c.clone().addScaledVector(x, Math.cos(a) * rad(u)).addScaledVector(z, -Math.sin(a) * rad(u))); } P.push(row); }
    this.sheet(P, (u) => C(u), { base: (i) => mid[i], delay: 0, gl: 0.25, rough: 0.55, trans: 0.15, ...o });
  }
  dot(p, r, c, o = {}, dir = UP, sides = 5) {   // a floret / seed / bead: a little rounded cone
    const q = new THREE.Quaternion().setFromUnitVectors(UP, dir), P = []; for (const [k, y] of o.soft ? [[0.55, 0], [1, 0.3], [0.9, 0.62], [0.45, 0.92], [0.0001, 1.02]] : [[0.9, 0], [0.8, 0.7], [0.0001, 1.1]]) { const row = []; for (let i = 0; i <= sides; i++) { const a = i / sides * 6.2832; row.push(V(Math.cos(a) * r * k, y * r * (o.tall || 1), Math.sin(a) * r * k).applyQuaternion(q).add(p)); } P.push(row.reverse()); }
    this.sheet(P, (u) => { const s = 0.62 + 0.5 * u; return [c[0] * s, c[1] * s, c[2] * s, o.tint || 0]; }, { rough: 0.7, trans: 0.1, ...o });
  }
  disc(r, h, c0, c1, n, o = {}) {   // the middle: a dome, covered with florets in a sunflower spiral
    const N = o.hi ? 14 : 6, M = o.hi ? 4 : 2, P = []; for (let i = 0; i <= M; i++) { const u = i / M, row = []; for (let j = 0; j <= N; j++) { const a = -j / N * 6.2832, q = Math.cos(u * Math.PI / 2); row.push(V(Math.cos(a) * r * q, h * Math.sin(u * Math.PI / 2) + (o.y || 0), Math.sin(a) * r * q)); } P.push(row); }
    this.sheet(P, (u) => c0.map((v, k) => (v + (c1[k] - v) * u) * (n ? 0.55 : 1)).concat(0), { rough: 0.8, trans: 0.1, delay: o.delay ?? 0.45, gl: -0.35 });
    for (let i = 0; i < n; i++) { const q = Math.sqrt((i + 0.6) / n), a = i * GA, u = 1 - q, x = Math.cos(a) * r * q * 0.97, z = Math.sin(a) * r * q * 0.97, y = h * Math.sqrt(Math.max(0, 1 - q * q)) * 0.97 + (o.y || 0), c = c0.map((v, k) => v + (c1[k] - v) * Math.min(1, u * 1.25)); this.dot(V(x, y, z), r * (o.s || 1.25) / Math.sqrt(n), c, { delay: (o.delay ?? 0.45) + 0.18 * q, gl: -0.3, tall: o.tall || 1.1 }, V(x * 1.1, r * 1.2, z * 1.1).normalize(), o.sides || 5); }
  }
  leaf(at, a, o) { this.M.makeTranslation(at.x, at.y, at.z); this.R.identity(); this.at = at; const d = o.dark || LEAF, b = o.light || LEAF2; this.petal(a, { cell: 'leaf', rough: 0.5, trans: 0.45, close: o.close ?? 50, cup: 0.35, round: 0, ...o }, (u, v) => { const q = 0.35 + 0.65 * u, k = 1 - 0.14 * (1 - Math.abs(v)); return [(d[0] + (b[0] - d[0]) * q) * k, (d[1] + (b[1] - d[1]) * q) * k, (d[2] + (b[2] - d[2]) * q) * k, 0]; }); this.root(); }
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
    p.disc(0.125, 0.075, [0.98, 0.62, 0.06], [1.0, 0.82, 0.16], hi ? 85 : 0, { hi, s: 1.2, y: 0.01 });
    return p.geo();
  },
  tulip(hi) {
    const p = new Plant(), cv = (u) => V(0.06 * Math.sin(u * 2.4), 1.32 * u, 0.03 * u * u), top = cv(1);
    p.tube(cv, (u) => 0.042 - 0.006 * u, hi ? 8 : 3, hi ? 9 : 4, (u) => [...mix(G1, [0.50, 0.70, 0.34], u), 0]);
    for (const [a, len, w, e0, e1, y] of [[0.5, 1.1, 0.12, 84, 38, 0.02], [3.4, 1.0, 0.125, 82, 30, 0.06], [5.1, 0.78, 0.1, 80, 44, 0.12]].slice(0, hi ? 3 : 2)) p.leaf(V(0, y, 0), a, { len, w, r0: 0.03, e0, e1, shape: LANCE, cup: 0.75, nu: hi ? 10 : 4, nv: hi ? 6 : 2, delay: 0.06, close: 14, dark: [0.20, 0.44, 0.22], light: [0.44, 0.68, 0.40], twist: 0.25, bow: 1.6 });
    p.frame(top, V(0.08, 1, -0.1));
    if (hi) { p.disc(0.05, 0.16, [0.72, 0.78, 0.36], [0.92, 0.9, 0.5], 0, { hi, delay: 0.4 }); for (let k = 0; k < 6; k++) { const a = k * 1.0472; p.dot(V(Math.cos(a) * 0.085, 0.05, Math.sin(a) * 0.085), 0.024, [0.16, 0.12, 0.10], { tall: 6, delay: 0.4 }); } }
    const egg = (u) => Math.pow(Math.sin(Math.PI * Math.min(0.995, 0.16 + 0.84 * Math.pow(u, 0.92))), 0.62);
    for (const [row, n, len, w, e0, e1, r0, turn] of [[0, 3, 0.66, 0.235, 30, 112, 0.03, 0.5], [1, 3, 0.68, 0.265, 20, 104, 0.05, 0]]) for (let k = 0; k < n; k++) p.petal((k + turn) / 3 * 6.2832 + 0.1 * row, { len, w, r0, y0: -0.01 * row, e0, e1, bow: 0.62, cup: 0.62, ripple: 0.012, seed: k + row * 3, round: -0.25, shape: egg, nu: hi ? 12 : 4, nv: hi ? 8 : 2, delay: 0.36 + 0.05 * (k + row * 3), close: -16, rough: 0.42, trans: 0.75 }, (u, v) => { const q = Math.min(1, Math.max(0, (u - 0.04) * 4)), e = 0.86 + 0.2 * Math.abs(v) * u; return [...mix([1.0, 0.92, 0.42], [e, e, e], q), q * (1 - 0.12 * Math.pow(Math.abs(v), 4) * u)]; });
    return p.geo();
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
      p.sheet(P, (u, v1) => { const v = Math.abs(v1 * 2 - 1), d = 0.64 + 0.36 * Math.pow(q, 0.6), e = Math.min(1.12, d * (0.56 + 0.5 * Math.min(1, u * 1.2)) + (u > 0.85 ? 0.14 * (u - 0.85) / 0.15 : 0) + 0.04 * v); return [e, e, e, 1]; }, { hinge: V(0, 0, 0), axis: V(Math.sin(a), 0, -Math.cos(a)), delay: 0.36 + 0.2 * q, close: 34 * q, cell: 'silk', rough: 0.6, trans: 0.5 });
    }
    return p.geo();
  },
  sunflower(hi) {
    const p = new Plant(), R = rand(21), cv = (u) => V(0.16 * Math.sin(u * 2.2), 3.6 * u - 0.1 * Math.pow(u, 6), -0.34 * Math.pow(u, 5)), top = cv(1);
    p.tube(cv, (u) => 0.085 - 0.028 * u, hi ? 14 : 4, hi ? 10 : 4, (u) => [...mix([0.28, 0.46, 0.16], [0.44, 0.64, 0.24], u), 0]);
    for (let k = 0; k < (hi ? 7 : 4); k++) { const s = hi ? 0.14 + k * 0.105 : 0.2 + k * 0.17, a = k * GA + 0.4, c = cv(s), l = (0.82 - 0.05 * k) * (hi ? 1 : 1.05), ca = Math.cos(a), sa = Math.sin(a), b = c.clone().add(V(ca * 0.26, 0.16, sa * 0.26)); p.M.makeTranslation(b.x, b.y, b.z); p.R.identity(); p.at = c; p.petal(a, { len: l, w: l * 0.42, r0: 0, e0: 24, e1: -38, shape: HEART, cup: 0.2, round: 0, ripple: 0.05, rn: 3, seed: k, nu: hi ? 12 : 3, nv: hi ? 8 : 2, delay: 0.1 + s * 0.45, close: 58, cell: 'leaf', rough: 0.55, trans: 0.45 }, (u, v) => [...mix([0.20, 0.42, 0.14], [0.38, 0.62, 0.22], 0.3 + 0.5 * u + 0.2 * Math.abs(v)), 0]); if (hi) { const P = [0, 1].map((u) => [-1, 1].map((v) => c.clone().add(V(ca * 0.3 * u - sa * 0.022 * v, 0.17 * u, sa * 0.3 * u + ca * 0.022 * v)))); p.M.identity(); p.R.identity(); p.sheet(P, () => [0.4, 0.6, 0.22, 0], { base: c, delay: 0.1 + s * 0.45, rough: 0.5 }); } }
    p.frame(top, V(0.05, 0.42, -1));
    for (let k = 0; k < (hi ? 26 : 9); k++) p.petal(k * GA, { len: 0.34 + 0.1 * R(), w: hi ? 0.085 : 0.13, r0: 0.3, y0: -0.07, e0: 4, e1: 26, shape: POINT, nu: hi ? 5 : 1, nv: 2, delay: 0.42, close: 66, cell: 'leaf', cup: 0.3 }, () => [0.34, 0.56, 0.20, 0]);
    p.disc(0.4, -0.16, [0.36, 0.56, 0.2], [0.36, 0.56, 0.2], 0, { hi, y: -0.02, delay: 0.3 });
    for (const [n, len, w, e0, e1, y0] of (hi ? [[21, 0.66, 0.105, -2, 10, -0.01], [21, 0.6, 0.1, 14, 4, 0.02], [13, 0.5, 0.085, 30, 12, 0.045]] : [[15, 0.64, 0.14, 8, 6, 0]])) for (let k = 0; k < n; k++) p.petal((k + y0 * 12) / n * 6.2832 + (R() - 0.5) * 0.14, { len: len * (0.9 + 0.18 * R()), w: w * (0.9 + 0.2 * R()), r0: 0.36, y0, e0: e0 + 12 * (R() - 0.5), e1: e1 + 26 * (R() - 0.5), shape: POINT, cup: 0.55, round: 0, ripple: 0.014, seed: k, twist: 0.3 * (R() - 0.5), nu: hi ? 8 : 2, nv: hi ? 4 : 2, delay: 0.5 + 0.22 * ((k * 0.382) % 1), close: 84, rough: 0.5, trans: 0.8 }, (u, v) => [...mix([0.98, 0.72, 0.35], [1.04, 1.06, 1.0], Math.min(1, u * 1.5)), 1].map((c, i) => i < 3 ? c * (0.9 + 0.12 * Math.abs(v)) : c));
    p.disc(0.4, 0.1, [0.74, 0.48, 0.14], [0.32, 0.19, 0.09], hi ? 260 : 0, { hi, s: 1.12, tall: 1.4, y: 0.01, delay: 0.42 });
    if (!hi) p.disc(0.22, 0.125, [0.16, 0.09, 0.05], [0.22, 0.13, 0.06], 0, { hi: false, y: 0.012, delay: 0.42 });
    return p.geo();
  },
  poppy(hi) {
    const p = new Plant(), R = rand(31), cv = (u) => V(0.09 * Math.sin(u * 3.2), 1.42 * u, 0.07 * u * Math.sin(u * 3)), top = cv(1);
    p.tube(cv, () => 0.02, hi ? 10 : 3, hi ? 6 : 3, stemC);
    for (let k = 0; k < (hi ? 8 : 4); k++) { const a = k * GA, l = 0.5 + 0.16 * R(); p.leaf(V(0, 0.02, 0), a, { len: l, w: 0.1, e0: 62 - 14 * R(), e1: -10, shape: (u) => LANCE(u) * (hi ? 0.45 + 0.55 * Math.abs(Math.sin(u * 15)) : 0.75), nu: hi ? 20 : 3, nv: hi ? 2 : 1, delay: 0.08, close: 30, cup: 0.2, dark: [0.26, 0.46, 0.22], light: [0.44, 0.66, 0.34] }); }
    p.frame(top, V(0.16, 1, -0.38));
    for (const [n, len, w, e0, e1, y0, turn] of [[3, 0.45, 0.31, 4, 24, 0, 0], [3, 0.41, 0.29, 20, 42, 0.015, 0.5]]) for (let k = 0; k < n; k++) p.petal((k + turn) / n * 6.2832 + R() * 0.2, { len, w, r0: 0.03, y0, e0, e1, cup: 0.42, ripple: 0.05, rn: 5, seed: k * 2 + turn, round: 0, shape: (u) => 0.16 + 0.84 * Math.pow(Math.sin(Math.PI * (0.02 + 0.62 * u)), 0.8), tipR: 0.5, nu: hi ? 14 : 4, nv: hi ? 14 : 3, delay: 0.42 + 0.06 * k, close: 66, cell: 'silk', rough: 0.55, trans: 1.0 }, (u, v) => { const q = Math.min(1, Math.max(0, (u - 0.16 - 0.1 * (1 - v * v)) * 5)), e = 0.84 + 0.2 * u; return [...mix([0.016, 0.03, 0.05], [e, e, e], q * q), 1]; });
    p.disc(0.07, 0.12, [0.44, 0.56, 0.26], [0.62, 0.72, 0.36], 0, { hi, y: 0.01 });
    if (hi) { for (let k = 0; k < 9; k++) { const a = k / 9 * 6.2832; p.dot(V(Math.cos(a) * 0.04, 0.115, Math.sin(a) * 0.04), 0.011, [0.20, 0.16, 0.12], { tall: 1 }); } for (let k = 0; k < 42; k++) { const a = k * GA, q = 0.1 + 0.055 * R(), h = 0.05 + 0.06 * R(); p.dot(V(Math.cos(a) * q, h, Math.sin(a) * q), 0.014, [0.14, 0.09, 0.16], { tall: 1.5, delay: 0.5 }); } }
    return p.geo();
  },
  cosmos(hi) {
    const p = new Plant(), R = rand(41), cv = (u) => V(-0.07 * Math.sin(u * 2.8), 1.55 * u, 0.05 * Math.sin(u * 4)), top = cv(1);
    p.tube(cv, (u) => 0.021 - 0.004 * u, hi ? 10 : 3, hi ? 6 : 3, stemC);
    for (let k = 0; k < (hi ? 22 : 6); k++) { const s = 0.08 + 0.72 * k / (hi ? 22 : 6), a = k * GA; p.leaf(cv(s), a, { len: 0.34 * (1 - 0.35 * s) + 0.08 * R(), w: 0.014, e0: 58, e1: 6, shape: LANCE, nu: hi ? 4 : 1, nv: 1, delay: 0.1 + s * 0.3, close: 30 }); }
    p.frame(top, V(-0.14, 1, -0.46));
    if (hi) for (let k = 0; k < 8; k++) p.petal(k * 0.7854 + 0.3, { len: 0.17, w: 0.035, r0: 0.03, y0: -0.03, e0: 10, e1: -10, shape: POINT, nu: 3, nv: 2, delay: 0.4, close: 70, cell: 'plain' }, () => [...G2, 0]);
    for (let k = 0; k < 8; k++) p.petal(k * 0.7854 + (R() - 0.5) * 0.08, { len: 0.42, w: 0.155, r0: 0.05, y0: (k % 2) * 0.008, e0: 22, e1: -2 + 8 * R(), cup: 0.22, notch: hi ? 0.05 : 0, tipR: 0.24, round: 0, ripple: 0.016, seed: k, shape: (u) => 0.2 + 0.8 * Math.pow(Math.sin(Math.PI * (0.03 + 0.56 * u)), 0.85), nu: hi ? 12 : 3, nv: hi ? 8 : 2, delay: 0.44 + 0.03 * k, close: 76, rough: 0.55, trans: 0.85 }, (u, v) => { const e = 0.72 + 0.34 * Math.min(1, u * 1.4); return [e, e * (0.8 + 0.2 * Math.min(1, u * 1.6)), e, 1]; });
    p.disc(0.085, 0.05, [0.92, 0.56, 0.06], [1.0, 0.84, 0.2], hi ? 44 : 0, { hi, s: 1.3, tall: 1.6, y: 0.01 });
    return p.geo();
  },
  forget(hi) {   // forget-me-not: a little cloud of small blue stars with a yellow eye
    const p = new Plant(), R = rand(51), n = hi ? 7 : 4, cv = (u) => V(0.03 * Math.sin(u * 3), 0.5 * u, 0.02 * u);
    p.tube(cv, () => 0.022, hi ? 5 : 2, hi ? 6 : 3, stemC);
    for (let k = 0; k < (hi ? 7 : 4); k++) p.leaf(V(0, 0.03, 0), k * GA, { len: 0.42 + 0.1 * R(), w: 0.07, e0: 58, e1: 2, shape: LANCE, nu: hi ? 7 : 2, nv: hi ? 4 : 1, delay: 0.08, close: 28 });
    for (let s = 0; s < n; s++) {
      const a = s * GA, b = cv(0.55 + 0.45 * s / n), q = 0.06 + 0.2 * Math.sqrt(s / n), e = V(Math.cos(a) * q, 0.66 + 0.2 * (1 - s / n) + 0.05 * R(), Math.sin(a) * q); p.root(); p.tube((u) => b.clone().lerp(e, u).add(V(0, 0.03 * Math.sin(u * 3.14), 0)), () => 0.011, hi ? 3 : 1, 3, stemC, { delay: 0.2 });
      for (let f = 0; f < (hi ? 4 : 2); f++) { const t = f * 1.57 + s, c = e.clone().add(f ? V(Math.cos(t) * 0.075, 0.012 * (f % 2), Math.sin(t) * 0.075) : V(0, 0.03, 0)), d = V((c.x) * 1.6, 1, (c.z) * 1.6 - 0.25); p.frame(c, d); for (let k = 0; k < 5; k++) p.petal(k * 1.2566 + t, { len: 0.072, w: 0.037, r0: 0.008, e0: 14, e1: -6, cup: 0.25, round: 0, tipR: hi ? 0.5 : 0, shape: (u) => 0.35 + 0.65 * Math.sin(Math.PI * (0.06 + 0.5 * u)), nu: hi ? 7 : 1, nv: hi ? 4 : 1, delay: 0.42 + 0.03 * (s + f), close: 70, rough: 0.55, trans: 0.7, cell: hi ? 'petal' : 'plain' }, (u) => [1, 1, 1, hi ? Math.min(1, 0.1 + u * 3) : 0.55 + 0.45 * u]); p.disc(0.02, 0.014, [1.0, 0.78, 0.12], [1.0, 0.9, 0.3], 0, { hi: false, y: 0.008 }); }
    }
    return p.geo();
  },
  lavender(hi) {
    const p = new Plant(), R = rand(61), N = hi ? 5 : 3;
    for (let s = 0; s < N; s++) { const a = s * GA, h = 1.25 - 0.16 * (s % 3), l = 0.1 + 0.2 * Math.sqrt(s / N), cv = (u) => V(Math.cos(a) * l * u * u, h * u, Math.sin(a) * l * u * u); p.root(); p.tube(cv, () => 0.014, hi ? 6 : 2, hi ? 5 : 3, (u) => [...mix([0.30, 0.46, 0.26], [0.46, 0.62, 0.40], u), 0]); const m = hi ? 84 : 8; for (let k = 0; k < m; k++) { const u = 0.6 + 0.4 * k / (m - 1), c = cv(u), b = k * GA, r = (hi ? 0.046 : 0.05) * Math.sin(Math.PI * (0.2 + 0.72 * (u - 0.6) / 0.4)) + 0.008, d = V(Math.cos(b), 0.6, Math.sin(b)).normalize(); p.at = c; p.dot(c.clone().addScaledVector(V(Math.cos(b), 0, Math.sin(b)), r * 0.6), hi ? 0.0195 : 0.06, mix([0.72, 0.72, 0.84], [1.1, 1.06, 1.1], R()), { tall: hi ? 2.2 : 1.3, tint: 1, soft: hi, delay: 0.32 + 0.4 * (u - 0.6) / 0.4, trans: 0.5 }, d, hi ? 6 : 4); } }
    for (let k = 0; k < (hi ? 16 : 5); k++) p.leaf(V(0, 0.02, 0), k * GA, { len: 0.4 + 0.2 * R(), w: 0.022, e0: 74 - 12 * R(), e1: 40, shape: LANCE, nu: hi ? 4 : 2, nv: 1, delay: 0.06, close: 16, dark: [0.38, 0.54, 0.36], light: [0.54, 0.70, 0.50] });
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
varying vec3 vBC; varying vec2 vBM;
vec3 rotA(vec3 v, vec3 k, float a) { float c = cos(a), s = sin(a); return v * c + cross(k, v) * s + k * dot(k, v) * (1.0 - c); }
float backOut(float x) { x = clamp(x, 0.0, 1.0); float q = x - 1.0; return 1.0 + 2.3 * q * q * q + 1.3 * q * q; }
void bloomAt(out vec3 P, inout vec3 N) {
  float g = clamp((uT - aLife.x) / aLife.z, 0.0, 1.0), away = smoothstep(0.0, 0.22, uT - aLife.y);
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
    sh.vertexShader = sh.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal; vec3 bP_; bloomAt(bP_, objectNormal);').replace('#include <begin_vertex>', `vec3 transformed = bP_; ${WIND} vBC = mix(aCol, aCol * aTint, aMat.x); vBM = aMat.yz;`);
    sh.fragmentShader = 'varying vec3 vBC; varying vec2 vBM; uniform float uGlow;\n' + sh.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb *= vBC;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vBM.x;')
      // light that comes THROUGH a petal: bright from behind, like stained glass; and the soft glow of a kind deed at night (uGlow)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        #if NUM_DIR_LIGHTS > 0
        { float bk = max(0.0, dot(-normal, directionalLights[0].direction)); totalEmissiveRadiance += diffuseColor.rgb * diffuseColor.rgb * directionalLights[0].color * bk * 0.11 * vBM.y; }
        #endif
        totalEmissiveRadiance += diffuseColor.rgb * uGlow * vBM.y;`);
  };
  mat.customProgramCacheKey = () => `bloom${life ? 1 : 0}${depth ? 1 : 0}`; return mat;
}
const bloomMat = (life, tint) => { const A = atlas(); return inject(new THREE.MeshStandardMaterial({ map: A.map, bumpMap: A.bump, bumpScale: 0.6, roughness: 0.6, side: THREE.DoubleSide }), life, tint, false); };
const shade = (mesh, life, tint) => { mesh.customDepthMaterial = inject(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), life, tint, true); mesh.customDistanceMaterial = inject(new THREE.MeshDistanceMaterial({ side: THREE.DoubleSide }), life, tint, true); mesh.castShadow = mesh.receiveShadow = true; return mesh; };
const tintOf = (kind, color, k = 0) => { const P = PALETTE[kind], c = color || P[Math.floor(k * P.length) % P.length]; return new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace); };

// one flower as part of a prop model
export function bloomPart(p) {
  const life = new THREE.Vector4(-1e6, 1e9, 1, 0), c = tintOf(p.kind, p.color), m = shade(new THREE.Mesh(bloomGeo(p.kind, p.lod !== 0), bloomMat(life, V(c.r, c.g, c.b))), life, V(c.r, c.g, c.b)), s = p.s ?? 1;
  m.position.set(...(p.pos || [0, 0, 0])); m.rotation.set(...(p.rot || [0, 0, 0]).map((d) => d * DEG)); m.scale.setScalar(s); if (p.drop) m.translateY(-p.drop * s); m.frustumCulled = false; m.userData.label = 'bloom:' + p.kind; return m;
}

// all flowers of the map and the story, in squares
const FIELD = [], _c = new THREE.Vector3();
export function buildBlooms(scene, list, chunk = 14) {
  FIELD.length = 0; if (!list || !list.length) return 0;
  const bins = new Map(), mat = bloomMat(null), q = new THREE.Quaternion(), e = new THREE.Euler();
  list.forEach((b, i) => { const k = `${b[5]}|${Math.floor(b[0] / chunk)}|${Math.floor(b[2] / chunk)}`; if (!bins.has(k)) bins.set(k, []); bins.get(k).push([b, i]); });
  for (const [key, L] of bins) {
    const kind = key.split('|')[0], n = L.length, life = new Float32Array(n * 4), tint = new Float32Array(n * 3), Ms = [];
    L.forEach(([b, i], j) => { const r = rand(i * 7 + 5), k = r(); q.setFromEuler(e.set((b[9] || 0) * DEG, (b[3] || 0) * DEG, (b[10] || 0) * DEG, 'YXZ')); Ms.push(new THREE.Matrix4().compose(V(b[0], b[1] + groundAt(b[0], b[2]), b[2]), q, V(b[4], b[4], b[4]))); const c = tintOf(kind, b[6], k), v = 0.94 + 0.12 * r(); tint.set([c.r * v, c.g * v, c.b * v], j * 3); life.set([b[7] ?? -1e6, b[8] ?? 1e9, SPEED[kind] * (0.9 + 0.25 * r()), 0], j * 4); });
    const pair = [1, 0].map((hi) => {
      const g = bloomGeo(kind, hi).clone(); g.setAttribute('aLife', new THREE.InstancedBufferAttribute(life, 4)); g.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3));
      const im = shade(new THREE.InstancedMesh(g, mat, n)); Ms.forEach((M, j) => im.setMatrixAt(j, M)); im.computeBoundingSphere(); im.userData.label = 'bloom:' + kind; im.visible = !hi; scene.add(im); return im;
    });
    FIELD.push({ hi: pair[0], lo: pair[1], t0: Math.min(...L.map(([b]) => b[7] ?? -1e6)) });
  }
  return list.length;
}
// once per shot: squares near one of the camera's places show the close build (near = studs to the edge of the square)
export function bloomLOD(cams, near = 9) { for (const f of FIELD) { const s = f.hi.boundingSphere; _c.copy(s.center); const d = Math.min(...cams.map((c) => c.distanceTo(_c))) - s.radius; f.hi.visible = d < near; f.lo.visible = !f.hi.visible; } }
