// Preview renderer for "In This World" Roblox-style shorts.
// Reads the SAME data the Roblox Studio scripts read (shared/maps/*.json, shared/hair.json,
// stories/<id>/story.json) and draws it with blocky R15-style rigs, so the timing, shots,
// blocking and captions you see here match what the Studio Director plays back.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { DecalGeometry } from 'three/addons/geometries/DecalGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const W = 1080, H = 1920;
const DEG = Math.PI / 180;
const rgb = (c) => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace);
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const lerp = (a, b, u) => a + (b - a) * u;
const EASE = {
  linear: (u) => u,
  out: (u) => 1 - Math.pow(1 - u, 3),
  in: (u) => u * u * u,
  inout: (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2),
};
const smooth = (u) => u * u * (3 - 2 * u);

// ---------------------------------------------------------------- textures
function noiseTexture(base, amp, size = 256, repeat = 1, scale = 1) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  const img = g.createImageData(size, size);
  for (let i = 0; i < size * size; i++) {
    const n = (Math.random() - 0.5) * amp;
    img.data[i * 4] = 255 + n; img.data[i * 4 + 1] = 255 + n; img.data[i * 4 + 2] = 255 + n; img.data[i * 4 + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  if (scale > 1) { g.globalAlpha = 0.5; g.drawImage(c, 0, 0, size / scale, size / scale, 0, 0, size, size); }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeat, repeat);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function gridTexture() {
  // Roblox-ish grass: soft mottling.
  const s = 512, c = document.createElement('canvas');
  c.width = c.height = s;
  const g = c.getContext('2d');
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, s, s);
  for (let i = 0; i < 2600; i++) {
    const x = Math.random() * s, y = Math.random() * s, r = 2 + Math.random() * 10;
    g.fillStyle = `rgba(${Math.random() < 0.5 ? '0,30,0' : '255,255,210'},${0.03 + Math.random() * 0.05})`;
    g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ---------------------------------------------------------------- materials
const MAT_PROPS = {
  SmoothPlastic: { roughness: 0.55 }, Plastic: { roughness: 0.6 }, Grass: { roughness: 0.95 },
  Asphalt: { roughness: 0.95 }, Concrete: { roughness: 0.9 }, Wood: { roughness: 0.8 },
  WoodPlanks: { roughness: 0.8 }, Brick: { roughness: 0.9 }, Slate: { roughness: 0.85 },
  Metal: { roughness: 0.4, metalness: 0.4 }, DiamondPlate: { roughness: 0.4, metalness: 0.5 },
  Glass: { roughness: 0.08, metalness: 0.1 }, Neon: { roughness: 1 }, Cardboard: { roughness: 0.9 },
};
const texCache = {};
function texFor(mat) {
  if (texCache[mat] !== undefined) return texCache[mat];
  let t = null;
  if (mat === 'Asphalt') t = noiseTexture(0, 40, 256, 1);
  else if (mat === 'Concrete') t = noiseTexture(0, 26, 256, 1);
  else if (mat === 'Grass') t = noiseTexture(0, 30, 256, 1);
  else if (mat === 'Brick' || mat === 'Wood' || mat === 'Slate' || mat === 'Cardboard') t = noiseTexture(0, 24, 256, 1);
  texCache[mat] = t;
  return t;
}
function makeMaterial(color, mat, transp) {
  const p = MAT_PROPS[mat] || MAT_PROPS.SmoothPlastic;
  const m = new THREE.MeshStandardMaterial({
    color: rgb(color), roughness: p.roughness, metalness: p.metalness || 0, map: texFor(mat),
  });
  if (mat === 'Neon') { m.emissive = rgb(color); m.emissiveIntensity = 0.6; }
  if (transp) { m.transparent = true; m.opacity = 1 - transp; }
  return m;
}

// ---------------------------------------------------------------- map
function partGeometry(p) {
  let g;
  const [sx, sy, sz] = p.size;
  if (p.shape === 'Ball') g = new THREE.SphereGeometry(sx / 2, 24, 16);
  else if (p.shape === 'Cylinder') { g = new THREE.CylinderGeometry(sy / 2, sy / 2, sx, 20); g.rotateZ(-Math.PI / 2); }
  else g = new THREE.BoxGeometry(sx, sy, sz);
  // UVs scaled to studs so textures tile at a consistent density
  const uv = g.attributes.uv, n = g.attributes.normal;
  if (p.shape === 'Block') {
    for (let i = 0; i < uv.count; i++) {
      const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i));
      const [w, h] = ax > 0.5 ? [sz, sy] : ay > 0.5 ? [sx, sz] : [sx, sy];
      uv.setXY(i, uv.getX(i) * w / 8, uv.getY(i) * h / 8);
    }
  }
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
    const t = gridTexture(); t.repeat.set(base.size[0] / 24, base.size[2] / 24);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(base.size[0], base.size[2]),
      new THREE.MeshStandardMaterial({ color: rgb(base.color), roughness: 1, map: t }));
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = base.pos[1] + base.size[1] / 2;
    ground.receiveShadow = true;
    scene.add(ground);
  }
}

