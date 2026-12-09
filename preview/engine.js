// Preview renderer for "In This World" Roblox-style shorts.
// Reads the SAME data the Roblox Studio scripts read (shared/maps/*.json, shared/hair.json,
// stories/<id>/story.json) and draws it with R6 rigs wearing classic 2D clothing templates,
// so the timing, shots, blocking and captions match what the Studio Director plays back.
import * as THREE from 'three';
import { DecalGeometry } from 'three/addons/geometries/DecalGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { drawShirt, drawPants, REG, TW, TH } from './clothing.js';

const W = 1080, H = 1920;
const DEG = Math.PI / 180;
const rgb = (c) => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace);
const css = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const lerp = (a, b, u) => a + (b - a) * u;
const EASE = {
  linear: (u) => u,
  out: (u) => 1 - Math.pow(1 - u, 3),
  in: (u) => u * u * u,
  inout: (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2),
};
const smooth = (u) => u * u * (3 - 2 * u);
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

// ---------------------------------------------------------------- material textures
// One texture per (material, colour). Each covers 8 x 8 studs (UVs are in studs / 8).
const texCache = new Map();
function canvasTex(size, draw) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
function speckle(g, S, n, R, alpha = 0.06, size = 2) {
  for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '0,0,0' : '255,255,255'},${alpha * (0.5 + R())})`; g.fillRect(R() * S, R() * S, size, size); }
}
function blotches(g, S, n, R, dark = 0.08, light = 0.05, rmax = 60) {
  for (let i = 0; i < n; i++) {
    const x = R() * S, y = R() * S, r = 10 + R() * rmax;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    const d = R() < 0.5;
    gr.addColorStop(0, d ? `rgba(0,0,0,${dark})` : `rgba(255,255,255,${light})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
}
function materialTexture(mat, color) {
  const key = mat + '|' + color.join(',');
  if (texCache.has(key)) return texCache.get(key);
  const R = rng(color[0] * 7 + color[1] * 13 + color[2] * 17 + mat.length);
  const base = css(color);
  let t = null;
  if (mat === 'Brick') {
    t = canvasTex(512, (g, S) => {
      g.fillStyle = '#d9d2c6'; g.fillRect(0, 0, S, S);
      const rows = 20, bw = S / 8, bh = S / rows;
      for (let r = 0; r < rows; r++) for (let i = -1; i < 9; i++) {
        const k = 0.82 + R() * 0.3;
        g.fillStyle = css(color.map((v) => v * k));
        g.fillRect(i * bw + (r % 2) * bw / 2 + 2, r * bh + 2, bw - 4, bh - 4);
      }
      speckle(g, S, 9000, R, 0.08, 2); blotches(g, S, 40, R, 0.06, 0.04, 50);
    });
  } else if (mat === 'RoofShingles') {
    t = canvasTex(512, (g, S) => {
      g.fillStyle = css(color.map((v) => v * 0.6)); g.fillRect(0, 0, S, S);
      const rows = 16, rh = S / rows;
      for (let r = 0; r < rows; r++) {
        let x = -R() * 40;
        while (x < S) { const w = 26 + R() * 30, k = 0.86 + R() * 0.2; g.fillStyle = css(color.map((v) => v * k)); g.fillRect(x + 1.5, r * rh, w - 3, rh - 3); x += w; }
      }
      speckle(g, S, 12000, R, 0.1, 2);
    });
  } else if (mat === 'WoodPlanks') {
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      const rows = 12, rh = S / rows;
      for (let r = 0; r < rows; r++) {
        const gr = g.createLinearGradient(0, r * rh, 0, (r + 1) * rh);
        gr.addColorStop(0, 'rgba(255,255,255,0.08)'); gr.addColorStop(0.85, 'rgba(0,0,0,0.02)'); gr.addColorStop(1, 'rgba(0,0,0,0.28)');
        g.fillStyle = gr; g.fillRect(0, r * rh, S, rh);
      }
      speckle(g, S, 6000, R, 0.05, 2);
    });
  } else if (mat === 'Concrete' || mat === 'Asphalt' || mat === 'DiamondPlate' || mat === 'Metal') {
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      blotches(g, S, 70, R, mat === 'Asphalt' ? 0.12 : 0.07, 0.05, 80);
      speckle(g, S, mat === 'Asphalt' ? 40000 : 16000, R, mat === 'Asphalt' ? 0.12 : 0.07, 2);
      if (mat === 'Concrete') for (let i = 0; i < 18; i++) { // the dark stains on the reference sidewalk
        g.fillStyle = `rgba(60,40,25,${0.18 + R() * 0.25})`; g.beginPath(); g.ellipse(R() * S, R() * S, 2 + R() * 7, 1.5 + R() * 4, R() * 3, 0, 7); g.fill();
      }
    });
  } else if (mat === 'Grass') {
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      blotches(g, S, 50, R, 0.1, 0.07, 90);
      for (let i = 0; i < 26000; i++) {
        const x = R() * S, y = R() * S, l = 3 + R() * 6, k = 0.7 + R() * 0.6;
        g.strokeStyle = css(color.map((v, j) => v * k + (j === 1 ? 10 : 0)), 0.55); g.lineWidth = 1.2;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - 0.5) * 3, y - l); g.stroke();
      }
    });
  } else if (mat === 'Wood' || mat === 'Cardboard') {
    t = canvasTex(256, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      for (let i = 0; i < 120; i++) { g.strokeStyle = `rgba(0,0,0,${0.04 + R() * 0.08})`; g.lineWidth = 1 + R() * 2; const x = R() * S; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + (R() - 0.5) * 10, S); g.stroke(); }
    });
  }
  texCache.set(key, t);
  return t;
}
const MAT_PROPS = {
  SmoothPlastic: { roughness: 0.55 }, Plastic: { roughness: 0.6 }, Grass: { roughness: 1 },
  Asphalt: { roughness: 0.95 }, Concrete: { roughness: 0.95 }, Wood: { roughness: 0.85 },
  WoodPlanks: { roughness: 0.75 }, Brick: { roughness: 0.95 }, RoofShingles: { roughness: 0.95 }, Slate: { roughness: 0.85 },
  Metal: { roughness: 0.45, metalness: 0.4 }, DiamondPlate: { roughness: 0.4, metalness: 0.5 },
  Glass: { roughness: 0.05, metalness: 0.3 }, Neon: { roughness: 1 }, Cardboard: { roughness: 0.9 },
};
function makeMaterial(color, mat, transp) {
  const p = MAT_PROPS[mat] || MAT_PROPS.SmoothPlastic;
  const map = materialTexture(mat, color);
  const m = new THREE.MeshStandardMaterial({ color: map ? 0xffffff : rgb(color), roughness: p.roughness, metalness: p.metalness || 0, map });
  if (mat === 'Neon') { m.emissive = rgb(color); m.emissiveIntensity = 0.5; }
  if (mat === 'Glass') { m.envMapIntensity = 1.0; }
  if (transp) { m.transparent = true; m.opacity = 1 - transp; }
  return m;
}

