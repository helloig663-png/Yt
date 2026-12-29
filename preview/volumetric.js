// Volumetric light (user, Series 117 Part 3: "for light, volumetric light"): the air itself catches the light.
//   sun / moon   every ray of the picture is walked in small steps through the air; a step the sun's shadow map says is lit adds light. That gives real
//                beams through windows, doors, branches and round people, with dust drifting in them
//   lamps        a closed formula for the glow of a point light in thin mist, cut off by whatever stands in front of it
// Drawn at a fifth of the size, blurred, laid over the picture with 'screen'. On for maps with {volumetric: true} (tools/look_kit.py sets it) or story.look.volumetric.
// How much: every light preset has its own vol (engine.js); {a: 'vol', t, d, k} multiplies it in a shot (0 = none).
import * as THREE from 'three';

const MAXL = 8, STEPS = 34;

export function createVolumetric(renderer, scene, W, H) {
  const w = Math.round(W / 5), h = Math.round(H / 5);
  const depthRT = new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  depthRT.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); depthRT.texture.generateMipmaps = false;
  const depthMat = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide });
  const U = {
    tDepth: { value: depthRT.depthTexture }, tShadow: { value: null }, mShadow: { value: new THREE.Matrix4() }, mInv: { value: new THREE.Matrix4() }, cam: { value: new THREE.Vector3() },
    sunDir: { value: new THREE.Vector3() }, sunCol: { value: new THREE.Color() }, dens: { value: 0.3 }, time: { value: 0 }, maxD: { value: 95 }, floorY: { value: 0 }, lamps: { value: 1 }, nL: { value: 0 },
    lPos: { value: Array.from({ length: MAXL }, () => new THREE.Vector4()) }, lCol: { value: Array.from({ length: MAXL }, () => new THREE.Vector3()) },
  };
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, fog: false, toneMapped: false, uniforms: U,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `
      #include <packing>
      varying vec2 vUv; uniform sampler2D tDepth, tShadow; uniform mat4 mShadow, mInv; uniform vec3 cam, sunDir, sunCol; uniform float dens, time, maxD, floorY, lamps; uniform int nL;
      uniform vec4 lPos[${MAXL}]; uniform vec3 lCol[${MAXL}];
      float h1(vec3 p){ p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
      float n3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(mix(h1(i), h1(i + vec3(1,0,0)), f.x), mix(h1(i + vec3(0,1,0)), h1(i + vec3(1,1,0)), f.x), f.y), mix(mix(h1(i + vec3(0,0,1)), h1(i + vec3(1,0,1)), f.x), mix(h1(i + vec3(0,1,1)), h1(i + vec3(1,1,1)), f.x), f.y), f.z); }
      void main(){
        float z = texture2D(tDepth, vUv).x;
        vec4 q = mInv * vec4(vUv * 2.0 - 1.0, z * 2.0 - 1.0, 1.0); vec3 ray = q.xyz / q.w - cam; float L = length(ray); vec3 dir = ray / L; float D = min(L, maxD);
        float jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));              // a fixed pattern, blurred away afterwards
        float mu = dot(dir, sunDir), g = 0.66, ph = min((1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * mu, 1.5) * 0.36, 1.15) + 0.20, sum = 0.0, seen = 0.0, dt = D / float(${STEPS});
        for (int i = 0; i < ${STEPS}; i++) {
          float t = (float(i) + jit) * dt; vec3 p = cam + dir * t; vec4 s = mShadow * vec4(p, 1.0); s.xyz /= s.w;
          float lit = 1.0; vec2 e = min(s.xy, 1.0 - s.xy); float in_ = smoothstep(0.0, 0.06, min(e.x, e.y));
          if (in_ > 0.0 && s.z < 1.0) lit = mix(0.35, step(s.z - 0.0012, unpackRGBAToDepth(texture2D(tShadow, s.xy))), in_); else lit = 0.35;
          seen += lit;
          if (lit > 0.0) sum += lit * (0.4 + 1.1 * n3(p * 0.3 + vec3(time * 0.14, -time * 0.05, time * 0.08))) * (0.35 + 0.65 * exp(-max(p.y - floorY, 0.0) * 0.045)) * exp(-t * 0.02) * dt;
        }
        sum *= mix(0.3, 1.3, smoothstep(0.04, 0.42, seen / float(${STEPS})));                                     // clear edges: a ray that only grazes a beam gets little of it
        if (z > 0.99999) sum *= 0.2;                                                                        // the open sky stays clear
        vec3 c = sunCol * ph * sum * dens * 0.05;
        for (int k = 0; k < ${MAXL}; k++) { if (k >= nL) break;
          vec3 o = lPos[k].xyz - cam; float t0 = dot(o, dir), R = lPos[k].w, hh = max(dot(o, o) - t0 * t0, 0.0), hq = sqrt(hh + 0.22);
          float I = (atan((D - t0) / hq) + atan(t0 / hq)) / hq, f = max(1.0 - sqrt(hh) / R, 0.0);
          c += lCol[k] * I * f * f * lamps * 0.0085;
        }
        c = 1.0 - exp(-c); gl_FragColor = vec4(pow(c, vec3(0.72)), 1.0);
      }` }));
  quad.frustumCulled = false; const qs = new THREE.Scene(); qs.add(quad); const qc = new THREE.Camera();
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const cg = cv.getContext('2d');
  const v4 = new THREE.Vector4(), wp = new THREE.Vector3(); let marked = 0;
  function solids() {   // layer 3 = everything that stops a ray (not the thin grass, glass, mist or glow)
    scene.traverse((o) => { if (!o.isMesh || !o.material) return; const m = Array.isArray(o.material) ? o.material[0] : o.material; if (!m.transparent && !(m.alphaTest > 0) && m.depthWrite !== false && m.side !== THREE.BackSide && o.userData.label !== 'foliage:grass' && !m.isShaderMaterial) o.layers.enable(3); });
  }
  // og = the 2D picture. sun: DirectionalLight with its shadow map drawn, lights: the point lights that burn in this frame
  return function draw(og, camera, sun, lights, { k, t, lampK, floorY, maxD }) {
    if (!(k > 0) || !sun.shadow.map) return;
    if (marked++ % 90 === 0) solids();
    const am = scene.overrideMaterial, au = renderer.shadowMap.autoUpdate, vp = renderer.getViewport(v4).clone(), mask = camera.layers.mask, bg = scene.background; renderer.shadowMap.autoUpdate = false;
    camera.layers.set(3); scene.overrideMaterial = depthMat; renderer.setRenderTarget(depthRT); renderer.clear(true, true, false); renderer.render(scene, camera); renderer.setRenderTarget(null); scene.overrideMaterial = am; camera.layers.mask = mask; scene.background = bg;
    U.tShadow.value = sun.shadow.map.texture; U.mShadow.value.copy(sun.shadow.matrix); U.mInv.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse); U.cam.value.setFromMatrixPosition(camera.matrixWorld);
    U.sunDir.value.copy(sun.position).sub(sun.target.position).normalize(); U.sunCol.value.copy(sun.color).multiplyScalar(sun.intensity); U.dens.value = k; U.time.value = t; U.floorY.value = floorY || 0; U.lamps.value = lampK; U.maxD.value = maxD || 95;
    const lit = (l) => { for (let q = l; q; q = q.parent) if (!q.visible && !q.isLight) return false; return true; };      // a lamp in a hidden prop is off: it must not light the air either
    const L = lights.filter((l) => l.intensity > 0.05 && lit(l)).map((l) => { l.updateWorldMatrix(true, false); wp.setFromMatrixPosition(l.matrixWorld); return { l, p: wp.clone(), s: l.intensity / (6 + wp.distanceTo(U.cam.value)) }; }).sort((a, b) => b.s - a.s).slice(0, MAXL);
    U.nL.value = L.length; L.forEach(({ l, p }, i) => { U.lPos.value[i].set(p.x, p.y, p.z, l.distance || 40); U.lCol.value[i].set(l.color.r, l.color.g, l.color.b).multiplyScalar(l.intensity); });
    const ac = renderer.autoClear; renderer.autoClear = true; renderer.setViewport(0, 0, w, h); renderer.render(qs, qc); renderer.setViewport(vp); renderer.autoClear = ac; renderer.shadowMap.autoUpdate = au;
    cg.globalCompositeOperation = 'copy'; cg.filter = 'blur(1.6px)'; cg.drawImage(renderer.domElement, 0, H - h, w, h, 0, 0, w, h);
    og.save(); og.globalCompositeOperation = 'screen'; og.imageSmoothingEnabled = true; og.imageSmoothingQuality = 'high'; og.drawImage(cv, 0, 0, W, H); og.restore();
  };
}