function buildSky(scene) {
  const geo = new THREE.SphereGeometry(900, 32, 16);
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: {},
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ',
    fragmentShader: `varying vec3 vP;
      void main(){ float h = clamp(vP.y,0.0,1.0);
        vec3 top = vec3(0.24,0.52,0.92); vec3 hor = vec3(0.72,0.86,0.98);
        vec3 c = mix(hor, top, pow(h,0.55));
        gl_FragColor = vec4(c,1.0); }`,
  });
  scene.add(new THREE.Mesh(geo, mat));
  // fluffy clouds (billboards)
  const c = document.createElement('canvas'); c.width = 256; c.height = 128;
  const g = c.getContext('2d');
  for (let i = 0; i < 14; i++) {
    const x = 40 + Math.random() * 176, y = 50 + Math.random() * 40, r = 20 + Math.random() * 26;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  for (let i = 0; i < 26; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthWrite: false, fog: false, opacity: 0.9 }));
    const a = Math.random() * Math.PI * 2, d = 500 + Math.random() * 250;
    s.position.set(Math.cos(a) * d, 120 + Math.random() * 170, Math.sin(a) * d);
    s.scale.set(220 + Math.random() * 160, 90 + Math.random() * 50, 1);
    scene.add(s);
  }
}

// ---------------------------------------------------------------- faces
export function drawFace(g, kind, S = 256) {
  g.clearRect(0, 0, S, S);
  g.save(); g.translate(S / 2, S / 2); g.scale(1.22, 1.22); g.translate(-S / 2, -S * 0.47);
  g.fillStyle = '#111'; g.strokeStyle = '#111'; g.lineCap = 'round'; g.lineJoin = 'round';
  const eye = (x, y, w, h) => { g.beginPath(); g.ellipse(x, y, w, h, 0, 0, 7); g.fill(); };
  const shine = (x, y, r) => { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = '#111'; };
  const L = S * 0.36, R = S * 0.64, EY = S * 0.42;
  g.lineWidth = S * 0.04;
  if (kind === 'laugh') {
    for (const x of [L, R]) { g.beginPath(); g.moveTo(x - 18, EY + 6); g.lineTo(x, EY - 10); g.lineTo(x + 18, EY + 6); g.stroke(); }
  } else if (kind === 'shock') {
    eye(L, EY, 15, 22); eye(R, EY, 15, 22); shine(L - 4, EY - 8, 5); shine(R - 4, EY - 8, 5);
    g.lineWidth = S * 0.03;
    g.beginPath(); g.moveTo(L - 18, EY - 40); g.lineTo(L + 14, EY - 46); g.stroke();
    g.beginPath(); g.moveTo(R + 18, EY - 40); g.lineTo(R - 14, EY - 46); g.stroke();
  } else if (kind === 'sad') {
    eye(L, EY + 4, 11, 16); eye(R, EY + 4, 11, 16); shine(L - 3, EY - 2, 4); shine(R - 3, EY - 2, 4);
    g.lineWidth = S * 0.03;
    g.beginPath(); g.moveTo(L - 18, EY - 22); g.lineTo(L + 14, EY - 34); g.stroke();
    g.beginPath(); g.moveTo(R + 18, EY - 22); g.lineTo(R - 14, EY - 34); g.stroke();
  } else {
    eye(L, EY, 11, 17); eye(R, EY, 11, 17); shine(L - 3, EY - 6, 4); shine(R - 3, EY - 6, 4);
  }
  const MY = S * 0.66;
  g.lineWidth = S * 0.04;
  if (kind === 'smile') {
    g.beginPath(); g.arc(S / 2, MY - 26, 36, 0.22 * Math.PI, 0.78 * Math.PI); g.stroke();
  } else if (kind === 'neutral') {
    g.beginPath(); g.arc(S / 2, MY - 40, 34, 0.36 * Math.PI, 0.64 * Math.PI); g.stroke();
  } else if (kind === 'sad') {
    g.beginPath(); g.arc(S / 2, MY + 30, 30, 1.25 * Math.PI, 1.75 * Math.PI); g.stroke();
    g.fillStyle = '#5ab4ff'; g.beginPath(); g.ellipse(R + 6, EY + 34, 6, 10, 0, 0, 7); g.fill();
  } else if (kind === 'happy' || kind === 'laugh') {
    g.fillStyle = '#111';
    g.beginPath(); g.moveTo(S / 2 - 40, MY - 14); g.quadraticCurveTo(S / 2, MY - 8, S / 2 + 40, MY - 14);
    g.quadraticCurveTo(S / 2 + 36, MY + 36, S / 2, MY + 38); g.quadraticCurveTo(S / 2 - 36, MY + 36, S / 2 - 40, MY - 14); g.fill();
    g.fillStyle = '#fff'; g.fillRect(S / 2 - 30, MY - 12, 60, 9);
    g.fillStyle = '#e8566b'; g.beginPath(); g.ellipse(S / 2, MY + 26, 18, 9, 0, 0, 7); g.fill();
  } else if (kind === 'shock') {
    g.beginPath(); g.ellipse(S / 2, MY + 6, 13, 18, 0, 0, 7); g.fill();
  }
  g.restore();
}
const FACE_KINDS = ['smile', 'neutral', 'happy', 'sad', 'laugh', 'shock'];
const faceTex = {};
function getFaceTex(kind) {
  if (!faceTex[kind]) {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    drawFace(c.getContext('2d'), kind);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    faceTex[kind] = t;
  }
  return faceTex[kind];
}

