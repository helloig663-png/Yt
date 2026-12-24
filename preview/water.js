// Water shader: real reflections and refraction from three.js' physical material, with moving waves worked out per pixel at the world position.
//   'Water'      a pool seen from above: crossing wind ripples + rings running out from its middle (where the fountain falls), a pale band of foam where
//                the falling water lands and along the rim, dancing light (caustics) on the stone underneath. Part field water: {c: [x, z], ring, rim}
//   'WaterFall'  a falling sheet (Lathe / Block, y up): streaks running down, torn into drops lower down
import * as THREE from 'three';
const uT = { value: 0 };
export const setWaterTime = (t) => { uT.value = t; };

const NOISE = `
  uniform float uT; varying vec3 vWP; varying vec3 vLP;
  float wh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float wn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(wh(i), wh(i + vec2(1, 0)), f.x), mix(wh(i + vec2(0, 1)), wh(i + vec2(1, 1)), f.x), f.y); }
  float wf(vec2 p){ return 0.6 * wn(p) + 0.3 * wn(p * 2.1 + 7.3) + 0.1 * wn(p * 4.7 - 3.1); }`;
const hook = (m, u, frag) => {
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { uT }, u);
    sh.vertexShader = 'varying vec3 vWP; varying vec3 vLP;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vLP = position;');
    sh.fragmentShader = NOISE + '\n' + frag.head + '\n' + sh.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + (frag.color || ''))
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + (frag.normal || ''))
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + (frag.emissive || ''));
  };
  m.customProgramCacheKey = () => frag.key;
  return m;
};

export function waterMaterial(color, w = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color: new THREE.Color().setRGB(...color.map((v) => v / 255), THREE.SRGBColorSpace), roughness: 0.045, metalness: 0, transmission: 0.92, ior: 1.33, thickness: 0.8, envMapIntensity: 1.5,
    attenuationColor: new THREE.Color(0.1, 0.42, 0.55), attenuationDistance: 2.6 });
  return hook(m, { uC: { value: new THREE.Vector2(...(w.c || [0, 0])) }, uRing: { value: w.ring || 0 }, uRim: { value: w.rim || 0 } }, {
    key: 'water', head: `uniform vec2 uC; uniform float uRing; uniform float uRim;
      float wHeight(vec2 p){
        float h = 0.050 * sin(dot(p, vec2(1.9, 0.8)) + uT * 2.1) + 0.040 * sin(dot(p, vec2(-1.1, 2.3)) - uT * 2.6) + 0.030 * sin(dot(p, vec2(3.4, -2.2)) + uT * 3.3) + 0.022 * sin(dot(p, vec2(-4.6, -3.1)) + uT * 4.1);
        h += 0.09 * (wf(p * 1.5 + vec2(uT * 0.35, -uT * 0.28)) - 0.5);
        if (uRing > 0.0) { float r = length(p - uC), d = r - uRing; h += 0.075 * sin(r * 6.2 - uT * 9.0) * exp(-max(d, 0.0) * 0.55) * smoothstep(-0.8, 0.3, d); }      // rings running out from where the water lands
        return h; }
      float wFoam(vec2 p){
        float f = 0.0, r = length(p - uC), n = wf(p * 3.2 + vec2(uT * 0.7, uT * 0.5));
        if (uRing > 0.0) f += smoothstep(0.85, 0.0, abs(r - uRing) + (n - 0.5) * 0.7);
        if (uRim > 0.0) f += 0.55 * smoothstep(0.32, 0.0, uRim - r + (n - 0.5) * 0.3);
        return clamp(f, 0.0, 1.0); }`,
    color: `float wTop = smoothstep(0.5, 0.9, normalize(cross(dFdx(vWP), dFdy(vWP))).y * 1.0 + 0.0); wTop = 1.0;
      float foam = wFoam(vWP.xz); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.93, 0.97, 1.0), foam);`,
    normal: `{ vec2 p = vWP.xz; float e = 0.04, h0 = wHeight(p); vec3 nw = normalize(vec3(-(wHeight(p + vec2(e, 0.0)) - h0) / e, 1.0, -(wHeight(p + vec2(0.0, e)) - h0) / e)); normal = normalize((viewMatrix * vec4(nw, 0.0)).xyz); }`,
    emissive: `{ vec2 q = vWP.xz * 1.3; float a = wf(q + vec2(uT * 0.5, uT * 0.2)), b = wf(q * 1.1 + vec2(-uT * 0.35, uT * 0.45) + 11.0); float ca = pow(1.0 - abs(a - b) * 3.2, 9.0); totalEmissiveRadiance += vec3(0.5, 0.8, 0.85) * clamp(ca, 0.0, 1.0) * 0.16 * (1.0 - foam); }     // caustics: light gathered by the waves`,
  });
}

export function waterfallMaterial(color, w = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color: new THREE.Color().setRGB(...color.map((v) => v / 255), THREE.SRGBColorSpace), roughness: 0.12, metalness: 0, transparent: true, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 1.6 });
  return hook(m, { uC: { value: new THREE.Vector2(...(w.c || [0, 0])) }, uY: { value: new THREE.Vector2(...(w.y || [0, 5])) } }, {
    key: 'waterfall', head: 'uniform vec2 uC; uniform vec2 uY;',
    color: `vec2 wd = vWP.xz - uC; float wa = atan(wd.y, wd.x) * length(wd); float wv = clamp((uY.y - vWP.y) / (uY.y - uY.x), 0.0, 1.0);   // 0 at the lip, 1 where it lands
      float ws = uT * 6.5 - 2.2 * (1.0 - wv) * 0.0; float w1 = wf(vec2(wa * 3.4, vWP.y * 0.9 + ws)), w2 = wf(vec2(wa * 8.0 + 3.0, vWP.y * 2.4 + ws * 1.5));
      float streak = smoothstep(0.36, 0.74, 0.62 * w1 + 0.38 * w2); float torn = smoothstep(0.25, 0.62, w1 + (1.0 - wv) * 0.55);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.95, 0.98, 1.0), streak * 0.85);
      diffuseColor.a = (0.22 + 0.62 * streak) * mix(1.0, torn, wv);`,
    normal: `{ float n1 = wf(vec2(wa * 3.4 + 0.2, vWP.y * 0.9 + ws)) - w1; normal = normalize(normal + vec3(n1 * 2.2, (w2 - 0.5) * 0.5, 0.0)); }`,
  });
}