// ---------------------------------------------------------------- map geometry
function wedgeGeometry(sx, sy, sz) {
  // Roblox WedgePart: tall face at +Z, slope runs down to the -Z bottom edge.
  const x = sx / 2, y = sy / 2, z = sz / 2;
  const v = {
    a: [-x, -y, -z], b: [x, -y, -z], c: [x, -y, z], d: [-x, -y, z], e: [-x, y, z], f: [x, y, z],
  };
  const tris = [
    ['a', 'c', 'b'], ['a', 'd', 'c'], // bottom
    ['d', 'f', 'c'], ['d', 'e', 'f'], // back (tall face)
    ['a', 'b', 'f'], ['a', 'f', 'e'], // slope
    ['a', 'e', 'd'], // left triangle
    ['b', 'c', 'f'], // right triangle
  ];
  const pos = [], uv = [];
  for (const t of tris) {
    const p = t.map((k) => v[k]);
    const n = new THREE.Vector3().crossVectors(new THREE.Vector3(...p[1]).sub(new THREE.Vector3(...p[0])), new THREE.Vector3(...p[2]).sub(new THREE.Vector3(...p[0]))).normalize();
    for (const q of p) {
      pos.push(...q);
      const ax = Math.abs(n.x), ay = Math.abs(n.y);
      uv.push(...(ax > 0.5 ? [q[2] / 8, q[1] / 8] : ay > 0.7 ? [q[0] / 8, q[2] / 8] : [q[0] / 8, q[1] / 8]));
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

function partGeometry(p) {
  let g;
  const [sx, sy, sz] = p.size;
  if (p.shape === 'Ball') g = new THREE.SphereGeometry(sx / 2, 24, 16);
  else if (p.shape === 'Cylinder') { g = new THREE.CylinderGeometry(sy / 2, sy / 2, sx, 20); g.rotateZ(-Math.PI / 2); }
  else if (p.shape === 'Wedge') g = wedgeGeometry(sx, sy, sz);
  else {
    g = new THREE.BoxGeometry(sx, sy, sz);
    const uv = g.attributes.uv, n = g.attributes.normal;
    for (let i = 0; i < uv.count; i++) {
      const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i));
      const [w, h] = ax > 0.5 ? [sz, sy] : ay > 0.5 ? [sx, sz] : [sx, sy];
      uv.setXY(i, uv.getX(i) * w / 8, uv.getY(i) * h / 8);
    }
  }
  if (g.index) g = g.toNonIndexed();
  const m = new THREE.Matrix4().compose(
    new THREE.Vector3(...p.pos),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(...(p.rot || [0, 0, 0]).map((d) => d * DEG), 'XYZ')),
    new THREE.Vector3(1, 1, 1));
  g.applyMatrix4(m);
  return g;
}

function buildMap(scene, map) {
  const groups = new Map();
  for (const p of map.parts) {
    if (p.name === 'Baseplate') continue;
    const key = `${p.color.join(',')}|${p.mat}|${p.transp || 0}|${p.noShadow ? 1 : 0}`;
    if (!groups.has(key)) groups.set(key, { p, geoms: [] });
    groups.get(key).geoms.push(partGeometry(p));
  }
  for (const { p, geoms } of groups.values()) {
    const mesh = new THREE.Mesh(mergeGeometries(geoms), makeMaterial(p.color, p.mat, p.transp));
    mesh.castShadow = !p.noShadow && p.mat !== 'Glass';
    mesh.receiveShadow = true;
    scene.add(mesh);
  }
  const base = map.parts.find((p) => p.name === 'Baseplate');
  if (base) {
    const t = materialTexture('Grass', base.color).clone(); t.needsUpdate = true;
    t.repeat.set(base.size[0] / 8, base.size[2] / 8);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(base.size[0], base.size[2]), new THREE.MeshStandardMaterial({ roughness: 1, map: t }));
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = base.pos[1] + base.size[1] / 2;
    ground.receiveShadow = true;
    scene.add(ground);
  }
}

// ---------------------------------------------------------------- sky: gradient + procedural cumulus
function buildSky(scene, sunDir) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { sunDir: { value: sunDir } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ',
    fragmentShader: `varying vec3 vP; uniform vec3 sunDir;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
        return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      float fbm(vec2 p){ float v=0.0, a=0.5; for(int i=0;i<6;i++){ v+=a*n(p); p*=2.03; a*=0.5; } return v; }
      void main(){
        vec3 d = normalize(vP);
        float hgt = clamp(d.y, 0.0, 1.0);
        vec3 top = vec3(0.20,0.45,0.85), hor = vec3(0.74,0.82,0.90);
        vec3 col = mix(hor, top, pow(hgt, 0.5));
        float sun = max(dot(d, normalize(sunDir)), 0.0);
        col += vec3(1.0,0.75,0.45) * pow(sun, 8.0) * 0.25;
        if (d.y > 0.0) {
          vec2 uv = d.xz / (d.y + 0.12) * 2.2;
          float c = fbm(uv + vec2(3.1, 7.7));
          float dens = smoothstep(0.42, 0.72, c);
          float lightside = fbm(uv + vec2(3.1,7.7) + normalize(sunDir).xz*0.08);
          vec3 cc = mix(vec3(0.62,0.66,0.74), vec3(1.0,0.97,0.92), clamp(0.6 + (c - lightside)*4.0, 0.0, 1.0));
          col = mix(col, cc, dens * smoothstep(0.0, 0.12, d.y) * 0.95);
        }
        gl_FragColor = vec4(col, 1.0);
      }`,
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), mat));
}