// ---------------------------------------------------------------- number billboard
function drawNumber(canvas, value, color, glow) {
  const g = canvas.getContext('2d');
  const cw = canvas.width, ch = canvas.height;
  g.clearRect(0, 0, cw, ch);
  const fill = color === 'red' ? '#ff4a4a' : color === 'green' ? '#59ff7a' : color === 'yellow' ? '#ffe14a' : '#ffffff';
  g.font = `${ch * 0.78}px "Fredoka One"`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const txt = String(value);
  const tw = g.measureText(txt).width;
  const iconW = ch * 0.5, gap = ch * 0.08;
  const total = iconW + gap + tw;
  const x0 = cw / 2 - total / 2;
  // person icon
  const ix = x0 + iconW / 2, iy = ch * 0.52;
  g.lineWidth = ch * 0.09; g.strokeStyle = '#000'; g.fillStyle = fill;
  g.beginPath(); g.arc(ix, iy - ch * 0.15, ch * 0.13, 0, 7); g.stroke(); g.fill();
  g.beginPath(); g.ellipse(ix, iy + ch * 0.2, ch * 0.22, ch * 0.16, 0, Math.PI, 0); g.closePath(); g.stroke(); g.fill();
  if (glow) { g.shadowColor = fill; g.shadowBlur = ch * 0.25; }
  g.lineJoin = 'round'; g.lineWidth = ch * 0.14; g.strokeStyle = '#000';
  g.strokeText(txt, x0 + iconW + gap + tw / 2, ch * 0.54);
  g.shadowBlur = 0;
  g.fillStyle = fill; g.fillText(txt, x0 + iconW + gap + tw / 2, ch * 0.54);
}

