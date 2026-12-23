// Instanced foliage: map.foliage = [{kind: 'crown' | 'grass' | 'fallen', ...}] (kept apart from map.parts: the round 'core' parts
// under a crown stay as the fallback in Roblox Studio and as the dark inside here).
//   crown  {look: 'blossom' | 'leaf', lumps: [[x,y,z, rx,ry,rz], ...], n, size, colors: [[r,g,b], ...], seed}
//          n little cards of blossom / leaves lying on the surface of the lumps (never inside another lump), tips swaying a little
//   grass  {area: [x0,x1,z0,z1], holes: [[x0,x1,z0,z1], ...], density (tufts per square stud), h, y, color, seed}
//   fallen {at: [x,z], r, n, colors, y, seed}   petals lying on the ground under a tree
// Everything of one look within a 40-stud square is one InstancedMesh, so what is out of view costs nothing.
import * as THREE from 'three';

const CHUNK = 40;
const rand = (seed) => { let s = (seed * 2654435761) >>> 0 || 1; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };
const time = { value: 0 };
export const setFoliageTime = (t) => { time.value = t; };

function card(look) {   // a sprig: several blossoms or leaves on one card. rgb is filled in behind the cut-out so edges never go dark
  const S = 256, c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d'), R = rand(look === 'blossom' ? 11 : 23);
  const petal = (x, y, r, a, f) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = f; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-r * 0.62, -r * 0.3, -r * 0.6, -r * 1.02, -r * 0.12, -r); g.lineTo(0, -r * 0.86); g.lineTo(r * 0.12, -r); g.bezierCurveTo(r * 0.6, -r * 1.02, r * 0.62, -r * 0.3, 0, 0); g.fill(); g.restore(); };
  const leaf = (x, y, r, a, v) => {
    g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = `rgb(${v},${v},${v})`; g.beginPath(); g.moveTo(0, r); g.bezierCurveTo(-r * 0.75, r * 0.35, -r * 0.5, -r * 0.6, 0, -r); g.bezierCurveTo(r * 0.5, -r * 0.6, r * 0.75, r * 0.35, 0, r); g.fill();
    g.fillStyle = 'rgba(0,0,0,0.13)'; g.beginPath(); g.moveTo(0, r); g.bezierCurveTo(r * 0.75, r * 0.35, r * 0.5, -r * 0.6, 0, -r); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(0, r * 0.95); g.lineTo(0, -r * 0.8); g.stroke();
    g.restore();
  };
  const spots = [];
  const n = look === 'blossom' ? 13 : 24;
  for (let i = 0; i < n; i++) { const a = i * 2.399963, q = Math.sqrt((i + 0.4) / n) * S * 0.36; spots.push([S / 2 + Math.cos(a) * q + (R() - 0.5) * 12, S / 2 + Math.sin(a) * q + (R() - 0.5) * 12]); }
  spots.reverse();     // the middle ones on top
  spots.forEach(([x, y], i) => {
    if (look === 'blossom') {
      const r = 33 + R() * 11, a0 = R() * 6.28, sh = 232 + R() * 23;
      g.shadowColor = 'rgba(150,70,100,0.5)'; g.shadowBlur = 5;
      for (let k = 0; k < 5; k++) petal(x, y, r, a0 + k * 1.2566, `rgb(${sh},${sh - 5},${sh - 1})`);
      g.shadowBlur = 0;
      const gr = g.createRadialGradient(x, y, 0, x, y, r * 0.62); gr.addColorStop(0, 'rgba(226,60,120,0.8)'); gr.addColorStop(1, 'rgba(240,120,165,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * 0.62, 0, 7); g.fill();
      g.fillStyle = '#ffe28a'; for (let k = 0; k < 6; k++) { const b = a0 + k * 1.047; g.beginPath(); g.arc(x + Math.cos(b) * r * 0.22, y + Math.sin(b) * r * 0.22, 2.4, 0, 7); g.fill(); }
    } else leaf(x, y, 27 + R() * 12, Math.atan2(y - S / 2, x - S / 2) + Math.PI / 2 + (R() - 0.5) * 1.5, 165 + R() * 90 | 0);
  });
  const im = g.getImageData(0, 0, S, S), d = im.data, fill = look === 'blossom' ? [246, 226, 236] : [190, 190, 190];
  for (let i = 0; i < d.length; i += 4) { const a = d[i + 3] / 255; if (a < 0.5) for (let k = 0; k < 3; k++) d[i + k] = d[i + k] * a * 2 + fill[k] * (1 - a * 2); }
  const t = new THREE.DataTexture(new Uint8Array(d.buffer), S, S, THREE.RGBAFormat);
  t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true;
  return t;
}

