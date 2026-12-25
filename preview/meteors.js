// Burning meteors in the sky (user, Series 117 Part 3: "make meteor falling with fire from sky when destruction sovereign appear. They don't hit the ground, it's kinda falling
// star but only in sky"). Each one is a lump of glowing rock with a long tail of moving fire and a smoky end; it burns out well above the horizon. Far away (they move with the
// camera like the sky does), hidden by whatever stands in front. How many: light preset 'meteors' (red skies) times {a: 'meteors', t, d, k}. The same t always gives the same sky.
import * as THREE from 'three';

const N = 30, H = (i, s) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };

export function createMeteors(scene) {
  const g = new THREE.PlaneGeometry(1, 1, 1, 1); g.translate(-0.5, 0, 0);                      // x -1 (end of the tail) .. 0 (head)
  const pool = Array.from({ length: N }, () => {
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      uniforms: { T: { value: 0 }, sd: { value: 0 }, fade: { value: 0 }, asp: { value: 8 } },
      vertexShader: 'varying vec2 q; void main(){ q = vec2(position.x + 1.0, position.y * 2.0); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `varying vec2 q; uniform float T, sd, fade, asp;
        float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
        float fb(vec2 p){ return n(p) * 0.55 + n(p * 2.1 + 3.7) * 0.3 + n(p * 4.3 + 9.1) * 0.15; }
        void main(){
          float u = q.x, v = q.y, hd = 0.93;                                                     // the rock sits at u = hd
          float f = fb(vec2(u * asp * 0.9 + T * 9.0 + sd, v * 2.2 + sd * 3.0)), f2 = fb(vec2(u * asp * 2.2 + T * 15.0, v * 4.5 - sd));
          float w = u < hd ? 0.03 + 0.5 * pow(u / hd, 1.9) : 0.53 * sqrt(max(0.0, 1.0 - pow((u - hd) / (1.0 - hd), 2.0)));
          w *= 0.72 + 0.55 * f; float bend = (f - 0.5) * 0.55 * (1.0 - u);
          float body = smoothstep(w, w * 0.12, abs(v + bend)), along = pow(clamp(u / hd, 0.0, 1.0), 1.5), heat = body * along * (0.62 + 0.75 * f2);
          vec2 r = vec2((u - hd) * asp * 0.5, v); float rock = smoothstep(0.30, 0.22, length(r) + 0.1 * (f2 - 0.5)), crust = smoothstep(0.40, 0.56, fb(r * 7.0 + sd));
          vec3 c = mix(vec3(0.62, 0.025, 0.0), vec3(1.0, 0.26, 0.03), smoothstep(0.06, 0.36, heat)); c = mix(c, vec3(1.0, 0.72, 0.25), smoothstep(0.36, 0.66, heat)); c = mix(c, vec3(1.0, 0.97, 0.84), smoothstep(0.7, 1.0, heat));
          float a = clamp(heat * 1.9, 0.0, 1.0);
          float halo = exp(-dot(r, r) * 5.0) * 0.55; c = c * a + vec3(1.0, 0.36, 0.08) * halo * (1.0 - a); a = max(a, halo * 0.35);
          c = mix(c, mix(vec3(1.0, 0.55, 0.16), vec3(0.16, 0.05, 0.035), crust), rock * 0.9); a = max(a, rock);
          float smoke = smoothstep(w * 2.4, 0.0, abs(v + bend * 1.6)) * (1.0 - along) * u * 0.32 * f; c = mix(c, vec3(0.10, 0.03, 0.03) * smoke, smoke * (1.0 - a)); a = max(a, smoke);
          gl_FragColor = vec4(c, a) * fade;
        }` }));
    m.frustumCulled = false; m.visible = false; m.renderOrder = -1; m.layers.enable(2); m.userData.label = 'meteor'; scene.add(m); return m;
  });
  const X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), P = new THREE.Vector3(), Q = new THREE.Vector3(), M = new THREE.Matrix4(), UP = new THREE.Vector3(0, 1, 0);
  const at = (az, el, out) => out.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
  // level 0..1.5, eye = the middle of the storm: most of them fall round it
  return function update(t, camera, level, eye) {
    for (const m of pool) m.visible = false;
    if (!(level > 0.01)) return;
    const rate = 5.2 * level, az0 = Math.atan2(eye[0], eye[2]); let used = 0;
    for (let i = Math.floor((t - 4) * rate); i <= Math.ceil(t * rate) && used < N; i++) {
      const life = 1.5 + 1.7 * H(i, 1), u = (t - (i + H(i, 2)) / rate) / life; if (u <= 0 || u >= 1) continue;
      const big = H(i, 3) > 0.86, near = H(i, 4) < 0.76, side = H(i, 5) < 0.72 ? 1 : -1;                    // most fall the same way, like a shower
      const azS = az0 + (near ? (H(i, 6) - 0.5) * 1.7 : (H(i, 6) - 0.5) * 6.28), elS = 0.72 + 0.62 * H(i, 7), daz = side * (0.2 + 0.26 * H(i, 8)), elE = Math.max(0.33, elS - 0.38 - 0.4 * H(i, 9));   // never lower than 19 degrees above the horizon
      const D = big ? 300 : 520 + 200 * H(i, 10), pos = (k, out) => at(azS + daz * k, elS + (elE - elS) * k, out).multiplyScalar(D).add(camera.position);
      pos(u, P); pos(u - 0.02, Q); X.copy(P).sub(Q).normalize(); Z.copy(camera.position).sub(P).normalize(); Y.crossVectors(Z, X).normalize(); Z.crossVectors(X, Y);
      const m = pool[used++], len = (big ? 175 : 125 + 120 * H(i, 11)) * Math.min(1, u * 4 + 0.15), wd = (big ? 30 : 13 + 12 * H(i, 12)) * (D / 520 + (big ? 0.4 : 0));
      M.makeBasis(X, Y, Z); m.quaternion.setFromRotationMatrix(M); m.position.copy(P); m.scale.set(len, wd, 1); m.visible = true;
      const U = m.material.uniforms; U.T.value = t; U.sd.value = H(i, 13) * 40; U.asp.value = len / wd; U.fade.value = Math.min(1, u * 6) * Math.min(1, (1 - u) * 3.2) * Math.min(1, level * 1.4);
    }
  };
}