// ---------------------------------------------------------------- characters
const SKIN_R = 0.08;
function box(w, h, d, color, r = SKIN_R) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r),
    new THREE.MeshStandardMaterial({ color: rgb(color), roughness: 0.5 }));
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

function buildActor(spec, hairStyles) {
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);           // bob
  const torsoPivot = new THREE.Group(); torsoPivot.position.y = 2; body.add(torsoPivot); // lean around hips
  const torso = box(2, 2, 1, spec.shirt, 0.1); torso.position.y = 1; torsoPivot.add(torso);
  // simple shirt detail: collar band / hoodie pocket
  if (spec.sleeves === 'long') {
    const pocket = box(1.2, 0.45, 0.06, spec.shirt.map((v) => v * 0.85), 0.03); pocket.position.set(0, 0.45, -0.52); torsoPivot.add(pocket);
  }
  const neck = new THREE.Group(); neck.position.y = 2; torsoPivot.add(neck);
  const head = new THREE.Group(); head.position.y = 0.62; neck.add(head);
  const headMesh = box(1.22, 1.22, 1.22, spec.skin, 0.3); head.add(headMesh);
  headMesh.updateMatrixWorld(true);
  const decal = new DecalGeometry(headMesh, new THREE.Vector3(0, -0.02, -0.61), new THREE.Euler(0, Math.PI, 0), new THREE.Vector3(1.04, 1.04, 0.8));
  const faceMat = new THREE.MeshStandardMaterial({ map: getFaceTex(spec.face || 'smile'), transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -4, depthWrite: false });
  head.add(new THREE.Mesh(decal, faceMat));
  for (const h of hairStyles[spec.hair] || []) {
    const col = h.c === 'hair' ? spec.hairColor : h.c === 'hat' ? (spec.hatColor || spec.hairColor) : h.c;
    const m = box(...h.size, col, Math.min(0.08, Math.min(...h.size) / 3));
    m.position.set(...h.pos);
    if (h.rot) m.rotation.set(...h.rot.map((d) => d * DEG));
    head.add(m);
  }
  const mkArm = (side) => {
    const piv = new THREE.Group(); piv.position.set(side * 1.5, 1.8, 0); torsoPivot.add(piv);
    const sleeve = spec.sleeves === 'long' ? 1.7 : 0.75;
    const s = box(1, sleeve, 1, spec.shirt, 0.08); s.position.y = 0.2 - sleeve / 2; piv.add(s);
    const skin = box(0.98, 2 - sleeve, 0.98, spec.skin, 0.08); skin.position.y = 0.2 - sleeve - (2 - sleeve) / 2; piv.add(skin);
    return piv;
  };
  const mkLeg = (side) => {
    const piv = new THREE.Group(); piv.position.set(side * 0.5, 2, 0); body.add(piv);
    const p = box(1, 1.7, 1, spec.pants, 0.06); p.position.y = -0.85; piv.add(p);
    const s = box(1.02, 0.32, 1.06, spec.shoes, 0.08); s.position.set(0, -1.84, -0.02); piv.add(s);
    return piv;
  };
  const rS = mkArm(1), lS = mkArm(-1), rH = mkLeg(1), lH = mkLeg(-1);
  // number billboard
  const nc = document.createElement('canvas'); nc.width = 512; nc.height = 192;
  const ntex = new THREE.CanvasTexture(nc); ntex.colorSpace = THREE.SRGBColorSpace;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: ntex, depthTest: true, transparent: true }));
  sprite.position.y = 6.95; sprite.renderOrder = 10;
  body.add(sprite);
  // carried box prop
  const prop = box(1.9, 1.5, 1.4, [196, 152, 100], 0.06); prop.position.set(0, 3.0, -1.35); prop.visible = false; torsoPivot.add(prop);
  prop.position.set(0, 1.0, -1.3);
  return { root, body, torsoPivot, neck, head, faceMat, rS, lS, rH, lH, sprite, ntex, nc, prop, spec, last: {} };
}