// ---------------------------------------------------------------- faces (classic catalog-style)
export function drawFace(g, style, kind, S = 256) {
  g.clearRect(0, 0, S, S);
  g.lineCap = 'round'; g.lineJoin = 'round';
  const ink = '#141414';
  const cx = S / 2, EY = S * 0.43, EX = S * 0.115, MY = S * 0.6;
  const eye = (x, y, rx, ry) => { g.fillStyle = ink; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); };
  const brow = (x, y, tilt, len = 13) => { g.strokeStyle = ink; g.lineWidth = 4; g.beginPath(); g.moveTo(x - len, y + tilt); g.lineTo(x + len, y - tilt); g.stroke(); };
  const anime = style === 'anime';
  // eyes
  for (const s of [-1, 1]) {
    const x = cx + s * EX * (anime ? 1.25 : 1);
    if (kind === 'laugh') { g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); g.moveTo(x - 10, EY + 4); g.lineTo(x, EY - 7); g.lineTo(x + 10, EY + 4); g.stroke(); continue; }
    if (anime) {
      const big = kind === 'shock' ? 1.15 : 1;
      g.fillStyle = '#fff'; g.strokeStyle = ink; g.lineWidth = 3;
      g.beginPath(); g.ellipse(x, EY, 15 * big, 17 * big, 0, 0, 7); g.fill(); g.stroke();
      eye(x + s * 1, EY + (kind === 'sad' ? 4 : 1), 6 * big, 11 * big);
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x - 3, EY - 5, 2.5, 0, 7); g.fill();
    } else {
      const big = kind === 'shock' ? 1.35 : 1;
      eye(x, EY + (kind === 'sad' ? 3 : 0), 8 * big, 13 * big);
      if (kind === 'shock') { g.fillStyle = '#fff'; g.beginPath(); g.arc(x - 2.5, EY - 5, 2.5, 0, 7); g.fill(); }
      if (style === 'lashes') { g.strokeStyle = ink; g.lineWidth = 2.5; for (const k of [0, 1]) { g.beginPath(); g.moveTo(x + s * (5 + k * 3), EY - 9 + k * 4); g.lineTo(x + s * (12 + k * 3), EY - 14 + k * 4); g.stroke(); } }
    }
    if (kind === 'sad') brow(x, EY - 24, s * -5, 11);
    else if (kind === 'shock') brow(x, EY - 30, s * 2, 10);
    else if (style === 'mustache' || anime) { g.strokeStyle = ink; g.lineWidth = 3.5; g.beginPath(); g.arc(x, EY - 6, 13, 1.2 * Math.PI, 1.8 * Math.PI); g.stroke(); }
  }
  // mouth
  const lip = style === 'lashes' ? '#5a1f1f' : ink;
  let my = MY;
  if (style === 'mustache') {
    g.fillStyle = '#5b3a22';
    for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * 14, MY - 4, 17, 9, s * -0.25, 0, 7); g.fill(); }
    g.beginPath(); g.ellipse(cx, MY - 7, 8, 7, 0, 0, 7); g.fill();
    my = MY + 12;
  }
  g.strokeStyle = lip; g.lineWidth = style === 'lashes' ? 3.5 : 4.5;
  if (kind === 'smile') { g.beginPath(); g.arc(cx, my - 18, 20, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke(); }
  else if (kind === 'neutral') { g.beginPath(); g.moveTo(cx - 9, my + 1); g.lineTo(cx + 9, my - 1); g.stroke(); }
  else if (kind === 'sad') { g.beginPath(); g.arc(cx, my + 16, 15, 1.25 * Math.PI, 1.75 * Math.PI); g.stroke(); if (!anime) { g.fillStyle = '#5ab4ff'; g.beginPath(); g.ellipse(cx + EX + 4, EY + 26, 4.5, 8, 0, 0, 7); g.fill(); } }
  else if (kind === 'happy' || kind === 'laugh') {
    g.fillStyle = ink; g.beginPath(); g.moveTo(cx - 22, my - 6); g.quadraticCurveTo(cx, my - 2, cx + 22, my - 6); g.quadraticCurveTo(cx + 18, my + 22, cx, my + 22); g.quadraticCurveTo(cx - 18, my + 22, cx - 22, my - 6); g.fill();
    g.fillStyle = '#fff'; g.fillRect(cx - 15, my - 5, 30, 5);
    g.fillStyle = '#d9576a'; g.beginPath(); g.ellipse(cx, my + 14, 10, 5, 0, 0, 7); g.fill();
  } else if (kind === 'shock') {
    if (anime) { g.fillStyle = '#fff'; g.strokeStyle = ink; g.lineWidth = 2.5; g.beginPath(); g.ellipse(cx, my + 4, 13, 6, 0, 0, 7); g.fill(); g.stroke(); }
    else { g.fillStyle = ink; g.beginPath(); g.ellipse(cx, my + 4, 8, 11, 0, 0, 7); g.fill(); }
  }
}
const faceTex = new Map();
function getFaceTex(style, kind) {
  const key = style + '_' + kind;
  if (!faceTex.has(key)) {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    drawFace(c.getContext('2d'), style, kind);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    faceTex.set(key, t);
  }
  return faceTex.get(key);
}

