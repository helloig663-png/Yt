// Particle system: every emitter is a pure function of time (any frame can be rendered on its own), all particles are drawn in ONE
// instanced draw call. Colours are final screen colours (0..1); `add` 0 = paint over (smoke, confetti), 1 = light (glow, sparks).
// Places have their own standing emitters: map.particles = [{type, at, ...overrides}] (always on, skipped when the camera is far away: `far`, default 70).
//   story action: {a:'fx', kind:'ps', type:'steam', t, d, at:[x,y,z] | {actor, y, f, r} | {head: actor} | {prop, local}, ...overrides}
// Types (see TYPES): confetti, steam, glow, embers, dust, fog, breath, wisps, glitch, aura, sparks, puff, crowns, umbrella, leaves, moths, stink, twinkle,
// exhaust, glassfog. Any field of a type can be overridden from the story.
import * as THREE from 'three';

const TAU = Math.PI * 2, cl = (x) => Math.max(0, Math.min(1, x)), mix = (a, b, u) => a + (b - a) * u;
const H = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
const wob = (t, s) => Math.sin(t * 1.0 + s * 6.28) * 0.6 + Math.sin(t * 2.3 + s * 21.0) * 0.4;

// n: particles alive in a cycle, life [min, max], box: half-size of the birth volume, vel + jit: velocity and its random spread, g: gravity, drag,
// turb / tf: wobble amount and speed, size [birth, death] (+- var), op: peak opacity, fin / fout: fade-in / fade-out share of the life, burst: all at once
const TYPES = {
  dust:     { n: 70, life: [5, 9], box: [5, 3, 5], vel: [0.05, 0.05, 0], jit: 0.12, turb: 0.35, tf: 0.7, size: [0.035, 0.035], var: 0.6, op: 0.55, fin: 0.25, fout: 0.3, add: 1, tex: 0, cols: [[1, 0.9, 0.7]] },
  steam:    { n: 16, life: [1.6, 2.6], box: [0.35, 0.05, 0.35], vel: [0.05, 0.75, 0], jit: 0.12, turb: 0.28, tf: 1.6, size: [0.28, 1.05], var: 0.35, op: 0.36, fin: 0.25, fout: 0.65, add: 0.2, tex: 1, spin: 0.5, cols: [[1, 0.98, 0.94]] },
  fog:      { n: 34, life: [9, 14], box: [14, 0.25, 8], vel: [0.35, 0.02, 0.05], jit: 0.12, turb: 0.4, tf: 0.3, size: [4.5, 7.5], var: 0.35, flat: 0.42, op: 0.95, fin: 0.3, fout: 0.35, add: 0.1, tex: 1, spin: 0.05, cols: [[0.66, 0.72, 0.9], [0.54, 0.6, 0.8]] },
  breath:   { n: 12, every: 1.5, spanB: 0.45, life: [1.0, 1.7], box: [0.06, 0.05, 0.05], vel: [0, 0.3, 0], fwd: 1.0, side: 1.15, drag: 1.5, jit: 0.2, turb: 0.12, tf: 1.5, size: [0.16, 1.05], var: 0.3, op: 0.17, fin: 0.3, fout: 0.65, add: 0, tex: 1, spin: 0.6, cols: [[0.86, 0.9, 1]] },
  embers:   { n: 22, life: [1.2, 2.4], box: [1, 0.05, 1.4], vel: [0, 0.8, 0], jit: 0.25, turb: 0.3, tf: 2.2, size: [0.05, 0.015], var: 0.5, op: 0.95, fin: 0.1, fout: 0.5, add: 1, tex: 0, flick: 0.5, cols: [[1, 0.72, 0.25], [1, 0.5, 0.15]] },
  confetti: { n: 150, burst: true, life: [2.4, 3.8], box: [0.15, 0.1, 0.15], vel: [0, 9.5, 0], jit: 3.6, g: -6.5, drag: 1.5, vmin: -1.7, turb: 0.35, tf: 3, size: [0.17, 0.17], var: 0.3, op: 1, fin: 0.01, fout: 0.15, add: 0, tex: 3, tumble: 9, cols: [[1, 0.3, 0.42], [1, 0.82, 0.24], [0.3, 0.68, 1], [0.45, 0.88, 0.42], [0.78, 0.45, 1], [1, 1, 1]] },
  confall:  { n: 60, life: [3, 4.6], box: [4.5, 0.5, 2.5], vel: [0, -1.5, 0], jit: 0.35, turb: 0.5, tf: 2.2, size: [0.15, 0.15], var: 0.3, op: 1, fin: 0.03, fout: 0.08, add: 0, tex: 3, tumble: 8, cols: [[1, 0.3, 0.42], [1, 0.82, 0.24], [0.3, 0.68, 1], [0.45, 0.88, 0.42], [0.78, 0.45, 1], [1, 1, 1]] },
  aura:     { n: 46, life: [0.8, 1.7], ring: [0.42, 0.84], box: [0.05, 0.02, 0.05], vel: [0, 0.55, 0], jit: 0.12, out: 0.25, turb: 0.14, tf: 3, size: [0.075, 0.015], var: 0.6, op: 0.95, fin: 0.12, fout: 0.55, add: 1, tex: 0, flick: 0.4, cols: [[0.78, 0.42, 1], [0.55, 0.3, 1], [1, 0.6, 1]] },
  sparks:   { n: 46, burst: true, life: [0.3, 0.8], box: [0.05, 0.05, 0.05], vel: [0, 2.6, 0], jit: 4.4, g: -13, drag: 0.8, size: [0.075, 0.03], var: 0.4, stretch: 0.045, op: 1, fin: 0.01, fout: 0.5, add: 1, tex: 5, cols: [[1, 0.86, 0.45], [1, 0.62, 0.2], [1, 0.97, 0.85]] },
  puff:     { n: 14, burst: true, life: [0.6, 1.2], box: [0.2, 0.05, 0.2], vel: [0, 0.5, 0], jit: 1.1, drag: 2.6, turb: 0.1, tf: 2, size: [0.3, 1.2], var: 0.3, op: 0.6, fin: 0.05, fout: 0.8, add: 0, tex: 1, spin: 0.7, cols: [[0.82, 0.78, 0.7]] },
  crowns:   { n: 260, life: [0.22, 0.42], box: [15, 0.01, 8], vel: [0, 2.5, 0], jit: 1.0, g: -14, size: [0.09, 0.06], var: 0.5, stretch: 0.04, op: 1, fin: 0.02, fout: 0.3, add: 0.35, tex: 5, cols: [[0.88, 0.94, 1]] },
  umbrella: { n: 44, life: [0.42, 0.5], ring: [2.45, 2.45], box: [0.03, 0.02, 0.03], vel: [0, -0.8, 0], jit: 0.12, g: -24, size: [0.1, 0.09], var: 0.4, stretch: 0.05, op: 0.95, fin: 0.02, fout: 0.05, add: 0.4, tex: 5, cols: [[0.92, 0.96, 1]] },
  leaves:   { n: 16, life: [4, 7], box: [8, 2.5, 6], vel: [0.9, -0.85, 0.15], jit: 0.35, turb: 0.9, tf: 1.6, size: [0.3, 0.3], var: 0.35, op: 1, fin: 0.06, fout: 0.08, add: 0, tex: 4, tumble: 3.4, cols: [[0.95, 0.66, 0.2], [0.86, 0.4, 0.16], [0.62, 0.72, 0.25], [0.98, 0.8, 0.3]] },
  moths:    { n: 7, life: [60, 60], orbit: 0.75, box: [0.15, 0.2, 0.15], vel: [0, 0, 0], jit: 0, size: [0.13, 0.13], var: 0.3, op: 0.95, fin: 0, fout: 0, add: 0.15, tex: 4, tumble: 34, cols: [[0.96, 0.9, 0.76]] },
  stink:    { n: 20, life: [1.0, 1.7], box: [0.75, 0.05, 0.5], vel: [0, 0.95, 0], jit: 0.1, turb: 0.5, tf: 3.2, size: [0.24, 0.7], var: 0.3, op: 0.6, fin: 0.15, fout: 0.6, add: 0.05, tex: 1, spin: 0.8, cols: [[0.5, 0.8, 0.22], [0.36, 0.66, 0.18]] },
  twinkle:  { n: 26, life: [0.5, 1.1], box: [0.8, 2.2, 1.0], vel: [0, 0.15, 0], jit: 0.1, size: [0.12, 0.42], var: 0.5, op: 1, fin: 0.35, fout: 0.45, add: 1, tex: 2, spin: 1.5, cols: [[1, 0.9, 0.5], [1, 1, 0.92]] },
  exhaust:  { n: 26, life: [1.0, 1.8], box: [0.2, 0.1, 0.2], vel: [-1.6, 0.6, 0], jit: 0.4, drag: 0.8, turb: 0.3, tf: 1.5, size: [0.5, 2.4], var: 0.3, op: 0.6, fin: 0.08, fout: 0.75, add: 0, tex: 1, spin: 0.7, cols: [[0.62, 0.62, 0.66]] },
  wisps:    { n: 46, life: [1.0, 2.1], box: [1.3, 2.0, 0.55], vel: [0, 1.0, 0], jit: 0.3, turb: 0.65, tf: 2.3, size: [0.55, 1.9], var: 0.4, op: 0.95, fin: 0.2, fout: 0.6, add: 0, tex: 1, spin: 1.0, cols: [[0.05, 0.02, 0.09], [0.11, 0.03, 0.2], [0.02, 0.01, 0.04]] },
  glitch:   { n: 60, life: [0.5, 1.4], box: [2.05, 2.4, 0.62], shell: true, vel: [0.25, 1.15, 0], jit: 0.7, turb: 0.25, tf: 5, size: [0.2, 0.03], var: 0.75, op: 1, fin: 0.04, fout: 0.25, add: 0, tex: 3, snapRot: true, cols: [[0.03, 0.01, 0.06], [0.03, 0.01, 0.06], [0.36, 0.08, 0.62], [0.72, 0.2, 1]] },
  glow:     { n: 1, life: [60, 60], box: [0, 0, 0], vel: [0, 0, 0], jit: 0, size: [0.9, 0.9], var: 0, op: 0.5, fin: 0, fout: 0, add: 1, tex: 0, flick: 0.22, cols: [[1, 0.66, 0.28]] },
  // ---- Series 117
  motes:    { n: 60, life: [4, 8], box: [4, 0.4, 4], vel: [0, 0.5, 0], jit: 0.12, turb: 0.5, tf: 0.8, size: [0.07, 0.03], var: 0.6, op: 0.85, fin: 0.2, fout: 0.45, add: 1, tex: 0, flick: 0.35, cols: [[0.72, 0.48, 1], [0.55, 0.36, 1], [0.9, 0.8, 1]] },
  smoke:    { n: 12, life: [1.8, 3.2], box: [0.05, 0.03, 0.05], vel: [0, 0.8, 0], jit: 0.08, turb: 0.22, tf: 1.4, size: [0.1, 0.62], var: 0.3, op: 0.2, fin: 0.2, fout: 0.7, add: 0, tex: 1, spin: 0.7, cols: [[0.5, 0.5, 0.55]] },
  enigma:   { n: 70, life: [0.7, 1.6], ring: [0.62, 0.62], round: true, box: [0.1, 0.45, 0.1], vel: [0, 0.75, 0], jit: 0.35, out: 0.45, turb: 0.3, tf: 3.2, size: [0.17, 0.03], var: 0.6, op: 1, fin: 0.08, fout: 0.5, add: 1, tex: 0, flick: 0.4, cols: [[0.62, 0.36, 1], [0.8, 0.55, 1], [0.42, 0.22, 1], [1, 0.9, 1]] },      // the mark burning
  hush:     { n: 34, life: [0.9, 1.9], ring: [0.5, 0.5], round: true, box: [0.2, 0.3, 0.2], vel: [0, 0.6, 0], jit: 0.25, out: 0.35, turb: 0.5, tf: 2, size: [0.35, 1.3], var: 0.4, op: 0.62, fin: 0.2, fout: 0.6, add: 0, tex: 1, spin: 0.9, cols: [[0.16, 0.06, 0.3], [0.1, 0.03, 0.2], [0.24, 0.1, 0.44]] },                      // dark smoke curling off it
  memory:   { n: 150, life: [1.1, 2.3], box: [0.5, 0.45, 0.5], vel: [0, 1.5, 0], jit: 0.9, drag: 1.2, turb: 0.35, tf: 2.4, size: [0.2, 0.08], var: 0.7, op: 1, fin: 0.1, fout: 0.18, add: 1, tex: 0, flick: 0.25, cols: [[1, 0.84, 0.42], [1, 0.95, 0.76], [1, 0.72, 0.36]], cols2: [[0.66, 0.38, 1]] },   // memories leaving someone's head: gold sparks rising, then pulled into the mark (to: a point / actor) and turning violet
  // Part 3: the followers of the Enigmata have no legs: they float on clouds of violet mist (spec.mist in the cast)
  wraith:   { n: 46, stick: true, life: [1.8, 3.6], ring: [0.2, 1.2], round: true, box: [0.35, 0.24, 0.35], vel: [0, -0.05, 0], jit: 0.16, out: 0.4, turb: 0.45, tf: 1.1, size: [1.1, 3.0], var: 0.35, op: 0.9, fin: 0.22, fout: 0.5, add: 0.1, tex: 1, spin: 0.35, cols: [[0.46, 0.26, 0.86], [0.33, 0.16, 0.70], [0.64, 0.46, 1.0], [0.40, 0.23, 0.80]] },
  // user, Part 3: "also add some particle system". when: 'red' | 'night' | 'day' = only while that light is on
  ash:      { n: 170, life: [6, 11], box: [18, 8, 14], vel: [0.5, -0.85, 0.15], jit: 0.35, turb: 1.0, tf: 1.1, size: [0.13, 0.13], var: 0.6, op: 0.92, fin: 0.1, fout: 0.15, add: 0, tex: 4, tumble: 2.6, cols: [[0.13, 0.1, 0.1], [0.24, 0.2, 0.2], [0.07, 0.055, 0.06], [0.42, 0.34, 0.33], [0.62, 0.52, 0.5]] },
  cinders:  { n: 80, life: [4, 8], box: [18, 7, 14], vel: [0.65, -0.75, 0.2], jit: 0.45, turb: 0.9, tf: 1.4, size: [0.11, 0.035], var: 0.65, op: 1, fin: 0.1, fout: 0.4, add: 1, tex: 0, flick: 0.6, cols: [[1, 0.4, 0.08], [1, 0.6, 0.18], [1, 0.25, 0.05]] },
  flame:    { n: 90, life: [0.2, 0.5], box: [0.015, 0.01, 0.015], vel: [0, 0.95, 0], jit: 0.16, turb: 0.07, tf: 6, size: [0.17, 0.02], var: 0.5, flat: 2.0, op: 0.8, fin: 0.12, fout: 0.7, add: 1, tex: 0, flick: 0.45, cols: [[1, 0.6, 0.18], [1, 0.44, 0.09], [1, 0.74, 0.3]], cols2: [[1, 0.2, 0.03]] },   // small tongues of fire: at: {burn: prop}
  spores:   { n: 70, life: [6, 11], box: [12, 4, 10], vel: [0.05, 0.1, 0], jit: 0.1, turb: 0.6, tf: 0.5, size: [0.07, 0.05], var: 0.6, op: 0.8, fin: 0.25, fout: 0.3, add: 1, tex: 0, flick: 0.3, cols: [[0.6, 0.86, 0.92], [0.5, 0.7, 1], [0.8, 0.92, 0.72]] },
  wisp:     { n: 4, life: [60, 60], orbit: 1.6, box: [0.4, 0.7, 0.4], vel: [0, 0, 0], jit: 0, size: [0.62, 0.62], var: 0.35, op: 0.6, fin: 0, fout: 0, add: 1, tex: 0, flick: 0.35, cols: [[0.36, 0.7, 1], [0.5, 0.95, 0.82]] },
  papers:   { n: 22, life: [2.6, 4.4], box: [2.4, 1.2, 6], vel: [0.2, 0.55, -3.4], jit: 1.1, turb: 1.3, tf: 1.7, size: [0.42, 0.42], var: 0.25, op: 1, fin: 0.04, fout: 0.08, add: 0, tex: 3, tumble: 4.2, cols: [[0.95, 0.9, 0.78], [0.88, 0.82, 0.68], [0.98, 0.95, 0.88]] },
  splinters:{ n: 90, burst: true, life: [0.7, 1.7], box: [1.6, 2.6, 0.3], vel: [0, 3.0, 9.0], jit: 5.5, g: -16, drag: 0.7, size: [0.13, 0.1], var: 0.6, stretch: 0.03, op: 1, fin: 0.01, fout: 0.2, add: 0, tex: 5, cols: [[0.45, 0.28, 0.16], [0.62, 0.42, 0.26], [0.3, 0.18, 0.1]] },
  glassfog: { n: 26, burst: true, life: [6, 7], box: [0.42, 0.3, 0.005], vel: [0, 0, 0], jit: 0, size: [0.25, 0.8], var: 0.4, grow: 0.5, op: 0.1, fin: 0.05, fout: 0.4, add: 0.1, tex: 1, cols: [[0.9, 0.94, 1]] },
};