// ---------------------------------------------------------------- poses
function zeroPose() { return { rSx: 0, rSz: 0, lSx: 0, lSz: 0, rHx: 0, lHx: 0, neckX: 0, neckY: 0, leanX: 0, bob: 0, twist: 0 }; }
function addPose(a, b, w) { for (const k in a) a[k] += (b[k] || 0) * w; return a; }
function idlePose(t, seed) {
  const p = zeroPose(), s = Math.sin(t * 1.6 + seed);
  p.rSz = 0.05 + 0.025 * s; p.lSz = -0.05 - 0.025 * s; p.neckX = 0.02 * Math.sin(t * 0.9 + seed); p.bob = 0.02 * s;
  return p;
}
function walkPose(phase) {
  const p = zeroPose(), s = Math.sin(phase);
  p.rHx = 0.75 * s; p.lHx = -0.75 * s; p.rSx = -0.6 * s; p.lSx = 0.6 * s; p.rSz = 0.06; p.lSz = -0.06;
  p.bob = 0.14 * Math.abs(Math.cos(phase)) - 0.05; p.twist = 0.06 * s; p.leanX = -0.04;
  return p;
}
const ANIMS = {
  wave: (t) => ({ rSz: 2.75 + 0.32 * Math.sin(t * 13), rSx: 0.15, neckX: 0.06, neckY: -0.12, leanX: 0.03 }),
  cheer: (t) => {
    const pump = Math.abs(Math.sin(t * 7.5));
    return { rSz: 2.6 + 0.35 * pump, lSz: -2.6 - 0.35 * pump, bob: 0.45 * pump, neckX: 0.15, leanX: 0.05 };
  },
  laugh: (t) => {
    const sh = Math.sin(t * 22);
    return { leanX: 0.2 + 0.07 * sh, neckX: 0.3 + 0.08 * sh, rSx: 0.55, rSz: -0.28, lSx: 0.55, lSz: 0.28, bob: 0.05 * Math.abs(sh) };
  },
  pointlaugh: (t) => {
    const sh = Math.sin(t * 22);
    return { leanX: 0.16 + 0.06 * sh, neckX: 0.22 + 0.07 * sh, rSx: 1.55 + 0.04 * sh, rSz: -0.1, lSx: 0.55, lSz: 0.28, bob: 0.05 * Math.abs(sh) };
  },
  sad: () => ({ neckX: -0.2, leanX: -0.1, rSz: -0.02, lSz: 0.02, rSx: 0.08, lSx: 0.08, bob: -0.05 }),
};
const CARRY = { rSx: 1.25, rSz: -0.1, lSx: 1.25, lSz: 0.1 };