// ---------------------------------------------------------------- number billboard
function drawNumber(canvas, value, color, glow) {
  const g = canvas.getContext('2d');
  const cw = canvas.width, ch = canvas.height;
  g.clearRect(0, 0, cw, ch);
  const fill = color === 'red' ? '#ff4a4a' : color === 'green' ? '#59ff7a' : '#ffffff';
  g.font = `900 ${ch * 0.8}px "Source Sans 3"`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const txt = String(value);
  const tw = g.measureText(txt).width;
  const iconW = ch * 0.5, gap = ch * 0.08;
  const x0 = cw / 2 - (iconW + gap + tw) / 2;
  const ix = x0 + iconW / 2, iy = ch * 0.52;
  g.lineWidth = ch * 0.08; g.strokeStyle = '#000'; g.fillStyle = fill;
  g.beginPath(); g.arc(ix, iy - ch * 0.15, ch * 0.13, 0, 7); g.stroke(); g.fill();
  g.beginPath(); g.ellipse(ix, iy + ch * 0.2, ch * 0.22, ch * 0.16, 0, Math.PI, 0); g.closePath(); g.stroke(); g.fill();
  if (glow) { g.shadowColor = fill; g.shadowBlur = ch * 0.25; }
  g.lineJoin = 'round'; g.lineWidth = ch * 0.12; g.strokeStyle = '#000';
  g.strokeText(txt, x0 + iconW + gap + tw / 2, ch * 0.55);
  g.shadowBlur = 0;
  g.fillStyle = fill; g.fillText(txt, x0 + iconW + gap + tw / 2, ch * 0.55);
}

// ---------------------------------------------------------------- R6 characters
// Box whose faces sample the classic clothing template regions (see clothing.js REG).
function templateBox(w, h, d, reg) {
  const faces = {
    F: { n: [0, 0, -1], r: [-1, 0, 0], u: [0, 1, 0] },
    B: { n: [0, 0, 1], r: [1, 0, 0], u: [0, 1, 0] },
    R: { n: [1, 0, 0], r: [0, 0, -1], u: [0, 1, 0] },
    L: { n: [-1, 0, 0], r: [0, 0, 1], u: [0, 1, 0] },
    U: { n: [0, 1, 0], r: [-1, 0, 0], u: [0, 0, 1] },
    D: { n: [0, -1, 0], r: [-1, 0, 0], u: [0, 0, -1] },
  };
  const half = [w / 2, h / 2, d / 2];
  const pos = [], nor = [], uv = [], idx = [];
  for (const [k, f] of Object.entries(faces)) {
    const [px, py, pw, ph] = reg[k];
    const ext = (v) => Math.abs(v[0]) * half[0] + Math.abs(v[1]) * half[1] + Math.abs(v[2]) * half[2];
    const c = f.n.map((v, i) => v * half[i]);
    const er = ext(f.r), eu = ext(f.u);
    const corner = (sr, su) => c.map((v, i) => v + f.r[i] * er * sr + f.u[i] * eu * su);
    const base = pos.length / 3;
    // top-left, top-right, bottom-right, bottom-left (as seen looking at the face)
    const quads = [[-1, 1, px, py], [1, 1, px + pw, py], [1, -1, px + pw, py + ph], [-1, -1, px, py + ph]];
    for (const [sr, su, ix, iy] of quads) { pos.push(...corner(sr, su)); nor.push(...f.n); uv.push(ix / TW, 1 - iy / TH); }
    idx.push(base, base + 2, base + 1, base, base + 3, base + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}

function classicHeadGeometry() {
  // Roblox classic head: a cylinder with rounded top/bottom edges, ~1.2 studs.
  const pts = [], r = 0.6, h = 0.6, b = 0.22;
  pts.push(new THREE.Vector2(0, -h));
  for (let i = 0; i <= 6; i++) { const a = -Math.PI / 2 + (i / 6) * (Math.PI / 2); pts.push(new THREE.Vector2(r - b + Math.cos(a) * b, -h + b + Math.sin(a) * b)); }
  for (let i = 0; i <= 6; i++) { const a = (i / 6) * (Math.PI / 2); pts.push(new THREE.Vector2(r - b + Math.cos(a) * b, h - b + Math.sin(a) * b)); }
  pts.push(new THREE.Vector2(0, h));
  return new THREE.LatheGeometry(pts, 40);
}

function makeClothingCanvases(spec, seed) {
  const shirt = document.createElement('canvas'); shirt.width = TW; shirt.height = TH;
  const pants = document.createElement('canvas'); pants.width = TW; pants.height = TH;
  drawShirt(shirt, spec.shirt, seed);
  drawPants(pants, spec.pants, spec.shoes || [30, 30, 30], seed + 50);
  // composites: skin underneath (body colours show through transparent template areas, like Roblox)
  const upper = document.createElement('canvas'); upper.width = TW; upper.height = TH;
  const ug = upper.getContext('2d');
  ug.fillStyle = css(spec.skin); ug.fillRect(0, 0, TW, TH);
  const bc = spec.bodyColors; // per-part body colours, like Roblox BodyColors (torso / arms / legs)
  if (bc) {
    if (bc.torso) { ug.fillStyle = css(bc.torso); for (const r of Object.values(REG.torso)) ug.fillRect(...r); }
    if (bc.arms) { ug.fillStyle = css(bc.arms); for (const arm of ['right', 'left']) for (const r of Object.values(REG[arm])) ug.fillRect(...r); }
  }
  ug.save(); ug.beginPath(); for (const r of Object.values(REG.torso)) ug.rect(...r); ug.clip(); ug.drawImage(pants, 0, 0); ug.restore();
  ug.drawImage(shirt, 0, 0);
  const legs = document.createElement('canvas'); legs.width = TW; legs.height = TH;
  const lg = legs.getContext('2d');
  lg.fillStyle = css((bc && bc.legs) || spec.skin); lg.fillRect(0, 0, TW, TH); lg.drawImage(pants, 0, 0);
  return { shirt, pants, upper, legs };
}

function texFromCanvas(c) {
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
}

function buildActor(spec, hairStyles, seed) {
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  const clothes = makeClothingCanvases(spec, seed);
  const upperMat = new THREE.MeshStandardMaterial({ map: texFromCanvas(clothes.upper), roughness: 0.75 });
  const legMat = new THREE.MeshStandardMaterial({ map: texFromCanvas(clothes.legs), roughness: 0.75 });
  const mesh = (geo, mat) => { const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; return m; };

  const torsoPivot = new THREE.Group(); torsoPivot.position.y = 2; body.add(torsoPivot);
  const torso = mesh(templateBox(2, 2, 1, REG.torso), upperMat); torso.position.y = 1; torsoPivot.add(torso);

  const neck = new THREE.Group(); neck.position.y = 2; torsoPivot.add(neck);
  const head = new THREE.Group(); head.position.y = 0.62; neck.add(head);
  const headMesh = mesh(classicHeadGeometry(), new THREE.MeshStandardMaterial({ color: rgb(spec.skin), roughness: 0.6 }));
  head.add(headMesh);
  headMesh.updateMatrixWorld(true);
  const decal = new DecalGeometry(headMesh, new THREE.Vector3(0, 0, -0.6), new THREE.Euler(0, Math.PI, 0), new THREE.Vector3(1.0, 1.0, 0.7));
  const faceMat = new THREE.MeshStandardMaterial({ map: getFaceTex(spec.faceStyle || 'classic', spec.face || 'smile'), transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -4, depthWrite: false });
  head.add(new THREE.Mesh(decal, faceMat));
  for (const h of hairStyles[spec.hair] || []) {
    const col = h.c === 'hair' ? spec.hairColor : h.c === 'hair2' ? (spec.hairColor2 || spec.hairColor) : h.c === 'hat' ? (spec.hatColor || spec.hairColor) : h.c;
    const geo = h.shape === 'ball' ? new THREE.SphereGeometry(0.5, 28, 18) : new THREE.BoxGeometry(1, 1, 1);
    const m = mesh(geo, new THREE.MeshStandardMaterial({ color: rgb(col), roughness: 0.7 }));
    m.scale.set(...h.size); m.position.set(...h.pos);
    if (h.rot) m.rotation.set(...h.rot.map((d) => d * DEG));
    head.add(m);
  }
  const limb = (parent, x, y, reg, mat) => {
    const piv = new THREE.Group(); piv.position.set(x, y, 0); parent.add(piv);
    const m = mesh(templateBox(1, 2, 1, reg), mat); piv.add(m);
    return { piv, m };
  };
  // R6 joints: shoulders 0.5 below the top of the torso, hips at the bottom of the torso
  const rA = limb(torsoPivot, 1.5, 1.5, REG.right, upperMat); rA.m.position.y = -0.5;
  const lA = limb(torsoPivot, -1.5, 1.5, REG.left, upperMat); lA.m.position.y = -0.5;
  const rL = limb(body, 0.5, 2, REG.right, legMat); rL.m.position.y = -1;
  const lL = limb(body, -0.5, 2, REG.left, legMat); lL.m.position.y = -1;

  const nc = document.createElement('canvas'); nc.width = 512; nc.height = 192;
  const ntex = new THREE.CanvasTexture(nc); ntex.colorSpace = THREE.SRGBColorSpace;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: ntex, transparent: true }));
  sprite.position.y = 7.0; sprite.renderOrder = 10;
  body.add(sprite);
  const prop = mesh(new THREE.BoxGeometry(1.9, 1.5, 1.4), makeMaterial([190, 146, 98], 'Cardboard'));
  prop.position.set(0, 1.0, -1.3); prop.visible = false; torsoPivot.add(prop);
  return { root, body, torsoPivot, neck, head, faceMat, rS: rA.piv, lS: lA.piv, rH: rL.piv, lH: lL.piv, sprite, ntex, nc, prop, spec, clothes, last: {} };
}

