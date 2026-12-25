// A picture that burns away (user, Series 117 Part 3: "I want the page of enigmata not be torn, but burned"). Any picture can do it (a page, a letter, a photo, a map):
//   part text: {image, burn: {dir: [x, y], seed}}   dir = which way the fire comes from, in picture coordinates (x right, y down): [0.74, 0.5] = from the bottom right corner
//   prop: {burn: 0..1}  ·  story action {a: 'burn', prop, t, d, to}   0 = whole, 1 = all gone
//   particles that rise exactly from the burning edge: {a: 'fx', kind: 'ps', type: 'flame' | 'embers' | 'smoke' | 'ash', at: {burn: prop}}
// The paper browns, chars, curls up and glows along a ragged line. The line is worked out here twice, in the shader and in JS, with the same integer noise, so the sparks sit on it.
import * as THREE from 'three';

const OCT = [[5, 0.4, 0], [11, 0.22, 3], [25, 0.11, 7], [60, 0.056, 11], [140, 0.028, 17]];
const GL = `
  uniform float uBT, uHeat, uBTime, uBSeed, uBAsp; uniform vec2 uBDir;
  float bHash(ivec2 i){ uint h = uint(i.x + int(uBSeed) * 1009) * 374761393u + uint(i.y) * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return float((h ^ (h >> 16)) & 0xffffu) / 65535.0; }
  float bNoise(vec2 p){ vec2 f = fract(p); ivec2 i = ivec2(floor(p)); f = f * f * (3.0 - 2.0 * f); return mix(mix(bHash(i), bHash(i + ivec2(1, 0)), f.x), mix(bHash(i + ivec2(0, 1)), bHash(i + ivec2(1, 1)), f.x), f.y); }
  float bFront(vec2 q){ vec2 a = vec2(q.x, q.y * uBAsp); return dot(q, uBDir)${OCT.map(([f, a, o]) => ` + ${a.toFixed(3)} * (bNoise(a * ${f.toFixed(1)} + ${o.toFixed(1)}) - 0.5)`).join('')}; }
  float bDepth(vec2 uvIn){ return uBT - bFront(vec2(uvIn.x, 1.0 - uvIn.y)); }`;

export const levelAt = (B, dir) => { const top = Math.abs(dir[0]) + Math.abs(dir[1]) + 0.34; return top - B * (top + 0.36); };   // progress 0..1 -> the level everything above which has burned

export function burnable(mat, spec, w, h) {
  const dir = spec.dir || [0.74, 0.5], U = { uBT: { value: 99 }, uHeat: { value: 0 }, uBTime: { value: 0 }, uBSeed: { value: spec.seed || 1 }, uBAsp: { value: h / w }, uBDir: { value: new THREE.Vector2(...dir) }, uCurl: { value: spec.curl ?? 0.07 * w } };
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vB; uniform float uCurl;' + GL)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n  vB = uv; { float c = 1.0 - smoothstep(0.0, 0.2, max(bDepth(uv), 0.0)); transformed.z += c * c * uCurl * (0.6 + 0.8 * bNoise(uv * 9.0)); }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vB;' + GL)
      .replace('#include <map_fragment>', `#include <map_fragment>
  float bd = bDepth(vB); if (bd < 0.0) discard;
  { float sc = 1.0 - smoothstep(0.0, 0.2, bd), ch = 1.0 - smoothstep(0.012, 0.085, bd);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.107, 0.030, 0.008), sc * 0.88); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.005, 0.003, 0.003), pow(ch, 0.7)); }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  { vec2 q = vec2(vB.x, vB.y * uBAsp); float sp = bNoise(q * 46.0 + vec2(uBTime * 2.6, -uBTime * 1.9)), rim = clamp(1.0 - abs(bd - 0.007) / 0.016, 0.0, 1.0) * (0.35 + 1.0 * sp);
    float crawl = smoothstep(0.66, 0.9, bNoise(q * 70.0 + uBTime * 1.3)) * (1.0 - smoothstep(0.0, 0.085, bd));
    totalEmissiveRadiance += (vec3(1.0, 0.17, 0.02) * rim * 5.0 + vec3(1.0, 0.56, 0.17) * rim * rim * rim * 7.0 + vec3(1.0, 0.2, 0.03) * crawl * 2.2 + vec3(0.55, 0.12, 0.02) * (1.0 - smoothstep(0.0, 0.13, bd)) * 0.1) * uHeat; }`);
  };
  mat.customProgramCacheKey = () => 'burn'; mat.needsUpdate = true;
  return { U, dir, seed: spec.seed || 1, w, h };
}

const hash = (x, y, sd) => { let h = (Math.imul(x + sd * 1009, 374761393) + Math.imul(y, 668265263)) >>> 0; h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0; return ((h ^ (h >>> 16)) & 0xffff) / 65535; };
const noise = (x, y, sd) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const a = hash(i, j, sd), b = hash(i + 1, j, sd), c = hash(i, j + 1, sd), d = hash(i + 1, j + 1, sd); return (a + (b - a) * f) * (1 - g) + (c + (d - c) * f) * g; };
const front = (b, x, y) => { const v = y * b.h / b.w; let s = x * b.dir[0] + y * b.dir[1]; for (const [f, a, o] of OCT) s += a * (noise(x * f + o, v * f + o, b.seed) - 0.5); return s; };

// a point on the burning line at progress B, in picture coordinates [x, y] (0..1, y down); r = three random numbers. null: the line does not cross the row it tried
export function burnPoint(b, B, r) {
  const T = levelAt(B, b.dir), N = 30;
  for (const y of r) {
    const off = Math.floor(r[0] * 97) % N; let p = null;
    for (let k = 0; k <= N; k++) {                                              // start somewhere along the row, so a row with several edges gives all of them
      const x = ((k + off) % (N + 1)) / N, x1 = x + 1 / N; if (x1 > 1) { p = null; continue; }
      const a = p ?? T - front(b, x, y), c = T - front(b, x1, y); p = c;
      if (a * c < 0) { let lo = x, hi = x1, fa = a; for (let q = 0; q < 6; q++) { const m = (lo + hi) / 2, fm = T - front(b, m, y); if (fa * fm <= 0) hi = m; else { lo = m; fa = fm; } } return [(lo + hi) / 2, y]; }
    }
  }
  return null;
}