// ---------------------------------------------------------------- story evaluation
function buildTracks(story) {
  const tracks = {};
  for (const [id, a] of Object.entries(story.actors)) {
    tracks[id] = { segs: [{ t0: -1e9, t1: -1e9, p0: [a.start[0], a.start[1]], p1: [a.start[0], a.start[1]], y0: a.start[2], y1: a.start[2], walk: false }],
      anims: [], faces: [{ t: -1e9, face: a.face || 'smile' }], nums: [{ t: -1e9, value: a.num, fx: null, color: a.num === 0 ? 'red' : 'white' }],
      props: [], drops: [] };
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

function shortestYaw(a, b, u) {
  let d = ((b - a + 540) % 360) - 180;
  return a + d * u;
}

function actorState(tr, t) {
  // position/yaw
  let seg = tr.segs[0];
  for (const s of tr.segs) if (s.t0 <= t) seg = s;
  const u = seg.t1 > seg.t0 ? clamp01((t - seg.t0) / (seg.t1 - seg.t0)) : 1;
  const x = lerp(seg.p0[0], seg.p1[0], u), z = lerp(seg.p0[1], seg.p1[1], u);
  // smooth yaw into a walk heading over 0.2s
  let prevYaw = seg.y0;
  const idx = tr.segs.indexOf(seg);
  if (seg.walk && idx > 0) prevYaw = tr.segs[idx - 1].y1;
  let yaw = seg.walk ? shortestYaw(prevYaw, seg.y1, smooth(clamp01((t - seg.t0) / 0.2))) : shortestYaw(seg.y0, seg.y1, smooth(u));
  const walking = seg.walk && t < seg.t1;
  const walkDist = walking ? (t - seg.t0) * seg.speed : 0;
  return { x, z, yaw, walking, walkDist, speed: seg.speed || 0, walkT: t - seg.t0, walkEnd: seg.t1 };
}

const stepAt = (list, t) => { let r = list[0]; for (const e of list) if (e.t <= t) r = e; return r; };

// ---------------------------------------------------------------- captions
function parseCaption(text) {
  const out = [];
  for (const w of text.split(' ').filter(Boolean)) {
    const m = w.match(/^\{([yrg])\}(.*)$/);
    out.push(m ? { w: m[2], c: { y: '#ffe14a', r: '#ff4f4f', g: '#59ff7a' }[m[1]] } : { w, c: '#ffffff' });
  }
  // a colour tag colours the rest of the chunk ("{r}laughed at me." -> all red)
  let cur = null;
  for (const o of out) { if (o.c !== '#ffffff') cur = o.c; else if (cur) o.c = cur; }
  return out;
}
function drawCaption(g, cap, t) {
  if (!cap || !cap.text) return;
  const words = parseCaption(cap.text);
  const age = t - cap.t;
  const pop = age < 0.12 ? 1.18 - 0.18 * EASE.out(age / 0.12) : 1;
  let size = 104;
  g.font = `${size}px "Fredoka One"`;
  const space = size * 0.28;
  let total = words.reduce((s, o) => s + g.measureText(o.w).width, 0) + space * (words.length - 1);
  const maxW = W * 0.86;
  if (total > maxW) { size *= maxW / total; g.font = `${size}px "Fredoka One"`; total = words.reduce((s, o) => s + g.measureText(o.w).width, 0) + size * 0.28 * (words.length - 1); }
  const cx = W / 2, cy = H * 0.64;
  g.save();
  g.translate(cx, cy); g.scale(pop, pop); g.translate(-cx, -cy);
  g.textBaseline = 'middle'; g.lineJoin = 'round';
  let x = cx - total / 2;
  for (const o of words) {
    const w = g.measureText(o.w).width;
    g.fillStyle = 'rgba(0,0,0,0.45)'; g.fillText(o.w, x + 4, cy + 9);
    g.lineWidth = size * 0.2; g.strokeStyle = '#000'; g.strokeText(o.w, x, cy);
    g.fillStyle = o.c; g.fillText(o.w, x, cy);
    x += w + size * 0.28;
  }
  g.restore();
}

// ---------------------------------------------------------------- sparkles
function sparkleTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  g.fillStyle = '#fff';
  g.beginPath();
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
  await document.fonts.load('100px "Fredoka One"');

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xc4dcf2, 160, 700);
  buildSky(scene);
  buildMap(scene, map);

  scene.add(new THREE.HemisphereLight(0xdfeeff, 0x7d8c60, 1.15));
  const sun = new THREE.DirectionalLight(0xfff3df, 2.4);
  const sunDir = new THREE.Vector3(-0.45, 0.8, 0.4).normalize();
  sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.camera.left = -45; sun.shadow.camera.right = 45; sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
  sun.shadow.camera.near = 1; sun.shadow.camera.far = 300;
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3;
  scene.add(sun); scene.add(sun.target);

  const actors = {};
  for (const [id, spec] of Object.entries(story.actors)) {
    const a = buildActor(spec, hair);
    a.seed = Object.keys(actors).length * 1.7;
    scene.add(a.root);
    actors[id] = a;
  }
  const tracks = buildTracks(story);
  const groundBoxes = [];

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

  const resolveLook = (look, t) => {
    if (Array.isArray(look)) return new THREE.Vector3(...look);
    const st = actorState(tracks[look.actor], t);
    return new THREE.Vector3(st.x, 0.2 + look.y, st.z);
  };
  const noise = (t, s) => Math.sin(t * 13.1 + s) * 0.5 + Math.sin(t * 7.3 + s * 2.1) * 0.35 + Math.sin(t * 23.7 + s * 0.7) * 0.15;

  function renderFrame(t) {
    // ---- actors
    let sparkIdx = 0;
    for (const sp of sparkles) sp.visible = false;
    for (const [id, a] of Object.entries(actors)) {
      const tr = tracks[id];
      const st = actorState(tr, t);
      a.root.position.set(st.x, 0.2, st.z);
      a.root.rotation.y = st.yaw * DEG;
      // base pose
      let pose = zeroPose();
      if (st.walking) {
        const stride = 4.2;
        const ramp = clamp01(st.walkT / 0.15) * clamp01((st.walkEnd - t) / 0.15);
        addPose(pose, idlePose(t, a.seed), 1 - ramp);
        addPose(pose, walkPose(st.walkDist / stride * Math.PI * 2), ramp);
      } else addPose(pose, idlePose(t, a.seed), 1);
      // carrying
      const propEv = tr.props.filter((p) => p.t <= t).pop();
      const carrying = propEv ? propEv.on : false;
      a.prop.visible = carrying;
      if (carrying) { pose.rSx = CARRY.rSx; pose.lSx = CARRY.lSx; pose.rSz = CARRY.rSz; pose.lSz = CARRY.lSz; }
      // dropped boxes
      for (const p of tr.props) {
        if (p.drop && p.t <= t && !p.mesh) {
          p.mesh = a.prop.clone(); p.mesh.visible = true;
          const f = new THREE.Vector3(-Math.sin(st.yaw * DEG), 0, -Math.cos(st.yaw * DEG));
          p.mesh.position.set(st.x + f.x * 1.6 + 0.9, 0.2 + 0.75, st.z + f.z * 1.6 + 0.8);
          p.mesh.rotation.set(0, 0.4, 0);
          scene.add(p.mesh); groundBoxes.push(p.mesh);
        }
      }
      // overlay animation
      for (const an of tr.anims) {
        if (t >= an.t0 && t < an.t1 + 0.2) {
          const lt = t - an.t0;
          const w = clamp01(lt / 0.18) * clamp01((an.t1 - t) / 0.2 + (t < an.t1 ? 1 : 0)) ;
          const ww = t < an.t1 ? clamp01(lt / 0.18) : clamp01(1 - (t - an.t1) / 0.2);
          const target = { ...zeroPose(), ...ANIMS[an.name](lt) };
          for (const k in pose) {
            const isArm = /S[xz]/.test(k);
            const isLeg = /H[x]/.test(k);
            if (isLeg && st.walking) continue;
            if (isArm && an.name === 'sad' && st.walking) continue;
            pose[k] = lerp(pose[k], (k === 'bob' && st.walking) ? pose[k] : target[k], ww);
          }
          void w;
        }
      }
      a.rS.rotation.set(pose.rSx, 0, pose.rSz);
      a.lS.rotation.set(pose.lSx, 0, pose.lSz);
      a.rH.rotation.set(pose.rHx, 0, 0);
      a.lH.rotation.set(pose.lHx, 0, 0);
      a.neck.rotation.set(pose.neckX, pose.neckY, 0);
      a.torsoPivot.rotation.set(pose.leanX, pose.twist, 0);
      a.body.position.y = pose.bob;
      // face
      const f = stepAt(tr.faces, t).face;
      if (a.last.face !== f) { a.faceMat.map = getFaceTex(f); a.faceMat.needsUpdate = true; a.last.face = f; }
      // number
      const n = stepAt(tr.nums, t);
      const nt = t - n.t;
      let shown = n.value, color = n.color, glow = false, scale = 1, jitter = 0;
      if (n.fx === 'pop' && nt < 0.35) scale = 1 + 0.6 * (1 - EASE.out(nt / 0.35));
      if (n.fx === 'up') {
        if (nt < 0.12) { shown = 0; color = 'red'; scale = 1 + nt * 2; }
        else { scale = 1 + 0.7 * (1 - EASE.out(clamp01((nt - 0.12) / 0.4))); glow = nt < 1.2; }
        if (nt < 0.9) for (let i = 0; i < 12; i++) {
          const sp = sparkles[sparkIdx++]; if (!sp) break;
          const ang = i / 12 * Math.PI * 2 + a.seed, r = 0.6 + nt * 3.2;
          sp.visible = true;
          sp.position.set(st.x + Math.cos(ang) * r, 0.2 + 6.95 + Math.sin(ang) * r * 0.7 + pose.bob, st.z + Math.sin(ang * 1.3) * 0.3);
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
          sp.position.set(st.x + Math.cos(ang) * r, 0.2 + 6.95 + Math.sin(ang) * r * 0.6, st.z);
          const s = 0.45 * (1 - nt / 0.7); sp.scale.set(s, s, s); sp.material.opacity = 1 - nt / 0.7; sp.material.color.set(0xfff27a);
        }
      }
      const key = `${shown}|${color}|${glow}`;
      if (a.last.num !== key) { drawNumber(a.nc, shown, color, glow); a.ntex.needsUpdate = true; a.last.num = key; }
      a.sprite.scale.set(2.6 * scale, 0.975 * scale, 1);
      a.sprite.position.x = jitter ? (Math.random() - 0.5) * jitter * 2 : 0;
    }

    // ---- camera
    let shot = story.shots[0];
    for (const s of story.shots) if (s.t <= t) shot = s;
    const u = (EASE[shot.ease] || EASE.inout)(clamp01((t - shot.t) / shot.d));
    const p0 = new THREE.Vector3(...shot.from.pos), p1 = new THREE.Vector3(...shot.to.pos);
    const l0 = resolveLook(shot.from.look, t), l1 = resolveLook(shot.to.look, t);
    camera.position.lerpVectors(p0, p1, u);
    const look = l0.clone().lerp(l1, u);
    const sh = shot.shake || 0.012; // a touch of handheld on every shot
    camera.position.x += noise(t, 1) * sh; camera.position.y += noise(t, 2) * sh;
    look.x += noise(t, 3) * sh * 0.5; look.y += noise(t, 4) * sh * 0.5;
    camera.fov = lerp(shot.fov[0], shot.fov[1], u);
    camera.updateProjectionMatrix();
    camera.lookAt(look);
    // shadow frustum follows what we're looking at
    sun.target.position.copy(look);
    sun.position.copy(look).addScaledVector(sunDir, 150);

    renderer.render(scene, camera);

    // ---- composite + captions
    og.filter = 'saturate(1.12) contrast(1.05)';
    og.drawImage(renderer.domElement, 0, 0);
    og.filter = 'none';
    // soft vignette
    const vg = og.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.22)');
    og.fillStyle = vg; og.fillRect(0, 0, W, H);
    let cap = null;
    for (const c of story.captions) if (c.t <= t) cap = c;
    drawCaption(og, cap, t);
    return out.toDataURL('image/jpeg', 0.93);
  }

  window.renderFrame = renderFrame;
  window.storyInfo = { duration: story.duration, fps: story.fps, title: story.title };
  window.faceSheet = () => FACE_KINDS.map((k) => {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    drawFace(c.getContext('2d'), k);
    return { name: k, data: c.toDataURL('image/png') };
  });
  window.ready = true;
}

init().catch((e) => { window.initError = String(e.stack || e); console.error(e); });