// ---------------------------------------------------------------- poses (approximating Roblox's R6 defaults)
function zeroPose() { return { rSx: 0, rSz: 0, lSx: 0, lSz: 0, rHx: 0, lHx: 0, neckX: 0, neckY: 0, leanX: 0, bob: 0, twist: 0 }; }
function addPose(a, b, w) { for (const k in a) a[k] += (b[k] || 0) * w; return a; }
function idlePose(t, seed) {
  const p = zeroPose(), s = Math.sin(t * 1.3 + seed);
  p.rSx = 0.03 * s; p.lSx = -0.03 * s; p.rSz = 0.03; p.lSz = -0.03; p.neckY = 0.05 * Math.sin(t * 0.6 + seed);
  return p;
}
function walkPose(phase) {
  const p = zeroPose(), s = Math.sin(phase);
  p.rHx = 0.85 * s; p.lHx = -0.85 * s; p.rSx = -0.85 * s; p.lSx = 0.85 * s;
  return p;
}
const ANIMS = {
  wave: (t) => ({ rSz: 2.85 + 0.35 * Math.sin(t * 11), neckY: -0.1 }),
  cheer: (t) => { const pump = Math.abs(Math.sin(t * 7)); return { rSz: 2.5 + 0.5 * pump, lSz: -2.5 - 0.5 * pump, bob: 0.35 * pump, neckX: 0.12 }; },
  laugh: (t) => { const sh = Math.sin(t * 20); return { leanX: 0.18 + 0.06 * sh, neckX: 0.3 + 0.08 * sh, rSx: 0.5, rSz: -0.2, lSx: 0.5, lSz: 0.2, bob: 0.04 * Math.abs(sh) }; },
  pointlaugh: (t) => { const sh = Math.sin(t * 20); return { leanX: 0.14 + 0.05 * sh, neckX: 0.22 + 0.07 * sh, rSx: 1.57, lSx: 0.5, lSz: 0.2, bob: 0.04 * Math.abs(sh) }; },
  sad: () => ({ neckX: -0.25, leanX: -0.06 }),
  shock: () => ({ rSz: 1.2, lSz: -1.2, rSx: 0.3, lSx: 0.3, neckX: 0.15 }),
};
const CARRY = { rSx: 1.45, rSz: -0.05, lSx: 1.45, lSz: 0.05 };

