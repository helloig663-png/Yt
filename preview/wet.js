// Wet map (map.wet) for the standing world, and soaked / melting people (spec.wet).
// The map is a real texture, tiled over the ground: R = where water collects, G = where it runs down a wall, B = fine grain at the edge of a puddle.
// A wet pixel is darker (water fills the pores), far smoother (roughness 0.05 in a puddle, 0.3 in slush), flatter (the relief drowns) and mirrors the sky more.
// How wet: map.wet.amount x the light's own 'wet' (the sun melts, the frost dries) + spots: map.wet.spots [[x, z, radius, strength, y]] (the hall floor by the door)
// + warm people (spec.warm = radius, or the action {a: 'warm', actor, r}): the snow melts round them and a wet trail stays behind them.
import * as THREE from 'three';
const N = 16, H = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
export const WET = { uWetMap: { value: null }, uWet: { value: 0 }, uSpot: { value: Array.from({ length: N }, () => new THREE.Vector4(0, 0, 0.001, 0)) }, uSpotY: { value: new Float32Array(N) }, uDry: { value: Array.from({ length: 4 }, () => new THREE.Vector4(0, 0, 0, 0)) } };   // uDry: rooms [x0, z0, x1, z1]: dry except for the spots

export function wetMap() {
  if (WET.uWetMap.value) return WET.uWetMap.value;
  const S = 512, a = new Uint8Array(S * S * 4), f = new Float32Array(S * S);
  const n = (x, y, q, r = q) => { const u = x / S * q, v = y / S * r, i = Math.floor(u), j = Math.floor(v), s = (k) => k * k * (3 - 2 * k), U = s(u - i), V = s(v - j), h = (p, o) => H(((i + p) % q) + q * 7, ((j + o) % r) + r * 3); return (h(0, 0) * (1 - U) + h(1, 0) * U) * (1 - V) + (h(0, 1) * (1 - U) + h(1, 1) * U) * V; };
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { f[y * S + x] = 0.52 * n(x, y, 5) + 0.27 * n(x, y, 11) + 0.14 * n(x, y, 27) + 0.07 * n(x, y, 61); }
  const srt = Float32Array.from(f).sort(), rank = (v) => { let lo = 0, hi = srt.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (srt[m] < v) lo = m + 1; else hi = m; } return lo / (srt.length - 1); };   // evened out: amount 0.3 = 30 % of the ground
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = (y * S + x) * 4; a[k] = rank(f[y * S + x]) * 255; a[k + 1] = (0.62 * n(x, y, 46, 3) + 0.38 * n(x, y, 97, 7)) * 255; a[k + 2] = n(x, y, 128) * 255; a[k + 3] = 255; }
  const t = new THREE.DataTexture(a, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return (WET.uWetMap.value = t);
}