function atlas() {   // 4 x 2 tiles of 128 px: soft dot, smoke, star, square, leaf, streak, ring, smoke 2
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  const at = (k, f) => { g.save(); g.translate((k % 4) * 128 + 64, Math.floor(k / 4) * 128 + 64); g.beginPath(); g.rect(-63, -63, 126, 126); g.clip(); f(); g.restore(); };
  const blob = (x, y, r, a, p = 0.5) => { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(255,255,255,${a})`); q.addColorStop(p, `rgba(255,255,255,${a * 0.42})`); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); };
  at(0, () => { blob(0, 0, 60, 0.55, 0.35); blob(0, 0, 22, 1, 0.6); });
  for (const [tile, sd] of [[1, 3], [7, 9]]) at(tile, () => { blob(0, 0, 58, 0.5, 0.55); for (let i = 0; i < 34; i++) { const a = H(i, sd) * TAU, r = H(i, sd + 1) ** 0.7 * 34, s = 9 + H(i, sd + 2) * 17; blob(Math.cos(a) * r, Math.sin(a) * r, s, 0.1 + H(i, sd + 3) * 0.2, 0.5); } });
  at(2, () => { blob(0, 0, 16, 1, 0.5); blob(0, 0, 40, 0.25); for (const [w, h] of [[58, 2.6], [2.6, 58]]) { g.fillStyle = 'rgba(255,255,255,0.95)'; g.beginPath(); g.moveTo(-w, 0); g.quadraticCurveTo(0, 0, 0, -h); g.quadraticCurveTo(0, 0, w, 0); g.quadraticCurveTo(0, 0, 0, h); g.quadraticCurveTo(0, 0, -w, 0); g.fill(); } });
  at(3, () => { g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-50, -50, 100, 100, 8); g.fill(); });
  at(4, () => { g.fillStyle = '#fff'; g.beginPath(); g.moveTo(-54, 0); g.bezierCurveTo(-24, -38, 26, -34, 54, 0); g.bezierCurveTo(26, 34, -24, 38, -54, 0); g.fill(); g.strokeStyle = 'rgba(120,120,120,0.7)'; g.lineWidth = 4; g.beginPath(); g.moveTo(-50, 0); g.lineTo(50, 0); g.stroke(); });
  at(5, () => { g.save(); g.scale(1, 0.34); blob(0, 0, 58, 0.9, 0.55); blob(8, 0, 34, 1, 0.6); g.restore(); });
  at(6, () => { g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 7; g.beginPath(); g.arc(0, 0, 48, 0, TAU); g.stroke(); });
  const t = new THREE.CanvasTexture(c); t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.flipY = false;
  return t;
}

export function createParticles(scene, story, api, standing = []) {
  const keys = story.actions.filter((a) => a.a === 'fx' && a.kind === 'ps').concat(standing.map((e, i) => ({ far: 70, seed: i * 5.17 + 400, ...e, t: -1e3, d: 1e9 }))).map((e, k) => ({ ...TYPES[e.type], ...e, seed: e.seed ?? k * 7.31 + 1 }));
  if (!keys.length) return { update() {}, emissiveOnly() {} };
  const MAX = 8000, q = new THREE.PlaneGeometry(1, 1), geo = new THREE.InstancedBufferGeometry();
  geo.index = q.index; geo.setAttribute('position', q.attributes.position);
  const mk = (n) => { const b = new THREE.InstancedBufferAttribute(new Float32Array(MAX * n), n); b.setUsage(THREE.DynamicDrawUsage); return b; };
  const A = { iPos: mk(3), iSize: mk(3), iCol: mk(4), iMisc: mk(2), iDir: mk(3) };
  for (const k in A) geo.setAttribute(k, A[k]);
  const mat = new THREE.ShaderMaterial({
    uniforms: { map: { value: atlas() }, uE: { value: 0 } }, transparent: true, depthWrite: false, depthTest: true,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation,
    vertexShader: `attribute vec3 iPos; attribute vec3 iSize; attribute vec4 iCol; attribute vec2 iMisc; attribute vec3 iDir;
      varying vec2 vUv; varying vec4 vCol; varying float vAdd; varying float vY; varying float vSoft;
      void main(){
        vSoft = (iMisc.x == 1.0 || iMisc.x == 7.0) && iSize.x > 1.2 ? 1.0 : 0.0;
        vec4 mv = viewMatrix * vec4(iPos, 1.0); float a = iSize.z;
        if (dot(iDir, iDir) > 0.0) { vec3 d = (viewMatrix * vec4(iDir, 0.0)).xyz; a = atan(d.y, d.x); }
        vec2 c = position.xy * iSize.xy, o2 = vec2(c.x * cos(a) - c.y * sin(a), c.x * sin(a) + c.y * cos(a)); mv.xy += o2;
        vY = iPos.y + viewMatrix[1][0] * o2.x + viewMatrix[1][1] * o2.y;
        gl_Position = projectionMatrix * mv;
        float k = iMisc.x; vec2 uv0 = position.xy + 0.5; uv0 = uv0 * 0.97 + 0.015; vUv = (vec2(mod(k, 4.0), floor(k / 4.0)) + uv0) / vec2(4.0, 2.0);
        vCol = iCol; vCol.a *= smoothstep(0.35, 1.5, -mv.z); vAdd = iMisc.y;
      }`,
    fragmentShader: `uniform sampler2D map; uniform float uE; varying vec2 vUv; varying vec4 vCol; varying float vAdd; varying float vY; varying float vSoft;
      void main(){ vec4 s = texture2D(map, vUv); float a = s.a * vCol.a * mix(1.0, smoothstep(0.22, 1.5, vY), vSoft); a *= mix(1.0, vAdd, uE); if (a < 0.004) discard; gl_FragColor = vec4(vCol.rgb * s.rgb * a, a * (1.0 - vAdd)); }`,
  });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 6; mesh.castShadow = false; mesh.layers.enable(2); scene.add(mesh);
  const P = new Float32Array(MAX * 15), order = [], v = new THREE.Vector3(), o = new THREE.Vector3(), f = new THREE.Vector3();

  // stick: mist that belongs to a character is there at once when they are put somewhere new (a cut), and trails behind them when they move
  const placed = {}; for (const a of story.actions) if (a.a === 'place' && a.actor) (placed[a.actor] ||= []).push(a.t); for (const k in placed) placed[k].sort((a, b) => a - b);
  const lastPlace = (id, t) => { let v = -1e9; for (const q of placed[id] || []) if (q <= t) v = q; else break; return v; };
  // where the emitter is at time tb (a walker's breath stays where it was breathed out)
  function origin(e, tb, R) {
    const at = e.at; f.set(0, 0, -1);
    if (at.burn) { const q2 = api.burnWorld(at.burn, tb, [R(31), R(32), R(33)]); if (q2) o.copy(q2); return !!q2; }
    if (Array.isArray(at)) { o.set(...at); if (e.face !== undefined) f.set(-Math.sin(e.face * Math.PI / 180), 0, -Math.cos(e.face * Math.PI / 180)); return; }
    if (at.prop) { o.copy(api.propWorld(at.prop, at.local)); return; }
    if (at.head) { const h = api.head(at.head); o.set(0, -0.2, -0.68).applyMatrix4(h); f.set(0, 0, -1).transformDirection(h); return; }
    const st = api.actorState(at.actor, tb), s = api.scale(at.actor), y = st.yaw * Math.PI / 180; f.set(-Math.sin(y), 0, -Math.cos(y));
    o.set(st.x + f.x * (at.f || 0) * s + Math.cos(y) * (at.r || 0) * s, 0.2 + st.h + (at.y ?? 3) * s, st.z + f.z * (at.f || 0) * s - Math.sin(y) * (at.r || 0) * s);
  }

  function update(t, camera) {
    let m = 0;
    for (const e of keys) {
      const lt = t - e.t; if (lt < 0 || lt >= e.d) continue;
      if (e.far && !e.field && Array.isArray(e.at) && camera.position.distanceTo(o.set(...e.at)) > e.far) continue;
      if (e.field) {   // field: [x, y, z] = an endless cloud round the camera (ash, snow, dust): every flake keeps its own place in the world, the box only follows the lens. area: [x0, z0, x1, z1] = only while the camera is in there
        const c = camera.position, [Lx, Ly, Lz] = e.field, a = e.area; if (a && (c.x < a[0] || c.z < a[1] || c.x > a[2] || c.z > a[3])) continue;
        const L = api.light(), on = !e.when ? 1 : e.when === 'red' ? cl(L.red || 0) : e.when === 'night' ? cl(L.night * 1.6 - 0.3) : 1 - cl(L.night + (L.red || 0)); if (on < 0.01) continue;
        const E = camera.matrixWorld.elements, cx = c.x - E[8] * Lx * 0.36, cy = c.y - E[9] * Ly * 0.36, cz = c.z - E[10] * Lz * 0.36, wrap = (v, mid, l) => v - l * Math.floor((v - mid) / l + 0.5);
        for (let i = 0; i < e.n && m < MAX; i++) {
          const id = i + e.seed * 131, r = (k) => H(id, k), x = wrap(r(3) * Lx + (e.vel[0] + (r(7) - 0.5) * 2 * e.jit) * t + wob(t * e.tf, r(10)) * e.turb, cx, Lx), z = wrap(r(5) * Lz + (e.vel[2] + (r(9) - 0.5) * 2 * e.jit) * t + wob(t * e.tf * 0.9, r(10) + r(11)) * e.turb, cz, Lz),
            y = wrap(r(4) * Ly + (e.vel[1] * (0.7 + 0.6 * r(8))) * t + wob(t * e.tf * 0.8, r(11)) * e.turb * 0.4, cy, Ly);
          if (y < (e.floor ?? 0.1)) continue;
          const edge = cl((1 - Math.max(Math.abs(x - cx) / Lx, Math.abs(y - cy) / Ly, Math.abs(z - cz) / Lz) * 2) * 6); let op = e.op * on * edge; if (op < 0.01) continue;
          if (e.flick) op *= 1 - e.flick * (0.5 + 0.5 * Math.sin(t * 23 + r(19) * 40)) * (0.6 + 0.4 * Math.sin(t * 41 + r(20) * 60));
          const S = e.size[0] * (1 + (r(18) - 0.5) * 2 * e.var) * (e.scale || 1), b = m * 15, col = e.cols[Math.floor(r(25) * e.cols.length)]; let h = S, rot = 0, br = 1;
          if (e.tumble) { const q2 = r(21) * TAU + t * e.tumble * (0.6 + 0.8 * r(22)); rot = r(23) * TAU + t * (r(24) - 0.5) * 3; h = S * (0.16 + 0.84 * Math.abs(Math.cos(q2))) * 0.8; br = 0.72 + 0.28 * Math.cos(q2); }
          P[b] = x; P[b + 1] = y; P[b + 2] = z; P[b + 3] = S; P[b + 4] = h; P[b + 5] = rot; P[b + 6] = col[0] * br; P[b + 7] = col[1] * br; P[b + 8] = col[2] * br; P[b + 9] = op; P[b + 10] = e.tex; P[b + 11] = e.add; P[b + 12] = P[b + 13] = P[b + 14] = 0; m++;
        }
        continue;
      }
      let tgt = null;
      const nC = e.every ? Math.ceil((e.life[1] + e.every) / e.every) : 1;
      for (let c = 0; c < nC; c++) for (let i = 0; i < e.n && m < MAX; i++) {
        const id = i + e.seed * 131, r = (k) => H(id, k + (e.cyc || 0)), L = mix(e.life[0], e.life[1], r(1));
        let age;
        if (e.burst) age = lt - r(2) * (e.spanB ?? 0.05);
        else if (e.every) { const cy = Math.floor((lt + (e.pre ?? 0.6)) / e.every) - c; age = lt + (e.pre ?? 0.6) - cy * e.every - r(2) * e.spanB; }   // breaths: one small cloud after another
        else age = ((t + r(2) * 97) % L);                                                                                                       // a steady stream, already running when the shot starts
        if (e.start && !e.burst && age > lt) continue;                                                                                          // start: nothing before the emitter's own time
        if (age < 0 || age > L) continue;
        const n0 = e.burst || e.every ? 0 : Math.floor((t + r(2) * 97) / L), R = (k) => H(id + n0 * 13.7, k);
        if (origin(e, e.now ? t : e.stick ? Math.max(t - age, lastPlace(e.at.actor, t)) : t - age, R) === false) continue; const u = age / L, ex = e.expand || 1;
        let px, py, pz;
        if (e.ring) { const a = R(3) * TAU, w = e.ring; px = Math.sign(Math.cos(a)) * Math.min(w[0], Math.abs(Math.cos(a)) * w[0] * 1.4); pz = Math.sign(Math.sin(a)) * Math.min(w[1], Math.abs(Math.sin(a)) * w[1] * 1.4); py = 0; if (e.round) { px = Math.cos(a) * w[0]; pz = Math.sin(a) * w[1]; } px += (R(4) - 0.5) * 2 * e.box[0]; pz += (R(5) - 0.5) * 2 * e.box[2]; }
        else { px = (R(3) - 0.5) * 2 * e.box[0] * ex; py = (R(4) - 0.5) * 2 * e.box[1]; pz = (R(5) - 0.5) * 2 * e.box[2]; if (e.shell) { if (R(6) < 0.5) px = Math.sign(px) * e.box[0]; else pz = Math.sign(pz) * e.box[2]; } }
        let vx = e.vel[0] + (R(7) - 0.5) * 2 * e.jit, vy = e.vel[1] + (R(8) - 0.5) * 2 * e.jit * (e.burst ? 0.7 : 1), vz = e.vel[2] + (R(9) - 0.5) * 2 * e.jit;
        if (e.side) { vx += -f.z * e.side; vz += f.x * e.side; }   // drifts off to one side, not straight into the camera
        if (e.fwd) { vx += f.x * e.fwd; vy += f.y * e.fwd; vz += f.z * e.fwd; }
        if (e.out) { const q2 = Math.hypot(px, pz) || 1; vx += px / q2 * e.out; vz += pz / q2 * e.out; }
        const D = e.drag || 0, k = D ? (1 - Math.exp(-D * age)) / D : age; let dy = vy * k + (e.g ? (D ? e.g * (age - k) / D : 0.5 * e.g * age * age) : 0);
        if (e.vmin !== undefined && e.g) { const tv = 0.55; if (age > tv) { const kt = D ? (1 - Math.exp(-D * tv)) / D : tv, y0 = vy * kt + (D ? e.g * (tv - kt) / D : 0.5 * e.g * tv * tv); dy = Math.min(dy, y0) * 0 + Math.max(dy, y0 + (e.vmin * (0.7 + R(12) * 0.6)) * (age - tv)); } }   // light things reach a gentle falling speed
        let x = o.x + px + vx * k, y = o.y + py + dy, z = o.z + pz + vz * k;
        if (e.turb) { const w = e.turb * Math.min(1, age * 1.5), s1 = R(10), s2 = R(11); x += wob(t * e.tf, s1) * w; y += wob(t * e.tf * 0.8, s2) * w * 0.4; z += wob(t * e.tf * 0.9, s1 + s2) * w; }
        if (e.to) { if (!tgt) { const at0 = e.at; e.at = e.to; const ox = o.x, oy = o.y, oz = o.z; origin(e, t); tgt = [o.x, o.y, o.z]; o.set(ox, oy, oz); e.at = at0; } const w = cl((u - 0.22) / 0.78) ** 1.8, sw = (1 - w) * w * 1.6 * (R(27) - 0.5); x = mix(x, tgt[0], w); y = mix(y, tgt[1], w) + sw; z = mix(z, tgt[2], w) + sw; }   // drawn in along a loose arc
        if (e.orbit) { const w = 1.6 + r(13) * 2.4, a = t * w * (r(14) < 0.5 ? -1 : 1) + r(15) * TAU, rr = e.orbit * (0.55 + 0.5 * wob(t * 1.9, r(16))); x = o.x + Math.cos(a) * rr; z = o.z + Math.sin(a) * rr; y = o.y + py + wob(t * 3.1, r(17)) * 0.3; }
        if (e.floor !== undefined && y < e.floor) { if (e.life[1] < 1) continue; y = e.floor; }
        const gu = e.grow ? 1 - Math.exp(-age / e.grow) : u, S = mix(e.size[0], e.size[1], gu) * (1 + (R(18) - 0.5) * 2 * e.var) * (e.scale || 1);
        let op = e.op * (e.fin ? cl(u / e.fin) : 1) * (e.fout ? cl((1 - u) / e.fout) : 1);
        if (e.fade) op *= cl(lt / e.fade) * cl((e.d - lt) / e.fade);
        if (e.when) { const L = api.light(); op *= e.when === 'red' ? cl((L.red || 0) * (e.dark ? L.night * 2 : 1)) : e.when === 'night' ? cl(L.night * 1.6 - 0.3) : 1 - cl(L.night + (L.red || 0)); }
        if (e.flick) op *= 1 - e.flick * (0.5 + 0.5 * Math.sin(t * 23 + R(19) * 40)) * (0.6 + 0.4 * Math.sin(t * 41 + R(20) * 60));
        if (op < 0.004 || S <= 0) continue;
        let w = S, h = S * (e.flat || 1), rot = e.spin ? R(21) * TAU + (R(22) - 0.5) * 2 * e.spin * age : 0, br = 1, dx = 0, dY = 0, dz = 0;
        if (e.tumble) { const a = R(21) * TAU + t * e.tumble * (0.6 + 0.8 * R(22)); rot = R(23) * TAU + age * (R(24) - 0.5) * 5; h = S * (0.16 + 0.84 * Math.abs(Math.cos(a))) * (e.tex === 3 ? 0.62 : 0.8); br = 0.72 + 0.28 * Math.cos(a); }   // a flat piece turning over: narrows, darkens
        if (e.snapRot) { rot = Math.floor(R(21) * 2) * 0.785; }
        if (e.stretch) { const ex2 = Math.exp(-D * age); dx = vx * ex2; dY = vy * ex2 + (e.g || 0) * k; dz = vz * ex2; const sp = Math.hypot(dx, dY, dz); w = S + sp * e.stretch; h = S * 1.6; }
        let col = e.cols[Math.floor(R(25) * e.cols.length)]; const b = m * 15;
        if (e.cols2) { const q2 = e.cols2[Math.floor(R(28) * e.cols2.length)], w = cl(u * 1.5 - 0.35); col = [mix(col[0], q2[0], w), mix(col[1], q2[1], w), mix(col[2], q2[2], w)]; }
        P[b] = x; P[b + 1] = y; P[b + 2] = z; P[b + 3] = w; P[b + 4] = h; P[b + 5] = rot; P[b + 6] = col[0] * br; P[b + 7] = col[1] * br; P[b + 8] = col[2] * br; P[b + 9] = op;
        P[b + 10] = e.tex === 1 && R(26) < 0.5 ? 7 : e.tex; P[b + 11] = e.add; P[b + 12] = dx; P[b + 13] = dY; P[b + 14] = dz; m++;
      }
    }
    geo.instanceCount = m; mesh.visible = m > 0; if (!m) return;
    camera.updateMatrixWorld(true); const E = camera.matrixWorldInverse.elements; order.length = 0;                       // far ones first
    for (let i = 0; i < m; i++) { const b = i * 15; order.push([E[2] * P[b] + E[6] * P[b + 1] + E[10] * P[b + 2], b]); }
    order.sort((a, b) => a[0] - b[0]);
    for (let i = 0; i < m; i++) {
      const b = order[i][1];
      A.iPos.array.set(P.subarray(b, b + 3), i * 3); A.iSize.array.set(P.subarray(b + 3, b + 6), i * 3); A.iCol.array.set(P.subarray(b + 6, b + 10), i * 4); A.iMisc.array.set(P.subarray(b + 10, b + 12), i * 2); A.iDir.array.set(P.subarray(b + 12, b + 15), i * 3);
    }
    for (const k in A) A[k].needsUpdate = true;
  }
  return { update, emissiveOnly: (on) => { mat.uniforms.uE.value = on ? 1 : 0; } };
}