// ---------------------------------------------------------------- story evaluation (mirrors roblox/src/Timeline.lua)
function buildTracks(story) {
  const tracks = {};
  for (const [id, a] of Object.entries(story.actors)) {
    tracks[id] = { segs: [{ t0: -1e9, t1: -1e9, p0: [a.start[0], a.start[1]], p1: [a.start[0], a.start[1]], y0: a.start[2], y1: a.start[2], walk: false }],
      anims: [], faces: [{ t: -1e9, face: a.face || 'smile' }], nums: [{ t: -1e9, value: a.num, fx: null, color: a.num === 0 ? 'red' : 'white' }],
      props: [] };
  }
  const acts = [...story.actions].sort((a, b) => a.t - b.t);
  const lastPos = (tr) => { const s = tr.segs[tr.segs.length - 1]; return { p: s.p1, y: s.y1, t: s.t1 }; };
  for (const a of acts) {
    const tr = tracks[a.actor];
    if (!tr) continue;
    if (a.a === 'walk') {
      const { p } = lastPos(tr);
      const dx = a.to[0] - p[0], dz = a.to[1] - p[1], dist = Math.hypot(dx, dz);
      const yaw = Math.atan2(-dx, -dz) / DEG; // look = (-sin y, 0, -cos y)
      tr.segs.push({ t0: a.t, t1: a.t + dist / a.speed, p0: p, p1: a.to, y0: yaw, y1: yaw, walk: true, speed: a.speed });
    } else if (a.a === 'place') {
      tr.segs.push({ t0: a.t, t1: a.t, p0: a.pos, p1: a.pos, y0: a.yaw, y1: a.yaw, walk: false });
    } else if (a.a === 'turn') {
      const { p, y } = lastPos(tr);
      tr.segs.push({ t0: a.t, t1: a.t + (a.d || 0.3), p0: p, p1: p, y0: y, y1: a.yaw, walk: false });
    } else if (a.a === 'anim') tr.anims.push({ t0: a.t, t1: a.t + a.d, name: a.name });
    else if (a.a === 'face') tr.faces.push({ t: a.t, face: a.face });
    else if (a.a === 'num') tr.nums.push({ t: a.t, value: a.value, fx: a.fx, color: a.color || 'white' });
    else if (a.a === 'prop') tr.props.push({ t: a.t, on: a.on });
    else if (a.a === 'drop') tr.props.push({ t: a.t, on: false, drop: true });
  }
  return tracks;
}
function shortestYaw(a, b, u) { const d = ((b - a + 540) % 360) - 180; return a + d * u; }
function actorState(tr, t) {
  let seg = tr.segs[0];
  for (const s of tr.segs) if (s.t0 <= t) seg = s;
  const u = seg.t1 > seg.t0 ? clamp01((t - seg.t0) / (seg.t1 - seg.t0)) : 1;
  const x = lerp(seg.p0[0], seg.p1[0], u), z = lerp(seg.p0[1], seg.p1[1], u);
  let prevYaw = seg.y0;
  const idx = tr.segs.indexOf(seg);
  if (seg.walk && idx > 0) prevYaw = tr.segs[idx - 1].y1;
  const yaw = seg.walk ? shortestYaw(prevYaw, seg.y1, smooth(clamp01((t - seg.t0) / 0.2))) : shortestYaw(seg.y0, seg.y1, smooth(u));
  const walking = seg.walk && t < seg.t1;
  return { x, z, yaw, walking, walkDist: walking ? (t - seg.t0) * seg.speed : 0, speed: seg.speed || 0, walkT: t - seg.t0, walkEnd: seg.t1 };
}
const stepAt = (list, t) => { let r = list[0]; for (const e of list) if (e.t <= t) r = e; return r; };

// ---------------------------------------------------------------- captions: one word at a time
const CAPTION = { size: 84, y: 0.68, stroke: 9, shadow: [3, 6], font: '"Source Sans 3"', weight: 900 };
function drawCaption(g, cap, t) {
  if (!cap || !cap.text) return;
  const word = cap.text.replace(/\{[yrg]\}/g, '');
  const age = t - cap.t;
  const pop = age < 0.08 ? 1.1 - 0.1 * EASE.out(age / 0.08) : 1;
  let size = CAPTION.size;
  g.font = `${CAPTION.weight} ${size}px ${CAPTION.font}`;
  const w = g.measureText(word).width;
  if (w > W * 0.86) { size *= (W * 0.86) / w; g.font = `${CAPTION.weight} ${size}px ${CAPTION.font}`; }
  const cx = W / 2, cy = H * CAPTION.y;
  g.save();
  g.translate(cx, cy); g.scale(pop, pop); g.translate(-cx, -cy);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.save(); g.filter = 'blur(3px)'; g.fillStyle = 'rgba(0,0,0,0.75)';
  g.lineWidth = CAPTION.stroke; g.strokeStyle = 'rgba(0,0,0,0.75)';
  g.strokeText(word, cx + CAPTION.shadow[0], cy + CAPTION.shadow[1]); g.fillText(word, cx + CAPTION.shadow[0], cy + CAPTION.shadow[1]);
  g.restore();
  g.lineWidth = CAPTION.stroke; g.strokeStyle = '#000'; g.strokeText(word, cx, cy);
  g.fillStyle = '#fff'; g.fillText(word, cx, cy);
  g.restore();
}

function sparkleTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  g.fillStyle = '#fff'; g.beginPath();
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? 9 : 30; g.lineTo(32 + Math.cos(a) * r, 32 + Math.sin(a) * r); }
  g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ---------------------------------------------------------------- main