// kind: 0 stone, wood, cloth ... ; 1 snow (turns to slush); 2 already smooth (ice, metal, gloss paint): only the shine changes.   own: {value} = this person's wetness, 0..1, in the space of each limb
export function wetten(m, kind = 0, own = null) {
  if (!m || !m.isMeshStandardMaterial || m.transparent || m.userData.wet) return m;
  m.userData.wet = true; wetMap(); const uKind = { value: kind }, uOwn = own || { value: -1 };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, WET, { uKind, uOwn });
    sh.vertexShader = 'varying vec3 vWP; varying vec3 vWN; uniform float uOwn;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      if (uOwn < 0.0) { vWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal); } else { vWP = transformed * length(modelMatrix[1].xyz); vWN = objectNormal; }`);
    sh.fragmentShader = `varying vec3 vWP; varying vec3 vWN; uniform sampler2D uWetMap; uniform float uWet, uKind, uOwn; uniform vec4 uSpot[${N}]; uniform float uSpotY[${N}]; uniform vec4 uDry[4]; float wW = 0.0, wP = 0.0, wM = 0.0;
      void wetness() {
        float up = smoothstep(0.35, 0.85, vWN.y); vec3 q = vWP;
        if (uOwn >= 0.0) { float g = texture2D(uWetMap, vec2(q.x + q.z, q.y * 0.35) * 0.31).r; wW = smoothstep(1.0 - uOwn * 1.3, 1.5 - uOwn * 1.1, g) * 0.85; return; }
        float W = uWet; for (int i = 0; i < 4; i++) { vec4 d = uDry[i]; if (q.x > d.x && q.z > d.y && q.x < d.z && q.z < d.w) W = -0.3; }
        vec3 a = texture2D(uWetMap, q.xz / 17.0).rgb; float fine = texture2D(uWetMap, q.xz / 5.3 + 0.37).r, n = clamp(a.r + (fine - 0.5) * 0.24, 0.0, 1.0), th = 1.0 - W;
        float flo = smoothstep(th - 0.1, th + 0.06, n), sp = 0.0, hot = 0.0;
        for (int i = 0; i < ${N}; i++) { vec4 s = uSpot[i]; if (s.w > 0.0 && abs(q.y - uSpotY[i]) < 2.6) { float d = distance(q.xz, s.xy) + (fine - 0.5) * s.z * 0.55; sp = max(sp, s.w * (1.0 - smoothstep(s.z * 0.55, s.z, d))); if (abs(q.y - uSpotY[i]) < 0.55) hot = max(hot, s.w * (1.0 - smoothstep(s.z * 0.5, s.z * 0.78, d))); } }
        wM = smoothstep(0.35, 0.9, hot) * up;
        float run = smoothstep(1.02 - W * 0.7, 1.18 - W * 0.7, texture2D(uWetMap, vec2((q.x + q.z) * 0.071, q.y * 0.018)).g + 0.22) * 0.75;
        wW = mix(run, max(flo * 0.94, sp), up); wP = smoothstep(0.55, 0.95, max(smoothstep(th - 0.02, th + 0.2, n), sp)) * up;
      }\n` + sh.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
      wetness(); if (uOwn >= 0.0) diffuseColor.rgb *= mix(1.0, 0.86, wW); else if (uKind < 0.5) diffuseColor.rgb *= mix(vec3(1.0), mix(vec3(0.44, 0.46, 0.5), vec3(0.24, 0.25, 0.28), wP), wW); else if (uKind < 1.5) { diffuseColor.rgb *= mix(vec3(1.0), vec3(0.46, 0.58, 0.7), wW * (0.45 + 0.55 * wP)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.085, 0.09, 0.105) * (0.7 + 0.6 * texture2D(uWetMap, vWP.xz * 0.9).b), wM); }   // wM: melted right through to the wet ground`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      roughnessFactor = mix(roughnessFactor, uKind > 0.5 && uKind < 1.5 ? mix(0.34, 0.1, wP) : min(roughnessFactor, mix(0.24, 0.05, wP)), wW);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      normal = normalize(mix(normal, nonPerturbedNormal, wW * mix(0.45, 0.93, wP)));`)
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
      #if defined(USE_ENVMAP)
        radiance *= 1.0 + wW * mix(1.2, 4.5, wP) * pow(1.0 - clamp(dot(geometryNormal, geometryViewDir), 0.0, 1.0), 2.0);   // a puddle mirrors at a low angle and lets you see the ground from above
      #endif`);
  };
  return m;
}

// every frame: the amount (light x map) and the spots, first the map's own, then warm people and their trails
export function updateWet(t, amount, spots, warm, dry) {
  (dry || []).forEach((d, i) => WET.uDry.value[i].set(...d));
  WET.uWet.value = amount; let k = 0; const put = (x, z, r, s, y) => { if (k < N && s > 0.01) { WET.uSpot.value[k].set(x, z, r, s); WET.uSpotY.value[k++] = y; } };
  for (const s of spots || []) put(s[0], s[1], s[2], s[3] ?? 1, s[4] ?? 0.2);
  for (const w of warm) { let p = null; for (const back of [0, 0.5, 1.1, 1.9, 3.0]) { const q = w.at(t - back); if (!q || (p && Math.hypot(q.x - p.x, q.z - p.z) > 9)) break; if (!p || Math.hypot(q.x - p.x, q.z - p.z) > 0.7) { put(q.x, q.z, w.r * (back ? 0.72 : 1), 1 - back * 0.2, q.h + 0.2); p = q; } } }
  if (globalThis.WETLOG) console.error('wet', amount, k, JSON.stringify(WET.uSpot.value.slice(0, k)));
  while (k < N) WET.uSpot.value[k++].w = 0;
}