// one normal per instance (soft round shading for the whole crown, not a glitter of little flat cards) + a gentle sway
function soften(mat, sway) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uT = time;
    sh.vertexShader = 'attribute vec3 aN;\nuniform float uT;\n' + sh.vertexShader
      .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal = normalMatrix * aN;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        float ph = dot(instanceMatrix[3].xyz, vec3(0.7, 0.31, 0.53));
        ${sway}`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection = 1.0; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
  };
  return mat;
}

function tuft() {   // seven tapered, bent blades fanning out of one root; darker at the root
  const pos = [], col = [], R = rand(5);
  for (let b = 0; b < 7; b++) {
    const a = b * 0.9 + R() * 0.5, ca = Math.cos(a), sa = Math.sin(a), h = 0.62 + R() * 0.38, lean = 0.12 + R() * 0.34, w = 0.05 + R() * 0.025, ox = ca * 0.1 * R(), oz = sa * 0.1 * R();
    const P = (s, u) => [ox + ca * lean * u * u - sa * w * s * (1 - u * 0.55), h * u * (1 - 0.12 * u), oz + sa * lean * u * u + ca * w * s * (1 - u * 0.55)];
    const A = P(-1, 0), B = P(1, 0), C = P(-1, 0.55), D = P(1, 0.55), T = P(0, 1);
    for (const [q, k] of [[A, 0.62], [B, 0.62], [D, 0.95], [A, 0.62], [D, 0.95], [C, 0.95], [C, 0.95], [D, 0.95], [T, 1.22]]) { pos.push(...q); col.push(k, k, k * 0.96); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
  return g;
}

export function buildFoliage(scene, list) {
  if (!list || !list.length) return;
  const bins = new Map();
  const put = (look, x, z, item) => { const k = `${look}|${Math.floor(x / CHUNK)}|${Math.floor(z / CHUNK)}`; if (!bins.has(k)) bins.set(k, []); bins.get(k).push(item); };
  const srgb = (c, k = 1) => new THREE.Color().setRGB(c[0] / 255 * k, c[1] / 255 * k, c[2] / 255 * k, THREE.SRGBColorSpace);
  const UP = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
  list.forEach((f, fi) => {
    const R = rand(f.seed || fi * 97 + 13);
    if (f.kind === 'crown') {
      const L = f.lumps, C = new THREE.Vector3(), w = L.map((l) => l[3] * l[5] + l[3] * l[4]), W = w.reduce((a, b) => a + b, 0);
      for (const l of L) C.add(new THREE.Vector3(l[0], l[1], l[2])); C.divideScalar(L.length);
      L.forEach((l, li) => {
        const n = Math.max(3, Math.round(f.n * w[li] / W * 1.5));
        for (let i = 0; i < n; i++) {
          const y = 1 - 2 * (i + 0.5) / n, a = i * 2.399963 + li, q = Math.sqrt(1 - y * y), d = new THREE.Vector3(Math.cos(a) * q, y, Math.sin(a) * q);
          const lift = 0.94 + R() * 0.16, p = new THREE.Vector3(l[0] + d.x * l[3] * lift, l[1] + d.y * l[4] * lift, l[2] + d.z * l[5] * lift);
          if (L.some((m, mi) => mi !== li && ((p.x - m[0]) / m[3]) ** 2 + ((p.y - m[1]) / m[4]) ** 2 + ((p.z - m[2]) / m[5]) ** 2 < 0.8)) continue;
          if (p.y < (f.floor ?? -1e9)) continue;
          const nrm = d.clone().multiplyScalar(0.45).add(p.clone().sub(C).normalize().multiplyScalar(0.75)).add(new THREE.Vector3(0, 0.18, 0)).normalize();
          const face = d.clone().add(new THREE.Vector3(R() - 0.5, R() - 0.5, R() - 0.5).multiplyScalar(1.15)).normalize();
          const s = f.size * (0.78 + R() * 0.5);
          const M = new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(Z, face).multiply(new THREE.Quaternion().setFromAxisAngle(Z, R() * 6.283)), new THREE.Vector3(s, s, s));
          // undersides and hollows a little darker: depth without any extra light
          put(f.look, p.x, p.z, { M, nrm, c: srgb(f.colors[Math.floor(R() * f.colors.length)], 0.86 + 0.14 * (d.y * 0.5 + 0.5) + (R() - 0.5) * 0.1) });
        }
      });
    } else if (f.kind === 'grass') {
      const [x0, x1, z0, z1] = f.area, n = Math.round((x1 - x0) * (z1 - z0) * f.density), step = Math.sqrt((x1 - x0) * (z1 - z0) / n);
      for (let x = x0 + step / 2; x < x1; x += step) for (let z = z0 + step / 2; z < z1; z += step) {
        const px = x + (R() - 0.5) * step * 1.1, pz = z + (R() - 0.5) * step * 1.1, r = R(), r2 = R(), r3 = R();
        if (f.holes.some((h) => px > h[0] && px < h[1] && pz > h[2] && pz < h[3])) continue;
        const patch = 0.5 + 0.5 * Math.sin(px * 0.31 + Math.sin(pz * 0.4) * 1.7) * Math.cos(pz * 0.37 + px * 0.05), h = f.h * (0.62 + 0.5 * r + 0.3 * patch);
        const M = new THREE.Matrix4().compose(new THREE.Vector3(px, f.y || 0, pz), new THREE.Quaternion().setFromAxisAngle(UP, r2 * 6.283), new THREE.Vector3(1.15, h, 1.15));
        put('grass', px, pz, { M, nrm: UP, c: srgb([f.color[0] * (0.92 + 0.2 * patch), f.color[1] * (0.95 + 0.08 * r3), f.color[2] * (0.9 + 0.2 * r3)]) });
      }
    } else if (f.kind === 'fallen') {
      for (let i = 0; i < f.n; i++) {
        const a = R() * 6.283, q = Math.sqrt(R()) * f.r, x = f.at[0] + Math.cos(a) * q, z = f.at[1] + Math.sin(a) * q;
        if ((f.holes || []).some((h) => x > h[0] && x < h[1] && z > h[2] && z < h[3])) continue;
        const s = 0.16 + R() * 0.12, M = new THREE.Matrix4().compose(new THREE.Vector3(x, (f.y || 0.05) + R() * 0.3, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2 + (R() - 0.5) * 0.9, 0, R() * 6.283, 'YXZ')), new THREE.Vector3(s, s, s));
        put('petal', x, z, { M, nrm: UP, c: srgb(f.colors[i % f.colors.length]) });
      }
    }
  });
  const sprig = new THREE.PlaneGeometry(1, 1, 2, 2);                       // a bowed card, cupped round the crown
  { const p = sprig.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, -0.55 * (p.getX(i) ** 2 + p.getY(i) ** 2)); }
  const shape = new THREE.Shape(); shape.moveTo(0, -0.5); shape.bezierCurveTo(-0.6, -0.1, -0.5, 0.5, -0.1, 0.5); shape.lineTo(0, 0.38); shape.lineTo(0.1, 0.5); shape.bezierCurveTo(0.5, 0.5, 0.6, -0.1, 0, -0.5);
  const geo = { grass: tuft(), petal: new THREE.ShapeGeometry(shape, 3), blossom: sprig, leaf: sprig };
  const mats = {};
  const matFor = (look) => (mats[look] ||= look === 'grass' ? soften(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide }), 'float bend = position.y * position.y; transformed.x += sin(uT * 1.7 + ph) * 0.07 * bend; transformed.z += cos(uT * 1.3 + ph * 1.4) * 0.05 * bend;')
    : look === 'petal' ? soften(new THREE.MeshStandardMaterial({ roughness: 0.8, side: THREE.DoubleSide }), '')
      : soften(new THREE.MeshStandardMaterial({ map: card(look), alphaTest: 0.42, roughness: 0.85, side: THREE.DoubleSide }), 'transformed.x += sin(uT * 1.5 + ph) * 0.035; transformed.y += cos(uT * 1.15 + ph * 1.7) * 0.03;'));
  let total = 0;
  for (const [key, items] of bins) {
    const look = key.split('|')[0], g = geo[look].clone(), nr = new Float32Array(items.length * 3);
    const im = new THREE.InstancedMesh(g, matFor(look), items.length);
    items.forEach((it, i) => { im.setMatrixAt(i, it.M); im.setColorAt(i, it.c); nr.set([it.nrm.x, it.nrm.y, it.nrm.z], i * 3); });
    g.setAttribute('aN', new THREE.InstancedBufferAttribute(nr, 3));
    im.computeBoundingSphere();
    im.castShadow = look === 'blossom' || look === 'leaf'; im.receiveShadow = true;
    im.userData.label = 'foliage:' + look;
    scene.add(im); total += items.length;
  }
  return total;
}