export async function init() {
  const params = new URLSearchParams(location.search);
  const storyPath = params.get('story') || 'stories/01_friend_counter/story.json';
  const [story, hair] = await Promise.all([fetch('/' + storyPath).then((r) => r.json()), fetch('/shared/hair.json').then((r) => r.json())]);
  const map = await fetch(`/shared/maps/${story.map}.json`).then((r) => r.json());
  await document.fonts.load(`900 100px "Source Sans 3"`);
  const look = story.look || {};

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = look.exposure || 1.15;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(new THREE.Color(...(look.fog || [0.78, 0.8, 0.82])), 120, 650);
  const sunDir = new THREE.Vector3(...(look.sunDir || [-0.55, 0.5, 0.67])).normalize();
  buildSky(scene, sunDir);
  buildMap(scene, map);

  scene.add(new THREE.HemisphereLight(0xcfe0ff, 0x6b6a4a, look.ambient || 0.9));
  const sun = new THREE.DirectionalLight(new THREE.Color(...(look.sunColor || [1.0, 0.86, 0.68])), look.sun || 3.2);
  sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.camera.left = -45; sun.shadow.camera.right = 45; sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
  sun.shadow.camera.near = 1; sun.shadow.camera.far = 300;
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2.5;
  scene.add(sun); scene.add(sun.target);

  const actors = {};
  let seed = 1;
  for (const [id, spec] of Object.entries(story.actors)) {
    const a = buildActor(spec, hair, seed * 101);
    a.seed = seed++ * 1.7;
    scene.add(a.root);
    actors[id] = a;
  }
  const tracks = buildTracks(story);

  const spTex = sparkleTexture();
  const sparkles = [];
  for (let i = 0; i < 60; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: spTex, color: 0xffef7a, transparent: true, depthWrite: false }));
    s.visible = false; scene.add(s); sparkles.push(s);
  }

  const camera = new THREE.PerspectiveCamera(60, W / H, 0.1, 2000);
  const out = document.getElementById('out');
  out.width = W; out.height = H;
  const og = out.getContext('2d');
  const glow = document.createElement('canvas'); glow.width = W / 4; glow.height = H / 4;
  const gg = glow.getContext('2d');

  const resolveLook = (lk, t) => {
    if (Array.isArray(lk)) return new THREE.Vector3(...lk);
    const st = actorState(tracks[lk.actor], t);
    return new THREE.Vector3(st.x, 0.2 + lk.y, st.z);
  };
  const noise = (t, s) => Math.sin(t * 13.1 + s) * 0.5 + Math.sin(t * 7.3 + s * 2.1) * 0.35 + Math.sin(t * 23.7 + s * 0.7) * 0.15;

  function renderFrame(t) {
    let sparkIdx = 0;
    for (const sp of sparkles) sp.visible = false;
    for (const [id, a] of Object.entries(actors)) {
      const tr = tracks[id];
      const st = actorState(tr, t);
      a.root.position.set(st.x, 0.2, st.z);
      a.root.rotation.y = st.yaw * DEG;
      const pose = zeroPose();
      if (st.walking) {
        const ramp = clamp01(st.walkT / 0.12) * clamp01((st.walkEnd - t) / 0.12);
        addPose(pose, idlePose(t, a.seed), 1 - ramp);
        addPose(pose, walkPose(st.walkDist / 4.6 * Math.PI * 2), ramp);
      } else addPose(pose, idlePose(t, a.seed), 1);
      const propEv = tr.props.filter((p) => p.t <= t).pop();
      const carrying = propEv ? propEv.on : false;
      a.prop.visible = carrying;
      if (carrying) Object.assign(pose, { rSx: CARRY.rSx, lSx: CARRY.lSx, rSz: CARRY.rSz, lSz: CARRY.lSz });
      for (const p of tr.props) {
        if (p.drop && p.t <= t && !p.mesh) {
          p.mesh = a.prop.clone(); p.mesh.visible = true;
          const f = new THREE.Vector3(-Math.sin(st.yaw * DEG), 0, -Math.cos(st.yaw * DEG));
          p.mesh.position.set(st.x + f.x * 1.6 + 0.9, 0.2 + 0.75, st.z + f.z * 1.6 + 0.8);
          p.mesh.rotation.set(0, 0.4, 0);
          scene.add(p.mesh);
        }
      }
      for (const an of tr.anims) {
        if (t >= an.t0 && t < an.t1 + 0.2) {
          const lt = t - an.t0;
          const ww = t < an.t1 ? clamp01(lt / 0.15) : clamp01(1 - (t - an.t1) / 0.2);
          const target = { ...zeroPose(), ...ANIMS[an.name](lt) };
          for (const k in pose) {
            if (/H[x]/.test(k) && st.walking) continue;
            if (/S[xz]/.test(k) && an.name === 'sad' && st.walking) continue;
            if (/S[xz]/.test(k) && an.name === 'sad') continue;
            pose[k] = lerp(pose[k], (k === 'bob' && st.walking) ? pose[k] : target[k], ww);
          }
        }
      }
      a.rS.rotation.set(pose.rSx, 0, pose.rSz);
      a.lS.rotation.set(pose.lSx, 0, pose.lSz);
      a.rH.rotation.set(pose.rHx, 0, 0);
      a.lH.rotation.set(pose.lHx, 0, 0);
      a.neck.rotation.set(pose.neckX, pose.neckY, 0);
      a.torsoPivot.rotation.set(pose.leanX, pose.twist, 0);
      a.body.position.y = pose.bob;
      const f = stepAt(tr.faces, t).face;
      if (a.last.face !== f) { a.faceMat.map = getFaceTex(a.spec.faceStyle || 'classic', f); a.faceMat.needsUpdate = true; a.last.face = f; }
      const n = stepAt(tr.nums, t);
      const nt = t - n.t;
      let shown = n.value, color = n.color, glowOn = false, scale = 1, jitter = 0;
      if (n.fx === 'pop' && nt < 0.35) scale = 1 + 0.6 * (1 - EASE.out(nt / 0.35));
      if (n.fx === 'up') {
        if (nt < 0.12) { shown = 0; color = 'red'; scale = 1 + nt * 2; }
        else { scale = 1 + 0.7 * (1 - EASE.out(clamp01((nt - 0.12) / 0.4))); glowOn = nt < 1.2; }
        if (nt < 0.9) for (let i = 0; i < 12; i++) {
          const sp = sparkles[sparkIdx++]; if (!sp) break;
          const ang = i / 12 * Math.PI * 2 + a.seed, r = 0.6 + nt * 3.2;
          sp.visible = true;
          sp.position.set(st.x + Math.cos(ang) * r, 0.2 + 7.0 + Math.sin(ang) * r * 0.7 + pose.bob, st.z + Math.sin(ang * 1.3) * 0.3);
          const s = 0.55 * (1 - nt / 0.9); sp.scale.set(s, s, s); sp.material.opacity = 1 - nt / 0.9;
          sp.material.color.set(i % 2 ? 0x7dff9a : 0xfff27a);
        }
      }
      if (n.fx === 'crash') {
        const prev = tr.nums[tr.nums.indexOf(n) - 1].value;
        const u = clamp01(nt / 0.55);
        shown = Math.round(lerp(prev, n.value, EASE.in(u)));
        color = u < 1 ? (Math.floor(nt * 20) % 2 ? 'red' : 'white') : 'red';
        jitter = u < 1 ? 0.12 : (nt < 0.9 ? 0.05 : 0);
        scale = u < 1 ? 1.1 : 1 + 0.35 * (1 - EASE.out(clamp01((nt - 0.55) / 0.3)));
      }
      if (n.fx === 'pop' && n.value > 0 && nt < 0.7) {
        for (let i = 0; i < 8; i++) {
          const sp = sparkles[sparkIdx++]; if (!sp) break;
          const ang = i / 8 * Math.PI * 2 + 0.3, r = 0.8 + nt * 3;
          sp.visible = true;
          sp.position.set(st.x + Math.cos(ang) * r, 0.2 + 7.0 + Math.sin(ang) * r * 0.6, st.z);
          const s = 0.45 * (1 - nt / 0.7); sp.scale.set(s, s, s); sp.material.opacity = 1 - nt / 0.7; sp.material.color.set(0xfff27a);
        }
      }
      a.sprite.visible = shown !== null && shown !== undefined; // stories without counters
      const key = `${shown}|${color}|${glowOn}`;
      if (a.last.num !== key) { drawNumber(a.nc, shown, color, glowOn); a.ntex.needsUpdate = true; a.last.num = key; }
      a.sprite.scale.set(2.6 * scale, 0.975 * scale, 1);
      a.sprite.position.x = jitter ? (Math.random() - 0.5) * jitter * 2 : 0;
    }

    let shot = story.shots[0];
    for (const s of story.shots) if (s.t <= t) shot = s;
    const u = (EASE[shot.ease] || EASE.inout)(clamp01((t - shot.t) / shot.d));
    const p0 = new THREE.Vector3(...shot.from.pos), p1 = new THREE.Vector3(...shot.to.pos);
    camera.position.lerpVectors(p0, p1, u);
    const lk = resolveLook(shot.from.look, t).lerp(resolveLook(shot.to.look, t), u);
    const sh = shot.shake || 0.012;
    camera.position.x += noise(t, 1) * sh; camera.position.y += noise(t, 2) * sh;
    lk.x += noise(t, 3) * sh * 0.5; lk.y += noise(t, 4) * sh * 0.5;
    camera.fov = lerp(shot.fov[0], shot.fov[1], u);
    camera.updateProjectionMatrix();
    camera.lookAt(lk);
    sun.target.position.copy(lk);
    sun.position.copy(lk).addScaledVector(sunDir, 150);

    renderer.render(scene, camera);

    // grade: warm, punchy, a little bloom (like the reference frames)
    og.filter = look.grade || 'saturate(1.18) contrast(1.08) sepia(0.12)';
    og.drawImage(renderer.domElement, 0, 0);
    og.filter = 'none';
    gg.filter = 'blur(10px) brightness(1.15)'; gg.clearRect(0, 0, glow.width, glow.height); gg.drawImage(out, 0, 0, glow.width, glow.height);
    og.save(); og.globalCompositeOperation = 'screen'; og.globalAlpha = look.bloom ?? 0.22; og.drawImage(glow, 0, 0, W, H); og.restore();
    const vg = og.createRadialGradient(W / 2, H / 2, H * 0.38, W / 2, H / 2, H * 0.78);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.25)');
    og.fillStyle = vg; og.fillRect(0, 0, W, H);
    let cap = null;
    for (const c of story.captions) if (c.t <= t) cap = c;
    drawCaption(og, cap, t);
    return out.toDataURL('image/jpeg', 0.93);
  }

  window.renderFrame = renderFrame;
  window.storyInfo = { duration: story.duration, fps: story.fps, title: story.title };
  window.exportAssets = () => {
    const outA = [];
    const used = new Set();
    for (const [id, spec] of Object.entries(story.actors)) {
      const style = spec.faceStyle || 'classic';
      used.add(`${style}|${spec.face || 'smile'}`);
      for (const act of story.actions) if (act.actor === id && act.a === 'face') used.add(`${style}|${act.face}`);
      outA.push({ path: `clothing/${id}_shirt.png`, data: actors[id].clothes.shirt.toDataURL('image/png') });
      outA.push({ path: `clothing/${id}_pants.png`, data: actors[id].clothes.pants.toDataURL('image/png') });
    }
    for (const k of used) {
      const [style, kind] = k.split('|');
      const c = document.createElement('canvas'); c.width = c.height = 256;
      drawFace(c.getContext('2d'), style, kind);
      outA.push({ path: `faces/${style}_${kind}.png`, data: c.toDataURL('image/png') });
    }
    return outA;
  };
  window.ready = true;
}

init().catch((e) => { window.initError = String(e.stack || e); console.error(e); });
