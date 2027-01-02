// Preview renderer for "In This World" Roblox-style shorts.
// Reads the SAME data the Roblox Studio scripts read (shared/maps/*.json, shared/hair.json,
// stories/<id>/story.json) and draws it with R6 rigs wearing classic 2D clothing templates,
// so the timing, shots, blocking and captions match what the Studio Director plays back.
import * as THREE from 'three';
import { createParticles } from './particles.js';
import { burnable, burnPoint, levelAt } from './burn.js';
import { waterMaterial, waterfallMaterial, setWaterTime } from './water.js';
import { DecalGeometry } from 'three/addons/geometries/DecalGeometry.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { createVolumetric } from './volumetric.js';
import { createMeteors } from './meteors.js';
import { addLand, clearLand, groundTexture, terrainGeometry } from './trees.js';
import { mergeGeometries, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { wetten, updateWet } from './wet.js';
import { drawShirt, drawPants, fabricSwatch, REG, TW, TH } from './clothing.js';
import { drawFace, FACE_STYLES } from './faces.js';
import { buildFoliage, setFoliageTime, foliageLOD } from './foliage.js';
import { buildBlooms, bloomPart, bloomLOD, setBloomTime } from './bloom.js';
export { drawFace };

let W = 1080, H = 1920;   // story.frame = [w, h] overrides (e.g. a 2560x1440 channel banner)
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
  snap: (u) => 1 - Math.pow(1 - u, 6),                       // snap zoom: almost all of the move in the first beat, then a slow settle
  whip: (u) => u * u * u * (u * (u * 6 - 15) + 10),          // quintic: lazy start, fast middle, soft landing
  drift: (u) => 0.5 - 0.5 * Math.cos(u * Math.PI),           // gentle sine
};
const smooth = (u) => u * u * (3 - 2 * u);
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

// ---------------------------------------------------------------- material textures
// One texture per (material, colour). Each covers 8 x 8 studs (UVs are in studs / 8).
const texCache = new Map();
let ROUGH = false;  // map.rough: roughness maps on snow, ice, gloss paint, clothes, skin and hair too (stories up to 16 keep their look)
let PBR = false;   // set from map.pbr before anything is built
function canvasTex(size, draw) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = PBR ? 2 : 8;
  if (PBR) t.onUpdate = () => { const q = t.image; if (q && q.width > 1) q.width = q.height = 1; };      // on the graphics card now: give the canvas back (4 renderers share the memory)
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
  if (mat === 'WetSnow') return materialTexture('Snow', color);   // melting snow: the same grain, but wet and glossy (see makeMaterial)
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
  } else if (mat === 'Cobblestone') {   // castle masonry: cut stones in courses, bevelled, weathered (user: "make it better")
    t = canvasTex(512, (g, S) => masonry(g, S, rng(color[0] * 7 + color[1] * 13 + color[2] * 17 + 11), color, false));
  } else if (mat === 'LeadGlass') {     // castle windows: diamond panes in lead, sky reflected brighter at the top, glints and ripples
    t = canvasTex(256, (g, S) => {
      const gr = g.createLinearGradient(0, 0, S * 0.3, S);
      gr.addColorStop(0, css(color.map((v) => Math.min(255, v * 1.45)))); gr.addColorStop(0.45, base); gr.addColorStop(1, css(color.map((v) => v * 0.55)));
      g.fillStyle = gr; g.fillRect(0, 0, S, S);
      for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(255,255,255,${0.03 + R() * 0.06})`; g.beginPath(); g.ellipse(R() * S, R() * S, 6 + R() * 18, 2 + R() * 4, -0.6, 0, 7); g.fill(); }   // ripples in old glass
      const n = 4, d = S / n;
      for (let i = -1; i <= n; i++) for (let j = -1; j <= n; j++) {   // each diamond pane a slightly different tone
        g.fillStyle = `rgba(${R() < 0.5 ? '255,255,255' : '0,0,30'},${0.04 + R() * 0.08})`;
        g.beginPath(); g.moveTo(i * d + d / 2, j * d); g.lineTo(i * d + d, j * d + d / 2); g.lineTo(i * d + d / 2, j * d + d); g.lineTo(i * d, j * d + d / 2); g.fill();
      }
      g.strokeStyle = 'rgba(40,40,46,0.95)'; g.lineWidth = 5;                // the lead came
      for (let k = -n; k <= 2 * n; k++) { g.beginPath(); g.moveTo(k * d, 0); g.lineTo(k * d + S, S); g.stroke(); g.beginPath(); g.moveTo(k * d, S); g.lineTo(k * d + S, 0); g.stroke(); }
      g.strokeStyle = 'rgba(160,160,170,0.35)'; g.lineWidth = 1.2;
      for (let k = -n; k <= 2 * n; k++) { g.beginPath(); g.moveTo(k * d - 1.5, 0); g.lineTo(k * d + S - 1.5, S); g.stroke(); }
      for (let k = 0; k < 6; k++) { const x = R() * S, y = R() * S * 0.6; const sg = g.createRadialGradient(x, y, 0, x, y, 10); sg.addColorStop(0, 'rgba(255,255,255,0.7)'); sg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = sg; g.fillRect(x - 10, y - 10, 20, 20); }   // glints
    });
  } else if (mat === 'Slate' && PBR) {   // dark split stone: cloudy, flecked, a few pale veins
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S); blotches(g, S, 90, R, 0.2, 0.09, 80); speckle(g, S, 14000, R, 0.12, 2);
      for (let v = 0; v < 7; v++) { g.strokeStyle = `rgba(220,214,230,${0.05 + R() * 0.07})`; g.lineWidth = 1 + R() * 2; g.beginPath(); let x = R() * S, y = 0; g.moveTo(x, y); while (y < S) { x += (R() - 0.5) * 70; y += 14 + R() * 30; g.lineTo(x, y); } g.stroke(); }
    });
  } else if (mat === 'Leather' && PBR) {   // worn leather: rubbed lighter on the high spots, dark creases
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S); blotches(g, S, 60, R, 0.12, 0.1, 70); speckle(g, S, 9000, R, 0.08, 2);
      for (let v = 0; v < 26; v++) { g.strokeStyle = `rgba(20,10,6,${0.05 + R() * 0.1})`; g.lineWidth = 0.6 + R() * 0.7; g.beginPath(); let x = R() * S, y = R() * S; g.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (R() - 0.5) * 50; y += (R() - 0.5) * 30; g.lineTo(x, y); } g.stroke(); }
    });
  } else if (mat === 'Marble') {        // polished stone: pale base, soft grey veins
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      blotches(g, S, 30, R, 0.05, 0.03, 90);
      for (let v = 0; v < 9; v++) {
        g.strokeStyle = `rgba(120,120,136,${0.06 + R() * 0.08})`; g.lineWidth = 2 + R() * 4; g.beginPath();
        let x = R() * S, y = 0; g.moveTo(x, y);
        while (y < S) { x += (R() - 0.5) * 60; y += 20 + R() * 30; g.lineTo(x, y); }
        g.stroke();
      }
    });
  } else if (mat === 'Sand') {          // arena sand: fine grain, soft ripples
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      speckle(g, S, 26000, R, 0.12, 1.6); blotches(g, S, 50, R, 0.07, 0.05, 70);
      for (let k = 0; k < 14; k++) { g.strokeStyle = 'rgba(0,0,0,0.05)'; g.lineWidth = 3; g.beginPath(); const y = R() * S; g.moveTo(0, y); g.bezierCurveTo(S / 3, y + 12, S * 2 / 3, y - 12, S, y); g.stroke(); }
    });
  } else if (mat === 'Snow') {          // packed snow: cold-blue hollows, pressed hand marks, coarse grain, ice crystals
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      for (let i = 0; i < 110; i++) { const x = R() * S, y = R() * S, r = 10 + R() * 70; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(140,168,215,${0.08 + R() * 0.12})`); gr.addColorStop(1, 'rgba(140,168,215,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
      for (let i = 0; i < 26; i++) { const x = R() * S, y = R() * S, w = 18 + R() * 40; g.fillStyle = `rgba(120,150,200,${0.06 + R() * 0.06})`; g.beginPath(); g.ellipse(x, y, w, w * 0.45, R() * 3, 0, 7); g.fill(); g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 1.5; g.beginPath(); g.ellipse(x - 2, y - 2, w, w * 0.45, R() * 3, 3.6, 5.6); g.stroke(); }   // pats and hand marks
      for (let i = 0; i < 30000; i++) { const v = R(); g.fillStyle = v < 0.5 ? `rgba(110,135,180,${0.08 + R() * 0.1})` : `rgba(255,255,255,${0.2 + R() * 0.3})`; const sz = 1 + R() * 2.2; g.fillRect(R() * S, R() * S, sz, sz); }   // grain
      for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${R() < 0.3 ? '200,230,255' : '255,255,255'},1)`; const x = R() * S, y = R() * S; g.fillRect(x, y, 1.6, 1.6); }   // crystals
    });
  } else if (mat === 'Ice') {           // clear blue ice: streaks and frosted cracks
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      blotches(g, S, 40, R, 0.05, 0.12, 90);
      for (let k = 0; k < 30; k++) { g.strokeStyle = `rgba(255,255,255,${0.15 + R() * 0.25})`; g.lineWidth = 1 + R() * 1.5; g.beginPath(); let x = R() * S, y = R() * S; g.moveTo(x, y); for (let j = 0; j < 4; j++) { x += (R() - 0.5) * 80; y += (R() - 0.5) * 80; g.lineTo(x, y); } g.stroke(); }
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
  } else if (mat === 'Gold') {      // polished gold: fine brushed streaks, a few soft worn patches (the shine comes from goldEnv)
    t = canvasTex(256, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      blotches(g, S, 26, R, 0.07, 0.08, 40);
      for (let i = 0; i < 900; i++) { const y = R() * S, a = 0.03 + R() * 0.05; g.fillStyle = R() < 0.4 ? `rgba(255,240,190,${a})` : `rgba(90,50,0,${a * 1.4})`; g.fillRect(R() * S, y, 6 + R() * 30, 1); }
    });
  } else if (mat === 'Burlap' || mat === 'Fabric') {   // woven cloth: over-under threads (burlap coarse and hairy, fabric fine)
    t = canvasTex(1024, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      const step = mat === 'Burlap' ? 6 : 4;
      for (let y = 0; y < S; y += step) for (let x = 0; x < S; x += step) {
        const over = ((x + y) / step) % 2 === 0, k = 0.85 + R() * 0.3;
        g.fillStyle = css(color.map((v) => v * k * (over ? 1.06 : 0.86)));
        if (over) g.fillRect(x, y + 1, step, step - 2); else g.fillRect(x + 1, y, step - 2, step);
      }
      if (mat === 'Burlap') for (let i = 0; i < 1600; i++) { g.strokeStyle = `rgba(60,40,20,${0.12 + R() * 0.15})`; g.lineWidth = 0.8; const x = R() * S, y = R() * S; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - 0.5) * 14, y + (R() - 0.5) * 14); g.stroke(); }
      blotches(g, S, 16, R, 0.07, 0.04, 50);
    });
  } else if (mat === 'Wallpaper') {  // old-fashioned floral wallpaper: soft stripes with little rose sprigs between them
    t = canvasTex(512, (g, S) => {
      g.fillStyle = base; g.fillRect(0, 0, S, S);
      const dk = css(color.map((v) => v * 0.86)), fl = css(color.map((v, j) => Math.min(255, v * [1.0, 0.72, 0.74][j]))), lf = css(color.map((v, j) => v * [0.7, 0.86, 0.66][j]));
      for (let x = 0; x < S; x += 64) { g.fillStyle = dk; g.fillRect(x + 28, 0, 8, S); g.fillRect(x + 40, 0, 2, S); }
      for (let y = 0; y < S; y += 64) for (let x = 0; x < S; x += 64) {
        const cx = x + 8 + ((y / 64) % 2) * 0, cy = y + 32;
        g.fillStyle = lf; g.beginPath(); g.ellipse(cx - 6, cy + 6, 6, 3, 0.6, 0, 7); g.fill(); g.beginPath(); g.ellipse(cx + 6, cy + 6, 6, 3, -0.6, 0, 7); g.fill();
        g.fillStyle = fl; for (let k = 0; k < 5; k++) { const a = k * 1.2566; g.beginPath(); g.arc(cx + Math.cos(a) * 4, cy + Math.sin(a) * 4, 4, 0, 7); g.fill(); }
        g.fillStyle = 'rgba(255,240,200,0.8)'; g.beginPath(); g.arc(cx, cy, 2.4, 0, 7); g.fill();
      }
      blotches(g, S, 20, R, 0.05, 0.04, 70);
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
  Leather: { roughness: 0.6 }, WoodPlanks: { roughness: 0.75 }, Brick: { roughness: 0.95 }, RoofShingles: { roughness: 0.95 }, Slate: { roughness: 0.85 },
  Cobblestone: { roughness: 0.92 }, LeadGlass: { roughness: 0.2, metalness: 0 }, Marble: { roughness: 0.25, metalness: 0.05 }, Sand: { roughness: 1 },
  Metal: { roughness: 0.45, metalness: 0.4 }, DiamondPlate: { roughness: 0.4, metalness: 0.5 },
  Glass: { roughness: 0.05, metalness: 0.3 }, FrostGlass: { roughness: 0.2 }, ClearIce: { roughness: 0.12 }, ForceField: { roughness: 0.05, metalness: 0.3 }, Water: { roughness: 0.05 }, WaterFall: { roughness: 0.1 }, Neon: { roughness: 1 }, Cardboard: { roughness: 0.9 },
  Gold: { roughness: 0.26, metalness: 0.9 }, Burlap: { roughness: 1 }, Wallpaper: { roughness: 0.9 }, Fabric: { roughness: 0.95 }, Shiny: { roughness: 0.18, metalness: 0.05 },
  Snow: { roughness: 0.92 }, WetSnow: { roughness: 0.28 }, Ice: { roughness: 0.12, metalness: 0.08 },
  Cream: { roughness: 0.58 }, Ganache: { roughness: 0.2 }, Berry: { roughness: 0.3 }, Wax: { roughness: 0.42 },   // pastry
  Wet: { roughness: 0.38, metalness: 0 },   // soaked cloth: dark and glossy
  WetGloss: { roughness: 0.08, metalness: 0.1 },   // standing water / running wet tracks: near-mirror
  MeltWater: { roughness: 0.04, metalness: 0.2 },   // melt water on snow: clear, glassy, reflects the sky, small ripples
};

// castle masonry (Cobblestone): courses of cut stones of varied width, each with its own tone, a light top-left bevel and a dark
// bottom-right one, grain, chips and hairline cracks, dark mortar, then dirt streaks and moss. bump = true paints the height map
// (mortar low, stone faces high, bevels sloping) used as the material's bumpMap for real depth.
function masonry(g, S, R, color, bump) {
  const css2 = (c, k, a = 1) => `rgba(${Math.min(255, c[0] * k) | 0},${Math.min(255, c[1] * k) | 0},${Math.min(255, c[2] * k) | 0},${a})`;
  g.fillStyle = bump ? '#202020' : css2(color, 0.42); g.fillRect(0, 0, S, S);
  if (!bump) speckle(g, S, 5000, R, 0.12, 2);
  const rows = 7, rh = S / rows, M = 5;          // mortar gap
  for (let r = 0; r < rows; r++) {
    let x = -R() * 90;
    const y0 = r * rh;
    while (x < S) {
      const w = 70 + R() * 80, k = 0.8 + R() * 0.32, warm = (R() - 0.5) * 0.08;
      const c = [color[0] * (k + warm), color[1] * k, color[2] * (k - warm)];
      for (const dx of [0, -S, S]) {             // wrap so the tile repeats seamlessly
        const sx = x + dx + M / 2, sy = y0 + M / 2, sw = w - M, sh = rh - M;
        if (sx > S || sx + sw < 0) continue;
        g.save(); g.beginPath(); g.roundRect(sx, sy, sw, sh, 7); g.clip();
        if (bump) {
          const gr = g.createLinearGradient(sx, sy, sx, sy + sh); gr.addColorStop(0, '#d8d8d8'); gr.addColorStop(0.5, '#f0f0f0'); gr.addColorStop(1, '#c4c4c4');
          g.fillStyle = gr; g.fillRect(sx, sy, sw, sh);
          g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 6; g.strokeRect(sx, sy, sw, sh);
          for (let q = 0; q < 34; q++) { const x_ = sx + R() * sw, y_ = sy + R() * sh, r_ = 3 + R() * 13, h = g.createRadialGradient(x_, y_, 0, x_, y_, r_), dk = R() < 0.6; h.addColorStop(0, dk ? 'rgba(40,40,40,0.42)' : 'rgba(255,255,255,0.4)'); h.addColorStop(1, dk ? 'rgba(40,40,40,0)' : 'rgba(255,255,255,0)'); g.fillStyle = h; g.fillRect(x_ - r_, y_ - r_, r_ * 2, r_ * 2); }   // pits and lumps
        } else {
          const gr = g.createLinearGradient(sx, sy, sx + sw, sy + sh);
          gr.addColorStop(0, css2(c, 1.12)); gr.addColorStop(0.55, css2(c, 1.0)); gr.addColorStop(1, css2(c, 0.8));
          g.fillStyle = gr; g.fillRect(sx, sy, sw, sh);
          for (let q = 0; q < 140; q++) { g.fillStyle = R() < 0.5 ? 'rgba(0,0,0,0.07)' : 'rgba(255,255,255,0.06)'; g.fillRect(sx + R() * sw, sy + R() * sh, 1 + R() * 3, 1 + R() * 2); }
          g.fillStyle = 'rgba(255,255,255,0.16)'; g.fillRect(sx, sy, sw, 3); g.fillRect(sx, sy, 3, sh);           // bevel catching the light
          g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(sx, sy + sh - 4, sw, 4); g.fillRect(sx + sw - 4, sy, 4, sh); // bevel in shadow
        }
        if (R() < 0.35) {                         // a chipped corner
          const cx = R() < 0.5 ? sx : sx + sw, cy = R() < 0.5 ? sy : sy + sh, cs = 6 + R() * 10;
          g.fillStyle = bump ? '#303030' : css2(color, 0.5); g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + (cx === sx ? cs : -cs), cy); g.lineTo(cx, cy + (cy === sy ? cs : -cs)); g.fill();
        }
        if (R() < 0.18) {                         // a hairline crack
          g.strokeStyle = bump ? 'rgba(0,0,0,0.6)' : 'rgba(30,24,20,0.45)'; g.lineWidth = 1.4; g.beginPath();
          let px = sx + sw * (0.2 + R() * 0.6), py = sy; g.moveTo(px, py);
          while (py < sy + sh) { px += (R() - 0.5) * 12; py += 6 + R() * 8; g.lineTo(px, py); }
          g.stroke();
        }
        g.restore();
      }
      x += w;
    }
  }
  if (!bump) {
    for (let k = 0; k < 10; k++) {                // rain / dirt streaks
      const x = R() * S, w = 8 + R() * 26, gr = g.createLinearGradient(0, 0, 0, S);
      gr.addColorStop(0, 'rgba(30,26,20,0)'); gr.addColorStop(0.5 + R() * 0.3, 'rgba(30,26,20,0.09)'); gr.addColorStop(1, 'rgba(30,26,20,0)');
      g.fillStyle = gr; g.fillRect(x, 0, w, S);
    }
    for (let k = 0; k < 14; k++) {                // moss / lichen in the mortar lines
      const r = Math.floor(R() * rows), y = r * rh + (R() < 0.5 ? 0 : rh) - 3, x = R() * S;
      g.fillStyle = `rgba(${70 + R() * 30},${100 + R() * 30},${50 + R() * 20},${0.25 + R() * 0.25})`;
      for (let q = 0; q < 18; q++) { g.beginPath(); g.arc(x + (R() - 0.5) * 40, y + (R() - 0.5) * 7, 1.5 + R() * 3, 0, 7); g.fill(); }
    }
  }
}
const _bumpCache = new Map();
function materialBump(mat, color) {
  if (mat === 'Snow') {   // lumpy packed snow: big soft lumps + coarse grain
    if (!_bumpCache.has('Snow')) { const R = rng(77); const t = canvasTex(512, (g, S) => { g.fillStyle = '#808080'; g.fillRect(0, 0, S, S); for (let i = 0; i < 420; i++) { const x = R() * S, y = R() * S, r = 8 + R() * 46, v = Math.round(90 + R() * 80); const h = g.createRadialGradient(x, y, 0, x, y, r); h.addColorStop(0, `rgba(${v},${v},${v},0.55)`); h.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = h; g.fillRect(x - r, y - r, 2 * r, 2 * r); } for (let i = 0; i < 26000; i++) { const v = Math.round(60 + R() * 140); g.fillStyle = `rgba(${v},${v},${v},0.5)`; g.fillRect(R() * S, R() * S, 1.5, 1.5); } }); t.colorSpace = THREE.NoColorSpace; _bumpCache.set('Snow', t); }
    return _bumpCache.get('Snow');
  }
  if (mat === 'MeltWater') {   // fine wind ripples and a few soft rings on standing water
    if (!_bumpCache.has('MeltWater')) { const R = rng(311); const t = canvasTex(256, (g, S) => { g.fillStyle = '#808080'; g.fillRect(0, 0, S, S); for (let i = 0; i < 160; i++) { const x = R() * S, y = R() * S, r = 6 + R() * 26, v = Math.round(100 + R() * 56); const h = g.createRadialGradient(x, y, 0, x, y, r); h.addColorStop(0, `rgba(${v},${v},${v},0.35)`); h.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = h; g.fillRect(x - r, y - r, 2 * r, 2 * r); } g.lineWidth = 1.5; for (let i = 0; i < 6; i++) { const x = R() * S, y = R() * S; for (let k = 1; k < 4; k++) { g.strokeStyle = `rgba(160,160,160,${0.3 / k})`; g.beginPath(); g.ellipse(x, y, k * 9, k * 7, 0, 0, 7); g.stroke(); } } }); t.colorSpace = THREE.NoColorSpace; _bumpCache.set('MeltWater', t); }
    return _bumpCache.get('MeltWater');
  }
  if (mat !== 'Cobblestone') return null;
  const key = mat + '|' + color.join(',');
  if (!_bumpCache.has(key)) { const t = canvasTex(512, (g, S) => masonry(g, S, rng(color[0] * 7 + color[1] * 13 + color[2] * 17 + 11), color, true)); t.colorSpace = THREE.NoColorSpace; _bumpCache.set(key, t); }
  return _bumpCache.get(key);
}
// a soft studio/sky environment for polished metal (gold): sky above, a bright horizon band, warm ground, two hot spots
let _goldEnv = null;
let _castBump = null;
function castBump() {   // a soft hammered / cast-metal surface for statues
  if (_castBump) return _castBump;
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#808080'; g.fillRect(0, 0, 256, 256);
  const R = rng(91);
  for (let i = 0; i < 900; i++) { const x = R() * 256, y = R() * 256, r = 4 + R() * 14, v = Math.round(110 + R() * 40); const h = g.createRadialGradient(x, y, 0, x, y, r); h.addColorStop(0, `rgba(${v},${v},${v},0.5)`); h.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = h; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  _castBump = new THREE.CanvasTexture(c); _castBump.wrapS = _castBump.wrapT = THREE.RepeatWrapping;
  return _castBump;
}
function goldEnv() {
  if (_goldEnv) return _goldEnv;
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, '#5f86c4'); gr.addColorStop(0.4, '#c9d8ec'); gr.addColorStop(0.5, '#f4f0e6'); gr.addColorStop(0.55, '#8a6c40'); gr.addColorStop(1, '#2a1c0c');
  g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
  for (const [x, y, r] of [[120, 60, 26], [360, 90, 18], [250, 120, 60]]) { const h = g.createRadialGradient(x, y, 0, x, y, r); h.addColorStop(0, 'rgba(255,255,255,1)'); h.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = h; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  _goldEnv = new THREE.CanvasTexture(c); _goldEnv.mapping = THREE.EquirectangularReflectionMapping; _goldEnv.colorSpace = THREE.SRGBColorSpace;
  return _goldEnv;
}
// ---- PBR surfaces (map.pbr): every material gets a normal map, a roughness map and an occlusion map worked out from its own height field, real
// metalness, and light reflected from the sky (scene.environment). Off for older maps, so finished stories render as before.

const PBRM = {   // n: relief, r: [smoothest, roughest], ao: how dark the hollows get, m: metalness, noise: relief for materials that have no drawn texture
  Cobblestone: { n: 2.6, r: [0.62, 1.0], ao: 1.5 }, Slate: { n: 1.0, r: [0.5, 0.95], ao: 0.9, noise: 1 }, Concrete: { n: 0.9, r: [0.75, 1.0], ao: 0.4 }, RoofShingles: { n: 1.8, r: [0.6, 0.95], ao: 1.0 }, Brick: { n: 1.8, r: [0.7, 1], ao: 1 },
  WoodPlanks: { n: 1.5, r: [0.36, 0.78], ao: 0.9 }, Wood: { n: 1.6, r: [0.4, 0.8], ao: 0.7 }, Marble: { n: 0.1, r: [0.34, 0.52], ao: 0 }, Sand: { n: 1.3, r: [0.85, 1.0], ao: 0.5 }, Fabric: { n: 0.9, r: [0.82, 1.0], ao: 0.4 }, Burlap: { n: 1.6, r: [0.9, 1.0], ao: 0.6 },
  Metal: { n: 0.4, r: [0.24, 0.58], ao: 0, m: 0.86 }, SmoothPlastic: { n: 0, r: [0.4, 0.66], ao: 0, noise: 1 }, Leather: { n: 0.55, r: [0.5, 0.82], ao: 0.35, noise: 2 },
};
// map.rough: surfaces that had one flat roughness. Snow = dull powder with icy grains that catch the sun, ice = skated, scratched and polished patches, skin and hair = a little uneven
const ROUGHM = { Snow: { n: 0, r: [0.16, 1.0], ao: 0, noise: 4 }, WetSnow: { n: 0, r: [0.12, 0.5], ao: 0, noise: 1 }, Ice: { n: 0.5, r: [0.03, 0.5], ao: 0, noise: 3 }, Shiny: { n: 0, r: [0.1, 0.34], ao: 0, noise: 1 }, Gold: { n: 0, r: [0.16, 0.42], ao: 0, noise: 1 }, Skin: { n: 0, r: [0.46, 0.8], ao: 0, noise: 2 }, Cloth: { n: 0, r: [0.72, 1.0], ao: 0.3, noise: 5 }, Hair: { n: 0, r: [0.36, 0.78], ao: 0, noise: 6 } };
const pbrSpec = (mat) => PBRM[mat] || (ROUGH && ROUGHM[mat]);
// roughness (and a faint relief) for people: skin, cloth, hair. rep: how often the weave repeats on this piece
function roughen(m, mat, rep = 1) {
  if (!ROUGH || !m.isMeshStandardMaterial) return m;
  const M = ROUGHM[mat], q = pbrMaps(mat, [rep], null, rep); m.roughnessMap = q.orm; m.roughness = 1; if (q.normal && !m.bumpMap) { m.normalMap = q.normal; m.normalScale = new THREE.Vector2(M.n, M.n); } return m;
}
const _pbrCache = new Map();
function pbrMaps(mat, color, map, rep = 1) {
  const M = pbrSpec(mat), key = M.noise ? mat + (rep === 1 ? '' : '*' + rep) : mat + '|' + color.join(',');
  if (_pbrCache.has(key)) return _pbrCache.get(key);
  const S = M.noise || !['Cobblestone', 'WoodPlanks', 'Marble'].includes(mat) ? 256 : 512, H = new Float32Array(S * S);
  if (M.noise) {       // tiling noise: slate = layered lumps, leather = a fine pebbled grain
    const f = (x, y, q) => { const a = x / S * q, b = y / S * q, X = Math.floor(a), Y = Math.floor(b), u = smooth(a - X), v = smooth(b - Y), h = (i, j) => _h3(((i % q) + q) % q, ((j % q) + q) % q, q); return lerp(lerp(h(X, Y), h(X + 1, Y), u), lerp(h(X, Y + 1), h(X + 1, Y + 1), u), v); };
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) H[y * S + x] = M.noise === 3 ? clamp01(0.75 - 0.5 * f(x, y, 5) + 0.2 * f(x, y, 19) + (Math.abs(f(x, y, 9) - 0.5) < 0.012 || Math.abs(f(y, x, 13) - 0.52) < 0.008 ? -0.45 : 0))   // ice: polished pools, dull frost, skate lines
      : M.noise === 4 ? (_h3(x, y, 5) > 0.985 ? 0.9 : 0.12 + 0.2 * f(x, y, 7) + 0.14 * f(x, y, 61))       // snow: one grain in seventy is a little mirror
      : M.noise === 5 ? 0.5 + 0.3 * Math.sin(x / S * Math.PI * 64) * (Math.floor(y / S * 32) % 2 ? 1 : -1) * Math.abs(Math.sin(y / S * Math.PI * 32)) + 0.2 * (f(x, y, 23) - 0.5)   // cloth: over and under
      : M.noise === 6 ? 0.25 + 0.5 * _h3(x >> 1, 3, 9) + 0.25 * f(x, y, 9) : M.noise === 2 ? 0.12 * f(x, y, 11) + 0.4 * Math.abs(f(x, y, 52) - 0.5) * 2 + 0.48 * Math.abs(f(x, y, 91) - 0.5) * 2 : 0.34 * f(x, y, 6) + 0.28 * f(x, y, 15) + 0.22 * f(x, y, 37) + 0.16 * f(x, y, 89);
  } else {
    const src = mat === 'Cobblestone' ? materialBump(mat, color).image : map.image, c = document.createElement('canvas'); c.width = c.height = S;
    const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(src, 0, 0, S, S);
    const d = g.getImageData(0, 0, S, S).data; let mean = 0;
    for (let i = 0; i < H.length; i++) { H[i] = (d[i * 4] * 0.3 + d[i * 4 + 1] * 0.59 + d[i * 4 + 2] * 0.11) / 255; mean += H[i]; }
    mean /= H.length; if (mat !== 'Cobblestone') for (let i = 0; i < H.length; i++) H[i] = Math.min(1, H[i] / Math.max(0.05, mean) * 0.5);
  }
  const W1 = S - 1, at = (x, y) => H[(y & W1) * S + (x & W1)], nd = new Uint8Array(S * S * 4), od = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = (y * S + x) * 4, dx = (at(x + 1, y) - at(x - 1, y)) * 2 + at(x + 1, y - 1) - at(x - 1, y - 1) + at(x + 1, y + 1) - at(x - 1, y + 1), dy = (at(x, y + 1) - at(x, y - 1)) * 2 + at(x - 1, y + 1) - at(x - 1, y - 1) + at(x + 1, y + 1) - at(x + 1, y - 1);
    const nx = -dx, ny = dy, l = Math.hypot(nx, ny, 1); nd[k] = (nx / l * 0.5 + 0.5) * 255; nd[k + 1] = (ny / l * 0.5 + 0.5) * 255; nd[k + 2] = (1 / l * 0.5 + 0.5) * 255; nd[k + 3] = 255;
    const h = at(x, y), near = (at(x - 5, y) + at(x + 5, y) + at(x, y - 5) + at(x, y + 5) + at(x - 9, y - 9) + at(x + 9, y + 9) + at(x - 9, y + 9) + at(x + 9, y - 9)) / 8;
    od[k] = 255 * clamp01(1 - M.ao * Math.max(0, near - h)); od[k + 1] = 255 * clamp01(M.r[1] + (M.r[0] - M.r[1]) * clamp01(h * 1.1)); od[k + 2] = 255; od[k + 3] = 255;
  }
  const T = (a) => { const t = new THREE.DataTexture(a, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = !M.noise; t.repeat.set(rep, rep); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 1; t.needsUpdate = true; t.onUpdate = () => { t.source.data = { data: null, width: S, height: S }; }; return t; };   // no anisotropic filtering: it costs a fifth of the frame and does not show
  const out = { normal: M.n ? T(nd) : null, orm: T(od) };
  _pbrCache.set(key, out);
  return out;
}
function pbrUpgrade(m, mat, map, color) {
  const M = pbrSpec(mat); if (!M) return m;
  const q = pbrMaps(mat, color, map);
  if (q.normal) { m.normalMap = q.normal; m.normalScale.setScalar(M.n); m.bumpMap = null; }
  m.roughness = 1; m.roughnessMap = q.orm;
  if (M.ao) { m.aoMap = q.orm; m.aoMapIntensity = 1; }
  if (M.m) { m.metalness = M.m; m.envMapIntensity = 1.5; }
  return m;
}
function skyEnvironment(renderer, sunDir, night) {   // what shiny things mirror, and soft light from all round: sky, a bright horizon, the ground, the sun or the moon
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 512);
  for (const [u, k] of night ? [[0, '#0c1230'], [0.42, '#26345e'], [0.5, '#46507a'], [0.52, '#15182a'], [1, '#0a0b14']] : [[0, '#4f86d8'], [0.34, '#9cc4f2'], [0.49, '#f3f0e6'], [0.515, '#8d8f74'], [1, '#4c4a3a']]) gr.addColorStop(u, k);
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  const x = (Math.atan2(sunDir.z, sunDir.x) / (2 * Math.PI) + 0.5) * 1024, y = Math.acos(sunDir.y) / Math.PI * 512, r = night ? 34 : 90;
  const h = g.createRadialGradient(x, y, 0, x, y, r); h.addColorStop(0, night ? 'rgba(220,230,255,1)' : 'rgba(255,255,250,1)'); h.addColorStop(night ? 0.3 : 0.2, night ? 'rgba(150,170,230,0.5)' : 'rgba(255,248,226,0.9)'); h.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = h; g.fillRect(0, 0, 1024, 512);
  if (!night) for (let i = 0; i < 16; i++) { const R = rng(i + 5), X = R() * 1024, Y = 110 + R() * 110, Q = 40 + R() * 60, k = g.createRadialGradient(X, Y, 0, X, Y, Q); k.addColorStop(0, 'rgba(255,255,255,0.55)'); k.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = k; g.fillRect(X - Q, Y - Q, Q * 2, Q * 2); }
  const t = new THREE.CanvasTexture(c); t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace;
  const pm = new THREE.PMREMGenerator(renderer), e = pm.fromEquirectangular(t).texture; pm.dispose(); return e;
}
// real glass: light goes through it, bends, and picks up its tint (three.js draws what is behind it first; that extra picture is kept small, see init)
let _frost = null;
function frostMap() {   // roughness of a frosty pane: 0.05 where it is clear, 0.5 on the frost flowers (ferns growing out of the corners of every 8 studs)
  if (_frost) return _frost; const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), R = rng(41); g.fillStyle = 'rgb(0,13,0)'; g.fillRect(0, 0, 512, 512); g.lineCap = 'round';
  const fern = (x, y, a, l, w) => { if (l < 5) return; const x1 = x + Math.cos(a) * l, y1 = y + Math.sin(a) * l; g.strokeStyle = `rgba(0,${120 + R() * 60},0,0.55)`; g.lineWidth = w; for (const ox of [-512, 0, 512]) for (const oy of [-512, 0, 512]) { g.beginPath(); g.moveTo(x + ox, y + oy); g.lineTo(x1 + ox, y1 + oy); g.stroke(); } for (let k = 1; k < 5; k++) for (const s of [-1, 1]) { const u = k / 5; if (l > 14) fern(x + (x1 - x) * u, y + (y1 - y) * u, a + s * (0.75 + 0.2 * R()), l * 0.42 * (1.1 - u * 0.6), w * 0.6); } };
  for (let i = 0; i < 30; i++) fern(R() * 512, R() * 512, R() * 6.28, 50 + 60 * R(), 5); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return (_frost = t);
}
const _glass = new Map();
let _oldGlass = null;
function glassMaterial(color, transp = 0.5, kind = '') {
  const key = color.join() + '|' + transp + (kind || ''); if (_glass.has(key)) return _glass.get(key);
  if (!_oldGlass) {   // hand-blown panes are never quite flat
    const S = 128, a = new Uint8Array(S * S * 4), n = (x, y) => noise3(x / S * 6, y / S * 4, 3) + 0.4 * noise3(x / S * 13, y / S * 11, 8);
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = (y * S + x) * 4, dx = (n(x + 1, y) - n(x - 1, y)) * 6, dy = (n(x, y + 1) - n(x, y - 1)) * 6, l = Math.hypot(dx, dy, 1); a[k] = (-dx / l * 0.5 + 0.5) * 255; a[k + 1] = (-dy / l * 0.5 + 0.5) * 255; a[k + 2] = (1 / l * 0.5 + 0.5) * 255; a[k + 3] = 255; }
    _oldGlass = new THREE.DataTexture(a, S, S, THREE.RGBAFormat); _oldGlass.wrapS = _oldGlass.wrapT = THREE.MirroredRepeatWrapping; _oldGlass.repeat.set(3, 3); _oldGlass.magFilter = _oldGlass.minFilter = THREE.LinearFilter; _oldGlass.needsUpdate = true;
  }
  const pane = transp > 0.8, m = new THREE.MeshPhysicalMaterial({ color: rgb(color), roughness: pane ? 0.04 : 0.06, metalness: 0, transmission: 1, ior: pane ? 1.2 : 1.45, thickness: pane ? 0.12 : 0.5, envMapIntensity: pane ? 1.1 : 1.6, specularIntensity: 1 });
  if (pane) { m.normalMap = _oldGlass; m.normalScale.setScalar(0.35); }
  if (kind === 'ClearIce') { m.roughness = 0.07; m.transmission = 0.82; m.emissive = rgb(color.map((v) => v * 0.16)); m.ior = 1.31; m.thickness = 0.35; m.attenuationColor = rgb(color); m.attenuationDistance = 1.4; m.normalMap = _oldGlass; m.normalScale.setScalar(0.5); m.envMapIntensity = 2.0; }   // icicles: light runs through them
  if (kind === 'FrostGlass') { m.roughness = 1; m.roughnessMap = frostMap(); m.normalMap = _oldGlass; m.normalScale.setScalar(0.25); m.thickness = 0.15; m.ior = 1.2; }                                                    // a winter window: clear in the middle, frost flowers over it
  _glass.set(key, m); return m;
}
function makeMaterial(color, mat, transp) {
  if (PBR && (mat === 'Glass' || mat === 'FrostGlass' || mat === 'ClearIce')) return glassMaterial(color, transp, mat === 'Glass' ? '' : mat);
  const p = MAT_PROPS[mat] || MAT_PROPS.SmoothPlastic;
  const map = materialTexture(mat, color);
  const m = new THREE.MeshStandardMaterial({ color: map ? 0xffffff : rgb(color), roughness: p.roughness, metalness: p.metalness || 0, map });
  if (mat === 'Neon') { m.emissive = rgb(color); m.emissiveIntensity = 0.5; }
  if (mat === 'Glass') { m.envMapIntensity = 1.0; }
  if (mat === 'Gold') { m.envMap = goldEnv(); m.envMapIntensity = 1.0; m.emissive = rgb(color.map((v) => v * 0.06)); }
  if (mat === 'Shiny') { m.envMap = goldEnv(); m.envMapIntensity = 0.35; }
  if (mat === 'Snow') { m.emissive = rgb(color.map((v) => v * 0.06)); m.roughness = 0.82; }   // snow never goes mud-grey in the shade, but keeps its form
  if (mat === 'Cream' || mat === 'Wax') m.emissive = rgb(color.map((v) => v * 0.07));                   // light goes a little way into cream and wax
  if (mat === 'Ganache') { m.envMap = goldEnv(); m.envMapIntensity = 0.45; }
  if (mat === 'Berry') { m.envMap = goldEnv(); m.envMapIntensity = 0.3; m.emissive = rgb(color.map((v) => v * 0.05)); }
  if (mat === 'Ice') { m.envMap = goldEnv(); m.envMapIntensity = 0.55; }
  if (mat === 'MeltWater') { m.envMap = goldEnv(); m.envMapIntensity = 1.0; }
  if (mat === 'WetSnow') { m.envMap = goldEnv(); m.envMapIntensity = 0.45; m.emissive = rgb(color.map((v) => v * 0.05)); const b = materialBump('Snow', color); if (b) { m.bumpMap = b; m.bumpScale = 1.4; } }
  if (mat === 'LeadGlass') { m.emissive = new THREE.Color(1, 1, 1); m.emissiveMap = map; m.emissiveIntensity = 0.45; }   // old glass catching the sky: never a black hole
  const bump = materialBump(mat, color); if (bump) { m.bumpMap = bump; m.bumpScale = mat === 'Snow' ? 2.4 : mat === 'MeltWater' ? 0.6 : 3.0; }   // carved depth on castle stone
  if (PBR && !(transp > 0.3)) pbrUpgrade(m, mat, map, color);
  if (transp) { m.transparent = true; m.opacity = 1 - transp; if (mat === 'Glass' || transp > 0.5) m.depthWrite = false; } // see-through glass must not hide what's inside it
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
    const p = [...t].reverse().map((k) => v[k]);   // outward winding (the table above is listed inside-out)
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

// egg radius (0..0.5) at height u (0 = bottom, 1 = top); shared with tools/gen_models.py
const EGG_R = (u) => { const v = Math.min(1, Math.max(0, u)); return Math.sqrt(v * (1 - v)) * (1.07 - 0.14 * v); };
// ---- pastry: shapes a real cake is made of. Each is one smooth surface f(angle, v) -> [x, y, z] (v runs from the bottom to the top / tip)
function wrapSurface(nu, nv, f) {
  const pos = [], uv = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i < nu; i++) { pos.push(...f(i / nu * Math.PI * 2, j / nv)); uv.push(i / nu, j / nv); }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * nu + i, b = j * nu + (i + 1) % nu, c = a + nu, d = b + nu; idx.push(a, c, b, b, c, d); }
  let vol = 0; const P = (i) => [pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]];      // make the faces point outward
  for (let k = 0; k < idx.length; k += 3) { const [A, B, C] = [P(idx[k]), P(idx[k + 1]), P(idx[k + 2])]; vol += A[0] * (B[1] * C[2] - B[2] * C[1]) + A[1] * (B[2] * C[0] - B[0] * C[2]) + A[2] * (B[0] * C[1] - B[1] * C[0]); }
  if (vol < 0) for (let k = 0; k < idx.length; k += 3) { const q = idx[k + 1]; idx[k + 1] = idx[k + 2]; idx[k + 2] = q; }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
const BERRY_R = (h) => 0.5 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.04 + 0.62 * Math.pow(1 - h, 0.8) + 0.3 * (1 - h) * (1 - h))), 0.8) * (h > 0.97 ? 0.9 : 1);   // h 0 = the wide end, 1 = the tip
const PASTRY = {
  // cream piped through a star tip. p.ribs ridges, p.twist turns, p.coils > 0 = a tall swirl wound round and round, 0 = one squeezed star
  Swirl: (p, sx, sy, sz) => { const ribs = p.ribs || 8, tw = p.twist ?? 0.35, coils = p.coils || 0, dep = p.depth ?? 0.13;
    return wrapSurface(ribs * 6, coils ? 30 : 16, (a, v) => {
      let r = coils ? 0.5 * Math.pow(1 - v, 0.6) : 0.5 * (v < 0.25 ? 0.84 + 0.16 * Math.sin(v / 0.25 * Math.PI / 2) : Math.pow(1 - (v - 0.25) / 0.75, 0.85) * (1 - 0.18 * Math.sin((v - 0.25) / 0.75 * Math.PI)));
      if (coils) { const c = v * coils - a / (2 * Math.PI), ph = c - Math.floor(c); r *= 0.7 + 0.3 * Math.pow(Math.abs(Math.sin(Math.PI * ph)), 0.5); }
      r *= 1 + dep * (1 - v * 0.5) * Math.cos(ribs * (a + tw * v * 2 * Math.PI));
      const lean = 0.06 * v ** 4;                                                   // the tip bends over where the bag was pulled away
      return [(r * Math.cos(a) + lean) * sx, (v - 0.5) * sy, r * Math.sin(a) * sz]; }); },
  // a cake tier spread with buttercream: soft comb lines round the side, a spiral on top, slightly uneven like a hand-made one
  Frost: (p, sx, sy) => { const R = sx / 2, H = sy, b = Math.min(0.12, H * 0.2), sd = p.seed || 1, comb = p.comb ?? 0.016, side = H - b, arc = b * Math.PI / 2, tot = side + arc + R - b;
    return wrapSurface(120, 64, (a, v) => {
      const s = v * tot, wob = 0.008 * Math.sin(a * 3 + sd) + 0.006 * Math.sin(a * 7 + sd * 2.3); let r, y;
      if (s < side) { y = s; r = R + wob + comb * Math.sin(y * 34 + 0.5 * Math.sin(a * 2 + sd)) * Math.min(1, s / 0.05); }
      else if (s < side + arc) { const q = (s - side) / b; r = R - b + b * Math.cos(q) + wob; y = side + b * Math.sin(q); }
      else { r = Math.max(0, R - b - (s - side - arc)); y = H + 0.012 * Math.sin(r * 26 + a) * Math.min(1, r * 4); }
      return [r * Math.cos(a), y - H / 2, r * Math.sin(a)]; }); },
  // ganache poured over a tier (origin = the middle of the tier's top): flat on top, over the edge, running down in fat drips. size = [diameter, longest drip, -]
  Glaze: (p, sx, sy) => { const R = sx / 2, n = p.drips || 14, R01 = rng((p.seed || 1) * 97 + 5), th = p.thick ?? 0.05, D = [];
    for (let k = 0; k < n; k++) D.push([(k + 0.25 * (R01() - 0.5)) / n * 2 * Math.PI, sy * (0.35 + 0.65 * R01()), (0.62 + 0.3 * R01()) * Math.PI / n * 0.62]);
    return wrapSurface(n * 18, 34, (a, v) => {
      let L = 0.1 + 0.02 * Math.sin(a * 5), F = 0;
      for (const [c, len, w] of D) { let d = Math.abs(a - c); d = Math.min(d, 2 * Math.PI - d); const q = Math.exp(-((d / w) ** 4)); if (q > F) F = q; L = Math.max(L, 0.1 + (len - 0.1) * q); }
      let r, y;
      if (v < 0.22) { r = (R - 0.03) * v / 0.22; y = th; }
      else if (v < 0.4) { const q = (v - 0.22) / 0.18 * Math.PI / 2; r = R - 0.03 + (th + 0.03) * Math.sin(q); y = th - (th + 0.03) * (1 - Math.cos(q)); }
      else if (v < 0.86) { const u = (v - 0.4) / 0.46; r = R + th * (0.75 + F * 0.9 * u ** 3 + 0.25 * (1 - u)); y = -0.03 - (L - 0.03) * u; }
      else { const q = (v - 0.86) / 0.14 * Math.PI / 2, t0 = th * (0.75 + F * 0.9); r = R + t0 * Math.cos(q) - 0.02 * Math.sin(q); y = -L - t0 * 0.9 * Math.sin(q); }
      return [r * Math.cos(a), y, r * Math.sin(a)]; }); },
  // a strawberry, tip up: a plump heart with a dimple for every seed ('Seeds' = the seeds themselves, same size and place)
  Berry: (p, sx, sy, sz) => wrapSurface(48, 40, (a, v) => { let r = BERRY_R(v) * (1 + 0.03 * Math.sin(a * 3 + (p.seed || 0)));
    const row = v * 9, k = Math.round(row), n = Math.max(3, Math.round(BERRY_R(k / 9) * 22)), da = ((a / (2 * Math.PI) * n + (k % 2) * 0.5) % 1 + 1) % 1, dx = Math.min(da, 1 - da) * 2 * Math.PI / n * r, dy = (row - k) / 9;
    if (k > 0 && k < 9) r -= 0.03 * Math.exp(-(dx * dx + dy * dy) / 0.0011);
    return [r * Math.cos(a) * sx, (v - 0.5) * sy, r * Math.sin(a) * sz]; }),
  Seeds: (p, sx, sy, sz) => { const gs = [];
    for (let k = 1; k < 9; k++) { const v = k / 9, n = Math.max(3, Math.round(BERRY_R(v) * 22)); for (let i = 0; i < n; i++) { const a = (i - (k % 2) * 0.5) / n * 2 * Math.PI, r = BERRY_R(v) * (1 + 0.03 * Math.sin(a * 3 + (p.seed || 0))) - 0.018;
      const g = new THREE.SphereGeometry(0.5, 6, 5); g.scale(0.02, 0.055 * sx / sy, 0.035); g.rotateY(-a); g.translate(r * Math.cos(a), v - 0.5, r * Math.sin(a)); g.scale(sx, sy, sz); gs.push(g); } }
    return mergeGeometries(gs); },
  // a stripe wound round a candle: size = [diameter, height, -], p.turns, p.tube = its radius in studs
  Helix: (p, sx, sy) => { const T = p.turns || 4; class H extends THREE.Curve { getPoint(u, o = new THREE.Vector3()) { const a = u * T * 2 * Math.PI + (p.phase || 0); return o.set(Math.cos(a) * sx / 2, (u - 0.5) * sy, Math.sin(a) * sx / 2); } }
    return new THREE.TubeGeometry(new H(), T * 16, p.tube || 0.014, 6); },
};
// ---- noise displacement for stone (map.displace = depth in studs; props: part.disp). The faces are cut into a fine grid and pushed IN by
// layered noise read at the world position, so blocks that touch keep meeting exactly and nothing mounted on a wall gets buried.
const STONE = new Set(['Cobblestone', 'Slate']);
const _h3 = (x, y, z) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function noise3(x, y, z) {   // smooth value noise, 0..1
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = (t) => t * t * (3 - 2 * t), u = f(x - X), v = f(y - Y), w = f(z - Z), L = (a, b, t) => a + (b - a) * t;
  return L(L(L(_h3(X, Y, Z), _h3(X + 1, Y, Z), u), L(_h3(X, Y + 1, Z), _h3(X + 1, Y + 1, Z), u), v), L(L(_h3(X, Y, Z + 1), _h3(X + 1, Y, Z + 1), u), L(_h3(X, Y + 1, Z + 1), _h3(X + 1, Y + 1, Z + 1), u), v), w);
}
const stoneNoise = (x, y, z) => { const n = 0.5 * noise3(x * 0.42, y * 0.42, z * 0.42) + 0.32 * noise3(x * 1.05 + 9, y * 1.3, z * 1.05) + 0.18 * noise3(x * 2.3, y * 2.6 + 5, z * 2.3); return Math.min(1, Math.max(0, (n - 0.24) * 1.9)); };
const isFloor = (p) => (p.shape === 'Cylinder' ? p.size[0] < 0.9 && p.size[1] > 5 : p.size[1] < 0.9 && p.size[0] > 3 && p.size[2] > 3);
const displaced = (p) => p.disp && (p.shape === 'Block' || p.shape === 'Cylinder' || !p.shape) && !isFloor(p) && Math.min(...p.size) > 0.35;
const segs = (l, step) => Math.max(1, Math.min(120, Math.ceil(l / step)));
function displaceStone(g, p, m) {
  const P = g.attributes.position, s = p.size, v = new THREE.Vector3(), cyl = p.shape === 'Cylinder';
  const srt = [...s].sort((a, b) => a - b), wall = !cyl && srt[1] > 2.4 * srt[0], thin = s.indexOf(srt[0]);     // a wall only wears on its two big faces (its ends must keep meeting the next block)
  const A = Math.min(p.disp, (cyl ? s[1] : srt[0]) * 0.16);
  for (let i = 0; i < P.count; i++) {
    const q = [P.getX(i), P.getY(i), P.getZ(i)];
    v.set(...q).applyMatrix4(m);
    const d = A * stoneNoise(v.x, v.y, v.z);
    if (cyl) { const r = Math.hypot(q[1], q[2]); if (r > s[1] * 0.49) { const k = (r - d) / r; q[1] *= k; q[2] *= k; } }
    else for (let a = 0; a < 3; a++) if ((!wall || a === thin) && Math.abs(Math.abs(q[a]) - s[a] / 2) < 1e-4) q[a] -= Math.sign(q[a]) * d * (a === 1 && !wall ? 0.35 : 1);
    P.setXYZ(i, ...q);
  }
  g.computeVertexNormals();
}
// ---- displacement mapping (part.dmap = depth in studs): the drawn stone pattern itself is pressed into the geometry, so every stone stands out of its mortar and throws a real
// shadow. The face is cut into a grid of dstep studs (default 0.17); the edges of the block stay where they are, nothing opens up
const _hf = new Map();
function heightField(mat, color) {
  const key = mat + color.join(); if (_hf.has(key)) return _hf.get(key);
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true }); g.filter = 'blur(1.2px)'; g.drawImage(materialBump('Cobblestone', color).image, 0, 0, S, S);
  const d = g.getImageData(0, 0, S, S).data, H = new Float32Array(S * S); let lo = 1, hi = 0; for (let i = 0; i < H.length; i++) { H[i] = d[i * 4] / 255; lo = Math.min(lo, H[i]); hi = Math.max(hi, H[i]); } for (let i = 0; i < H.length; i++) H[i] = (H[i] - lo) / (hi - lo + 1e-6);
  const at = (x, y) => H[(y & 511) * S + (x & 511)], f = (u, v) => { const x = u * S - 0.5, y = (1 - v) * S - 0.5, X = Math.floor(x), Y = Math.floor(y), a = x - X, b = y - Y; return lerp(lerp(at(X, Y), at(X + 1, Y), a), lerp(at(X, Y + 1), at(X + 1, Y + 1), a), b); };
  _hf.set(key, f); return f;
}
const mapped = (p) => PBR && p.dmap && p.mat === 'Cobblestone' && (p.shape === 'Block' || !p.shape);
function displaceByMap(g, p, m) {
  const f = heightField(p.mat, p.color), P = g.attributes.position, N = g.attributes.normal, uv = g.attributes.uv, s = p.size, v = new THREE.Vector3();
  for (let i = 0; i < P.count; i++) {
    const q = [P.getX(i), P.getY(i), P.getZ(i)], n = [N.getX(i), N.getY(i), N.getZ(i)]; let edge = 1; for (let a = 0; a < 3; a++) if (Math.abs(n[a]) < 0.5) edge = Math.min(edge, (s[a] / 2 - Math.abs(q[a])) / 0.12);
    if (edge <= 0.01) continue; v.set(...q).applyMatrix4(m); const d = (p.dmap * (1 - f(uv.getX(i), uv.getY(i))) + p.dmap * 0.55 * stoneNoise(v.x, v.y, v.z)) * Math.min(1, edge); P.setXYZ(i, q[0] - n[0] * d, q[1] - n[1] * d, q[2] - n[2] * d);
  }
  g.computeVertexNormals();
}
// shape 'Sculpt' (props and maps): a sculpted mesh from shared/sculpt.json, {ref, refI, size: scale, pos, rot, color, mat}, its baked shading multiplied into the material
let SCULPTS = {};
const _sculptGeo = new Map();
function sculptPart(p, color) {
  const T = p.tile ? (p.size || [1, 1, 1]) : [1, 1, 1], key = p.ref + '|' + (p.refI ?? 0) + (p.tile ? '|' + T.join() : '');   // tile: a big scaled-up piece (roof, standing stone) keeps the texture at stud scale
  if (!_sculptGeo.has(key)) {
    const g = hairMeshGeometry(SCULPTS[p.ref][p.refI ?? 0]).clone(), P = g.attributes.position, uv = new Float32Array(P.count * 2);
    for (let i = 0; i < P.count; i++) { uv[i * 2] = (P.getX(i) * T[0] + P.getZ(i) * T[2]) / 8; uv[i * 2 + 1] = P.getY(i) * T[1] / 8; }   // stud scale, like every other part
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); _sculptGeo.set(key, g);
  }
  const mat = makeMaterial(color, p.mat, p.transp).clone();
  if (p.mat !== 'Neon') mat.vertexColors = true;
  const m = new THREE.Mesh(_sculptGeo.get(key), mat);
  m.position.set(...p.pos); m.rotation.set(...(p.rot || [0, 0, 0]).map((d) => d * DEG)); m.scale.set(...(p.size || [1, 1, 1]));
  return m;
}
function partGeometry(p) {
  let g;
  const [sx, sy, sz] = p.size;
  if (p.shape === 'Ball') { g = new THREE.SphereGeometry(0.5, 24, 16); g.scale(sx, sy, sz); } // ellipsoid (Studio: SpecialMesh Sphere)
  else if (p.shape === 'Egg') { // real egg profile: round bottom, tapered top (Studio: ellipsoid)
    const u0 = p.clipBottom || 0, u1 = p.clipTop || 1;   // hatched halves keep only part of the shell
    const pts = []; for (let i = 0; i <= 32; i++) { const u = u0 + (u1 - u0) * i / 32; pts.push(new THREE.Vector2(EGG_R(u), u - 0.5)); }
    g = new THREE.LatheGeometry(pts, 40); g.scale(sx, sy, sz);
  }
  else if (p.shape === 'Cylinder') {
    g = new THREE.CylinderGeometry(sy / 2, sy / 2, sx, p.seg || Math.max(20, Math.min(64, Math.round(sy * (displaced(p) ? 3.6 : 2)))), displaced(p) ? segs(sx, 0.8) : 1);
    const uv = g.attributes.uv, n = g.attributes.normal;     // textures at the same scale as on blocks (1 tile = 8 studs), not stretched round a tower
    for (let i = 0; i < uv.count; i++) { if (Math.abs(n.getY(i)) < 0.5) uv.setXY(i, uv.getX(i) * Math.PI * sy / 8, uv.getY(i) * sx / 8); else uv.setXY(i, uv.getX(i) * sy / 8, uv.getY(i) * sy / 8); }
    g.rotateZ(-Math.PI / 2);
  }
  else if (p.shape === 'Hex') { g = new THREE.CylinderGeometry(sy / 2, sy / 2, sx, 6); g.rotateZ(-Math.PI / 2); }   // a hexagonal prism (axis X, like Cylinder; Studio: Cylinder)
  else if (p.shape === 'Wedge') g = wedgeGeometry(sx, sy, sz);
  else if (p.shape === 'Cone') {   // a pointed prism tip (axis X like Cylinder): p.sides faces (6 = a crystal point), p.top = tip radius fraction
    g = new THREE.CylinderGeometry((p.top || 0) * sy / 2, sy / 2, sx, p.sides || 6); g.rotateZ(-Math.PI / 2);
  }
  else if (p.shape === 'Flame') {  // a candle flame: a teardrop, round at the bottom, drawn to a point at the top
    const pts = []; for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push(new THREE.Vector2(0.5 * Math.sin(Math.PI * Math.pow(u, 0.62)) * Math.pow(1 - u, 0.35), u - 0.5)); }
    g = new THREE.LatheGeometry(pts, 20); g.scale(sx, sy, sz);
  }
  else if (p.shape === 'Rock') {   // a real stone: a lumpy, chipped, faceted solid (p.seed varies it), Studio: a Rock-material ball
    g = new THREE.IcosahedronGeometry(0.5, 11);
    const pos = g.attributes.position, sd = (p.seed || 1) * 1.7, v = new THREE.Vector3();
    const n3 = (x, y, z) => Math.sin(x * 3.1 + sd) * Math.sin(y * 2.7 + sd * 1.3) * Math.sin(z * 3.3 + sd * 0.7);
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).normalize();
      let r = 0.5 * (1 + 0.22 * n3(v.x * 2, v.y * 2, v.z * 2) + 0.1 * n3(v.x * 5 + 1, v.y * 5, v.z * 5 - 2) + 0.05 * n3(v.x * 11, v.y * 11 + 3, v.z * 11) + 0.11 * (noise3(v.x * 3.4 + sd, v.y * 3.4, v.z * 3.4) - 0.5) + 0.06 * (noise3(v.x * 8 + sd, v.y * 8, v.z * 8) - 0.5) + 0.03 * (noise3(v.x * 17, v.y * 17 + sd, v.z * 17) - 0.5));   // noise displacement: lumps, pits, grain
      const flat = Math.max(0, -v.y - 0.55); r *= 1 - flat * 0.9;                       // a flatter base it rests on
      for (const [cx, cy, cz] of [[0.8, 0.5, 0.3], [-0.6, 0.6, -0.5], [0.1, -0.2, 0.95]]) {   // a few chipped-off planes
        const d = v.x * cx + v.y * cy + v.z * cz; if (d > 0.82) r *= 1 - (d - 0.82) * 1.4;
      }
      pos.setXYZ(i, v.x * r, v.y * r, v.z * r);
    }
    g = toCreasedNormals(g.index ? g.toNonIndexed() : g, 24 * DEG); g.scale(sx, sy, sz);                 // soft where it is worn, sharp where it split
  }
  else if (p.shape === 'Lathe') {  // a turned shape about Y from a profile [[r, y], ...] (unit: r <= 0.5, y -0.5..0.5): bowls, buckets, sacks, coins
    let pr = p.profile.map(([r, y]) => new THREE.Vector2(Math.max(0.0001, r), y));
    let area = 0; for (let i = 0; i < pr.length; i++) { const A = pr[i], B = pr[(i + 1) % pr.length]; area += A.x * B.y - B.x * A.y; }
    if (area < 0) pr = pr.reverse();                  // traced the other way round: flip it so the faces point outward
    const ph = p.phi || [0, 360];
    g = new THREE.LatheGeometry(pr, p.seg || 40, ph[0] * DEG, ph[1] * DEG); g.scale(sx, sy, sz);
    { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * Math.PI * sx * ph[1] / 360 / 8, uv.getY(i) * sy / 8); }   // textures at stud scale (1 tile = 8 studs)
  }
  else if (p.shape === 'Extrude') {  // a side profile [[z, y], ...] (studs, about pos) extruded across X by size[0], rounded edges (p.bevel):
    // car bodies, roofs. p.dents: [[x, y, z, r, depth], ...] push the surface in (smooth craters) = a coin-dented car
    const src = p.profile, dense = [];
    for (let i = 0; i < src.length; i++) {
      const A = src[i], B = src[(i + 1) % src.length], k = Math.max(1, Math.ceil(Math.hypot(B[0] - A[0], B[1] - A[1]) / 0.3));
      for (let j = 0; j < k; j++) dense.push(new THREE.Vector2(A[0] + (B[0] - A[0]) * j / k, A[1] + (B[1] - A[1]) * j / k));
    }
    const b = p.bevel ?? 0.15, depth = Math.max(0.01, sx - 2 * b);
    g = new THREE.ExtrudeGeometry(new THREE.Shape(dense), { depth, steps: Math.max(1, Math.ceil(sx / 0.3)), bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelSegments: 3, curveSegments: 4 });
    g.translate(0, 0, -depth / 2); g.rotateY(-Math.PI / 2);
    if (p.dents) {
      const pa = g.attributes.position, v = new THREE.Vector3();
      for (let i = 0; i < pa.count; i++) {
        v.fromBufferAttribute(pa, i);
        for (const [dx, dy, dz, r, dep] of p.dents) { const d = Math.hypot(v.x - dx, v.y - dy, v.z - dz); if (d < r) { const f = (1 - (d / r) ** 2) ** 2; v.y -= dep * f; } }
        pa.setXYZ(i, v.x, v.y, v.z);
      }
    }
    { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 8, uv.getY(i) / 8); }
    g = toCreasedNormals(g.index ? g.toNonIndexed() : g, 40 * DEG);
  }
  else if (p.shape === 'Ribbon') {   // a strip of cloth: swept smoothly along p.path ([[x, y, z], ...], about pos), p.ups = which way its face looks at each point, p.w = width. Use with double: true
    const C = new THREE.CatmullRomCurve3(p.path.map((q) => new THREE.Vector3(...q))), N = p.path.length * 7, ps = [], uv = [], ix = [], T = new THREE.Vector3(), U = new THREE.Vector3(), S = new THREE.Vector3(), L = C.getLength();
    for (let i = 0; i <= N; i++) {
      const u = i / N, c = C.getPoint(u), k = u * (p.path.length - 1), a = Math.min(p.path.length - 2, Math.floor(k)); C.getTangent(u, T);
      const ua = (p.ups || [[0, 1, 0]])[Math.min(a, (p.ups || [0]).length - 1)], ub = (p.ups || [[0, 1, 0]])[Math.min(a + 1, (p.ups || [0]).length - 1)];
      U.set(...ua).lerp(new THREE.Vector3(...ub), k - a); S.crossVectors(T, U).normalize(); U.crossVectors(S, T).normalize();
      for (let j = 0; j <= 4; j++) { const v = j / 4 - 0.5, cup = 0.07 * p.w * Math.sin(u * L * 5 + 1) * (v * v * 4 - 0.5); ps.push(c.x + S.x * v * p.w + U.x * cup, c.y + S.y * v * p.w + U.y * cup, c.z + S.z * v * p.w + U.z * cup); uv.push(u * L / 8 * 2.5, v * p.w / 8 * 2.5); }
      if (i) for (let j = 0; j < 4; j++) { const q = (i - 1) * 5 + j; ix.push(q, q + 1, q + 5, q + 1, q + 6, q + 5); }
    }
    g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(ps, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  }
  else if (PASTRY[p.shape]) g = PASTRY[p.shape](p, sx, sy, sz);
  else if (p.shape === 'Torus') {  // a ring in the XY plane (axis Z): p.tube = tube radius (unit), p.arc = degrees (default a full ring)
    g = new THREE.TorusGeometry(0.5, p.tube ?? 0.1, 12, p.seg || 40, (p.arc ?? 360) * DEG); g.scale(sx, sy, sz);
  }
  else {
    const ds = p.dstep || 0.17, dn = (l) => Math.max(1, Math.min(420, Math.ceil(l / ds)));
    g = mapped(p) ? new THREE.BoxGeometry(sx, sy, sz, dn(sx), dn(sy), dn(sz)) : displaced(p) ? new THREE.BoxGeometry(sx, sy, sz, segs(sx, 0.75), segs(sy, 0.75), segs(sz, 0.75)) : new THREE.BoxGeometry(sx, sy, sz);
    const uv = g.attributes.uv, n = g.attributes.normal;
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
  if (mapped(p)) displaceByMap(g, p, m); else if (displaced(p)) displaceStone(g, p, m);
  if (g.index) g = g.toNonIndexed();
  g.applyMatrix4(m);
  return g;
}

// a text panel on one face of a (possibly rotated) part: {text, color, bg, face, font, size, image}
const SIGN_TEX = {};
const IMAGES = {};   // picture URL -> loaded <img>, filled in init() before anything is built
function signPlane(p) {
  const [sx, sy, sz] = p.size, face = p.text.face || 'Front';
  const top0 = face === 'Top';
  const W0 = p.text.res || 512;   // res: sharper pictures for close-ups (book pages)
  const c = document.createElement('canvas'); c.width = W0; c.height = Math.max(8, Math.round(W0 * (top0 ? sz : sy) / sx));
  const g = c.getContext('2d');
  if (p.text.bg !== null) { g.fillStyle = css(p.text.bg || p.color || [255, 255, 255]); g.fillRect(0, 0, c.width, c.height); }
  if (p.text.image && IMAGES[p.text.image]) g.drawImage(IMAGES[p.text.image], 0, 0, c.width, c.height);   // a picture (photo, poster)
  const lines = p.text.text.split('\n'), fs = Math.min(c.height / (lines.length * 1.25), p.text.size || 90);
  g.font = p.text.font ? p.text.font.replace('{fs}', fs) : `900 ${fs}px "Source Sans 3", sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = css(p.text.color || [255, 255, 255]);
  lines.forEach((ln, i) => g.fillText(ln, c.width / 2, c.height / 2 + (i - (lines.length - 1) / 2) * fs * 1.15, c.width * 0.92));
  const sk = !p.text.text && p.text.image ? [p.text.image, c.width, c.height, p.text.bg, p.color].join('|') : null;   // the same picture many times (a street full of posters): one texture
  const tex = (sk && SIGN_TEX[sk]) || new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; if (sk) SIGN_TEX[sk] = tex;
  const back = face === 'Back', top = face === 'Top';
  const lit = p.text.screen;   // text.screen: a phone / tablet / monitor that lights itself: true colours day and night, right to the edge
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(sx * (lit ? 1 : 0.96), (top ? sz : sy) * (lit ? 1 : 0.92)), lit ? new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(lit, lit, lit), fog: false, polygonOffset: true, polygonOffsetFactor: -2 }) : new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8, transparent: p.text.bg === null, depthWrite: p.text.bg !== null, polygonOffset: true, polygonOffsetFactor: -2,
    emissive: p.text.glow ? 0xffffff : 0x000000, emissiveMap: p.text.glow ? tex : null, emissiveIntensity: p.text.glow || 0 }));   // text.glow: stained glass, glowing marks
  if (p.text.bend) {   // a book page: rises out of the gutter and falls away to the outer edge. bend = {h, s: -1 | 1 (the side of the spine it lies on), inv: the back of a leaf}
    const { h: bh, s: bs, inv } = p.text.bend, w = sx, bg = new THREE.PlaneGeometry(w, sz, p.text.burn ? 56 : 28, p.text.burn ? 72 : 1), bp = bg.attributes.position;
    for (let i = 0; i < bp.count; i++) { const u = 0.5 - (inv ? -1 : 1) * bs * bp.getX(i) / w; bp.setZ(i, (inv ? -1 : 1) * bh * (1 - Math.exp(-7 * u)) * (1 - 0.5 * u)); }
    bg.computeVertexNormals(); plane.geometry = bg;
  }
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(...(p.rot || [0, 0, 0]).map((d) => d * DEG), 'XYZ'));
  const off = new THREE.Vector3(0, top ? sy / 2 + 0.01 : 0, top ? 0 : (back ? 1 : -1) * (sz / 2 + 0.02)).applyQuaternion(q);
  plane.position.set(p.pos[0] + off.x, p.pos[1] + off.y, p.pos[2] + off.z);
  const faceRot = top ? new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, Math.PI)) : new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), back ? 0 : Math.PI);
  plane.quaternion.copy(q).multiply(faceRot);
  if (p.text.both) plane.material.side = THREE.DoubleSide;
  if (p.text.burn) { plane.userData.burn = burnable(plane.material, p.text.burn, plane.geometry.parameters.width, plane.geometry.parameters.height); plane.layers.enable(2); }   // burn.js
  if (p.text.glow || p.text.screen) plane.layers.enable(2);
  return plane;
}

// fresh snow on the ground (Terrain with snow: true): the snow picture and its lumps, repeated every few studs, sparkling a little
function snowGround(color) {
  const map = materialTexture('Snow', color).clone(); map.wrapS = map.wrapT = THREE.RepeatWrapping; map.needsUpdate = true;
  const b = materialBump('Snow', color)?.clone?.(); if (b) { b.wrapS = b.wrapT = THREE.RepeatWrapping; b.needsUpdate = true; }
  return new THREE.MeshStandardMaterial({ map, bumpMap: b || null, bumpScale: 1.4, roughness: 0.84, emissive: rgb(color.map((v) => v * 0.05)), ...(ROUGH ? { roughness: 1, roughnessMap: pbrMaps('Snow', color, null).orm } : {}) });
}
const wetKind = (mat) => (mat === 'Snow' || mat === 'WetSnow' ? 1 : mat === 'Ice' || mat === 'Metal' || mat === 'Gold' || mat === 'Shiny' ? 2 : 0), NOWET = new Set(['Neon', 'Glass', 'FrostGlass', 'ClearIce', 'Water', 'WaterFall', 'ForceField', 'Grass', 'MeltWater']);
function buildMap(scene, map) {
  const groups = new Map();
  const out = { glass: [], lamps: [] };
  clearLand(); for (const p of map.parts) if (p.shape === 'Terrain') addLand(p);
  for (const p of map.parts) if (p.name && p.name.startsWith('LampHead')) out.lamps.push(p.pos);
  for (const p of map.parts) {
    if (p.name === 'Baseplate') continue;
    if (map.displace && STONE.has(p.mat) && !p.flat) p.disp = map.displace;
    if (p.shape === 'Terrain') {   // displaced ground (trees.js)
      const m = new THREE.Mesh(terrainGeometry(p), p.snow ? snowGround(p.color) : p.plain ? new THREE.MeshStandardMaterial({ color: rgb(p.color), roughness: 1 }) : new THREE.MeshStandardMaterial({ map: groundTexture(p.color), normalMap: groundTexture(p.color, 'n'), normalScale: new THREE.Vector2(1.3, 1.3), roughness: 0.96 }));
      if (map.wet) wetten(m.material, p.snow ? 1 : 0);
      m.receiveShadow = true; m.userData.label = 'map#' + p.name; if (PBR) m.layers.enable(1); scene.add(m); continue;
    }
    if (p.shape === 'Sculpt') {   // sculpted trees, rocks, ruins ...: one mesh each, the geometry is shared
      const m = sculptPart(p, p.color); if (map.wet && !NOWET.has(p.mat)) wetten(m.material, wetKind(p.mat)); m.userData.label = 'map#' + p.name; m.castShadow = !p.noShadow && p.mat !== 'Neon'; m.receiveShadow = true;
      if (PBR && p.mat !== 'Neon') m.layers.enable(1); if (p.mat === 'Neon') m.layers.enable(2);
      scene.add(m); continue;
    }
    const cell = map.chunk ? `${Math.floor(p.pos[0] / map.chunk)},${Math.floor(p.pos[2] / map.chunk)}|` : '';   // map.chunk: one mesh per square, so sets that are out of view are not drawn at all
    const key = `${cell}${p.color.join(',')}|${p.mat}|${p.transp || 0}|${p.noShadow ? 1 : 0}|${p.dside ? 1 : 0}|${p.nofog ? 1 : 0}`;
    if (!groups.has(key)) groups.set(key, { p, geoms: [] });
    groups.get(key).geoms.push(partGeometry(p));
  }
  for (const { p, geoms } of groups.values()) {
    const mesh = new THREE.Mesh(mergeGeometries(geoms), p.mat === 'Water' ? waterMaterial(p.color, p.water) : p.mat === 'WaterFall' ? waterfallMaterial(p.color, p.water) : makeMaterial(p.color, p.mat, p.transp));
    if (map.wet && !NOWET.has(p.mat)) wetten(mesh.material, wetKind(p.mat));
    if (p.dside) mesh.material.side = THREE.DoubleSide;   // domes / barriers seen from inside too
    if (p.nofog) mesh.material.fog = false;               // the star sky: no fog greying it
    mesh.userData.label = 'map#' + p.color.map((c) => (c | 0).toString(16).padStart(2, '0')).join('') + '#' + p.mat;
    mesh.castShadow = !p.noShadow && !p.mat.endsWith('Glass') && p.mat !== 'ClearIce' && p.mat !== 'Water' && p.mat !== 'WaterFall' && !(PBR && (p.mat === 'Neon' || p.transp > 0.3));   // light sources and see-through things throw no shadow
    mesh.receiveShadow = true;
    if (PBR && !p.transp && p.mat !== 'Glass' && p.mat !== 'FrostGlass' && p.mat !== 'ClearIce' && !p.mat.startsWith('Water')) mesh.layers.enable(1);          // drawn in the depth pass first
    scene.add(mesh);
    if (p.mat === 'Glass' && !p.transp) out.glass.push(mesh);
    if (p.mat === 'Neon') { out.neon = (out.neon || []).concat(mesh); if (!(p.transp > 0.8)) mesh.layers.enable(2); }   // layer 2: everything that shines (the emissive pass)
  }
  buildFoliage(scene, map.foliage);   // instanced leaves, blossoms and grass
  // signs: parts with {text} get a text panel on one face (Studio: SurfaceGui + TextLabel)
  for (const p of map.parts) if (p.text) scene.add(signPlane(p));
  // spinning groups (map.spin: [{center, axis, rpm, parts}]): magic circles, orbiting runes. Parts are relative to the centre.
  out.spinners = [];
  for (const sp of map.spin || []) {
    const grp = new THREE.Group(); grp.position.set(...sp.center);
    const byKey = new Map();
    for (const p of sp.parts) { const key = `${p.color.join(',')}|${p.mat}|${p.transp || 0}`; if (!byKey.has(key)) byKey.set(key, { p, geoms: [] }); byKey.get(key).geoms.push(partGeometry(p)); }
    for (const { p, geoms } of byKey.values()) { const m = new THREE.Mesh(mergeGeometries(geoms), makeMaterial(p.color, p.mat, p.transp)); m.castShadow = false; if (p.mat === 'Neon' && !(p.transp > 0.8)) m.layers.enable(2); grp.add(m); }
    for (const p of sp.parts) if (p.text) grp.add(signPlane(p));
    scene.add(grp);
    out.spinners.push({ grp, axis: new THREE.Vector3(...(sp.axis || [0, 1, 0])).normalize(), rpm: sp.rpm || 4, tilt: sp.tilt || [0, 0, 0] });
  }
  // ambient particle fields (map.ambient: [{center, radius, height, n, color, size, speed}]): glowing motes drifting up and twinkling
  out.motes = []; out.flames = [];
  const moteTex = sparkleTexture(), flameTex = softDotTexture();
  for (const f of (map.ambient || []).filter((q) => q.kind === 'fire')) {   // a real fire: soft blobs rising fast, shrinking, yellow -> orange -> red
    const n = f.n || 26, R0 = rng(f.seed || Math.round(f.center[0] * 13 + f.center[2] * 7));
    for (let i = 0; i < n; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      s.layers.enable(2);
      s.userData = { c: f.center, r: (f.radius || 0.5) * Math.sqrt(R0()), a: R0() * 6.283, h: f.height || 2.2, ph: R0(), sp: (f.speed || 1.6) * (0.7 + R0() * 0.6), sz: (f.size || 0.9) * (0.7 + R0() * 0.6), wob: R0() * 9 };
      scene.add(s); out.flames.push(s);
    }
  }
  out.drips = [];
  for (const f of (map.ambient || []).filter((q) => q.kind === 'drip')) {    // glowing particles dripping down from a ring (a Sovereign's hem)
    const n = f.n || 60, R0 = rng(f.seed || Math.round(f.center[0] * 3 + f.center[2] * 5));
    for (let i = 0; i < n; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex, color: new THREE.Color(...(f.color || [255, 160, 80]).map((v) => v / 255)), transparent: true, depthWrite: false, fog: false }));   // normal blending: keeps its colour (additive washes to cream)
      const a = R0() * Math.PI * 2, r = (f.radius || 10) * (0.85 + R0() * 0.15);
      s.userData = { x: f.center[0] + Math.cos(a) * r, y0: f.center[1], z: f.center[2] + Math.sin(a) * r, h: f.height || 20, ph: R0(), sp: (f.speed || 3) * (0.6 + R0() * 0.8), sz: (f.size || 0.8) * (0.6 + R0() * 0.8), op: f.opacity ?? 0.9 };
      scene.add(s); out.drips.push(s);
    }
  }
  out.eyes = [];
  { const ec = document.createElement('canvas'); ec.width = 128; ec.height = 64; const eg = ec.getContext('2d'); const q = eg.createRadialGradient(64, 32, 0, 64, 32, 62); q.addColorStop(0, 'rgba(255,255,255,0.55)'); q.addColorStop(0.5, 'rgba(255,255,255,0.12)'); q.addColorStop(1, 'rgba(255,255,255,0)'); eg.fillStyle = q; eg.fillRect(0, 0, 128, 64);
    eg.fillStyle = '#fff'; eg.beginPath(); eg.moveTo(18, 26); eg.quadraticCurveTo(66, 8, 112, 40); eg.quadraticCurveTo(62, 54, 18, 26); eg.fill(); eg.globalCompositeOperation = 'destination-out'; eg.beginPath(); eg.ellipse(66, 31, 4.5, 14, 0, 0, 7); eg.fill();
    const et = new THREE.CanvasTexture(ec);
    for (const f of (map.ambient || []).filter((e) => e.kind === 'eyes')) {
      const gr = new THREE.Group(); gr.position.set(...f.at); gr.rotation.y = (f.yaw || 0) * DEG; const s = f.size || 0.5, R0 = rng(Math.round(f.at[0] * 31 + f.at[2] * 17));
      for (const sd of [-1, 1]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(s, s / 2), new THREE.MeshBasicMaterial({ map: et, color: new THREE.Color(...(f.color || [255, 150, 60]).map((v) => v / 255)), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide })); m.position.x = sd * s * (f.gap || 0.72); m.scale.x = -sd; m.layers.enable(2); gr.add(m); }
      gr.userData = { ph: R0() * 20, per: 5.5 + R0() * 5, on: 0.5 + 0.3 * R0() }; scene.add(gr); out.eyes.push(gr);
    } }
  for (const f of (map.ambient || []).filter((q) => q.kind !== 'fire' && q.kind !== 'drip' && q.kind !== 'eyes')) {
    const n = f.n || 60, R0 = rng(f.seed || 7);
    for (let i = 0; i < n; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: moteTex, color: new THREE.Color(...(f.color || [180, 210, 255]).map((v) => v / 255)), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      const a = R0() * Math.PI * 2, r = Math.sqrt(R0()) * (f.radius || 8);
      s.userData = { x: f.center[0] + Math.cos(a) * r, y0: f.center[1], z: f.center[2] + Math.sin(a) * r, h: f.height || 10, ph: R0(), sp: (f.speed || 0.6) * (0.6 + R0() * 0.8), sz: (f.size || 0.35) * (0.5 + R0()), wob: R0() * 6 };
      s.scale.setScalar(s.userData.sz); scene.add(s); out.motes.push(s);
    }
  }
  // always-on point lights (interiors): part field light {color, i, r}  (Studio: PointLight)
  out.flicker = [];
  for (const p of map.parts) if (p.light) { const L = new THREE.PointLight(new THREE.Color(...(p.light.color || [255, 220, 170]).map((v) => v / 255)), p.light.i || 30, p.light.r || 20, 1.2); L.position.set(p.pos[0], p.pos[1] - 0.6, p.pos[2]); if (p.light.zone) L.userData.zone = p.light.zone; L.userData.house = L.intensity; scene.add(L); if (p.light.flicker) out.flicker.push({ L, base: p.light.i || 30, ph: p.pos[0] * 0.7 + p.pos[2] * 1.3 }); }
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
  return out;
}

// ---------------------------------------------------------------- prop models (shared/models.json)
function buildModel(parts, colors = {}) {
  const group = new THREE.Group(), wings = [], lights = [], limbs = {};
  const col = (p) => (p.c ? (colors[p.c] || [200, 200, 200]) : p.color);
  const merged = new Map();   // untagged, unnamed parts with the same look become ONE mesh (a cake has 600 pieces: drawing them one by one is what made frames slow)
  const plain = (p) => p.shape !== 'Sculpt' && p.shape !== 'Bloom' && !p.name && !p.text && !p.transp && p.tag !== 'light' && p.tag !== 'wingL' && p.tag !== 'wingR' && !(p.tag && !p.pivot);
  for (const p of parts) if (plain(p)) {
    const pv = p.pivot || [0, 0, 0], key = [col(p).join(), p.mat, p.double ? 1 : 0, p.nofog ? 2 : p.noShadow ? 1 : 0, p.tag || '', p.tag ? pv.join() : ''].join('|');
    if (!merged.has(key)) merged.set(key, []);
    merged.get(key).push(partGeometry({ ...p, pos: p.tag && p.pivot ? [p.pos[0] - pv[0], p.pos[1] - pv[1], p.pos[2] - pv[2]] : p.pos }));
    p._mk = key;
  }
  const done = new Set();
  for (const p of parts) {
    if (plain(p)) { if (done.has(p._mk)) continue; done.add(p._mk); }
    const pv = p.pivot || [0, 0, 0];
    const q = { ...p, pos: p.tag && p.pivot ? [p.pos[0] - pv[0], p.pos[1] - pv[1], p.pos[2] - pv[2]] : p.pos };
    const m = p.shape === 'Bloom' ? bloomPart(q) : p.shape === 'Sculpt' ? sculptPart(q, col(p)) : new THREE.Mesh(plain(p) ? mergeGeometries(merged.get(p._mk).map((g) => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); return g; })) : partGeometry(q), makeMaterial(col(p), p.mat, p.transp));
    m.castShadow = !p.noShadow && !(PBR && p.mat === 'Neon'); m.receiveShadow = true;
    if (p.mat === 'Neon' && !(p.transp > 0.8)) m.layers.enable(2);
    if (p.nofog) { m.material = m.material.clone(); m.material.fog = false; m.castShadow = false; }
    if (p.double) m.material.side = THREE.DoubleSide;   // open shells (an umbrella canopy, a net bag) are seen from both sides
    let parent = group;
    if (p.tag === 'wingL' || p.tag === 'wingR') {
      const piv = new THREE.Group(); piv.position.set(...pv); piv.add(m); group.add(piv); parent = piv;
      wings.push({ piv, side: p.tag === 'wingL' ? -1 : 1, base: 0 });
    } else if (p.tag && p.pivot && p.tag !== 'light') {   // limbs: armL/armR/legL/legR/head... parts with one tag and pivot share a group
      const key = limbs[p.tag] && limbs[p.tag].userData.pv.join() !== pv.join() ? `${p.tag}@${pv.join()}` : p.tag;
      if (!limbs[key]) { const piv = new THREE.Group(); piv.position.set(...pv); piv.userData = { tag: p.tag, pv }; group.add(piv); limbs[key] = piv; }
      limbs[key].add(m); parent = limbs[key];
    } else group.add(m);
    if (p.name) { m.userData.part = p.name; m.userData.baseColor = col(p); }
    if (p.text) { const pl = signPlane({ ...q, color: col(p) }); parent.add(pl); }
    if (p.tag === 'light') lights.push(p.pos);
  }
  return { group, wings, lights, limbs };
}

// ---------------------------------------------------------------- sky: gradient + procedural cumulus
function buildSky(scene, sunDir) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { sunDir: { value: sunDir }, night: { value: 0 }, gold: { value: 0 }, red: { value: 0 }, time: { value: 0 }, eye: { value: new THREE.Vector3(0, 0.5, 0.86) }, rich: { value: 0 }, dawn: { value: 0 }, sunD: { value: new THREE.Vector3(0.8, 0.3, 0.3) }, veil: { value: 0 }, veilCol: { value: new THREE.Color(0.5, 0.6, 0.7) } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ',
    fragmentShader: `varying vec3 vP; uniform vec3 sunDir; uniform float night; uniform float gold; uniform float red; uniform float time; uniform vec3 eye; uniform float veil; uniform vec3 veilCol; uniform float rich; uniform float dawn; uniform vec3 sunD;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
        return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      float fbm(vec2 p){ float v=0.0, a=0.5; for(int i=0;i<6;i++){ v+=a*n(p); p*=2.03; a*=0.5; } return v; }
      // Series 117 Part 3: the sky a god looks down from. Black-red clouds winding round the eye of a storm, fire inside them, lightning running through (eye = where it turns)
      vec3 redSky(vec3 d){
        vec3 e = normalize(eye), ax = normalize(cross(vec3(0.0, 1.0, 0.0), e)), ay = cross(e, ax);
        vec2 q = vec2(dot(d, ax), dot(d, ay) * 1.25) / (0.42 + max(dot(d, e), 0.0));
        float r = length(q), hg = clamp(d.y, 0.0, 1.0), a = 2.1 / (r + 0.34) - time * 0.05 / (r + 0.3), ca = cos(a), sa = sin(a);
        vec2 w = mat2(ca, -sa, sa, ca) * q;
        float c1 = fbm(w * 2.3 + vec2(2.0, 5.0)), c2 = fbm(w * 5.6 + c1 * 2.0 + vec2(9.0, time * 0.03)), c = c1 * 0.62 + c2 * 0.38;
        float heart = exp(-r * r * 5.0), wide = exp(-r * 1.25);
        vec3 col = mix(vec3(0.42, 0.026, 0.024), vec3(0.10, 0.006, 0.014), pow(hg, 0.45));
        col += vec3(0.86, 0.075, 0.03) * (pow(1.0 - hg, 9.0) * 0.3 + wide * 0.24 + heart * 0.2);
        float dens = smoothstep(0.34, 0.60, c), rim = smoothstep(0.35, 0.44, c) * (1.0 - smoothstep(0.44, 0.55, c));
        float bolt = pow(max(0.0, sin(time * 2.3 + q.x * 1.5) * sin(time * 3.7 + 1.3)), 10.0) * smoothstep(0.52, 0.7, c2);
        float bulk = smoothstep(0.25, 0.75, c2);                                             // light and dark inside the clouds
        vec3 cl = mix(vec3(0.028, 0.003, 0.008), vec3(0.20, 0.012, 0.018), bulk * (0.35 + wide * 0.65)) + vec3(1.0, 0.2, 0.06) * bolt * 0.8;
        col = mix(col, cl, dens * 0.95) + vec3(1.0, 0.13, 0.04) * rim * (0.05 + wide * 0.38);
        return col;
      }
      // story 18: a fairytale night: deep blue, round stars of every size, the Milky Way, a big moon
      float stars(vec3 d, float s, float cut, float r0){ vec2 q = vec2(atan(d.z, d.x) * 57.3 * cos(asin(clamp(d.y, -0.999, 0.999))), asin(clamp(d.y, -0.999, 0.999)) * 57.3) * s, c = floor(q), f = fract(q); float k = h(c); if (k < cut) return 0.0; vec2 o = vec2(0.25) + 0.5 * vec2(h(c + 7.0), h(c + 19.0)); float e = length(f - o), tw = 0.75 + 0.25 * sin(time * (1.0 + 3.0 * h(c + 31.0)) + 40.0 * k); return (smoothstep(r0, 0.0, e) + 0.35 * smoothstep(r0 * 3.2, 0.0, e)) * (0.45 + 0.55 * h(c + 3.0)) * tw; }
      vec3 richNight(vec3 d, float hg){
        vec3 col = mix(vec3(0.085, 0.15, 0.33), vec3(0.012, 0.03, 0.12), pow(hg, 0.55)); float band = exp(-pow(dot(d, normalize(vec3(0.62, 0.5, -0.6))) * 3.4, 2.0)), dust = fbm(d.xz * 5.0 + d.y * 3.0);
        col += vec3(0.16, 0.17, 0.34) * band * smoothstep(0.25, 0.8, dust) * smoothstep(0.0, 0.3, d.y); float vis = smoothstep(0.03, 0.22, d.y);
        col += vec3(0.86, 0.92, 1.0) * vis * (stars(d, 0.55, 0.62, 0.05) * 1.1 + stars(d, 1.3, 0.55, 0.075) * (0.5 + 0.7 * band) + stars(d, 0.22, 0.72, 0.035) * 1.5);
        vec3 m = normalize(vec3(0.72, 0.42, -0.34)); float a = dot(d, m), disc = smoothstep(0.9982, 0.9986, a), crat = fbm((d - m).xy * 60.0 + 4.0); col += vec3(0.34, 0.42, 0.66) * (pow(max(a, 0.0), 90.0) * 0.5 + pow(max(a, 0.0), 12.0) * 0.16); col = mix(col, vec3(0.98, 0.97, 0.9) * (0.78 + 0.3 * crat), disc);
        float c = fbm(d.xz / (d.y + 0.16) * 1.5 + 3.0), dens = smoothstep(0.5, 0.78, c) * smoothstep(0.02, 0.16, d.y); return mix(col, vec3(0.10, 0.145, 0.28) + vec3(0.2, 0.23, 0.3) * pow(max(a, 0.0), 8.0), dens * 0.55);
      }
      // the sun coming up: gold at the horizon, pink above it, lavender and soft blue on top, clouds lit from below
      vec3 dawnSky(vec3 d, float hg){
        vec3 s = normalize(sunD); float a = max(dot(d, s), 0.0), w = 0.5 + 0.5 * dot(normalize(d.xz + 1e-4), normalize(s.xz)); vec3 col = mix(mix(vec3(0.98, 0.72, 0.58), vec3(1.0, 0.62, 0.34), w), vec3(0.94, 0.62, 0.66), smoothstep(0.0, 0.2, hg)); col = mix(col, vec3(0.64, 0.62, 0.86), smoothstep(0.12, 0.42, hg)); col = mix(col, vec3(0.32, 0.50, 0.84), smoothstep(0.35, 0.9, hg));
        vec2 uv = d.xz / (d.y + 0.14) * 1.9; float c = fbm(uv + vec2(5.1, 1.7)), dens = smoothstep(0.44, 0.7, c) * smoothstep(0.0, 0.1, d.y), lit = clamp(0.55 + (c - fbm(uv + vec2(5.1, 1.7) + s.xz * 0.12)) * 5.0, 0.0, 1.0); col = mix(col, mix(vec3(0.72, 0.5, 0.64), vec3(1.0, 0.82, 0.62), lit * (0.45 + 0.55 * w)), dens * 0.85);
        return col + vec3(1.0, 0.72, 0.36) * (pow(a, 10.0) * 0.26 + pow(a, 220.0) * 0.9);
      }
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
        vec3 ncol = mix(vec3(0.03,0.04,0.09), vec3(0.01,0.015,0.04), pow(hgt, 0.4));
        vec2 sg = floor(vec2(atan(d.z, d.x) * 180.0, d.y * 260.0));
        float st = step(0.9965, h(sg)) * smoothstep(0.02, 0.2, d.y);
        ncol += vec3(0.85,0.9,1.0) * st * (0.6 + 0.4 * h(sg + 3.0));
        float moon = smoothstep(0.9993, 0.9996, dot(d, normalize(sunDir)));
        ncol += vec3(0.9,0.93,1.0) * moon + vec3(0.25,0.3,0.45) * pow(max(dot(d, normalize(sunDir)), 0.0), 60.0) * 0.4;
        vec3 gcol = vec3(dot(col, vec3(0.3, 0.55, 0.15))) * vec3(1.32, 0.98, 0.42) + vec3(0.06, 0.03, 0.0);   // the gold storm: heavy yellow clouds
        col = mix(col, gcol, gold);
        col = mix(col, ncol, night);
        if (rich > 0.001) col = mix(col, richNight(d, hgt), rich);
        if (dawn > 0.001) col = mix(col, dawnSky(d, hgt), dawn);
        if (red > 0.001) col = mix(col, redSky(d) * (1.0 - 0.45 * night), red);
        if (veil > 0.001) col = mix(col, veilCol * (0.88 + 0.24 * smoothstep(-0.05, 0.7, d.y)), veil);   // a snowstorm: no sky, only the colour of the snow in the air
        gl_FragColor = vec4(col, 1.0);
      }`,
  });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), mat);
  scene.add(sky);
  return mat;
}

// ---------------------------------------------------------------- faces (classic catalog-style)
const faceTex = new Map();
function getFaceTex(style, kind, talk = 0) {
  const key = style + '_' + kind + '_' + talk;
  if (!faceTex.has(key)) {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    drawFace(c.getContext('2d'), style, kind, 256, talk);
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

// a lock of hair: a tapered, gently curved strand (root at y -0.5, full width; tip at y +0.5, a point), bent toward +Z by 'bend'
function lockGeometry(bend) {
  const key = 'lock' + bend;
  if (GEO_CACHE[key]) return GEO_CACHE[key];
  // chunky like catalog hair: thick most of the way, then a soft rounded tip (never a needle point)
  const prof = [new THREE.Vector2(0, -0.5)];
  for (let k = 0; k <= 16; k++) {
    const u = k / 16, cap = u > 0.7 ? Math.sqrt(Math.max(0, 1 - ((u - 0.7) / 0.3) ** 2)) : 1;
    prof.push(new THREE.Vector2(Math.max(0.0001, 0.5 * (1 - 0.45 * u ** 1.4) * cap), -0.5 + u));
  }
  const g = new THREE.LatheGeometry(prof, 16);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) + 0.5; p.setZ(i, p.getZ(i) + bend * y * y); p.setX(i, p.getX(i) * (1 - 0.12 * y)); }
  g.computeVertexNormals();
  return (GEO_CACHE[key] = g);
}
const GEO_CACHE = {};
// sculpted hair (tools/hair_sculpt.py): one continuous mesh, packed as base64 (positions, normals, uvs, baked shade, indices)
const _hairMesh = new Map();
function hairMeshGeometry(h) {
  if (_hairMesh.has(h)) return _hairMesh.get(h);
  const raw = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
  const g = new THREE.BufferGeometry(), sh = raw(h.s, Uint8Array), col = new Float32Array(sh.length * 3);
  for (let i = 0; i < sh.length; i++) col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = sh[i] / 200;
  g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(raw(h.v, Int16Array), (x) => x / 8000), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(raw(h.n, Int8Array), (x) => x / 127), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(raw(h.uv, Uint16Array), (x) => x / 4000), 2));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setIndex(new THREE.BufferAttribute(raw(h.i, h.i16 ? Uint16Array : Uint32Array), 1));
  _hairMesh.set(h, g);
  return g;
}
function sculptMaterial(col, isHair) {   // satin, painted look of catalog hair: the shape does the work, the strands are only a hint
  const lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2], lift = isHair && lum < 60 ? (60 - lum) * 0.6 : 0;
  const m = new THREE.MeshPhysicalMaterial({ color: rgb(col.map((v) => Math.min(255, v + lift))).multiplyScalar(isHair ? 1.2 : 1.05), vertexColors: true, roughness: isHair ? 0.55 : 0.6, metalness: 0 });
  if (isHair) { hairMaterial(col); m.bumpMap = HAIR_TEX; m.bumpScale = 0.5; m.sheen = 0.5; m.sheenRoughness = 0.4; m.sheenColor = rgb(col.map((v) => Math.min(255, v * 1.4 + 40))); }
  return m;
}
// hair: a fine combed-strand texture (light and dark streaks) used as colour + bump, with a soft sheen - reads as hair, not plastic
let HAIR_TEX = null;
function hairMaterial(col, tone = 1) {
  if (!HAIR_TEX) {
    const c = document.createElement('canvas'); c.width = 128; c.height = 128; const g = c.getContext('2d');
    g.fillStyle = '#bdbdbd'; g.fillRect(0, 0, 128, 128);
    let seed = 7; const R = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let k = 0; k < 260; k++) {
      const x = R() * 128, w = 0.6 + R() * 1.6, v = Math.floor(120 + R() * 135);
      g.strokeStyle = `rgba(${v},${v},${v},${0.35 + R() * 0.5})`; g.lineWidth = w; g.beginPath();
      g.moveTo(x, -4); g.bezierCurveTo(x + (R() - 0.5) * 8, 40, x + (R() - 0.5) * 8, 90, x + (R() - 0.5) * 6, 132); g.stroke();
    }
    HAIR_TEX = new THREE.CanvasTexture(c); HAIR_TEX.wrapS = HAIR_TEX.wrapT = THREE.RepeatWrapping; HAIR_TEX.repeat.set(3, 1); HAIR_TEX.anisotropy = 8;
  }
  // very dark hair is lifted a little so its strands and shine still read (pure black hair renders as a flat blob)
  const lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2], lift = lum < 60 ? (60 - lum) * 0.9 : 0;
  const c = rgb(col.map((v) => Math.min(255, v + lift))).multiplyScalar(1.25 * tone);
  const sh = rgb(col.map((v) => Math.min(255, v * 1.6 + 70)));
  return new THREE.MeshPhysicalMaterial({ color: c, map: HAIR_TEX, bumpMap: HAIR_TEX, bumpScale: 1.6, roughness: 0.42, metalness: 0.0,
    sheen: 1.0, sheenColor: sh, sheenRoughness: 0.32, clearcoat: 0.35, clearcoatRoughness: 0.38 });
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

const _layerMats = new Map();
let SOAK = null;   // while a wet character (spec.wet) is being built: their own {value}
const soak = (m, kind = 0) => { if (SOAK) wetten(m, kind, SOAK); return m; };
const clothRep = (L) => [1, 2, 4][Math.min(2, Math.floor(Math.max(...L.size) * 1.01))];   // bigger pieces repeat the weave more often
function layerMaterial(L) {
  if (PBR && L.glass) return glassMaterial(L.c, 0.5);
  const key = JSON.stringify([L.c, L.fabric, L.fabric ? L.size : 0, L.rep || 0, L.glow || 0, L.img || '', L.solid ? 1 : 0, ROUGH && !L.img ? clothRep(L) : 0, SOAK ? SOAK.id : 0]);
  if (_layerMats.has(key)) return _layerMats.get(key);
  let mat;
  if (L.img) {   // a picture on a flat decal (transparent PNG): Path marks on skin, enamel badges. glow lights it from inside.
    const t = new THREE.Texture(IMAGES[L.img]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true;
    mat = new THREE.MeshStandardMaterial({ map: t, transparent: !L.solid, alphaTest: L.solid ? 0 : 0.03, depthWrite: !!L.solid, roughness: L.solid ? 0.88 : L.shiny ? 0.35 : 0.7,   // solid: a whole printed shirt or sleeve, not a sticker
      metalness: L.shiny ? 0.3 : 0,
      emissive: L.glow ? 0xffffff : 0x000000, emissiveMap: L.glow ? t : null, emissiveIntensity: L.glow || 0, polygonOffset: !L.solid, polygonOffsetFactor: -2 });
    if (L.solid) soak(roughen(mat, 'Cloth', 4));
    _layerMats.set(key, mat);
    return mat;
  }
  if (L.fabric) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 128;
    fabricSwatch(cv, L.fabric, 7);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
    if (L.rep) t.repeat.set(...L.rep); else t.repeat.set(Math.max(0.5, Math.max(L.size[0], L.size[2]) / 2), Math.max(0.5, L.size[1] / 2));   // rep: how often the print repeats (round skirts)
    mat = new THREE.MeshStandardMaterial({ map: t, roughness: 0.85 });
  } else mat = new THREE.MeshStandardMaterial({ color: rgb(L.c || [200, 200, 200]), roughness: L.shiny ? 0.3 : 0.8, metalness: L.shiny ? 0.6 : 0,
    emissive: L.glow ? rgb(L.c || [200, 200, 200]) : 0x000000, emissiveIntensity: L.glow || 0 });   // glow: emblems / marks that light up (Studio: Neon)
  if (!L.shiny && !L.glow && L.shape !== 'ball') soak(roughen(mat, 'Cloth', clothRep(L)));
  _layerMats.set(key, mat);
  return mat;
}
let soakId = 0;
function buildActor(spec, hairStyles, seed) {
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  const clothes = makeClothingCanvases(spec, seed); SOAK = ROUGH && spec.wet !== undefined ? { value: spec.wet, id: ++soakId } : null; root.userData.soak = SOAK;
  const upperMat = soak(roughen(new THREE.MeshStandardMaterial({ map: texFromCanvas(clothes.upper), roughness: 0.75 }), 'Skin', 4));
  const legMat = soak(roughen(new THREE.MeshStandardMaterial({ map: texFromCanvas(clothes.legs), roughness: 0.75 }), 'Skin', 4));
  const mesh = (geo, mat) => { const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; return m; };

  const torsoPivot = new THREE.Group(); torsoPivot.position.y = 2; body.add(torsoPivot);
  const torso = mesh(templateBox(2, 2, 1, REG.torso), upperMat); torso.position.y = 1; torsoPivot.add(torso); torso.userData.part = 'body:torso';

  const neck = new THREE.Group(); neck.position.y = 2; torsoPivot.add(neck);
  const head = new THREE.Group(); head.position.y = 0.62; neck.add(head);
  const headMesh = mesh(classicHeadGeometry(), soak(roughen(new THREE.MeshStandardMaterial({ color: rgb(spec.headColor || spec.skin), roughness: 0.6 }), 'Skin', 2)));   // headColor: a face that turned red
  head.add(headMesh);
  headMesh.updateMatrixWorld(true);
  const decal = new DecalGeometry(headMesh, new THREE.Vector3(0, 0, -0.6), new THREE.Euler(0, Math.PI, 0), new THREE.Vector3(1.0, 1.0, 0.7));
  const faceMat = new THREE.MeshStandardMaterial({ map: getFaceTex(spec.faceStyle || 'classic', spec.face || 'smile'), transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -4, depthWrite: false });
  head.add(new THREE.Mesh(decal, faceMat));
  for (const h of hairStyles[spec.hair] || []) {
    const col = h.c === 'hair' ? spec.hairColor : h.c === 'hair2' ? (spec.hairColor2 || spec.hairColor) : h.c === 'hat' ? (spec.hatColor || spec.hairColor) : h.c;
    if (h.shape === 'mesh') { const m = mesh(hairMeshGeometry(h), soak(roughen(sculptMaterial(col, h.c !== 'hat' && !h.plain), h.c === 'hat' || h.plain ? 'Cloth' : 'Hair', 2))); if (h.noShadow) m.castShadow = false; head.add(m); continue; }
    const geo = h.shape === 'ball' ? new THREE.SphereGeometry(0.5, 28, 18) : h.shape === 'cyl' ? new THREE.CylinderGeometry(0.5 * (h.taper ?? 1), 0.5, 1, 28)
      : h.shape === 'lock' ? lockGeometry(h.bend ?? 0.25) : h.shape === 'wedge' ? wedgeGeometry(1, 1, 1) : new THREE.BoxGeometry(1, 1, 1);
    const isHair = h.c === 'hair' || h.c === 'hair2';
    const m = mesh(geo, isHair && !h.plain ? hairMaterial(col, h.tone ?? 1) : new THREE.MeshStandardMaterial({ color: rgb(col), roughness: 0.7 }));
    m.scale.set(...h.size); m.position.set(...h.pos);
    if (h.rot) m.rotation.set(...h.rot.map((d) => d * DEG));
    if (h.noShadow) m.castShadow = false; // brims/visors: keep the face readable
    head.add(m);
  }
  const limb = (parent, x, y, reg, mat) => {
    const piv = new THREE.Group(); piv.position.set(x, y, 0); parent.add(piv);
    // arms 0.98 deep (small children are scaled down, so 0.99 was not enough for them): their front/back never share the torso's plane where a swung arm dips into it
    const m = mesh(parent === body ? templateBox(0.98, 2, 0.98, reg) : templateBox(1, 2, 0.98, reg), mat); piv.add(m); m.userData.part = 'body:' + (reg === REG.right ? 'R' : 'L') + (parent === body ? 'leg' : 'arm');
    return { piv, m };
  };
  // R6 joints: shoulders 0.5 below the top of the torso, hips at the bottom of the torso
  const rA = limb(torsoPivot, 1.5, 1.5, REG.right, upperMat); rA.m.position.y = -0.5;
  const lA = limb(torsoPivot, -1.5, 1.5, REG.left, upperMat); lA.m.position.y = -0.5;
  const rL = limb(body, 0.5, 2, REG.right, legMat); rL.m.position.y = -1;
  const lL = limb(body, -0.5, 2, REG.left, legMat); lL.m.position.y = -1;
  if (spec.legless) rL.m.visible = lL.m.visible = false;   // floats: no legs under the robe (spec.float, spec.mist)

  // 3D layered clothing (spec.layers): pieces fixed to a body part, so they move with it, like Roblox layered clothing /
  // welded accessories. on: torso | rarm | larm | rleg | lleg | head | hips (hips = the waist, doesn't swing with a leg).
  // Each: { on, shape: block|ball|cyl|wedge, size, pos (from that part's centre; front = -Z), rot (deg), c: [r,g,b] or
  //         fabric: { color, color2, color3, pattern }, taper (cyl top radius ×), noShadow }
  if (spec.layers && spec.layers.length) {
    const hips = new THREE.Group(); hips.position.y = 2; body.add(hips);
    const parents = { torso, rarm: rA.m, larm: lA.m, rleg: rL.m, lleg: lL.m, head, hips };
    for (const L of spec.layers) {
      let geo;
      if (L.shape === 'drape') {   // a print that follows a round sculpted shirt (a belly): size = width, height, depth of the stamp, pos = its middle; over: the sculpted piece {ref, refI}
        const base = new THREE.Mesh(hairMeshGeometry(hairStyles[L.over.ref][L.over.refI ?? 0])); base.updateMatrixWorld(true);
        const dm = new THREE.Mesh(new DecalGeometry(base, new THREE.Vector3(...L.pos), new THREE.Euler(0, Math.PI, 0), new THREE.Vector3(...L.size)), layerMaterial(L));
        dm.receiveShadow = true; dm.userData.part = 'layer' + spec.layers.indexOf(L) + ':' + L.on + ':drape'; (parents[L.on] || torso).add(dm); continue;
      }
      if (L.shape === 'ball') geo = new THREE.SphereGeometry(0.5, 24, 16);
      else if (L.shape === 'cyl') geo = new THREE.CylinderGeometry(0.5 * (L.taper ?? 1), 0.5, 1, 28);
      else if (L.shape === 'wedge') geo = wedgeGeometry(1, 1, 1);
      else if (L.shape === 'torus') geo = new THREE.TorusGeometry(0.5, L.tube ?? 0.1, 14, L.seg || 44, (L.arc ?? 360) * DEG);   // a ring in the XY plane: goggles, scarves
      else if (L.shape === 'mesh') geo = hairMeshGeometry(L.ref ? hairStyles[L.ref][L.refI ?? 0] : L);   // sculpted cloth (tools/hair_sculpt.py, sdf_sculpt.py), size [1, 1, 1]; ref: a mesh kept in shared/hair.json
      else if (L.shape === 'decal') { geo = new THREE.PlaneGeometry(1, 1); geo.rotateY(Math.PI); }   // faces -Z (the part's front) before rot; size z unused
      else geo = new THREE.BoxGeometry(1, 1, 1);
      const m = mesh(geo, L.baked ? soak(roughen(sculptMaterial(L.c, L.baked === 'hair'), L.baked === 'hair' ? 'Hair' : 'Cloth', 2)) : layerMaterial(L));   // baked: a sculpted piece (tools/sdf_sculpt.py) with its own painted shading; 'hair' = combed strands (fur)
      m.userData.part = 'layer' + spec.layers.indexOf(L) + ':' + L.on + ':' + (L.shape || 'block');
      m.scale.set(...L.size); m.position.set(...L.pos);
      if (L.rot) m.rotation.set(...L.rot.map((d) => d * DEG));
      if (L.noShadow || L.shape === 'decal') m.castShadow = false;
      if (L.glow >= 0.4) m.layers.enable(2);
      if (L.emit) {   // a glowing mark or gem that lights the arm, the clothes and the wall next to it: {i, r, out: studs in front of it}
        const pl = new THREE.PointLight(rgb(L.emit.c || L.c || [255, 255, 255]), L.emit.i, L.emit.r || 6, 1.4); pl.position.set(L.pos[0], L.pos[1], L.pos[2] - (L.emit.out ?? 0.7)); (parents[L.on] || torso).add(pl);
      }
      (parents[L.on] || torso).add(m);
    }
  }
  if (spec.statue) {   // a solid-metal statue of the character (story 09's gold mayor): every part one polished metal, face engraved
    // polished cast gold: full metal, gold reflectance, fine casting streaks; its envMap is swapped for a live reflection of
    // the scene around it (statue cube camera, set up after the actors), so its faces mirror the square, the sky, the people
    // cast, not plastic: every block gets rounded (bevelled) edges that catch light and dark, and a faint hammered surface
    // (bump noise) breaks the reflections up across the big flat faces
    const sc = spec.statue === true ? [242, 162, 40] : spec.statue;
    const metal = new THREE.MeshStandardMaterial({ color: rgb(sc), metalness: 1.0, roughness: 0.24, envMap: goldEnv(), envMapIntensity: 1.2, bumpMap: castBump(), bumpScale: 1.2 });
    root.traverse((o) => {
      if (!o.isMesh || o.material === faceMat) return;
      const g = o.geometry;
      if (g && g.type === 'BoxGeometry') { const { width: w, height: h, depth: d } = g.parameters; o.geometry = new RoundedBoxGeometry(w, h, d, 3, Math.min(w, h, d) * 0.16); }
      o.material = metal;
    });
    faceMat.color = rgb(sc.map((v) => v * 0.85));
    root.userData.statueMat = metal;
  }
  const nc = document.createElement('canvas'); nc.width = 512; nc.height = 192;
  const ntex = new THREE.CanvasTexture(nc); ntex.colorSpace = THREE.SRGBColorSpace;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: ntex, transparent: true }));
  sprite.position.y = 7.0; sprite.renderOrder = 10;
  body.add(sprite);
  const prop = mesh(new THREE.BoxGeometry(1.9, 1.5, 1.4), makeMaterial([190, 146, 98], 'Cardboard'));
  prop.position.set(0, 1.0, -1.3); prop.visible = false; torsoPivot.add(prop);
  SOAK = null;
  return { root, body, torsoPivot, neck, head, faceMat, rS: rA.piv, lS: lA.piv, rH: rL.piv, lH: lL.piv, sprite, ntex, nc, prop, spec, clothes, last: {} };
}

// ---------------------------------------------------------------- poses (approximating Roblox's R6 defaults)
function zeroPose() { return { rSx: 0, rSz: 0, lSx: 0, lSz: 0, rHx: 0, lHx: 0, neckX: 0, neckY: 0, leanX: 0, bob: 0, twist: 0, rootX: 0 }; }   // rootX: whole-body tilt (knocked down)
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
Object.assign(ANIMS, {
  carry: () => ({ ...CARRY }),
  hold: () => ({ rSx: 1.35, rSz: -0.1, neckX: 0.05 }),
  hold_side: (t) => ({ rSx: 0.22 + 0.04 * Math.sin(t * 5), rSz: 0.45, lSz: -0.12, neckX: -0.12 }),   // carrying something that hangs at the side (an upside-down umbrella catching coins)                     // one arm forward (flashlight)
  cradle: () => ({ rSx: 1.05, rSz: -0.55, lSx: 1.05, lSz: 0.55, neckX: -0.12 }),   // both forearms meet under an egg held against the belly
  sit_hold: () => ({ rHx: 1.5, lHx: 1.5, rSx: 1.05, rSz: -0.55, lSx: 1.05, lSz: 0.55, neckX: -0.05 }),   // sitting, hugging something in her lap
  point: () => ({ rSx: 1.57, neckY: -0.1 }),
  sit: () => ({ rHx: 1.5, lHx: 1.5, rSx: 0.35, lSx: 0.35, rSz: -0.15, lSz: 0.15 }),
  scared: (t) => { const j = Math.sin(t * 55) * 0.035; return { rSx: 0.55, lSx: 0.55, rSz: -0.35, lSz: 0.35, neckX: 0.12, twist: j, leanX: 0.05 + j }; },
  shiver: (t) => { const j = Math.sin(t * 60) * 0.04; return { twist: j, neckY: j * 2, rSz: 0.12, lSz: -0.12 }; },
  lookdown: () => ({ neckX: -0.42, leanX: -0.05 }),
  lookup: () => ({ neckX: 0.35 }),
  hug: () => ({ rSx: 1.3, lSx: 1.3, rSz: 0.6, lSz: -0.6 }),
  crouch: () => ({ rHx: 0.9, lHx: 0.9, leanX: -0.35, bob: -0.7, rSx: 0.6, lSx: 0.6 }),
  arms_out: () => ({ rSz: 1.4, lSz: -1.4 }),
  facepalm: () => ({ rSx: 2.2, rSz: 0.5, neckX: -0.3 }),
  nod: (t) => ({ neckX: -0.2 * Math.abs(Math.sin(t * 6)) }),
  headshake: (t) => ({ neckY: 0.35 * Math.sin(t * 9) }),
  dust: (t) => ({ rSx: 1.15, rSz: -0.2 + 0.35 * Math.sin(t * 9), neckX: -0.15 }),
  yell: () => ({ rSx: 1.9, rSz: 0.55, lSx: 1.9, lSz: -0.55, neckX: 0.15, leanX: 0.06 }),
  climb: (t) => { const c = Math.sin(t * 7); return { rSx: 2.7 + 0.35 * c, lSx: 2.7 - 0.35 * c, rHx: 0.6 + 0.5 * c, lHx: 0.6 - 0.5 * c }; },
  jump: () => ({ rSz: 2.6, lSz: -2.6, rHx: 0.4, lHx: -0.3 }),
  // story 05
  swing: (t) => { const u = Math.min(1, t / 0.45), k = u < 0.4 ? u / 0.4 : 1 - (u - 0.4) / 0.6;   // wind up over the head, then chop down
    return { rSx: lerp(2.9, 0.9, smooth(Math.min(1, Math.max(0, (u - 0.35) / 0.4)))) * (0.6 + 0.4 * Math.min(1, u * 3)), rSz: -0.15, lSx: 0.4, leanX: 0.12 * k, twist: 0.25 * (1 - u) }; },
  sleepdesk: () => ({ leanX: 0.75, neckX: -0.45, rSx: 1.6, rSz: 0.5, lSx: 1.6, lSz: -0.5, rHx: 1.5, lHx: 1.5 }),   // asleep on the desk (sitting)
  draw: (t) => ({ rSx: 1.2, rSz: -0.15 + 0.12 * Math.sin(t * 14), lSx: 0.9, lSz: 0.35, neckX: -0.35, leanX: 0.18, rHx: 1.5, lHx: 1.5 }),   // sitting, drawing
  wipe: (t) => { const r = Math.sin(t * 9), k = Math.min(1, t / 0.25);   // both forearms up to the eyes, rubbing in turn, head down, a sniff
    return { rSx: 2.72 * k, rSz: (-0.74 + 0.1 * r) * k, lSx: 2.72 * k, lSz: (0.74 + 0.1 * r) * k, neckX: -0.2, leanX: 0.06, bob: 0.06 * Math.abs(Math.sin(t * 6)) }; },
  sob: (t) => { const h = Math.abs(Math.sin(t * 7.5));   // crying: shoulders hunched and jerking with each sob, head dropping
    return { rSx: 0.25, lSx: 0.25, rSz: -0.18, lSz: 0.18, neckX: -0.28 - 0.1 * h, leanX: 0.1 + 0.05 * h, bob: 0.12 * h }; },
  sobrun: (t) => ({ neckX: -0.22 - 0.08 * Math.abs(Math.sin(t * 7.5)) }),
  hand_out: () => ({ rSx: 1.45, rSz: 0.12, neckX: -0.3 }),           // holds out his hand, looking at it
  colour_in: (t) => ({ rSx: 1.35, rSz: 0.35 + 0.15 * Math.sin(t * 12), lSx: 1.1, lSz: -0.25, neckX: -0.25 }),
  stomp_run: (t) => ({ leanX: 0.25 }),
  shrug: () => ({ rSz: 0.5, lSz: -0.5, rSx: 0.5, lSx: 0.5, neckX: -0.1 }),
  // story 09
  hang: (t) => { const k = Math.sin(t * 9); return { rSx: 2.95, lSx: 2.95, rSz: -0.12, lSz: 0.12, rHx: 0.35 * k, lHx: -0.35 * k, neckX: 0.28 }; },   // hanging by the arms, legs kicking
  hang_sack: (t) => { const k = Math.sin(t * 9); return { rSx: 2.9, lSx: 2.9, rSz: -0.42, lSz: 0.42, rHx: 0.4 * k, lHx: -0.4 * k, neckX: 0.32 }; },   // both hands up gripping a sack above the head, legs kicking
  reach_up: (t) => { const k = Math.sin(t * 7); return { rSx: 2.8, lSx: 2.8, rSz: -0.28, lSz: 0.28, rHx: 0.25 * k, lHx: -0.25 * k, neckX: 0.4 }; },   // hanging on to someone above
  count: (t) => ({ rSx: 1.15 + 0.18 * Math.max(0, Math.sin(t * 12)), rSz: -0.12, lSx: 1.0, lSz: 0.3, neckX: -0.38 }),   // counting coins on the desk in front
  hold_up: (t) => ({ rSx: 1.9 + 0.08 * Math.sin(t * 3), lSx: 1.9 + 0.08 * Math.sin(t * 3), rSz: 0.22, lSz: -0.22, neckX: 0.3 }),   // holding something up to the sky (net, umbrella, bucket)
  flail: (t) => ({ rSz: 2.3 + 0.6 * Math.sin(t * 14), lSz: -2.3 - 0.6 * Math.sin(t * 14 + 1.1), rHx: 0.5 * Math.sin(t * 10), lHx: -0.5 * Math.sin(t * 10), neckX: 0.2 }),   // falling
  // story 06
  handhead: () => ({ rSx: 2.64, rSz: 0.0, neckX: -0.12 }),                     // rests a hand on top of someone's head (in front of him)
  tap: (t) => ({ rSx: 0.95 + 0.22 * Math.max(0, Math.sin(t * 10)), rSz: -0.08, neckX: -0.15 }),   // taps something with a cane
  smash: (t) => { const u = Math.min(1, t / 0.5), up = u < 0.55 ? u / 0.55 : 1 - (u - 0.55) / 0.45;   // both arms up over the head, then slam down
    return { rSx: 0.6 + 2.4 * up, lSx: 0.6 + 2.4 * up, rSz: -0.2, lSz: 0.2, leanX: 0.25 * (1 - up), neckX: -0.25 * (1 - up) }; },
  limp: (t) => { const k = Math.abs(Math.sin(t * 4.2)); return { leanX: 0.14 + 0.1 * k, twist: 0.08 * Math.sin(t * 4.2), rSx: 0.5, rSz: 0.1, neckX: -0.08 - 0.06 * k }; },
  slide: () => ({ rSx: 1.2, rSz: 0.05, leanX: 0.2, neckX: -0.2 }),             // pushes something across a counter
  uncork: (t) => ({ rSx: 1.0, rSz: -0.5, lSx: 1.3 + 0.5 * Math.min(1, t / 0.3), lSz: 0.5, neckX: -0.25 }),   // left hand pulls the cork
  shove: () => ({ rSx: 1.4, lSx: 1.4, rSz: 0.2, lSz: -0.2, leanX: 0.15 }),
  sweep: (t) => { const w = Math.sin(t * 5.2); return { rSx: 0.95 + 0.3 * w, lSx: 0.75 + 0.3 * w, rSz: -0.45, lSz: 0.4, leanX: 0.22, twist: 0.14 * w, neckX: 0.15 }; },   // pushing a broom across the floor
  punch: (t) => { const u = Math.min(1, t / 0.14), back = t < 0.5 ? 1 : Math.max(0, 1 - (t - 0.5) / 0.4); return { rSx: 1.6 * u * back + 0.3, rSz: -0.05, lSx: 0.45, lSz: 0.2, leanX: 0.18 * u * back, twist: -0.25 * u * back, rHx: -0.35, lHx: 0.35 }; },   // a straight right punch
  bow_aim: () => ({ lSx: 1.57, lSz: 0.05, rSx: 1.45, rSz: -0.5, twist: 0.3, neckX: -0.02, rHx: -0.15, lHx: 0.2 }),          // bow held out in the left hand, the right drawing the string
  trip: (t) => { const u = Math.min(1, t / 0.32); return { rootX: -1.48 * u, bob: 0.5 * u, rSx: 2.6 * u, lSx: 2.6 * u, rSz: -0.3, lSz: 0.3, neckX: -0.5 * u, rHx: -0.3 * u, lHx: 0.2 * u }; },   // falls flat on the face
  kneel: () => ({ rHx: 1.55, lHx: -0.2, bob: -1.0, leanX: 0.18, rSx: 0.6, lSx: 0.3, rSz: -0.15, lSz: 0.15, neckX: 0.2 }),   // down on one knee
  raise_mark: () => ({ rSz: 2.45, rSx: 0.2, neckY: -0.12, neckX: 0.08 }),   // right arm raised up and out to the side: the forearm mark faces the viewer
  brace: () => ({ rSx: 1.2, lSx: 1.2, rSz: 0.35, lSz: -0.35, leanX: -0.12, neckX: -0.2, bob: -0.2, rHx: -0.2, lHx: 0.25 }),   // flinching, arms up in front, head down
  hold_low: () => ({ rSx: 0.35, rSz: -0.05 }),                                   // holding something upright at the side (a broom)
  show_mark: () => ({ rSx: 1.9, rSz: -0.55, neckX: 0.25, neckY: -0.25 }),          // raises a hand, back of it to the face, looking at it
  shield_up: () => ({ rSx: 1.62, lSx: 1.62, rSz: -0.14, lSz: 0.14, leanX: 0.14, rHx: -0.3, lHx: 0.4, bob: -0.15, neckX: -0.05 }),   // both arms thrust forward holding a barrier, braced in a lunge
  knocked: (t) => { const u = Math.min(1, t / 0.4); return { rSx: 2.5, lSx: 2.2, rSz: 0.6, lSz: -0.6, leanX: -0.3 * u, rHx: 0.6, lHx: 0.25, neckX: 0.25, rootX: 0.75 * u }; },   // blown backwards off the feet
  // story 11
  bike: (t) => { const k = Math.sin(t * 9); return { rHx: 0.85 + 0.5 * k, lHx: 0.85 - 0.5 * k, rSx: 1.2, lSx: 1.2, rSz: -0.12, lSz: 0.12, leanX: -0.24, neckX: 0.2, bob: 0.03 * k, twist: 0.03 * k }; },   // pedalling hard, hands on the bars
  downed: () => ({ rootX: 1.5, bob: 0.52, rSx: 0.35, lSx: 0.15, rSz: 0.5, lSz: -0.6, rHx: 0.15, lHx: -0.1, neckX: -0.25 }),          // flat on the back on the ground       // slaps cash down on the counter
});

// ---------------------------------------------------------------- story evaluation (mirrors roblox/src/Timeline.lua)
function buildTracks(story) {
  const tracks = {};
  for (const [id, a] of Object.entries(story.actors)) {
    tracks[id] = { rides: [], segs: [{ t0: -1e9, t1: -1e9, p0: [a.start[0], a.start[1]], p1: [a.start[0], a.start[1]], y0: a.start[2], y1: a.start[2], h0: a.h || 0, h1: a.h || 0, walk: false }],
      anims: [], talks: [], faces: [{ t: -1e9, face: a.face || 'smile' }], nums: [{ t: -1e9, value: a.num, fx: null, color: a.num === 0 ? 'red' : 'white' }],
      props: [] };
  }
  const acts = [...story.actions].sort((a, b) => a.t - b.t);
  const lastPos = (tr) => { const s = tr.segs[tr.segs.length - 1]; return { p: s.p1, y: s.y1, t: s.t1, h: s.h1 }; };
  for (const a of acts) {
    const tr = tracks[a.actor];
    if (!tr) continue;
    if (a.a === 'walk') {
      const { p, h } = lastPos(tr);
      const dx = a.to[0] - p[0], dz = a.to[1] - p[1], dist = Math.hypot(dx, dz);
      const yaw = a.yaw ?? Math.atan2(-dx, -dz) / DEG; // look = (-sin y, 0, -cos y)
      tr.segs.push({ t0: a.t, t1: a.t + Math.max(dist, 0.01) / a.speed, p0: p, p1: a.to, y0: yaw, y1: yaw, h0: h, h1: a.h ?? h, walk: !a.arc, speed: a.speed, arc: a.arc || 0 });
    } else if (a.a === 'place') {
      tr.segs.push({ t0: a.t, t1: a.t, p0: a.pos, p1: a.pos, y0: a.yaw, y1: a.yaw, h0: a.h || 0, h1: a.h || 0, walk: false });
    } else if (a.a === 'turn') {
      const { p, y, h } = lastPos(tr);
      tr.segs.push({ t0: a.t, t1: a.t + (a.d || 0.3), p0: p, p1: p, y0: y, y1: a.yaw, h0: h, h1: h, walk: false });
    } else if (a.a === 'anim') tr.anims.push({ t0: a.t, t1: a.t + a.d, name: a.name, arms: !!a.arms, pose: a.pose || null, ramp: a.ramp || 0.15, snap: !!a.snap, cut: !!a.cut });   // snap: already in the pose on its first frame (a cut), no easing in   // pose: {rSx: 1.2, neckY: 0.8, ...}: only these joints, eased in over ramp seconds
   // arms: only the arms/neck (layer on a sit)
    else if (a.a === 'face') tr.faces.push({ t: a.t, face: a.face });
    else if (a.a === 'talk') tr.talks.push({ t: a.t, d: a.d || 1 });
    else if (a.a === 'grow') (tr.grows ||= []).push({ t: a.t, d: a.d || 0.01, to: a.to });   // a character gets bigger / smaller: to = their new scale
    else if (a.a === 'num') tr.nums.push({ t: a.t, value: a.value, fx: a.fx, color: a.color || 'white' });
    else if (a.a === 'prop') tr.props.push({ t: a.t, on: a.on });
    else if (a.a === 'drop') tr.props.push({ t: a.t, on: false, drop: true });
    else if (a.a === 'ride') tr.rides.push({ t: a.t, on: a.on, offset: a.offset || [0, 1.2, -1.3], yaw: a.yaw || 0 });
    else if (a.a === 'unride') tr.rides.push({ t: a.t, on: null });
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
  const h = lerp(seg.h0 || 0, seg.h1 || 0, u) + 4 * (seg.arc || 0) * u * (1 - u);   // arc > 0: a jump (up first, then falls)
  return { x, z, h, yaw, walking, walkDist: walking ? (t - seg.t0) * seg.speed : 0, speed: seg.speed || 0, walkT: t - seg.t0, walkEnd: seg.t1 };
}
const growScale = (tr, base, t) => { let s = base; for (const g of tr.grows || []) if (g.t <= t) { const u = clamp01((t - g.t) / g.d), k = u * u * (3 - 2 * u); s = lerp(s, g.to, k); } return s; };
const stepAt = (list, t) => { let r = list[0]; for (const e of list) if (e.t <= t) r = e; return r; };

// ---------------------------------------------------------------- captions: one word at a time
const CAPTION = { size: 84, y: 0.68, stroke: 9, shadow: [3, 6], font: '"Source Sans 3"', weight: 900 };
function drawCaption(g, cap, t) {
  if (!cap || !cap.text) return;
  const word = cap.text.replace(/\{[yrg]\}/g, '');
  const age = t - cap.t;
  const pop = age < 0.08 ? 1.1 - 0.1 * EASE.out(age / 0.08) : 1;
  const kS = W / 1080;   // smaller test renders get smaller words
  let size = CAPTION.size * kS;
  g.font = `${CAPTION.weight} ${size}px ${CAPTION.font}`;
  const w = g.measureText(word).width;
  if (w > W * 0.86) { size *= (W * 0.86) / w; g.font = `${CAPTION.weight} ${size}px ${CAPTION.font}`; }
  const cx = W / 2, cy = H * CAPTION.y;
  g.save();
  g.translate(cx, cy); g.scale(pop, pop); g.translate(-cx, -cy);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.save(); g.filter = 'blur(3px)'; g.fillStyle = 'rgba(0,0,0,0.75)';
  g.lineWidth = CAPTION.stroke * kS; g.strokeStyle = 'rgba(0,0,0,0.75)';
  g.strokeText(word, cx + CAPTION.shadow[0] * kS, cy + CAPTION.shadow[1] * kS); g.fillText(word, cx + CAPTION.shadow[0] * kS, cy + CAPTION.shadow[1] * kS);
  g.restore();
  g.lineWidth = CAPTION.stroke * kS; g.strokeStyle = '#000'; g.strokeText(word, cx, cy);
  g.fillStyle = cap.text.startsWith('{y}') ? '#ffe14d' : cap.text.startsWith('{r}') ? '#ff5a4a' : cap.text.startsWith('{g}') ? '#7dff6a' : '#fff';   // keyword colours
  g.fillText(word, cx, cy);
  g.restore();
}

function softDotTexture() {   // a soft round glow (flames, embers)
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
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
  const [story, hair0, sculpt, sculptSets] = await Promise.all([fetch('/' + storyPath).then((r) => r.json()), fetch('/shared/hair.json').then((r) => r.json()), fetch('/shared/sculpt.json').then((r) => (r.ok ? r.json() : {})), fetch('/shared/sculpt_sets.json').then((r) => (r.ok ? r.json() : {}))]);
  const hair = { ...hair0, ...sculpt, ...sculptSets }; SCULPTS = hair;   // sculpted masks, hoods and clothes have their own file (tools/sdf_sculpt.py)
  const map = await fetch(`/shared/maps/${story.map}.json`).then((r) => r.json());
  await document.fonts.load(`900 100px "Source Sans 3"`);
  const look = story.look || {};
  if (story.frame) [W, H] = story.frame;

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = look.exposure || 1.15;

  {   // the picture glass looks through: 40 % size is plenty (it is seen bent and tinted), and it saves most of the cost
    const T = THREE.WebGLRenderTarget.prototype, set0 = T.setSize;
    T.setSize = function (w, h, d) { if (this.texture && this.texture.generateMipmaps && this.samples === 4) { this.samples = 0; this._small = true; } return this._small ? set0.call(this, Math.ceil(w * 0.4), Math.ceil(h * 0.4), d) : set0.call(this, w, h, d); };
  }
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(new THREE.Color(...(look.fog || [0.78, 0.8, 0.82])), 120, 650);
  const sunDir = new THREE.Vector3(...(look.sunDir || [-0.55, 0.5, 0.67])).normalize();
  const skyMat = buildSky(scene, sunDir);
  const models = await fetch('/shared/models.json').then((r) => r.json()).catch(() => ({}));
  {
    const urls = new Set();
    const scan = (parts) => { for (const q of parts || []) if (q.text && q.text.image) urls.add(q.text.image); };
    for (const k in models) scan(models[k]);
    scan(map.parts);
    for (const s of story.shots || []) if (s.feed) urls.add(s.feed);
    for (const k in story.actors || {}) for (const L of story.actors[k].layers || []) if (L.img) urls.add(L.img);   // layer pictures (Path marks, badges)
    await Promise.all([...urls].map((u) => new Promise((res) => { const im = new Image(); im.onload = () => { IMAGES[u] = im; res(); }; im.onerror = res; im.src = u; })));
  }
  PBR = !!(map.pbr || look.pbr); ROUGH = PBR && !!(map.rough || map.wet || look.rough);
  const envs = PBR ? [skyEnvironment(renderer, sunDir, false), skyEnvironment(renderer, sunDir, true)] : null;
  if (envs) scene.environment = envs[0];
  const mapInfo = buildMap(scene, map);   // after the pictures are loaded: map signs draw them
  buildBlooms(scene, [...(map.blooms || []), ...(story.blooms || [])]);   // flowers that grow (bloom.js)

  const hemi = new THREE.HemisphereLight(0xcfe0ff, 0x6b6a4a, look.ambient || 0.9);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(new THREE.Color(...(look.sunColor || [1.0, 0.86, 0.68])), look.sun || 3.2);
  sun.castShadow = true;
  sun.shadow.mapSize.setScalar(look.shadow || 4096);   // quick checks use a small one (qa_story.py)
  sun.shadow.camera.left = -45; sun.shadow.camera.right = 45; sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
  sun.shadow.camera.near = 1; sun.shadow.camera.far = 300;
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2.5;
  if (PBR) { for (const k of ['left', 'bottom']) sun.shadow.camera[k] = -52; for (const k of ['right', 'top']) sun.shadow.camera[k] = 52; sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.04; }
  scene.add(sun); scene.add(sun.target);

  // ---- lighting presets (story actions {a:'light', preset, d}); 'day' is the story's look
  const dayFog = new THREE.Color(...(look.fog || [0.78, 0.8, 0.82]));
  const PRESETS = {
    day: { night: 0, sun: look.sun || 3.2, sunCol: new THREE.Color(...(look.sunColor || [1.0, 0.86, 0.68])), amb: look.ambient || 0.9, sky: new THREE.Color(0xcfe0ff), gnd: new THREE.Color(0x6b6a4a), fog: dayFog, near: 120, far: 650, exp: look.exposure || 1.15, lamps: 0, windows: 0 },
    dusk: { night: 0.45, sun: 1.6, sunCol: new THREE.Color(1.0, 0.55, 0.32), amb: 0.55, sky: new THREE.Color(0xb08fb8), gnd: new THREE.Color(0x3a3040), fog: new THREE.Color(0.45, 0.36, 0.42), near: 80, far: 420, exp: 1.1, lamps: 0.6, windows: 0.6 },
    night: { night: 1, sun: 1.7, sunCol: new THREE.Color(0.64, 0.74, 1.0), amb: 1.55, sky: new THREE.Color(0x7080c0), gnd: new THREE.Color(0x343a58), fog: new THREE.Color(0.10, 0.12, 0.22), near: 80, far: 380, exp: 1.42, lamps: 1, windows: 1 },
    // deep in a spooky forest: thick cold fog close to the camera, desaturated, heavy vignette, ground mist
    woods: { night: 1, sun: 0.9, sunCol: new THREE.Color(0.5, 0.62, 0.95), amb: 1.15, sky: new THREE.Color(0x4a6478), gnd: new THREE.Color(0x18241f), fog: new THREE.Color(0.05, 0.085, 0.09), near: 6, far: 62, exp: 1.38, lamps: 1, windows: 1, spook: 1 },
  };
  PRESETS.memory = { ...PRESETS.day, memory: 1, amb: (look.ambient || 0.9) * 0.9, exp: (look.exposure || 1.15) * 0.9 };   // warm sepia flashback
  PRESETS.nightin = { ...PRESETS.night, amb: 0.3, sun: 0.3, exp: 0.95 };   // indoors at night: the room's lamps do the work
  PRESETS.moon = { ...PRESETS.night, amb: 0.7, sun: 0.9, exp: 1.05 };       // a darker moonlit street than 'night'
  PRESETS.goldstorm = { ...PRESETS.day, gold: 1, sun: 1.7, sunCol: new THREE.Color(1.0, 0.8, 0.42), amb: 1.0, sky: new THREE.Color(0xf4cf6a), gnd: new THREE.Color(0x6a5a2a), fog: new THREE.Color(0.86, 0.72, 0.4), near: 50, far: 380, exp: 1.12 };   // story 09: yellow clouds raining gold
  PRESETS.goldnight = { ...PRESETS.moon, night: 0.68, gold: 1, sky: new THREE.Color(0x8a7650), fog: new THREE.Color(0.2, 0.16, 0.09), amb: 0.85, exp: 1.08 };   // the night under the gold storm: dark golden clouds, not a black sky
  PRESETS.winter = { ...PRESETS.day, sun: 2.6, sunCol: new THREE.Color(1.0, 0.94, 0.86), amb: 1.05, sky: new THREE.Color(0xdfe9f6), gnd: new THREE.Color(0xc2cad8) };   // a cold bright winter day: snow bounces light up
  PRESETS.snownight = { ...PRESETS.night, sun: 0.9, amb: 1.0, exp: 1.0, lamps: 0.18, gnd: new THREE.Color(0x3a4468), sky: new THREE.Color(0x5a6aa8) };   // a winter night: the snow glows blue under the moon
  PRESETS.thaw = { ...PRESETS.day, sun: 3.6, sunCol: new THREE.Color(1.0, 0.82, 0.58), amb: 0.95, sky: new THREE.Color(0xbfdcff), gnd: new THREE.Color(0xa8a890) };   // the warm front: hot yellow sun
  PRESETS.icein = { ...PRESETS.nightin, amb: 0.75, sun: 0.4, sky: new THREE.Color(0xa8c4e8), gnd: new THREE.Color(0x5a6a88), exp: 1.0 };   // Mrs. Holloway's freezing house: cold blue fill
  PRESETS.softday = { ...PRESETS.day, amb: 1.75, sun: 2.7 };   // daytime with more sky light: faces under big hair stay readable
  PRESETS.rainy = { ...PRESETS.day, night: 0.42, sun: 0.7, sunCol: new THREE.Color(0.8, 0.88, 1.0), amb: 1.7, sky: new THREE.Color(0x9fb0c8), gnd: new THREE.Color(0x505a68), fog: new THREE.Color(0.42, 0.48, 0.56), near: 20, far: 170, exp: 1.0 };   // a grey downpour
  PRESETS.latenight = { ...PRESETS.night, night: 0.94, sun: 0.75, amb: 0.5, exp: 1.0, lamps: 0.3, fog: new THREE.Color(0.05, 0.06, 0.13) };   // a sleeping street: dim lamps, blue moonlight, lit windows stand out
  // story 12: a warm low sun on the houses; a dim street lit by its party lights; sepia rooms that don't blow out
  PRESETS.sunset = { ...PRESETS.dusk, night: 0.16, sun: 2.5, sunCol: new THREE.Color(1.0, 0.6, 0.34), amb: 0.95, sky: new THREE.Color(0xffc9a0), gnd: new THREE.Color(0x5a4038), fog: new THREE.Color(0.9, 0.62, 0.46), near: 90, far: 480, exp: 1.02, lamps: 0, fill: 0.3 };
  PRESETS.hushnight = { ...PRESETS.latenight, sun: 0.62, amb: 0.42, exp: 0.98, lamps: 0.03, fill: 0.2 };
  PRESETS.memoryin = { ...PRESETS.memory, amb: 0.55, exp: 0.72 };
  // rooms with real window openings: low sun (or moon) coming in from +X, so the window bars fall across the floor
  PRESETS.hallday = { ...PRESETS.day, sun: 5.2, sunCol: new THREE.Color(1.0, 0.84, 0.62), sunDir: [0.78, 0.6, 0.18], amb: 0.62, sky: new THREE.Color(0xd8e2f4), gnd: new THREE.Color(0x7a6650), exp: 1.18, env: 0.4 };
  PRESETS.hallmoon = { ...PRESETS.nightin, sun: 2.0, sunCol: new THREE.Color(0.56, 0.68, 1.0), sunDir: [0.78, 0.6, 0.18], amb: 0.34, exp: 1.05, env: 0.12 };
  PRESETS.towerdim = { ...PRESETS.hallday, sun: 1.3, amb: 0.3, env: 0.16, exp: 1.0 };   // the same room when a cloud crosses the sun
  PRESETS.altarnight = { ...PRESETS.night, sun: 0.7, amb: 0.85, fill: 0.3, exp: 1.35, env: 0.16 };   // under the stars: the fires and the glowing mark do the work
  // Series 117 Part 3: the forest beyond the academy. Black trunks against a thin blue mist, the moon low behind them, almost no fill: whatever glows carries the picture
  PRESETS.forestnight = { ...PRESETS.night, sun: 3.4, sunCol: new THREE.Color(0.46, 0.62, 1.0), sunDir: [-0.5, 0.62, 0.6], amb: 1.25, sky: new THREE.Color(0x5a7cb0), gnd: new THREE.Color(0x1c2a2c), fog: new THREE.Color(0.075, 0.125, 0.2), near: 7, far: 62, exp: 1.3, env: 0.1, fill: 0.5, lamps: 0 };
  PRESETS.forestdark = { ...PRESETS.forestnight, fill: 0.1 };   // the same without the soft light on the camera: for shots past something close by (it would burn out)
  // the morning the sky turns red. redsky: the courtyard (looking at the castle); redback: behind the castle (looking back at it); redhall: indoors with real windows; redwood: the first trees, the burning sky behind
  PRESETS.redsky = { ...PRESETS.day, red: 1, eye: [0.02, 0.62, 0.78], sun: 1.6, sunCol: new THREE.Color(1.0, 0.46, 0.28), sunDir: [0.42, 0.62, -0.66], amb: 0.86, sky: new THREE.Color(0xd8685c), gnd: new THREE.Color(0x4a1c1c), fog: new THREE.Color(0.24, 0.028, 0.026), near: 80, far: 460, exp: 1.04, env: 0.1 };
  PRESETS.redback = { ...PRESETS.redsky, eye: [0.06, 0.55, -0.83], sun: 2.4, sunCol: new THREE.Color(1.0, 0.36, 0.2), sunDir: [-0.36, 0.5, -0.78], amb: 1.3, near: 60, far: 330 };
  PRESETS.redhall = { ...PRESETS.hallday, red: 1, house: 0.22, face: 0.26, sun: 6.0, sunCol: new THREE.Color(1.0, 0.24, 0.1), amb: 0.3, sky: new THREE.Color(0xd06a62), gnd: new THREE.Color(0x4a1e20), fog: new THREE.Color(0.2, 0.03, 0.03), exp: 1.1, env: 0.07 };
  PRESETS.redpass = { ...PRESETS.redhall, face: 0.15, amb: 0.2, house: 0.16 };                                                           // the dark side passage
  PRESETS.redgreat = { ...PRESETS.redhall, sun: 5.0, face: 0.3, house: 0.4 };                                                              // the great hall: five tall windows
  PRESETS.redwood = { ...PRESETS.redback, night: 0.35, sun: 3.6, sunDir: [-0.12, 0.3, -0.92], amb: 0.95, sky: new THREE.Color(0xa85a58), gnd: new THREE.Color(0x20181c), fog: new THREE.Color(0.26, 0.06, 0.035), near: 14, far: 125, exp: 1.12 };
  PRESETS.agofire = { ...PRESETS.night, sun: 1.0, sunCol: new THREE.Color(0.62, 0.72, 1.0), sunDir: [-0.42, 0.6, 0.55], amb: 0.36, sky: new THREE.Color(0x6a78a8), gnd: new THREE.Color(0x282c38), fog: new THREE.Color(0.06, 0.065, 0.1), near: 18, far: 110, exp: 1.2, fill: 0.25, env: 0.05 };   // the same night, dark enough for a fire to be the light
  PRESETS.agonight = { ...PRESETS.night, sun: 2.6, sunCol: new THREE.Color(0.62, 0.72, 1.0), sunDir: [-0.42, 0.6, 0.55], amb: 0.95, sky: new THREE.Color(0x6a78a8), gnd: new THREE.Color(0x282c38), fog: new THREE.Color(0.11, 0.12, 0.18), near: 22, far: 130, exp: 1.3, fill: 0.7, env: 0.1 };   // the last night of the seventh Path
  PRESETS.office = { ...PRESETS.nightin, red: 1, night: 0.6, eye: [0.06, 0.4, 0.9], sun: 3.4, sunCol: new THREE.Color(1.0, 0.3, 0.13), sunDir: [-0.34, 0.5, 0.8], amb: 0.5, sky: new THREE.Color(0xb07a86), gnd: new THREE.Color(0x3a2830), fog: new THREE.Color(0.2, 0.05, 0.04), near: 60, far: 330, exp: 1.12, env: 0.12 };   // Mr Sable's office: candles, and the red morning through the window
  PRESETS.officeblast = { ...PRESETS.office, sun: 6.6, sunCol: new THREE.Color(1.0, 0.44, 0.14), sunDir: [0.06, 0.24, -0.96], sunZ: 101.6, amb: 0.34, sky: new THREE.Color(0xd06a48), house: 0.35, face: 0.12, exp: 0.9 };   // the light coming through the broken door
  // story 15 Missing Posters: a hazy autumn morning in a small town; its street at night; Ren's bedroom (the moon through his window, one lamp); the hallway outside his door; Goldie's treehouse; inside the hat
  PRESETS.postday = { ...PRESETS.day, sun: 2.9, sunCol: new THREE.Color(1.0, 0.84, 0.64), sunDir: [0.5, 0.52, 0.5], amb: 1.0, sky: new THREE.Color(0xd2dae6), gnd: new THREE.Color(0x7a6448), fog: new THREE.Color(0.74, 0.72, 0.7), near: 46, far: 300, exp: 1.08 };
  PRESETS.postnight = { ...PRESETS.latenight, night: 1, sun: 1.5, sunCol: new THREE.Color(0.5, 0.64, 1.0), sunDir: [-0.42, 0.62, 0.5], amb: 0.62, lamps: 0.42, windows: 0.4, fog: new THREE.Color(0.06, 0.075, 0.14), near: 24, far: 190, exp: 1.12, env: 0.1, fill: 0.16 };
  PRESETS.bednight = { ...PRESETS.nightin, sun: 2.7, sunCol: new THREE.Color(0.42, 0.58, 1.0), sunDir: [0.16, 0.46, 0.86], amb: 0.56, sky: new THREE.Color(0x7c8cc0), gnd: new THREE.Color(0x4a3a3a), fog: new THREE.Color(0.05, 0.06, 0.12), near: 40, far: 200, exp: 1.06, env: 0.07, lamps: 0.3, fill: 0.09 };
  PRESETS.postrain = { ...PRESETS.rainy, sun: 0.3, amb: 1.0, night: 0.25, fog: new THREE.Color(0.3, 0.35, 0.42), near: 30, far: 190, exp: 0.95, fill: 0.3 };
  PRESETS.hallnight = { ...PRESETS.nightin, fill: 0.1, sun: 0.3, amb: 0.26, sky: new THREE.Color(0xa88878), gnd: new THREE.Color(0x3a2a28), exp: 1.1, env: 0.1 };
  PRESETS.hidenight = { ...PRESETS.nightin, fill: 0.1, sun: 2.4, sunCol: new THREE.Color(0.46, 0.62, 1.0), sunDir: [-0.3, 0.5, 0.8], amb: 0.34, sky: new THREE.Color(0x6a80b4), gnd: new THREE.Color(0x3a3028), fog: new THREE.Color(0.05, 0.085, 0.13), near: 16, far: 90, exp: 1.18, env: 0.1 };
  PRESETS.hatdeep = { ...PRESETS.nightin, sun: 0, amb: 0.62, sky: new THREE.Color(0xc49a88), gnd: new THREE.Color(0x3c2466), fog: new THREE.Color(0.016, 0.008, 0.034), near: 26, far: 110, exp: 1.2, env: 0.05, fill: 0.08 };
  // story 16 Food Tastes Like the Cook's Feelings: the sunny cafeteria; the same room full of tears (cold, grey); the kitchen at five in the morning; Ren's kitchen at night; Grandma's kitchen; the parking garage; the hospital room by day and in the evening
  PRESETS.lunchday = { ...PRESETS.hallday, sun: 4.4, sunCol: new THREE.Color(1.0, 0.86, 0.64), sunDir: [0.34, 0.56, 0.76], amb: 0.95, sky: new THREE.Color(0xf0ece2), gnd: new THREE.Color(0x9a8468), exp: 1.1, env: 0.3, fill: 0.55 };
  PRESETS.lunchsad = { ...PRESETS.lunchday, sun: 0.9, sunCol: new THREE.Color(0.7, 0.8, 1.0), amb: 0.92, sky: new THREE.Color(0xa8bcd8), gnd: new THREE.Color(0x5a6070), fog: new THREE.Color(0.42, 0.48, 0.58), exp: 1.02, env: 0.22, fill: 0.42 };
  PRESETS.dawnkitchen = { ...PRESETS.nightin, sun: 2.4, sunCol: new THREE.Color(0.55, 0.68, 1.0), sunDir: [-0.24, 0.42, -0.86], amb: 0.5, sky: new THREE.Color(0x8494c4), gnd: new THREE.Color(0x4a4038), fog: new THREE.Color(0.12, 0.15, 0.25), near: 40, far: 220, exp: 1.12, env: 0.12, fill: 0.14 };
  PRESETS.homenight = { ...PRESETS.nightin, sun: 1.2, sunCol: new THREE.Color(0.5, 0.64, 1.0), sunDir: [0.2, 0.5, 0.84], amb: 0.42, sky: new THREE.Color(0x8890b8), gnd: new THREE.Color(0x4a3c34), exp: 1.1, env: 0.1, fill: 0.14 };
  PRESETS.granday = { ...PRESETS.lunchday, sunDir: [0.3, 0.5, 0.8], amb: 1.05, sky: new THREE.Color(0xfff0d8) };
  PRESETS.garage = { ...PRESETS.nightin, sun: 0, amb: 1.15, sky: new THREE.Color(0xa8c0b4), gnd: new THREE.Color(0x4a4e4c), fog: new THREE.Color(0.1, 0.13, 0.12), near: 24, far: 90, exp: 1.12, env: 0.2, fill: 0.4 };
  PRESETS.wardday = { ...PRESETS.lunchday, sun: 3.6, sunDir: [0.82, 0.46, -0.1], amb: 1.0, sky: new THREE.Color(0xe8f0f4), gnd: new THREE.Color(0x90a0a4), exp: 1.06 };
  PRESETS.warddusk = { ...PRESETS.lunchday, sun: 4.2, sunCol: new THREE.Color(1.0, 0.62, 0.36), sunDir: [0.86, 0.3, -0.12], amb: 0.62, sky: new THREE.Color(0xd8b8b0), gnd: new THREE.Color(0x6a6470), fog: new THREE.Color(0.8, 0.56, 0.42), exp: 1.08, env: 0.22, fill: 0.3 };
  // story 17 One Hug: a glittering winter day; the grey hour before the storm; the blizzard at night (thick, white, lamps drowning in it); the same storm forty years ago and the sunrise after it; Ren's warm hall; his cold bedroom in the morning; Mr Finch's room without a fire
  PRESETS.snowday = { ...PRESETS.winter, sun: 2.5, sunCol: new THREE.Color(1.0, 0.89, 0.72), sunDir: [0.42, 0.46, 0.5], amb: 0.72, sky: new THREE.Color(0xb4ccee), gnd: new THREE.Color(0xa8b8d4), fog: new THREE.Color(0.8, 0.87, 0.95), near: 70, far: 420, exp: 0.92, env: 0.26, fill: 0.5, wet: 1.0 };
  PRESETS.stormcoming = { ...PRESETS.snowday, sun: 1.3, sunCol: new THREE.Color(0.86, 0.9, 1.0), amb: 1.25, sky: new THREE.Color(0x9fb2cc), gnd: new THREE.Color(0x8c9ab2), fog: new THREE.Color(0.58, 0.65, 0.75), near: 30, far: 190, exp: 1.02, fill: 0.7, veil: 0.75, wet: 0.8 };
  PRESETS.blizzard = { ...PRESETS.snownight, sun: 0.9, sunCol: new THREE.Color(0.58, 0.7, 1.0), sunDir: [-0.4, 0.6, 0.5], amb: 0.95, sky: new THREE.Color(0x6f86b8), gnd: new THREE.Color(0x56648a), fog: new THREE.Color(0.3, 0.375, 0.52), near: 8, far: 58, exp: 1.08, env: 0.12, lamps: 0.6, windows: 1, fill: 0.34, veil: 1, wet: 0.35 };
  PRESETS.oldstorm = { ...PRESETS.blizzard, fog: new THREE.Color(0.34, 0.4, 0.52), near: 7, far: 46, lamps: 0, amb: 1.0, veil: 1, wet: 0.3 };
  PRESETS.oldsunrise = { ...PRESETS.snowday, sun: 4.0, sunCol: new THREE.Color(1.0, 0.62, 0.34), sunDir: [0.3, 0.2, 0.9], amb: 1.15, sky: new THREE.Color(0xf4c6b0), gnd: new THREE.Color(0x9a94b4), fog: new THREE.Color(0.96, 0.74, 0.6), near: 34, far: 240, exp: 1.0, fill: 0.8, veil: 0.35, wet: 1.15 };
  PRESETS.warmhall = { ...PRESETS.nightin, sun: 0.7, sunCol: new THREE.Color(0.55, 0.68, 1.0), sunDir: [-0.3, 0.5, -0.8], amb: 0.62, sky: new THREE.Color(0xf0cfa4), gnd: new THREE.Color(0x6a4a34), fog: new THREE.Color(0.2, 0.255, 0.37), near: 40, far: 160, exp: 1.08, env: 0.14, fill: 0.3, veil: 1, wet: 1.0 };
  PRESETS.coldmorning = { ...PRESETS.hallday, sun: 3.4, sunCol: new THREE.Color(0.84, 0.92, 1.0), sunDir: [0.3, 0.44, 0.84], amb: 0.86, sky: new THREE.Color(0xc4d8f0), gnd: new THREE.Color(0x7c86a0), exp: 1.04, env: 0.26, fill: 0.42, wet: 1.0 };
  PRESETS.finchnight = { ...PRESETS.nightin, sun: 2.6, sunCol: new THREE.Color(0.5, 0.64, 1.0), sunDir: [0.16, 0.44, -0.88], amb: 0.86, sky: new THREE.Color(0x8492c4), gnd: new THREE.Color(0x5a4a46), fog: new THREE.Color(0.16, 0.2, 0.3), near: 30, far: 120, exp: 1.12, env: 0.16, fill: 0.34, veil: 1, wet: 0.7 };
  // story 18 Kind Flowers: a fresh spring day; the night the flowers lead the way (they glow a little); sunrise behind Mr Moss's house; the classroom by day and swept at night; Ren's room at night; Mr Moss's room full of flowers
  PRESETS.kindday = { ...PRESETS.day, sun: 3.1, sunCol: new THREE.Color(1.0, 0.92, 0.78), sunDir: [-0.42, 0.62, 0.46], amb: 1.0, sky: new THREE.Color(0xcfe2f6), gnd: new THREE.Color(0x8c9a70), fog: new THREE.Color(0.78, 0.87, 0.95), near: 90, far: 420, exp: 0.98, env: 0.32, fill: 0.5, wet: 0.5 };
  PRESETS.kindnight = { ...PRESETS.latenight, night: 1, sun: 2.1, sunCol: new THREE.Color(0.5, 0.64, 1.0), sunDir: [-0.46, 0.6, 0.44], amb: 0.8, sky: new THREE.Color(0x6c84c0), gnd: new THREE.Color(0x36425c), lamps: 0.34, windows: 0.3, fog: new THREE.Color(0.07, 0.12, 0.27), near: 40, far: 280, exp: 1.18, env: 0.13, fill: 0.24, wet: 1.0, bloomGlow: 0.62, rich: 1 };
  PRESETS.kinddawn = { ...PRESETS.day, night: 0.06, sun: 3.3, sunCol: new THREE.Color(1.0, 0.68, 0.42), sunDir: [0.84, 0.34, 0.34], amb: 1.3, sky: new THREE.Color(0xf4cfc4), gnd: new THREE.Color(0x9a9080), fog: new THREE.Color(0.95, 0.74, 0.64), near: 90, far: 480, exp: 0.98, env: 0.26, fill: 1.0, lamps: 0, wet: 1.0, bloomGlow: 0.05, dawn: 1 };
  PRESETS.kindmorn = { ...PRESETS.kinddawn, sun: 3.4, sunCol: new THREE.Color(1.0, 0.8, 0.58), sunDir: [-0.5, 0.42, 0.62], amb: 1.25 };      // the same golden hour, the light on the front of his house and on all the faces
  PRESETS.kindclass = { ...PRESETS.lunchday, sun: 4.2, sunCol: new THREE.Color(1.0, 0.9, 0.72), sunDir: [-0.84, 0.5, 0.1], amb: 1.0 };
  PRESETS.classnight = { ...PRESETS.nightin, sun: 3.0, sunCol: new THREE.Color(0.46, 0.6, 1.0), sunDir: [-0.84, 0.5, 0.1], amb: 0.56, sky: new THREE.Color(0x7486b8), gnd: new THREE.Color(0x40424e), fog: new THREE.Color(0.07, 0.09, 0.17), near: 40, far: 180, exp: 1.14, env: 0.12, fill: 0.2, bloomGlow: 0.4 , rich: 1 };
  PRESETS.kindbed = { ...PRESETS.nightin, sun: 2.9, sunCol: new THREE.Color(0.46, 0.6, 1.0), sunDir: [0.16, 0.46, 0.86], amb: 1.0, sky: new THREE.Color(0xa4b0dc), gnd: new THREE.Color(0x6a5e58), fog: new THREE.Color(0.065, 0.09, 0.18), near: 40, far: 200, exp: 1.16, env: 0.1, fill: 0.4, bloomGlow: 0.3 , rich: 1 };
  PRESETS.mossroom = { ...PRESETS.nightin, sun: 1.0, sunCol: new THREE.Color(0.5, 0.64, 1.0), sunDir: [-0.1, 0.5, -0.86], amb: 0.62, sky: new THREE.Color(0xe6c69a), gnd: new THREE.Color(0x6a4e38), fog: new THREE.Color(0.07, 0.09, 0.17), near: 40, far: 180, exp: 1.1, env: 0.13, fill: 0.32, bloomGlow: 0.16 , rich: 1 };
  for (const p of Object.values(PRESETS)) { p.env = p.env ?? (p.night > 0.5 ? 0.13 : 0.42); if (PBR) p.amb *= 0.78; }
  for (const [n, k] of Object.entries({ redsky: 1, redback: 1, redhall: 1, redgreat: 1, redpass: 1, redwood: 0.8, office: 1 })) PRESETS[n].meteors = k;             // burning meteors fall through the red sky (meteors.js)
  // volumetric light: how much the air catches the sun (vol) and the lamps (volLamp)
  const VOLS = { kindday: 0.05, kindnight: 0.14, kinddawn: 0.035, kindmorn: 0.03, kindclass: 0.7, classnight: 1.1, kindbed: 0.8, mossroom: 0.3, snowday: 0.05, stormcoming: 0.05, blizzard: 0.1, oldstorm: 0.08, oldsunrise: 0.16, warmhall: 0.3, coldmorning: 1.2, finchnight: 0.7, day: 0.05, softday: 0.05, dusk: 0.15, sunset: 0.15, night: 0.13, moon: 0.15, latenight: 0.13, hallday: 1.7, hallmoon: 3.6, towerdim: 1.8, altarnight: 0.12, forestnight: 0.17, forestdark: 0.17, redsky: 0.1, redback: 0.09, redhall: 3.4, redpass: 3.0, redgreat: 1.5, redwood: 0.26, office: 2.0, officeblast: 0.5, winter: 0.06, snownight: 0.12, goldstorm: 0.08, postday: 0.07, postnight: 0.08, bednight: 0.8, hallnight: 0.3, hidenight: 0.35, hatdeep: 0.1, postrain: 0.015, lunchday: 0.9, lunchsad: 0.4, dawnkitchen: 1.0, homenight: 0.4, granday: 0.8, garage: 0.3, wardday: 0.8, warddusk: 1.2 };   // thin in the open (it would only be fog), strong where walls and trees cut the light into beams
  for (const [n, p] of Object.entries(PRESETS)) { p.vol = VOLS[n] ?? 0.12; p.volD = { bednight: 22, hidenight: 30, hatdeep: 60, lunchday: 55, lunchsad: 55, dawnkitchen: 40, granday: 40, wardday: 40, warddusk: 40, office: 25, officeblast: 30, redhall: 70, redpass: 70, redgreat: 70, hallday: 70, hallmoon: 70, towerdim: 44 }[n] || 95; p.volLamp = p.night > 0.3 || /hall|office|tower|in$/.test(n) ? 1 : 0.25; }
  Object.assign(PRESETS.hatdeep, { volLamp: 0.06 }); PRESETS.bednight.volLamp = 0.4; PRESETS.hallnight.volLamp = 0.45; PRESETS.postnight.volLamp = 0.5; PRESETS.hidenight.volLamp = 0.5; for (const n of ['mossroom', 'kindbed', 'classnight', 'kindclass', 'warmhall', 'coldmorning', 'finchnight', 'blizzard', 'lunchday', 'lunchsad', 'dawnkitchen', 'homenight', 'granday', 'garage', 'wardday', 'warddusk']) PRESETS[n].volLamp = 0.3;      // small rooms full of lamps: thinner air, or the picture turns milky
  for (const p of Object.values(PRESETS)) { p.spook = p.spook || 0; p.memory = p.memory || 0; p.gold = p.gold || 0; }
  PRESETS.winter.mist = 0.3; PRESETS.snownight.mist = 0.5; PRESETS.thaw.mist = 0.1; PRESETS.icein.mist = 0.2; PRESETS.day.mist = 0.15; PRESETS.dusk.mist = 0.35; PRESETS.night.mist = 0.6; PRESETS.moon.mist = 0.4; PRESETS.nightin.mist = 0; PRESETS.latenight.mist = 0.35; PRESETS.sunset.mist = 0.2; PRESETS.hushnight.mist = 0.2; PRESETS.memoryin.mist = 0; PRESETS.woods.mist = 1; PRESETS.goldstorm.mist = 0.2; PRESETS.goldnight.mist = 0.4;
  const lightKeys = story.actions.filter((a) => a.a === 'light').sort((a, b) => a.t - b.t);
  const lampLights = mapInfo.lamps.filter((p) => Math.abs(p[0]) < 260).map((p) => {
    const l = new THREE.PointLight(0xffd9a0, 0, 36, 1.2); l.position.set(p[0], p[1] - 0.6, p[2]); scene.add(l); return l;
  });
  for (const g of mapInfo.glass) { g.material = g.material.clone(); g.material.emissive = new THREE.Color(1.0, 0.78, 0.45); g.material.emissiveIntensity = 0; }
  function lightingAt(t) {
    let cur = PRESETS[story.lighting?.preset || 'day'], prev = cur, u = 1;
    for (const k of lightKeys) if (k.t <= t) { prev = cur; cur = PRESETS[k.preset]; u = clamp01((t - k.t) / (k.d || 0.01)); }
    const L = (a, b) => lerp(a, b, smooth(u)), C = (a, b) => a.clone().lerp(b, smooth(u));
    return { env: L(prev.env, cur.env), sunDir: cur.sunDir, fill: L(prev.fill ?? 1, cur.fill ?? 1), gold: L(prev.gold, cur.gold), veil: L(prev.veil || 0, cur.veil || 0), bloomGlow: L(prev.bloomGlow || 0, cur.bloomGlow || 0), rich: L(prev.rich || 0, cur.rich || 0), dawn: L(prev.dawn || 0, cur.dawn || 0), bloomWind: cur.bloomWind, wet: L(prev.wet ?? 1, cur.wet ?? 1), red: L(prev.red || 0, cur.red || 0), meteors: L(prev.meteors || 0, cur.meteors || 0), sunZ: cur.sunZ, vol: L(prev.vol, cur.vol), volD: cur.volD, volLamp: L(prev.volLamp, cur.volLamp), house: L(prev.house ?? 1, cur.house ?? 1), face: L(prev.face || 0, cur.face || 0), eye: cur.eye || prev.eye, night: L(prev.night, cur.night), sun: L(prev.sun, cur.sun), sunCol: C(prev.sunCol, cur.sunCol), amb: L(prev.amb, cur.amb), sky: C(prev.sky, cur.sky), gnd: C(prev.gnd, cur.gnd), fog: C(prev.fog, cur.fog), near: L(prev.near, cur.near), far: L(prev.far, cur.far), exp: L(prev.exp, cur.exp), lamps: L(prev.lamps, cur.lamps), windows: L(prev.windows, cur.windows), spook: L(prev.spook, cur.spook), mist: L(prev.mist, cur.mist), memory: L(prev.memory, cur.memory) };
  }

  // ---- props: story.props {id: {model, pos:[x,y,z], yaw, scale, visible, colors, hover:{amp,freq}, flap:{amp,freq}, light}}
  const props = {};
  for (const [id, pd] of Object.entries(story.props || {})) {
    const parts = models[pd.model];
    if (!parts) { console.error('missing model ' + pd.model); continue; }
    const m = buildModel(parts, pd.colors || {});
    const holder = new THREE.Group(); holder.add(m.group); scene.add(holder);
    holder.matrixAutoUpdate = false;
    // alternate models (faces, erase stages, poses): story action {a:'model', prop, model}
    const alts = { [pd.model]: m };
    for (const e of story.actions) for (const mn of (e.prop === id && (e.a === 'model' || e.a === 'talk')) ? [e.model || e.open] : []) if (!alts[mn]) {
      if (!models[mn]) { console.error('missing model ' + mn); continue; }
      alts[mn] = buildModel(models[mn], pd.colors || {}); holder.add(alts[mn].group); alts[mn].group.visible = false;
    }
    for (const lp of m.lights) {
      const spot = new THREE.SpotLight(0xfff1c8, pd.light ?? 700, 55, 0.45, 0.5, 1.0);
      spot.position.set(...lp); spot.castShadow = false;
      const tgt = new THREE.Object3D(); tgt.position.set(lp[0], lp[1] - 0.5, lp[2] - 10);
      m.group.add(spot); m.group.add(tgt); spot.target = tgt;
      const cone = new THREE.Mesh(new THREE.ConeGeometry(2.6, 14, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff0c0, transparent: true, opacity: 0.09, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
      cone.rotation.x = Math.PI / 2; cone.position.set(lp[0], lp[1], lp[2] - 7); m.group.add(cone);
      m.cone = cone; m.spot = spot;
    }
    // glowing props (memory jars): story prop {glow: {color, i, r, y}} = a point light inside that moves with the prop
    if (pd.glow && pd.glow.halo !== 0) {   // soft additive halo sprite = the glow you'd get from bloom
      const hc = document.createElement('canvas'); hc.width = hc.height = 128; const hg = hc.getContext('2d');
      const col = pd.glow.color || [255, 200, 90], gr = hg.createRadialGradient(64, 64, 0, 64, 64, 64);
      gr.addColorStop(0, `rgba(${col},0.9)`); gr.addColorStop(0.35, `rgba(${col},0.35)`); gr.addColorStop(1, `rgba(${col},0)`);
      hg.fillStyle = gr; hg.fillRect(0, 0, 128, 128);
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(hc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: pd.glow.haloOpacity ?? 0.8 }));
      const hs = pd.glow.halo ?? 1.8; sp.scale.set(hs, hs * 1.15, 1); sp.position.set(0, pd.glow.y ?? 0.45, 0); m.group.add(sp);
      for (const k in alts) if (alts[k] !== m) alts[k].group.add(sp.clone());
    }
    if (pd.glow && pd.glow.i !== 0) { const g = pd.glow, L = new THREE.PointLight(new THREE.Color(...(g.color || [255, 200, 90]).map((v) => v / 255)), g.i ?? 6, g.r ?? 8, 1.4); L.position.set(0, g.y ?? 0.45, 0); m.group.add(L); for (const k in alts) if (alts[k] !== m) { const L2 = L.clone(); alts[k].group.add(L2); } }
    const evs = story.actions.filter((a) => a.prop === id).sort((a, b) => a.t - b.t);
    holder.userData.label = 'prop:' + id;
    props[id] = { def: pd, m, holder, evs, alts };
    if (pd.burn > 0 || evs.some((e) => e.a === 'burn')) { const L = new THREE.PointLight(0xff8636, 0, pd.fireR || 11, 1.3); scene.add(L); props[id].fire = L; }   // a burning page lights what is round it
  }
  const BONES = { torso: (a) => [a.torsoPivot, [0, 1, 0]], back: (a) => [a.torsoPivot, [0, 1, 0.5]], chest: (a) => [a.torsoPivot, [0, 1.2, -0.5]],
    rhand: (a) => [a.rS, [0, -1.6, 0]], lhand: (a) => [a.lS, [0, -1.6, 0]], head: (a) => [a.head, [0, 0, 0]], root: (a) => [a.root, [0, 0, 0]] };
  function propState(P, t) {
    const d = P.def;
    const st = { pos: [...(d.pos || [0, 0, 0])], yaw: d.yaw || 0, scale: d.scale || 1, visible: d.visible !== false, attach: d.attach || null, pitch: 0, roll: 0, model: d.model, limbs: {}, limbScale: {}, limbPos: {}, stomp: null, opacity: d.opacity ?? 1, parts: {}, burn: d.burn || 0, heat: d.burn > 0 && d.burn < 1 ? 1 : 0 };
    for (const e of P.evs) {
      if (e.t > t) break;
      if (e.a === 'model') { st.model = e.model; continue; }
      if (e.a === 'talk') { if (t < e.t + (e.d || 1)) { const env = story.voiceEnv, i = Math.floor(t * (env?.fps || 30)); const open = env ? (env.v[i] || 0) >= 2 : Math.floor(t * 9) % 2 === 0; if (open) st.talkModel = e.open; } continue; }
      if (e.a === 'partfade') { const u = clamp01((t - e.t) / (e.d || 0.8)); st.parts[e.part] = u; continue; }
      if (e.a === 'burn') { const u = clamp01((t - e.t) / (e.d || 1.5)); st.burn = lerp(st.burn, e.to ?? 1, u); st.heat = u < 1 ? Math.min(1, st.heat + (t - e.t) / 0.12) : Math.exp(-(t - e.t - (e.d || 1.5)) / 0.9); continue; }   // a page burning away (burn.js)
      if (e.a === 'fade') { st.opacity = lerp(st.opacity, e.to, clamp01((t - e.t) / (e.d || 0.5))); continue; }
      if (e.a === 'limb') {   // ease a limb pivot to rot (degrees, XYZ) over d
        const prev = st.limbs[e.limb] || [0, 0, 0], u = (EASE[e.ease] || EASE.inout)(clamp01((t - e.t) / (e.d || 0.4)));
        if (e.rot) st.limbs[e.limb] = prev.map((v, i) => lerp(v, e.rot[i], u));
        if (e.pos) { const ps = st.limbPos[e.limb] || [0, 0, 0]; st.limbPos[e.limb] = ps.map((v, i) => lerp(v, e.pos[i], u)); }   // slide a limb away from its place (a bolt, a drawer)
        if (e.scale) { const ps = st.limbScale[e.limb] || [1, 1, 1]; st.limbScale[e.limb] = ps.map((v, i) => lerp(v, e.scale[i], u)); }   // stretch a limb from its pivot (curtains drawn along a rod, a water jet)
        continue;
      }
      if (e.a === 'move' && e.stomp && t < e.t + (e.d || 1)) st.stomp = { ph: (t - e.t) * (e.freq || 4.5) * Math.PI, amp: e.stomp, sway: e.sway };
      if (e.a === 'wobble') { const lt2 = t - e.t; if (lt2 < (e.d || 0.5)) { const k = 1 - lt2 / (e.d || 0.5); st.roll += (e.amp || 10) * Math.sin(lt2 * 34) * k; st.pitch += (e.amp || 10) * 0.5 * Math.sin(lt2 * 27 + 1) * k; } }
      else if (e.a === 'laugh') {   // a big creature laughing: rocks back (nose up) and bounces, easing in and out
        const lt2 = t - e.t, d2 = e.d || 1;
        if (lt2 < d2) { const k = Math.min(1, lt2 / 0.2) * Math.min(1, (d2 - lt2) / 0.3), f = e.freq || 15;
          st.pitch = (e.amp || 10) * k * (0.65 + 0.35 * Math.sin(lt2 * f)); st.pos = [...st.pos]; st.pos[1] += (e.bounce || 0.4) * k * Math.abs(Math.sin(lt2 * f)); }
      }
      else if (e.a === 'show') st.visible = true;
      else if (e.a === 'hide') st.visible = false;
      else if (e.a === 'place') { st.pos = [...e.pos]; if (e.yaw !== undefined) st.yaw = e.yaw; st.attach = null; if (e.scale) st.scale = e.scale; if (e.pitch !== undefined) st.pitch = e.pitch; if (e.roll !== undefined) st.roll = e.roll; }
      else if (e.a === 'move') {
        const u = (EASE[e.ease] || EASE.inout)(clamp01((t - e.t) / (e.d || 1)));
        st.pos = st.pos.map((v, i) => lerp(v, e.to[i], u)); if (e.yaw !== undefined) st.yaw = lerp(st.yaw, e.yaw, u);
        if (e.scale !== undefined) st.scale = lerp(st.scale, e.scale, u); st.attach = null;
        if (e.pitch !== undefined) st.pitch = lerp(st.pitch, e.pitch, u); if (e.roll !== undefined) st.roll = lerp(st.roll, e.roll, u);
      } else if (e.a === 'scale') st.scale = lerp(st.scale, e.to, (EASE[e.ease] || EASE.out)(clamp01((t - e.t) / (e.d || 0.5))));
      else if (e.a === 'attach') { st.attach = { actor: e.actor, bone: e.bone || 'rhand', offset: e.offset || [0, 0, 0], rot: e.rot || [0, 0, 0], upright: !!e.upright }; if (e.scale) st.scale = e.scale; }
      else if (e.a === 'detach') { st.attach = null; st.pos = [...e.pos]; if (e.yaw !== undefined) st.yaw = e.yaw; }
    }
    return st;
  }
  function updateProps(t) {
    for (const [id, P] of Object.entries(props)) {
      const st = propState(P, t), d = P.def;
      P.holder.visible = st.visible;
      if (P.fire) P.fire.intensity = 0;
      if (!st.visible) continue;
      const showM = st.talkModel && P.alts[st.talkModel] ? st.talkModel : st.model;
      for (const [name, alt] of Object.entries(P.alts)) alt.group.visible = name === showM;
      P.m = P.alts[showM] || P.m;
      for (const [key, piv] of Object.entries(P.m.limbs)) {
        const tag = piv.userData.tag || key;
        const r = st.limbs[tag] || [0, 0, 0];
        let sx = 0;
        if (st.stomp) { const sn = Math.sin(st.stomp.ph), A = st.stomp.amp * DEG; sx = tag === 'legL' ? A * sn : tag === 'legR' ? -A * sn : tag === 'armL' ? -0.6 * A * sn : tag === 'armR' ? 0.6 * A * sn : 0; }
        piv.rotation.set(r[0] * DEG + sx, r[1] * DEG, r[2] * DEG);
        const ls = st.limbScale[tag]; if (ls) piv.scale.set(...ls);
        const lp = st.limbPos[tag]; if (lp) { const pv = piv.userData.pv; piv.position.set(pv[0] + lp[0], pv[1] + lp[1], pv[2] + lp[2]); }
      }
      if (!P.m.burns) { P.m.burns = []; P.m.group.traverse((o) => { if (o.userData.burn) P.m.burns.push(o); }); }
      for (const o of P.m.burns) { const b = o.userData.burn, U = b.U; U.uBT.value = levelAt(st.burn, b.dir); U.uHeat.value = st.heat; U.uBTime.value = t; }
      if (P.fire && st.heat > 0.01) P.lit = [st, t]; else P.lit = null;
      const pkey = JSON.stringify(st.parts);
      if (P.m.lastParts !== pkey) {   // named parts being erased: grey first (first 45%), then fade out
        P.m.group.traverse((o) => { const nm = o.userData.part; if (!nm || !o.material) return;
          let u = 0; for (const [k, v] of Object.entries(st.parts)) if (nm.startsWith(k)) u = Math.max(u, v);
          if (!o.userData.ownMat) { o.material = o.material.clone(); o.userData.ownMat = true; o.userData.baseOp = o.material.opacity; o.userData.baseTr = o.material.transparent; }
          const g = clamp01(u / 0.45), f = clamp01((u - 0.45) / 0.55), bc = o.userData.baseColor;
          o.material.color.setRGB(...bc.map((c) => (c / 255) * (1 - g) + 0.6 * g));
          o.material.transparent = f > 0 || o.userData.baseTr; o.material.opacity = (1 - f) * o.userData.baseOp; o.material.depthWrite = f < 0.5; o.visible = f < 0.999; });
        P.m.lastParts = pkey;
      }
      if ((P.m.lastOpacity ?? 1) !== st.opacity) {   // fade a whole prop (e.g. dissolving into dust)
        P.m.group.traverse((o) => { if (o.material) {
          if (!o.userData.ownMat) { o.material = o.material.clone(); o.userData.ownMat = true; o.userData.baseOp = o.material.opacity; o.userData.baseTr = o.material.transparent; }
          o.material.transparent = o.userData.baseTr || st.opacity < 1; o.material.opacity = st.opacity * o.userData.baseOp; o.material.depthWrite = st.opacity > 0.98; } });
        P.m.lastOpacity = st.opacity;
      }
      const hov = (d.hover ? Math.sin(t * (d.hover.freq || 2) + (d.hover.phase || 0)) * (d.hover.amp || 0.3) : 0) + (st.stomp ? Math.abs(Math.sin(st.stomp.ph)) * 0.25 : 0);
      // a heavy walker sways as it steps: rolls side to side with each footfall and dips its head (stomp)
      const swR = st.stomp ? Math.sin(st.stomp.ph) * (st.stomp.sway ?? 2.5) : 0, swP = st.stomp ? Math.sin(st.stomp.ph * 2) * (st.stomp.sway ?? 2.5) * 0.45 : 0;
      const local = new THREE.Matrix4().compose(new THREE.Vector3(0, hov, 0), new THREE.Quaternion().setFromEuler(new THREE.Euler((st.pitch + swP) * DEG, st.yaw * DEG, (st.roll + swR) * DEG, 'YXZ')), new THREE.Vector3(st.scale, st.scale, st.scale));
      if (st.attach && actors[st.attach.actor]) {
        const [bone, off] = BONES[st.attach.bone](actors[st.attach.actor]);
        bone.updateWorldMatrix(true, false);
        const o = st.attach.offset;
        const rel = new THREE.Matrix4().compose(new THREE.Vector3(off[0] + o[0], off[1] + o[1], off[2] + o[2]), new THREE.Quaternion().setFromEuler(new THREE.Euler(...st.attach.rot.map((r) => r * DEG), 'XYZ')), new THREE.Vector3(1, 1, 1));
        P.holder.matrix.copy(bone.matrixWorld).multiply(rel);
        if (st.attach.upright) {   // hangs straight down from the grip whatever the arm does (an umbrella, a bucket): keep only the holder's yaw
          const pW = new THREE.Vector3().setFromMatrixPosition(P.holder.matrix), qR = new THREE.Quaternion();
          actors[st.attach.actor].root.getWorldQuaternion(qR);
          const yaw = new THREE.Euler().setFromQuaternion(qR, 'YXZ').y, sc = new THREE.Vector3().setFromMatrixScale(P.holder.matrix);
          P.holder.matrix.compose(pW, new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw, 0)), sc);
        }
        P.holder.matrix.multiply(local);
      } else {
        P.holder.matrix.makeTranslation(...st.pos).multiply(local);
      }
      P.holder.matrixWorldNeedsUpdate = true;
      if (d.flap) for (const w of P.m.wings) w.piv.rotation.z = w.side * (Math.sin(t * (d.flap.freq || 6)) * (d.flap.amp || 0.5));
      if (P.m.spot) P.m.cone.material.opacity = 0.09 * (0.4 + lt.night);
      if (P.lit) {   // the light sits over the middle of the burning edge and flickers
        const c = new THREE.Vector3(); let n = 0; for (const y of [0.12, 0.3, 0.5, 0.7, 0.88]) { const q = burnWorld(id, t, [y]); if (q) { c.add(q); n++; } }
        if (n) { P.fire.position.copy(c.multiplyScalar(1 / n)); P.fire.position.y += 0.8; P.fire.intensity = (d.fire ?? 9) * st.heat * (0.82 + 0.1 * Math.sin(t * 17.3) + 0.08 * Math.sin(t * 31.7 + 1.3)); }
      }
    }
  }
  const _bq = new THREE.Vector3();
  function burnWorld(id, tb, r) {   // where the burning edge of a prop's page is at time tb (particles rise from it); null = nothing burns there then
    const P = props[id], st = propState(P, tb), o = (P.m.burns || [])[0]; if (!o || !st.visible || st.burn <= 0 || st.burn >= 1 || st.heat < 0.35) return null;
    const b = o.userData.burn, q = burnPoint(b, st.burn, r); if (!q) return null;
    const pos = o.geometry.attributes.position, gx = Math.round(q[0] * 56), gy = Math.round(q[1] * 72);
    P.holder.updateMatrixWorld(true); return _bq.set((q[0] - 0.5) * b.w, (0.5 - q[1]) * b.h, pos.getZ(gy * 57 + gx) + 0.04 * b.w).applyMatrix4(o.matrixWorld);
  }
  function propWorld(id, localPos) {
    const P = props[id]; P.holder.updateMatrixWorld(true);
    return new THREE.Vector3(...(localPos || [0, 0, 0])).applyMatrix4(P.holder.matrixWorld);
  }

  // ---- particle FX: {a:'fx', kind:'fire'|'shards'|'sparkle'|'smoke', at:[x,y,z] | {prop, local} | {actor, y}, dir, d, n}
  const fxKeys = story.actions.filter((a) => a.a === 'fx');
  const fxPool = [];
  const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.6)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); return t; })();
  for (let i = 0; i < 760; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.visible = false; scene.add(s); fxPool.push(s); }
  // ripple rings for kind 'splash' (flat rings growing on the water surface)
  const ripples = [];
  for (let i = 0; i < 6; i++) {
    const m = new THREE.Mesh(new THREE.RingGeometry(0.72, 1, 64), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
    m.rotation.x = -Math.PI / 2; m.visible = false; scene.add(m); ripples.push(m);
  }
  const fxHash = (i) => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
  function fxOrigin(e) {
    if (e.kind === 'tears' && e.at.actor) { const a = actors[e.at.actor]; a.head.updateWorldMatrix(true, false); return new THREE.Vector3(0, 0, 0).applyMatrix4(a.head.matrixWorld); }
    if (Array.isArray(e.at)) return new THREE.Vector3(...e.at);
    if (e.at.prop) return propWorld(e.at.prop, e.at.local);
    const st = actorState(tracks[e.at.actor], e.t); return new THREE.Vector3(st.x, 0.2 + st.h + (e.at.y || 3), st.z);
  }
  // ---- disintegration (Thanos snap): {a:'disintegrate', prop, t, d, dir:[x,y,z], wind:[x,y,z], n, color:[r,g,b] 0..1}
  // The body is eaten away in patchy flakes along 'dir' (a shader discards everything behind a noisy moving front) while dark ash
  // peels off the front and drifts away on the wind, swirling and fading. Stateless: every frame is computed from t alone.
  const disKeys = story.actions.filter((a) => a.a === 'disintegrate');
  for (const e of disKeys) {
    const P = props[e.prop]; if (!P) continue;
    e._U = { uS: { value: -1e9 }, uDir: { value: new THREE.Vector3(...(e.dir || [0, 0, -1])).normalize() }, uAmp: { value: e.amp ?? 1.6 } };
    e._meshes = [];
    for (const alt of Object.values(P.alts)) alt.group.traverse((m) => {
      if (!m.isMesh) return;
      m.material = m.material.clone();
      m.material.customProgramCacheKey = () => 'disintegrate';
      m.material.onBeforeCompile = (sh) => {
        Object.assign(sh.uniforms, e._U);
        sh.vertexShader = 'varying vec3 vWPos;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vWPos = (modelMatrix * vec4(transformed, 1.0)).xyz;');
        sh.fragmentShader = 'uniform float uS; uniform vec3 uDir; uniform float uAmp; varying vec3 vWPos;\n' +
          sh.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
  vec3 dq = floor(vWPos * 2.6); float dn = fract(sin(dot(dq, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
  float dd = dot(uDir, vWPos) - (uS + dn * uAmp);
  if (dd < 0.0) discard;`).replace('#include <dithering_fragment>', `#include <dithering_fragment>
  gl_FragColor.rgb = mix(vec3(0.16, 0.14, 0.13), gl_FragColor.rgb, clamp(dd / 0.7, 0.0, 1.0));   // the edge turns to grey ash first`);
      };
      if (alt === P.m) e._meshes.push(m);
    });
    // ash sources: vertices sampled over the body (fixed, seeded), turned to world space each frame
    e._src = [];
    const nS = e.n || 340;
    for (let i = 0; i < nS && e._meshes.length; i++) {
      const m = e._meshes[Math.floor(fxHash(i * 3.17 + 1) * e._meshes.length)], pa = m.geometry.attributes.position;
      e._src.push([m, Math.floor(fxHash(i * 7.31 + 2) * pa.count)]);
    }
  }
  const vTmp = new THREE.Vector3();
  function updateDisintegrate(t, startK) {
    let k = startK;
    for (const e of disKeys) {
      if (!e._U) continue;
      const lt = t - e.t, d = e.d || 2.0, dir = e._U.uDir.value;
      if (lt < 0) { e._U.uS.value = -1e9; for (const m of e._meshes) m.castShadow = true; continue; }
      // the extent of the body along dir (from the sampled points, now)
      const pts = e._src.map(([m, vi]) => { m.updateWorldMatrix(true, false); return vTmp.fromBufferAttribute(m.geometry.attributes.position, vi).applyMatrix4(m.matrixWorld).clone(); });
      let lo = 1e9, hi = -1e9; for (const q of pts) { const pr = q.dot(dir); lo = Math.min(lo, pr); hi = Math.max(hi, pr); }
      const amp = e._U.uAmp.value, s0 = lo - amp - 0.2, s1 = hi + 0.2;
      const front = s0 + (s1 - s0) * Math.min(1, lt / d);
      e._U.uS.value = front;
      for (const m of e._meshes) m.castShadow = lt < d * 0.3;                // the shadow goes with the body (a discarded mesh would leave its shadow behind)
      const wind = new THREE.Vector3(...(e.wind || [1, 0.4, 0.3])), col = e.color || [0.2, 0.18, 0.2];
      for (let i = 0; i < pts.length && k < fxPool.length; i++) {
        const q = pts[i], pr = q.dot(dir) - fxHash(i * 5.1 + 3) * amp * 0.9;
        const born = e.t + Math.max(0, (pr - s0) / (s1 - s0)) * d, age = t - born, life = 2.2 + fxHash(i * 2.3) * 1.6;
        if (age < 0 || age > life) continue;
        const r1 = fxHash(i * 1.7 + 4), r2 = fxHash(i * 9.2 + 6), acc = 1.6 + r1 * 2.2;
        const sp = fxPool[k++];
        sp.position.set(q.x + wind.x * (age * 1.2 + acc * age * age) + Math.sin(age * 3 + i) * 0.5 * age,
                        q.y + wind.y * (age * 1.2 + acc * age * age) + age * (0.6 + r2) + Math.sin(age * 2.3 + i * 1.3) * 0.3 * age,
                        q.z + wind.z * (age * 1.2 + acc * age * age) + Math.cos(age * 2.7 + i) * 0.5 * age);
        const sz = (0.45 + r2 * 0.6) * (e.size || 1) * (1 - 0.45 * age / life);
        sp.scale.set(sz, sz * (0.6 + r1 * 0.5), sz);
        const shade = 0.75 + r1 * 0.5;
        sp.material.color.setRGB(col[0] * shade, col[1] * shade, col[2] * shade);
        sp.material.opacity = 0.95 * Math.min(1, age / 0.12) * (1 - Math.pow(age / life, 2));
        sp.material.blending = THREE.NormalBlending; sp.visible = true;
      }
    }
    return k;
  }
  // ---- light bursts: {a:'fx', kind:'burst', at, color:[r,g,b] 0..1, d, size}: a real light source flaring up (lights the scene),
  // a glow + white-hot core, and a shockwave ring racing out over the ground
  // story 09: real 3D coins (or candy) raining down: {a:'fx', kind:'coinrain'|'candyrain', t, d (how long it rains), at:[x,y,z] (the ground
  // centre), size:[w,d] (area), n, h (fall height, 34), stay (how long landed pieces stay after it stops, 999 = for good), until (hide at),
  // from (show only from), landed (true: every piece already lies on the ground: a street left covered after the storm)}
  // falling rain: {kind:'rain', at:[x, groundY, z], size:[w, d], h, n}: thin streaks, slightly slanted, with little splash rings on the ground
  const showers = fxKeys.filter((e) => e.kind === 'rain').map((e) => {
    const n = e.n || 1400;
    const drops = new THREE.InstancedMesh(new THREE.BoxGeometry(0.035, 1.3, 0.035), new THREE.MeshBasicMaterial({ color: 0xcfe2f6, transparent: true, opacity: 0.5, depthWrite: false }), n);
    const rings = new THREE.InstancedMesh(new THREE.TorusGeometry(0.22, 0.02, 4, 14).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xe4eefa, transparent: true, opacity: 0.5, depthWrite: false }), 260);
    for (const m of [drops, rings]) { m.frustumCulled = false; m.visible = false; scene.add(m); }
    return { e, n, drops, rings };
  });
  const _wm = new THREE.Matrix4(), _wq = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, 0.09)), _wq0 = new THREE.Quaternion(), _wv = new THREE.Vector3(), _ws = new THREE.Vector3();
  const frac = (v) => v - Math.floor(v), hsh = (i, k) => frac(Math.sin(i * 127.1 + k * 311.7) * 43758.5453);
  function updateShowers(t) {
    for (const { e, n, drops, rings } of showers) {
      const on = t >= e.t && t < e.t + e.d; drops.visible = rings.visible = on; if (!on) continue;
      const [w, d] = e.size || [30, 30], H0 = e.h || 16;
      for (let i = 0; i < n; i++) {
        const k = frac(t * (2.0 + hsh(i, 1) * 0.6) + hsh(i, 2)), c = Math.floor(t * (2.0 + hsh(i, 1) * 0.6) + hsh(i, 2));
        const y = e.at[1] + H0 * (1 - k);
        _wm.compose(_wv.set(e.at[0] + (hsh(i, c + 3) - 0.5) * w + (1 - k) * 1.4, y, e.at[2] + (hsh(i, c + 7) - 0.5) * d), _wq, _ws.set(1, 0.7 + hsh(i, 5) * 0.6, 1)); drops.setMatrixAt(i, _wm);
      }
      for (let i = 0; i < 260; i++) {
        const q = t * 3.2 + hsh(i, 11), k = frac(q), c = Math.floor(q), s = 0.3 + k * 1.3;
        _wm.compose(_wv.set(e.at[0] + (hsh(i, c + 13) - 0.5) * w, e.at[1] + 0.03, e.at[2] + (hsh(i, c + 17) - 0.5) * d), _wq0, _ws.set(s, 1 - k, s)); rings.setMatrixAt(i, _wm);
      }
      drops.instanceMatrix.needsUpdate = rings.instanceMatrix.needsUpdate = true;
    }
  }
  const rains = fxKeys.filter((e) => e.kind === 'coinrain' || e.kind === 'candyrain').map((e) => {
    const n = e.n || 500, candy = e.kind === 'candyrain';
    const meshes = [];
    const coinParts = !candy && typeof models !== 'undefined' && models[e.model || 'coin_rain'];
    if (coinParts) {          // the SAME coin as every coin prop (rim, sunken field, emblem): one instanced mesh per part
      for (const p of coinParts) {
        const im = new THREE.InstancedMesh(partGeometry(p), makeMaterial(p.color, p.mat), n);
        im.frustumCulled = false; im.castShadow = true; im.receiveShadow = true; im.visible = false; scene.add(im); meshes.push(im);
      }
    } else {
      const geo = candy ? new THREE.SphereGeometry(0.26, 12, 8) : new THREE.CylinderGeometry(0.41, 0.41, 0.12, 18);
      const mat = candy ? new THREE.MeshStandardMaterial({ roughness: 0.2, metalness: 0.0, envMap: goldEnv(), envMapIntensity: 0.4 })
        : new THREE.MeshStandardMaterial({ color: rgb([238, 168, 34]), roughness: 0.26, metalness: 0.9, envMap: goldEnv(), envMapIntensity: 1.0 });
      const mesh = new THREE.InstancedMesh(geo, mat, n); mesh.frustumCulled = false; mesh.castShadow = true; mesh.visible = false; scene.add(mesh);
      if (candy) { const CC = [[255, 64, 90], [60, 190, 255], [255, 206, 40], [120, 214, 70], [190, 100, 255], [255, 140, 40], [250, 250, 250]]; for (let i = 0; i < n; i++) mesh.setColorAt(i, rgb(CC[i % CC.length])); }
      meshes.push(mesh);
    }
    // where each piece lands: random spots kept a piece's width apart (dart throwing, in spawn order), so pieces never overlap;
    // when the ground is full, later pieces land ON the earlier ones (a second layer, again spaced), so nothing sinks into another
    const [w, dd] = e.size || [30, 30], gap = candy ? 0.56 : 0.86, CS = gap;
    const order = [...Array(n).keys()].sort((a, b) => fxHash(a * 1.37 + 2) - fxHash(b * 1.37 + 2));   // by spawn time
    const land = new Array(n), layers = [];
    let seed = 0;
    order.forEach((i) => {
      for (let L = 0; L < 6; L++) {
        const grid = layers[L] || (layers[L] = new Map());
        for (let k = 0; k < 24; k++) {
          const x = (fxHash(i * 6.1 + k * 3.3 + L * 1.9 + 5 + seed) - 0.5) * w, z = (fxHash(i * 7.7 + k * 5.9 + L * 2.7 + 9 + seed) - 0.5) * dd;
          const gx = Math.floor(x / CS), gz = Math.floor(z / CS);
          let ok = true;
          for (let ax = -1; ax <= 1 && ok; ax++) for (let az = -1; az <= 1 && ok; az++) {
            const c = grid.get((gx + ax) + ',' + (gz + az));
            if (c) for (const [qx, qz] of c) if ((qx - x) ** 2 + (qz - z) ** 2 < gap * gap) { ok = false; break; }
          }
          if (!ok) continue;
          const key = gx + ',' + gz; if (!grid.has(key)) grid.set(key, []); grid.get(key).push([x, z]);
          land[i] = [x, z, L]; return;
        }
      }
      land[i] = [(fxHash(i * 3.1) - 0.5) * w, (fxHash(i * 4.3) - 0.5) * dd, 6];
      seed += 0.001;
    });
    // the ground under each piece: the top of the low map part it lands on (road 0.2, curb 0.42, sidewalk 0.4, lawn 0.0, a driveway...),
    // so nothing sinks into a sidewalk or hovers over a lawn
    const [cx0, gy0, cz0] = e.at;
    const low = (map.parts || []).filter((p) => (p.shape || 'Block') === 'Block' && !(p.rot && p.rot.some((v) => Math.abs(v) > 0.01))
      && Math.abs(p.pos[0] - cx0) <= (p.size[0] + w) / 2 && Math.abs(p.pos[2] - cz0) <= (p.size[2] + dd) / 2
      && p.pos[1] + p.size[1] / 2 >= gy0 - 0.5 && p.pos[1] + p.size[1] / 2 <= gy0 + 0.9 && !p.transp);
    const ground = land.map(([lx, lz]) => {
      const x = cx0 + lx, z = cz0 + lz, r = candy ? 0.26 : 0.41;
      let g = -1e9;
      for (const p of low) if (Math.abs(x - p.pos[0]) <= p.size[0] / 2 - r * 0.3 && Math.abs(z - p.pos[2]) <= p.size[2] / 2 - r * 0.3) g = Math.max(g, p.pos[1] + p.size[1] / 2);
      for (const p of low) if (Math.abs(x - p.pos[0]) < p.size[0] / 2 + r && Math.abs(z - p.pos[2]) < p.size[2] / 2 + r) {   // straddling a higher edge (a curb): lift onto it
        const top = p.pos[1] + p.size[1] / 2; if (top > g && top - g < 0.5) g = top;
      }
      return g > -1e8 ? g : gy0;
    });
    return { e, meshes, n, land, ground };
  });
  const _rm = new THREE.Matrix4(), _rq = new THREE.Quaternion(), _re = new THREE.Euler(), _rv = new THREE.Vector3(), _rs = new THREE.Vector3();
  function updateRain(t) {
    for (const R of rains) {
      const e = R.e, lt = t - e.t, life = e.d || 4, stay = e.stay ?? 999;
      const vis = lt >= 0 && lt <= life + stay && !(e.until !== undefined && t >= e.until) && !(e.from !== undefined && t < e.from);
      for (const m of R.meshes) m.visible = vis;
      if (!vis) continue;
      const [cx, gy, cz] = e.at, H = e.h || 34, G = 30, candy = e.kind === 'candyrain';
      for (let i = 0; i < R.n; i++) {
        const r1 = fxHash(i * 1.37 + 2), r2 = fxHash(i * 2.11 + 7), r3 = fxHash(i * 3.7 + 1), r4 = fxHash(i * 5.3 + 3);
        const spawn = r1 * life, age = e.landed ? 99 : lt - spawn, h0 = H * (0.75 + 0.5 * r4), tf = Math.sqrt(2 * h0 / G);
        const [lx, lz, layer] = R.land[i], x = cx + lx, z = cz + lz;
        if (age < 0) { _rs.set(0, 0, 0); _rm.compose(_rv.set(x, -100, z), _rq.identity(), _rs); }
        else {
          if (age < tf) {                // falling, spinning
            _rv.set(x, R.ground[i] + h0 - 0.5 * G * age * age, z); _re.set(age * (6 + r2 * 8), r3 * 6.28, age * (4 + r4 * 6));
          } else {                       // landed: lying flat in its own spot (a little bounce first), a random turn
            const b = age - tf, bounce = b < 0.25 ? Math.sin(b / 0.25 * Math.PI) * 0.35 * (1 - b / 0.25) : 0;
            _rv.set(x, R.ground[i] + (candy ? 0.27 + layer * 0.5 : 0.07 + layer * 0.134) + bounce, z); _re.set(0, r3 * 6.28, 0);
          }
          _rs.set(1, 1, 1); _rm.compose(_rv, _rq.setFromEuler(_re), _rs);
        }
        for (const m of R.meshes) m.setMatrixAt(i, _rm);
      }
      for (const m of R.meshes) m.instanceMatrix.needsUpdate = true;
    }
  }
  // story 09: 3D debris bursting out of a roof: {a:'fx', kind:'debris', t, at:[x,y,z], n, d (how long they stay), up (launch speed),
  // spread, pieces:[{size:[x,y,z], color:[r,g,b], mat, share}], ground (y), land:{box:[x0,x1,z0,z1], y:[x0, y0, dydx, dydz]} (a roof slope
  // the pieces settle on), dust}: shingles and snapped planks fly up, tumble, fall back and lie on the roof / the lawn
  const debrisSets = fxKeys.filter((e) => e.kind === 'debris').map((e) => {
    const n = e.n || 60, kinds = e.pieces || [{ size: [0.9, 0.09, 0.55], color: [110, 50, 40] }];
    const tot = kinds.reduce((a, k) => a + (k.share || 1), 0);
    const groups = [];
    let start = 0;
    kinds.forEach((k, ki) => {
      const cnt = ki === kinds.length - 1 ? n - start : Math.round(n * (k.share || 1) / tot);
      const im = new THREE.InstancedMesh(new THREE.BoxGeometry(...k.size), makeMaterial(k.color, k.mat || 'SmoothPlastic'), cnt);
      im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; im.visible = false; scene.add(im);
      groups.push({ im, start, cnt, half: k.size[1] / 2 }); start += cnt;
    });
    return { e, groups, n };
  });
  const _de = new THREE.Euler();
  function updateDebris(t) {
    for (const D of debrisSets) {
      const e = D.e, lt = t - e.t, vis = lt >= 0 && lt <= (e.d || 3);
      for (const g of D.groups) g.im.visible = vis;
      if (!vis) continue;
      const [ax, ay, az] = e.at, up = e.up || 14, sp = e.spread || 6, G = 26, gy = e.ground ?? 0.2, L = e.land;
      const surf = (x, z) => {
        if (L && x >= L.box[0] && x <= L.box[1] && z >= L.box[2] && z <= L.box[3]) return L.y[1] + L.y[2] * (x - L.y[0]) + L.y[3] * (z - (L.y[4] ?? 0));
        return gy;
      };
      for (const g of D.groups) for (let j = 0; j < g.cnt; j++) {
        const i = g.start + j;
        const r1 = fxHash(i * 1.91 + 3), r2 = fxHash(i * 2.73 + 5), r3 = fxHash(i * 3.31 + 7), r4 = fxHash(i * 4.17 + 1), r5 = fxHash(i * 5.9 + 2);
        const delay = r5 * 0.12, a = r1 * Math.PI * 2, hs = sp * (0.25 + 0.75 * r2);
        const vx = Math.cos(a) * hs + (e.push ? e.push[0] : 0), vz = Math.sin(a) * hs + (e.push ? e.push[1] : 0), vy = up * (0.45 + 0.75 * r3);
        let tt = Math.max(0, lt - delay);
        // when it lands: solve y(t) = surface under x(t), z(t) by stepping
        let x = ax, y = ay, z = az, landed = false, tl = 0;
        for (let k = 1; k <= 60; k++) {
          const q = k * 0.05, X = ax + vx * q, Y = ay + vy * q - 0.5 * G * q * q, Z = az + vz * q;
          if (vy - G * q < 0 && Y <= surf(X, Z) + g.half) { tl = q; landed = true; break; }
        }
        if (landed && tt >= tl) { x = ax + vx * tl; z = az + vz * tl; y = surf(x, z) + g.half + (i % 5) * 0.012; }
        else { x = ax + vx * tt; y = ay + vy * tt - 0.5 * G * tt * tt; z = az + vz * tt; }
        const spin = Math.min(tt, landed ? tl : tt);
        if (landed && tt >= tl) _de.set(0, r4 * 6.28, L && surf(x, z) !== gy ? Math.atan(L.y[2]) : 0, 'ZYX');   // lying flat on the slope / the lawn
        else _de.set(spin * (5 + r2 * 9), r4 * 6.28 + spin * 3, spin * (4 + r3 * 8), 'XYZ');
        _rs.set(1, 1, 1); _rm.compose(_rv.set(x, y, z), _rq.setFromEuler(_de), _rs);
        g.im.setMatrixAt(j, _rm);
      }
      for (const g of D.groups) g.im.instanceMatrix.needsUpdate = true;
    }
  }
  const burstLights = [0, 1].map(() => { const l = new THREE.PointLight(0xffffff, 0, 70, 1.3); l.castShadow = false; scene.add(l); return l; });
  function updateFx(t) {
    let k = 0, rk = 0;
    let bl = 0; for (const l of burstLights) l.intensity = 0;
    for (const s of fxPool) s.visible = false;
    for (const r of ripples) r.visible = false;
    k = updateDisintegrate(t, 0);
    updateRain(t); updateDebris(t);
    for (const e of fxKeys) {
      const life = e.d || 1, lt0 = t - e.t;
      if (lt0 < 0 || lt0 > life + 1.2) continue;
      if (e.kind === 'coinrain' || e.kind === 'candyrain' || e.kind === 'debris' || e.kind === 'rain' || e.kind === 'ps') continue;   // 3D pieces: updateRain / updateDebris
      if (e.kind === 'drips') {   // water dripping off a prop for the whole span: drops fall from local points to its floor
        const P = props[e.at.prop]; if (!P || !P.holder.visible) continue;
        const pts = e.points || [[0, 1, 0]], n = e.n || 24, base = propWorld(e.at.prop, [0, 0, 0]).y, G = 38;
        for (let i = 0; i < n && k < fxPool.length; i++) {
          const r1 = fxHash(i * 1.37 + 5), r2 = fxHash(i * 2.91 + 9), per = 0.45 + 0.55 * r1, age = (lt0 + r2 * per) % per;
          const p0 = propWorld(e.at.prop, pts[i % pts.length]), h = p0.y - base, tf = Math.sqrt(2 * Math.max(h, 0.05) / G);
          if (lt0 > life || age > tf + 0.12) continue;
          const s = fxPool[k++];
          if (age <= tf) {             // falling drop, stretched a little as it speeds up
            s.position.set(p0.x, p0.y - 0.5 * G * age * age, p0.z); const sz = 0.1 * (e.size || 1);
            s.scale.set(sz, sz * (1.4 + 2.2 * age / tf), sz); s.material.opacity = 0.7;
          } else {                     // a tiny splash on the floor
            const u = (age - tf) / 0.12; s.position.set(p0.x, base + 0.08, p0.z); const sz = 0.3 * (e.size || 1) * (0.5 + u);
            s.scale.set(sz, sz * 0.35, sz); s.material.opacity = 0.8 * (1 - u);
          }
          s.visible = true; s.material.color.setRGB(0.9, 0.95, 1.0); s.material.blending = THREE.NormalBlending;
        }
        continue;
      }
      if (e.kind === 'chimney') {   // chimney smoke: a thin grey column that rises, drifts with the wind, spreads and fades (continuous)
        if (lt0 > life) continue;
        const o = fxOrigin(e), n = e.n || 40, per = e.life || 4.5, wind = e.wind || [0.9, 0, 0.25], S = e.size || 1;
        for (let i = 0; i < n && k < fxPool.length; i++) {
          const r1 = fxHash(i * 1.13 + 2), r2 = fxHash(i * 2.71 + 5), age = (lt0 + (i / n) * per) % per, u = age / per;
          const s = fxPool[k++], rise = 1.5 * age - 0.06 * age * age;
          s.position.set(o.x + wind[0] * age * age * 0.35 + (r1 - 0.5) * 0.5 * (0.3 + u), o.y + rise, o.z + wind[2] * age * age * 0.35 + (r2 - 0.5) * 0.5 * (0.3 + u));
          const sz = S * (0.7 + 3.4 * u); s.scale.set(sz, sz, sz);
          const g = 0.78 + 0.12 * r1; s.material.color.setRGB(g, g, g + 0.02);
          s.material.opacity = 0.42 * Math.min(1, u * 8) * (1 - u) ** 1.4; s.material.blending = THREE.NormalBlending; s.visible = true;
        }
        continue;
      }
      if (e.kind === 'snowfall') {   // gently falling snow over a box: at = ground centre, size [w, d], h = height; flakes drift and sway
        if (lt0 > life) continue;
        const o = fxOrigin(e), [w, dd] = e.size || [30, 30], h = e.h || 18, v = e.speed || 2.2, per = h / v, n = e.n || 260;
        for (let i = 0; i < n && k < fxPool.length; i++) {
          const r1 = fxHash(i * 1.71 + 3), r2 = fxHash(i * 2.33 + 7), r3 = fxHash(i * 3.97 + 11), age = (lt0 + r2 * per) % per;
          const s = fxPool[k++], sz = (e.flake || 0.16) * (0.6 + 0.8 * r3);
          s.position.set(o.x + (r1 - 0.5) * w + Math.sin(t * 1.3 + i) * 0.35, o.y + h - v * age, o.z + (r3 - 0.5) * dd + Math.cos(t * 1.1 + i * 0.7) * 0.3);
          s.scale.set(sz, sz, sz); s.material.color.setRGB(1, 1, 1); s.material.opacity = 0.92 * Math.min(1, age * 2, (per - age) * 2);
          s.material.blending = THREE.NormalBlending; s.visible = true;
        }
        continue;
      }
      if (e.kind === 'burst') {
        const o = fxOrigin(e), c = e.color || [0.75, 0.5, 1.0], sz = e.size || 1, u = lt0 / life;
        const env = lt0 < 0.07 ? lt0 / 0.07 : Math.max(0, 1 - (lt0 - 0.07) / (life - 0.07)) ** 1.6;   // a fast flare-up, a long falloff
        if (bl < burstLights.length && env > 0) { const L = burstLights[bl++]; L.position.copy(o); L.color.setRGB(...c); L.intensity = 900 * env * sz * sz; }   // small bursts are far dimmer (they sit right by the camera)
        for (const [scl, op, col] of [[9, 0.32, c], [3.6, 0.6, [Math.min(1, c[0] + 0.4), Math.min(1, c[1] + 0.4), Math.min(1, c[2] + 0.3)]], [1.3, 0.9, [1, 1, 1]]]) {
          if (k >= fxPool.length || env <= 0) break;
          const sp = fxPool[k++]; sp.position.copy(o); const g = scl * sz * (0.55 + 0.45 * Math.min(1, lt0 / 0.12));
          sp.scale.set(g, g, g); sp.material.color.setRGB(...col); sp.material.opacity = op * env; sp.material.blending = THREE.AdditiveBlending; sp.visible = true;
        }
        if (rk < ripples.length && lt0 < 0.9) {     // the shockwave over the ground
          const r = ripples[rk++], ru = lt0 / 0.9, rad = 1 + 24 * sz * (1 - (1 - ru) ** 2);
          r.position.set(o.x, (e.ground ?? 0.25), o.z); r.scale.set(rad, rad, rad); r.material.color.setRGB(...c); r.material.opacity = 0.7 * (1 - ru); r.material.blending = THREE.AdditiveBlending; r.visible = true;
        }
        continue;
      }
      const o = fxOrigin(e), dir = new THREE.Vector3(...(e.dir || [0, 0, -1])).normalize();
      const n = e.n || (e.kind === 'fire' ? 70 : e.kind === 'splash' ? 110 : 30);
      if (e.kind === 'splash') for (let j = 0; j < 3 && rk < ripples.length; j++) {   // three rings, one after another
        const ra = lt0 - j * 0.2; if (ra < 0 || ra > 1.8) continue;
        const r = ripples[rk++], rad = (e.size || 1) * (0.8 + ra * 4.2);
        r.visible = true; r.position.set(o.x, o.y + 0.03, o.z); r.scale.set(rad, rad, rad); r.material.opacity = 0.95 * (1 - ra / 1.8);
      }
      for (let i = 0; i < n && k < fxPool.length; i++) {
        const born = (e.kind === 'fire' || e.kind === 'smoke' || e.kind === 'motes' || e.kind === 'tears' || e.kind === 'stream') ? (i / n) * life : 0, age = lt0 - born;
        const maxAge = e.kind === 'fire' ? 0.55 : e.kind === 'smoke' ? 1.2 : e.kind === 'shards' ? 0.9 : e.kind === 'splash' ? 1.4 : e.kind === 'motes' ? 1.6 : e.kind === 'tears' ? 0.75 : e.kind === 'stream' ? (e.travel || 0.9) : 1.0;
        if (age < 0 || age > maxAge) continue;
        const s = fxPool[k++], u = age / maxAge, r1 = fxHash(i + e.t * 13), r2 = fxHash(i * 3.1 + 1), r3 = fxHash(i * 7.7 + 2);
        const spread = new THREE.Vector3(r1 - 0.5, r2 - 0.5, r3 - 0.5);
        let pos, size, col, op;
        if (e.kind === 'fire') {
          const sp = (e.speed || 14);
          pos = o.clone().addScaledVector(dir, sp * age).addScaledVector(spread, 2.2 * age * sp / 6); pos.y += age * 2;
          size = (e.size || 1) * (0.6 + u * 2.4); col = new THREE.Color().setHSL(0.13 - u * 0.11, 1, 0.6 - u * 0.25); op = 1 - u;
        } else if (e.kind === 'smoke') {
          const sc = (e.size || 1.6) / 1.6;   // e.size / e.radius / e.color: big dust clouds (a wall bursting), sandy colour
          pos = o.clone().addScaledVector(spread, e.radius || 1.5).add(new THREE.Vector3(0, age * 2.2 * Math.sqrt(sc), 0)); size = (0.8 + u * 2.5) * sc; col = e.color ? new THREE.Color(...e.color) : new THREE.Color(0.5, 0.5, 0.52); op = (e.color ? 0.62 : 0.5) * (1 - u);
        } else if (e.kind === 'splash') {   // water: a tall column + a crown of big droplets (gravity) + thick foam on the surface
          const a = r1 * Math.PI * 2, S = e.size || 1, H = e.height || 1, g = i % 4;
          if (g === 0) {          // foam / spray mist spreading on the surface
            const rr = S * (0.5 + age * (2.5 + 2.5 * r2));
            pos = o.clone().add(new THREE.Vector3(Math.cos(a) * rr, 0.3 + 0.6 * r3 * (1 - u), Math.sin(a) * rr));
            size = S * (1.8 + u * 3.0); col = new THREE.Color(1, 1, 1); op = 0.9 * (1 - u);
          } else if (g === 1) {   // central column shooting straight up
            const up = H * (10 + r3 * 9);
            pos = o.clone().add(new THREE.Vector3((r2 - 0.5) * 0.9 * S, up * age - 13 * age * age, (r3 - 0.5) * 0.9 * S));
            size = S * (0.9 + 0.6 * r2) * (1 - 0.3 * u); col = new THREE.Color(0.95, 0.98, 1); op = 1 - u * u;
            if (pos.y < o.y - 0.05) op = 0;
          } else {                // crown droplets thrown up and out
            const out = S * (2 + r2 * 4.5), up = H * (5 + r3 * 8);
            pos = o.clone().add(new THREE.Vector3(Math.cos(a) * out * age, up * age - 13 * age * age, Math.sin(a) * out * age));
            size = S * (0.5 + 0.6 * r2) * (1 - 0.35 * u); col = new THREE.Color(0.92, 0.97, 1); op = 1 - u * u;
            if (pos.y < o.y - 0.05) op = 0;   // back in the water
          }
        } else if (e.kind === 'motes') {   // soft glowing light motes spiralling up out of a picture coming alive
          const a = r1 * Math.PI * 2 + age * (2 + r2 * 2), rr = (e.radius || 0.8) * (0.3 + 0.7 * r3) * (1 + age * 0.6), S = e.size || 1;
          pos = o.clone().add(new THREE.Vector3(Math.cos(a) * rr, age * (1.2 + r2 * 1.6) * S, Math.sin(a) * rr));
          size = S * (0.16 + 0.22 * r3) * (u < 0.2 ? u / 0.2 : 1 - (u - 0.2) / 0.8) * (0.8 + 0.4 * Math.sin(t * 20 + i));
          col = new THREE.Color(...(e.color || [1, 0.92, 0.55])); op = 1;
        } else if (e.kind === 'stream') {   // a ribbon of light flowing from 'at' (a head) along an arc into 'to' (a jar)
          const T = fxOrigin({ ...e, at: e.to }), mid = o.clone().lerp(T, 0.5); mid.y += e.arc ?? 1.2;
          pos = o.clone().multiplyScalar((1 - u) * (1 - u)).addScaledVector(mid, 2 * u * (1 - u)).addScaledVector(T, u * u);
          const a = r1 * 6.283 + age * 9, rr = (e.radius || 0.22) * (1 - u * 0.75);
          pos.x += Math.cos(a) * rr; pos.y += Math.sin(a) * rr; pos.z += Math.sin(a + 1.3) * rr;
          size = (e.size || 1) * (0.14 + 0.2 * r3) * (0.75 + 0.25 * Math.sin(t * 25 + i)); col = new THREE.Color(...(e.color || [1, 0.85, 0.4])); op = 1;
        } else if (e.kind === 'tears') {   // drops from both eyes: run down the cheek, then fall
          const a = actors[e.at.actor], sc = a.scale, side = i % 2 ? 1 : -1;
          a.head.updateWorldMatrix(true, false);
          const run = Math.min(age, 0.35) / 0.35;                    // 0 = under the eye .. 1 = at the jaw
          const cheek = new THREE.Vector3(side * 0.27 * (e.spread || 1), 0.0 - run * 0.48, -0.615).applyMatrix4(a.head.matrixWorld);
          pos = cheek; if (age > 0.35) pos.y -= 9 * (age - 0.35) * (age - 0.35) * sc;
          size = 0.15 * sc * (e.size || 1) * (age < 0.08 ? age / 0.08 : 1); col = new THREE.Color(0.35, 0.7, 1); op = age > 0.35 ? 1 - (age - 0.35) / 0.4 : 1;
        } else if (e.kind === 'shards') {
          const v = spread.clone().multiplyScalar(7); v.y = 3 + r2 * 5;
          pos = o.clone().addScaledVector(v, age); pos.y -= 9 * age * age; size = 0.22; col = new THREE.Color(...(e.color || [1, 0.96, 0.85])); op = 1 - u * u;
        } else {
          const a = i / n * Math.PI * 2 + r1, rr = 0.4 + age * (e.radius || 3);
          pos = o.clone().add(new THREE.Vector3(Math.cos(a) * rr, Math.sin(a) * rr * 0.7, Math.sin(a * 1.3) * 0.3)); size = 0.5 * (1 - u); col = new THREE.Color(...(e.color || [1, 0.94, 0.45])); op = 1 - u;
        }
        s.visible = true; s.position.copy(pos); s.scale.set(size, size, size);
        s.material.color.copy(col); s.material.opacity = op;
        s.material.blending = e.kind === 'smoke' || e.kind === 'shards' || e.kind === 'splash' || e.kind === 'tears' ? THREE.NormalBlending : THREE.AdditiveBlending;
      }
    }
  }
  let lt = lightingAt(0);

  const actors = {};
  let seed = 1;
  for (const [id, spec] of Object.entries(story.actors)) {
    const a = buildActor(spec, hair, seed * 101);
    a.seed = seed++ * 1.7;
    a.scale = spec.scale || 1;
    a.root.userData.label = 'actor:' + id;
    scene.add(a.root);
    actors[id] = a;
  }
  const tracks = buildTracks(story);
  // statues: a cube camera at the chest renders the scene around them each frame (the statue itself hidden) = real reflections
  const statueCams = [];
  for (const a of Object.values(actors)) if (a.root.userData.statueMat) {
    const rt = new THREE.WebGLCubeRenderTarget(256, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const cc = new THREE.CubeCamera(0.5, 1500, rt); scene.add(cc);
    a.root.userData.statueMat.envMap = rt.texture; a.root.userData.statueMat.envMapIntensity = 1.15;
    statueCams.push({ a, cc });
  }
  const _sp = new THREE.Vector3();
  function updateStatueCams() {
    for (const { a, cc } of statueCams) {
      if (!a.root.visible) continue;
      a.root.getWorldPosition(_sp);
      if (_sp.distanceTo(camera.position) > 220) continue;
      cc.position.set(_sp.x, _sp.y + 4.2 * (a.scale || 1), _sp.z);
      a.root.visible = false; cc.update(renderer, scene); a.root.visible = true;
    }
  }

  const spTex = sparkleTexture();
  const sparkles = [];
  for (let i = 0; i < 60; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: spTex, color: 0xffef7a, transparent: true, depthWrite: false }));
    s.visible = false; scene.add(s); sparkles.push(s);
  }

  // ground mist: soft drifting sprites in story.mist = {x:[x0,x1], z:[z0,z1], n, color:[r,g,b], opacity, size:[a,b], avoid:[[x,z,r],...]}
  const mistSprites = [];
  if (story.mist) {
    const M = story.mist, mt = puffTex;
    let seed = 7; const RR = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < (M.n || 150); i++) {
      const sz = lerp(M.size?.[0] || 6, M.size?.[1] || 12, RR());
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: mt, color: new THREE.Color(...(M.color || [0.6, 0.7, 0.75])), transparent: true, depthWrite: false, fog: true, opacity: 0 }));
      s.scale.set(sz, sz * 0.42, 1);
      s.userData = { x: lerp(M.x[0], M.x[1], RR()), z: lerp(M.z[0], M.z[1], RR()), y: lerp(M.y?.[0] ?? 0.4, M.y?.[1] ?? 2.2, RR()), ph: RR() * 6.28, sp: 0.15 + RR() * 0.25 };
      s.renderOrder = 2; scene.add(s); mistSprites.push(s);
    }
  }
  const camera = new THREE.PerspectiveCamera(60, W / H, 0.1, 2000);
  // soft fill light riding on the camera: keeps faces readable at night (film-style key/fill)
  const camFill = new THREE.PointLight(0xc8d4ff, 0, 0, 2); scene.add(camFill);
  const out = document.getElementById('out');
  out.width = W; out.height = H;
  const og = out.getContext('2d');
  const glow = document.createElement('canvas'); glow.width = W / 4; glow.height = H / 4;
  const gg = glow.getContext('2d');

  const resolveLook = (lk, t) => {
    if (Array.isArray(lk)) return new THREE.Vector3(...lk);
    if (lk.prop) { const v = propWorld(lk.prop, [0, 0, 0]); v.y += lk.y || 0; return v; }
    const a = actors[lk.actor]; a.root.updateMatrixWorld(true);
    return new THREE.Vector3(a.root.position.x, a.root.position.y + lk.y, a.root.position.z);
  };
  // camera position: [x,y,z] or {actor, off:[dx,dy,dz]} (a tracking camera that rides along with a walker) or {prop, off}
  const resolvePos = (p, t) => {
    if (Array.isArray(p)) return new THREE.Vector3(...p);
    const o = p.off || [0, 0, 0];
    if (p.prop) return propWorld(p.prop, [0, 0, 0]).add(new THREE.Vector3(...o));
    const a = actors[p.actor]; a.root.updateMatrixWorld(true);
    return new THREE.Vector3(a.root.position.x + o[0], a.root.position.y + o[1], a.root.position.z + o[2]);
  };
  // impact kicks: actions {a:'camkick', t, amp, d} add a sharp decaying shake on stomps, roars, crashes
  const camKicks = story.actions.filter((e) => e.a === 'camkick');
  const flashes = story.actions.filter((a) => a.a === 'flash');
  // ---- edge glow (user's reference: dark smoky tendrils of colour creeping in from the screen edges and pulsing, like power or
  // corruption seeping in): {a:'edgeglow', t, d, color:[r,g,b] (the bright fringe), dark:[r,g,b] (the core at the very edge), amp}
  const edgeKeys = story.actions.filter((a) => a.a === 'edgeglow');
  const EW = 216, EH = 384, edgeCv = document.createElement('canvas'); edgeCv.width = EW; edgeCv.height = EH;
  const edgeCtx = edgeCv.getContext('2d'), edgeImg = edgeCtx.createImageData(EW, EH);
  const NZ = 64, nzTab = new Float32Array(NZ * NZ); { let sd = 9; for (let i = 0; i < nzTab.length; i++) { sd = (sd * 16807) % 2147483647; nzTab[i] = sd / 2147483647; } }
  const vnoise = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
    const a = nzTab[((yi & 63) * NZ) + (xi & 63)], b = nzTab[((yi & 63) * NZ) + ((xi + 1) & 63)], c = nzTab[(((yi + 1) & 63) * NZ) + (xi & 63)], d = nzTab[(((yi + 1) & 63) * NZ) + ((xi + 1) & 63)];
    return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy; };
  const fbm = (x, y) => 0.55 * vnoise(x, y) + 0.3 * vnoise(x * 2.1 + 5.2, y * 2.1 - 1.7) + 0.15 * vnoise(x * 4.3 - 3.1, y * 4.3 + 7.7);
  function drawEdgeGlow(t) {
    let amp = 0, col = null, dark = null;
    for (const e of edgeKeys) {
      const dt = t - e.t, d = e.d || 1.5; if (dt < 0 || dt > d) continue;
      const env = Math.min(1, dt / 0.35) * Math.min(1, (d - dt) / 0.6);       // creeps in fast, lingers, ebbs away
      const a = (e.amp ?? 1) * env * (0.85 + 0.15 * Math.sin(dt * 7.5));       // a slow pulse, like breathing
      if (a > amp) { amp = a; col = e.color || [150, 60, 240]; dark = e.dark || [24, 0, 46]; }
    }
    if (amp <= 0.01) return null;
    const px = edgeImg.data, reach = 0.07 + 0.11 * amp;
    for (let y = 0; y < EH; y++) for (let x = 0; x < EW; x++) {
      const u = x / EW, v = y / EH, ex = Math.min(u, 1 - u), ey = Math.min(v, 1 - v) * 0.62;   // distance to the nearest edge (sides reach in further)
      const e0 = Math.min(ex, ey);
      const n = fbm(u * 5.0 + t * 0.35, v * 8.0 - t * 0.22), w = fbm(u * 11 - t * 0.6, v * 17 + t * 0.4);
      const e1 = e0 + (n - 0.5) * 0.16 * (0.6 + amp) - (w - 0.5) * 0.05;         // ragged, smoky, moving
      let k = 1 - e1 / reach; k = k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
      const i4 = (y * EW + x) * 4, core = Math.min(1, k * 1.5) ** 2;           // deep dark right at the edge, bright wisps at the fringe
      const fr = k * (1 - core) * 1.6 + 0.25 * k;
      px[i4] = dark[0] * core + col[0] * Math.min(1, fr); px[i4 + 1] = dark[1] * core + col[1] * Math.min(1, fr); px[i4 + 2] = dark[2] * core + col[2] * Math.min(1, fr);
      const pz = fbm(u * 3.2 + t * 0.18 + 9.1, v * 5.5 - t * 0.12 + 2.3);       // patchy: wisps and clouds with gaps, not a solid band
      const patch = pz < 0.38 ? 0 : pz > 0.66 ? 1 : (pz - 0.38) / 0.28;
      px[i4 + 3] = 255 * Math.pow(k, 1.3) * (0.3 + 0.7 * patch) * Math.min(0.92, amp);
    }
    edgeCtx.putImageData(edgeImg, 0, 0);
    return edgeCv;
  }   // {a:'flash', color:[r,g,b], amp 0..1, d}: the whole frame lights up and fades (a blast of magic)
  const noise = (t, s) => Math.sin(t * 13.1 + s) * 0.5 + Math.sin(t * 7.3 + s * 2.1) * 0.35 + Math.sin(t * 23.7 + s * 0.7) * 0.15;

  // every pixel pays for every point light, so lights whose reach does not touch the view are switched off for the frame (the picture
  // stays the same). The count is rounded up to a few fixed sizes: each new count makes three.js compile every shader again.
  const pointLights = []; scene.traverse((o) => { if (o.isPointLight && o !== camFill) pointLights.push(o); });
  const LIGHT_STEPS = look.lampSteps || (PBR ? [3, 6, 9, 12, 16, 20, 999] : [2, 5, 9, 14, 20, 999]), _fr = new THREE.Frustum(), _lsp = new THREE.Sphere(), _pm = new THREE.Matrix4();
  // ---- shadows from torches, candles and lamps: the two lamps that matter most in a shot hand their light to two shadow-casting stand-ins (a
  // fixed number, so the shaders never have to be rebuilt; picked once per shot, so shadows never jump in the middle of it)
  const _sd = new THREE.Vector3(), _sx = new THREE.Vector3(), _sy = new THREE.Vector3(), rigs = [], lampPick = new Map();
  if (PBR) for (let i = 0; i < (look.lampShadows ?? 2); i++) {
    const l = new THREE.PointLight(0xffffff, 0, 30, 1.2); l.castShadow = true; l.shadow.mapSize.setScalar(look.shadow && look.shadow < 4096 ? 256 : 512);
    l.shadow.camera.near = 1.1; l.shadow.bias = -0.004; l.shadow.normalBias = 0.06; l.shadow.radius = 3; scene.add(l); rigs.push(l);
  }
  const _wp = new THREE.Vector3();
  const lampOn = (l) => { for (let q = l.parent; q; q = q.parent) if (!q.visible) return false; return true; };   // a lamp inside a hidden prop is off (its place is stale: the origin, or where it was last seen)
  function pickShadowLamps(shot, t) {
    let pick = lampPick.get(shot);
    if (!pick) {
      const L0 = resolveLook(shot.from.look, t).lerp(resolveLook(shot.to.look, t), 0.5);
      pick = pointLights.filter((l) => window.GHOSTS || lampOn(l)).map((l) => { l.updateWorldMatrix(true, false); const d = _wp.setFromMatrixPosition(l.matrixWorld).distanceTo(L0); return [l.intensity * Math.max(0, 1 - d / (l.distance || 60)) ** 2 / (d + 3), l]; }).filter((q) => q[0] > 0.02).sort((a, b) => b[0] - a[0]).slice(0, rigs.length).map((q) => q[1]);
      lampPick.set(shot, pick);
    }
    rigs.forEach((r, i) => {
      const l = pick[i]; r.userData.of = l || null;
      r.userData.ghost = !!l && !lampOn(l);
      if (!l || !(l.intensity > 0) || (r.userData.ghost && !window.GHOSTS)) { r.intensity = 0; r.userData.of = null; return; }
      r.position.setFromMatrixPosition(l.matrixWorld); r.position.y += 0.75;           // out of its own cup or holder
      r.color.copy(l.color); r.intensity = l.intensity; r.distance = l.distance; r.decay = l.decay; r.shadow.camera.far = l.distance || 60; r.shadow.camera.updateProjectionMatrix();
    });
  }
  const inZone = (z, p) => p.x > z[0] && p.x < z[1] && p.z > z[2] && p.z < z[3];   // a lamp in a side room (light.zone = [x0, x1, z0, z1]) only burns while the camera or what it looks at is in there
  function cullLights() {
    if (window.NO_LIGHT_CULL && !rigs.length) { for (const l of pointLights) l.visible = true; return; }
    camera.updateMatrixWorld(true); _fr.setFromProjectionMatrix(_pm.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    const on = [], idle = [];
    const taken = new Set(rigs.map((r) => r.userData.of));
    for (const l of pointLights) { if (taken.has(l)) { l.visible = false; continue; } l.updateWorldMatrix(true, false); _lsp.center.setFromMatrixPosition(l.matrixWorld); _lsp.radius = l.distance || 1e6; const zn = l.userData.zone, away = PBR && (camera.position.distanceTo(_lsp.center) > 120 + _lsp.radius || (zn && !inZone(zn, camera.position) && !inZone(zn, sun.target.position))); (l.intensity > 0 && !away && _fr.intersectsSphere(_lsp) ? on : idle).push(l); }
    const want = LIGHT_STEPS.find((n) => n >= on.length);
    for (const l of on) l.visible = true;
    idle.forEach((l, i) => { l.visible = on.length + i < want; });
  }

  // warm people melt the snow (preview/wet.js): spec.warm = radius, or from a moment on: {a: 'warm', actor, r}
  const warmOnes = Object.keys(story.actors || {}).map((id) => ({ id, keys: story.actions.filter((a) => a.a === 'warm' && a.actor === id), r: story.actors[id].warm || 0 })).filter((w) => w.r || w.keys.length).map((w) => ({ get r() { return w.now; }, at: (tt) => { const k = w.keys.filter((q) => q.t <= tt).pop(); w.now = k ? k.r * clamp01((tt - k.t) / (k.d || 1.2)) : w.r; if (!(w.now > 0.05)) return null; const s = actorState(tracks[w.id], tt); return { x: s.x, z: s.z, h: s.h }; } }));
  const particles = createParticles(scene, story, { light: () => lt || {}, propWorld, burnWorld, actorState: (id, tt) => actorState(tracks[id], tt), scale: (id) => actors[id].scale || 1,
    head: (id) => { actors[id].head.updateWorldMatrix(true, false); return actors[id].head.matrixWorld; } },
    [...(map.particles || []), ...Object.entries(story.actors).flatMap(([id, s]) => (s.mist || []).map((m) => ({ ...m, at: { actor: id, ...m.at } })))]);   // mist that belongs to a character goes where they go
  // ---- emissive bloom: only what shines (neon, flames, glowing marks, sparks) is drawn once more, alone and unlit, against the depth that is
  // already there (so walls still hide it), blurred at three sizes and added on top. White walls and faces never bloom.
  const EM = [[2, 5, 0.16], [5, 8, 0.26], [12, 11, 0.42]].map(([div, blur, a]) => { const c = document.createElement('canvas'); c.width = Math.round(W / div); c.height = Math.round(H / div); return { c, g: c.getContext('2d'), blur, a }; });
  function emissiveBloom() {
    const k = (look.emissive ?? 1) * lerp(0.6, 1.0, clamp01(lt.night)); if (k <= 0) return;
    const sm = renderer.shadowMap.autoUpdate, ei = scene.environmentIntensity; renderer.shadowMap.autoUpdate = false; scene.environmentIntensity = 0;
    camera.layers.set(2); renderer.autoClear = false; renderer.clear(true, false, false); particles.emissiveOnly(true);
    renderer.render(scene, camera);
    particles.emissiveOnly(false); renderer.autoClear = true; camera.layers.set(0); renderer.shadowMap.autoUpdate = sm; scene.environmentIntensity = ei;
    og.save(); og.globalCompositeOperation = 'lighter';
    let src = renderer.domElement;
    for (const e of EM) { e.g.filter = `blur(${e.blur * W / 1080}px)` + (src === renderer.domElement ? ' saturate(1.7)' : ''); e.g.globalCompositeOperation = 'copy'; e.g.drawImage(src, 0, 0, e.c.width, e.c.height); og.globalAlpha = e.a * k; og.drawImage(e.c, 0, 0, W, H); src = e.c; }
    og.restore();
  }
  const meteors = Object.values(PRESETS).some((p) => p.meteors && lightKeys.concat(story.lighting || {}).some((k) => PRESETS[k.preset] === p)) ? createMeteors(scene) : null, metKeys = story.actions.filter((a) => a.a === 'meteors').sort((a, b) => a.t - b.t);
  const metAt = (t) => { let v = 1; for (const k of metKeys) if (k.t <= t) v = lerp(v, k.k, smooth(clamp01((t - k.t) / (k.d || 0.01)))); return v; };
  // ---- volumetric light: beams and glow in the air (volumetric.js)
  const volumetric = PBR && (look.volumetric ?? (map.volumetric ? 1 : 0)) > 0 ? createVolumetric(renderer, scene, W, H) : null, volKeys = story.actions.filter((a) => a.a === 'vol').sort((a, b) => a.t - b.t);
  const volAt = (t) => { let v = 1; for (const k of volKeys) if (k.t <= t) v = lerp(v, k.k, smooth(clamp01((t - k.t) / (k.d || 0.01)))); return v * (look.volumetric ?? 1); };
  // ---- colour grading (user, Series 117 Part 2), like a film grade: an S-curve for contrast, one tint in the shadows and another in the highlights,
  // and saturation - all worked out per pixel after the bloom and before captions. Every light preset has its own grade; {a:'grade', name, t, d} overrides
  // it ('auto' hands it back) and crossfades over d. keep: this hue stays coloured while the rest of the picture is drained.
  const GRADES = {   // sh / hi: r g b added in the shadows / highlights, c: contrast, s: saturation, lift: raised blacks
    winterday: { sh: [0.0, 0.012, 0.04], hi: [0.03, 0.016, -0.012], c: 1.08, s: 1.14, lift: 0.0 }, icy: { sh: [-0.012, 0.006, 0.05], hi: [0.02, 0.012, 0.0], c: 1.06, s: 1.06, lift: 0.008 },
    none: { sh: [0, 0, 0], hi: [0, 0, 0], c: 0, s: 1, lift: 0 },
    academy: { sh: [-0.012, 0.004, 0.03], hi: [0.03, 0.012, -0.03], c: 0.26, s: 1.08, lift: 0 },          // outdoors: clean sunlight, cool shade
    golden: { sh: [-0.012, 0.006, 0.042], hi: [0.05, 0.016, -0.06], c: 0.34, s: 1.06, lift: 0 },           // hallway, classroom: honey light, blue shade
    recap: { sh: [0.1, 0.035, -0.045], hi: [0.13, 0.045, -0.22], c: 0.16, s: 0.44, lift: 0.045, keep: 1 },  // a flashback: faded sepia like an old photograph, only the violet mark keeps its colour
    arcane: { sh: [0.012, -0.01, 0.05], hi: [0.045, 0.012, -0.02], c: 0.4, s: 1.12, lift: 0 },              // the forbidden shelves: violet dark, amber candles
    tense: { sh: [-0.02, 0.008, 0.05], hi: [0.035, 0.004, -0.035], c: 0.46, s: 0.94, lift: 0 },              // the argument: teal and orange, hard contrast
    violet: { sh: [0.022, -0.02, 0.06], hi: [0.03, -0.012, 0.05], c: 0.48, s: 1.14, lift: 0 },               // the mark blazing
    autumn: { sh: [-0.016, 0.0, 0.036], hi: [0.05, 0.02, -0.055], c: 0.36, s: 0.98, lift: 0 },                  // story 15: a small town in October: honey light, cold shade
    dread: { sh: [-0.014, 0.004, 0.05], hi: [0.034, 0.004, -0.03], c: 0.46, s: 0.96, lift: 0, keep: 0.4 },         // story 15: his bedroom at nine: blue moonlight against one warm lamp, purple stays purple
    cozy: { sh: [0.0, 0.0, 0.02], hi: [0.045, 0.016, -0.045], c: 0.28, s: 1.12, lift: 0.004 },                    // story 16: a warm kitchen, honey light, clean colours
    tears: { sh: [-0.014, 0.0, 0.04], hi: [-0.012, 0.004, 0.02], c: 0.32, s: 0.74, lift: 0.004 },               // story 16: the soup is sad: the colour washes out into blue-grey
    longago: { sh: [0.095, 0.04, -0.035], hi: [0.115, 0.045, -0.2], c: 0.22, s: 0.3, lift: 0.04, keep: 1, pure: 1 },   // Series 117 Part 3: a hundred years back. Older than 'recap', and violet stays a true violet (pure: the warm tint leaves it alone)
    recapfire: { sh: [0.1, 0.035, -0.045], hi: [0.13, 0.045, -0.22], c: 0.2, s: 0.44, lift: 0.035, keep: 1, fire: 1 },   // a flashback with fire in it
    longfire: { sh: [0.07, 0.028, -0.03], hi: [0.1, 0.035, -0.16], c: 0.34, s: 0.4, lift: 0.02, keep: 1, pure: 1, fire: 1 },   // the same, but fire keeps its colour too (the burning page)
    crimson: { sh: [0.02, -0.012, 0.018], hi: [0.05, 0.006, -0.05], c: 0.42, s: 1.1, lift: 0, keep: 0.6, pure: 0.8 },   // the red sky: black-red shade, burning light; violet stays violet
    erased: { sh: [-0.006, 0.004, 0.034], hi: [-0.014, 0, 0.022], c: 0.42, s: 0.24, lift: 0.01, keep: 1 },     // a memory gone: the colour drains out, only violet stays
    lonely: { sh: [-0.012, 0.0, 0.045], hi: [-0.012, 0.0, 0.012], c: 0.36, s: 0.66, lift: 0.006 },           // after it
    ember: { sh: [-0.012, 0.0, 0.04], hi: [0.07, 0.008, -0.07], c: 0.42, s: 1.12, lift: 0 },                 // the altar: fire against the night
  };
  const GRADE_OF = { kindday: 'academy', kindnight: 'arcane', kinddawn: 'golden', kindmorn: 'golden', kindclass: 'academy', classnight: 'arcane', kindbed: 'arcane', mossroom: 'cozy', snowday: 'winterday', stormcoming: 'tears', blizzard: 'icy', oldstorm: 'icy', oldsunrise: 'golden', warmhall: 'cozy', coldmorning: 'winterday', finchnight: 'icy', day: 'academy', softday: 'academy', dusk: 'golden', hallday: 'golden', towerdim: 'tense', hallmoon: 'arcane', nightin: 'arcane', night: 'arcane', altarnight: 'ember', redsky: 'crimson', redback: 'crimson', redhall: 'crimson', redgreat: 'crimson', redpass: 'crimson', redwood: 'crimson', office: 'crimson', officeblast: 'crimson', forestnight: 'arcane', forestdark: 'arcane', postday: 'autumn', postnight: 'dread', bednight: 'dread', hallnight: 'dread', hidenight: 'dread', hatdeep: 'arcane', lunchday: 'cozy', granday: 'cozy', wardday: 'cozy', warddusk: 'golden', lunchsad: 'tears', dawnkitchen: 'dread', homenight: 'dread', garage: 'tears' };
  const gradeKeys = story.actions.filter((a) => a.a === 'grade').sort((a, b) => a.t - b.t);
  const gradeName = (t) => { let p = story.lighting?.preset || 'day'; for (const k of lightKeys) if (k.t <= t) p = k.preset; return GRADE_OF[p] || 'none'; };
  const _gt = [new Uint8ClampedArray(256), new Uint8ClampedArray(256), new Uint8ClampedArray(256)];
  function colourGrade(t) {
    if (!PBR || look.grading === 0) return;
    let cur = GRADES[gradeName(t)], prev = cur, u = 1;
    for (const k of gradeKeys) if (k.t <= t) { prev = k.t > 0 ? cur : GRADES[k.name] || cur; cur = k.name === 'auto' ? GRADES[gradeName(t)] : GRADES[k.name]; u = smooth(clamp01((t - k.t) / (k.d || 0.01))); }
    const L = (f) => lerp(prev[f] || 0, cur[f] || 0, u), c = L('c'), sat = L('s'), lift = L('lift'), keep = L('keep'), pure = L('pure'), fire = L('fire'), A = look.grading ?? 1;
    for (let q = 0; q < 3; q++) {
      const sh = lerp(prev.sh[q], cur.sh[q], u), hi = lerp(prev.hi[q], cur.hi[q], u);
      for (let v = 0; v < 256; v++) { const x = v / 255, s = x * x * (3 - 2 * x), y = lerp(x, s, c * A); _gt[q][v] = 255 * (lift * A * (1 - y) + y + A * (sh * (1 - y) * (1 - y) * Math.min(1, y * 7) + hi * y * y)); }
    }
    const im = og.getImageData(0, 0, W, H), d = im.data, [R, G, B] = _gt, k = 1 + (sat - 1) * A;
    for (let i = 0; i < d.length; i += 4) {
      let r = R[d[i]], g = G[d[i + 1]], b = B[d[i + 2]];
      if (pure) { const r0 = d[i], g0 = d[i + 1], b0 = d[i + 2], v = b0 > r0 * 0.8 ? pure * Math.min(1, Math.max(0, (Math.min(r0, b0) - g0 - 5) / 26)) : 0; r += (r0 - r) * v; g += (g0 - g) * v; b += (b0 - b) * v; }
      let hot = 0; if (fire) { const r0 = d[i], g0 = d[i + 1], b0 = d[i + 2]; hot = fire * clamp01((r0 - b0 - 112) / 50) * clamp01((r0 - 150) / 60); r += (r0 - r) * hot; g += (g0 - g) * hot; b += (b0 - b) * hot; }
      const y = 0.299 * r + 0.587 * g + 0.114 * b;
      let s = k + (1.1 - k) * hot; if (keep) { const vi = Math.min(1, Math.max(0, (Math.min(r, b) - g - 5) / 26)) * (b > r * 0.8 ? 1 : 0); s += (1.15 - s) * vi * keep; }
      d[i] = y + (r - y) * s; d[i + 1] = y + (g - y) * s; d[i + 2] = y + (b - y) * s;
    }
    og.putImageData(im, 0, 0);
  }
  // ---- flashbacks (user, Series 117 Part 2): {a:'flashback', t, on:true} .. {a:'flashback', t, on:false}, together with the 'recap' grade.
  // While it is on: a soft dream glow, the edges out of focus, cream mist drifting round the frame, a slow warm light leak and fine film grain.
  // On the cut itself, in and out: the picture ripples like water and washes to white (from 0.3 s before the cut to 0.5 s after it). Captions are drawn on top, untouched.
  const fbKeys = story.actions.filter((a) => a.a === 'flashback').sort((a, b) => a.t - b.t);
  let fbA = null, fbB = null, fbGrain = null;
  const fbOn = (t) => { let on = false; for (const k of fbKeys) if (k.t <= t + 1e-4) on = !!k.on; return on; };
  const fbCut = (t) => { let v = 0; for (const k of fbKeys) { const d = t - k.t; if (d >= -0.3 && d < 0) v = Math.max(v, Math.pow((d + 0.3) / 0.3, 2)); else if (d >= 0 && d < 0.5) v = Math.max(v, Math.pow(1 - d / 0.5, 2)); } return v; };
  function flashbackLook(t) {
    const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    fbA = fbA || cv(W >> 2, H >> 2); fbB = fbB || cv(W >> 2, H >> 2);
    const w = fbA.width, h = fbA.height, q = W / 1080, ga = fbA.getContext('2d'), gb = fbB.getContext('2d');
    ga.globalCompositeOperation = 'copy'; ga.filter = `blur(${5 * q}px) brightness(1.06)`; ga.drawImage(out, 0, 0, w, h); ga.filter = 'none';
    og.save();
    og.globalCompositeOperation = 'lighten'; og.globalAlpha = 0.42; og.drawImage(fbA, 0, 0, W, H);                       // the dream glow: bright parts bleed softly
    gb.globalCompositeOperation = 'copy'; gb.drawImage(fbA, 0, 0); gb.globalCompositeOperation = 'destination-in';       // the edges out of focus
    gb.save(); gb.translate(w / 2, h * 0.47); gb.scale(w / 2, h / 2);
    const m = gb.createRadialGradient(0, 0, 0.62, 0, 0, 1.12); m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(1, 'rgba(0,0,0,1)'); gb.fillStyle = m; gb.fillRect(-1, -1, 2, 2.2); gb.restore();
    og.globalCompositeOperation = 'source-over'; og.globalAlpha = 0.95; og.drawImage(fbB, 0, 0, W, H); og.globalAlpha = 1;
    const ell = (x, y, rx, ry, r0, stops, op) => { og.save(); og.globalCompositeOperation = op || 'source-over'; og.translate(x, y); og.scale(rx, ry); const e = og.createRadialGradient(0, 0, r0, 0, 0, 1); stops.forEach((s, k) => e.addColorStop(k / (stops.length - 1), s)); og.fillStyle = e; og.fillRect(-x / rx, -y / ry, W / rx, H / ry); og.restore(); };
    const br = 1 + 0.02 * Math.sin(t * 1.1);
    ell(W / 2, H * 0.47, W * 0.72 * br, H * 0.68 * br, 0.52, ['rgba(255,240,214,0)', 'rgba(255,240,214,0.15)', 'rgba(255,240,214,0.64)']);   // cream mist closing in from the edges
    for (let k = 0; k < 11; k++) {                                                                                       // puffs of it drift slowly round the rim
      const an = k / 11 * Math.PI * 2 + 0.16 * t * (k % 2 ? 1 : -1) + k, R0 = 1 + 0.05 * Math.sin(t * 0.8 + k * 2.1);
      const x = W / 2 + Math.cos(an) * W * 0.53 * R0, y = H * 0.48 + Math.sin(an) * H * 0.51 * R0, r = W * (0.2 + 0.06 * Math.sin(k * 3.7));
      ell(x, y, r, r * 1.15, 0, ['rgba(255,245,224,0.34)', 'rgba(255,243,220,0.16)', 'rgba(255,240,214,0)']);
    }
    ell(W * (0.02 + 0.1 * Math.sin(t * 0.5)), H * (0.3 + 0.12 * Math.sin(t * 0.37 + 1)), W * 0.62, H * 0.34, 0, ['rgba(255,150,60,0.24)', 'rgba(255,150,60,0.1)', 'rgba(255,150,60,0)'], 'screen');   // a warm light leak
    if (!fbGrain) { fbGrain = cv(270, 270); const g = fbGrain.getContext('2d'), im = g.createImageData(270, 270), R = rng(77); for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (R() + R() - 1) * 120; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); }
    const gR = rng(Math.round(t * 30) + 5), gx = -Math.floor(gR() * 270) * 2 * q, gy = -Math.floor(gR() * 270) * 2 * q;
    og.globalCompositeOperation = 'soft-light'; og.globalAlpha = 0.2; for (let y = gy; y < H; y += 540 * q) for (let x = gx; x < W; x += 540 * q) og.drawImage(fbGrain, x, y, 540 * q, 540 * q);   // film grain
    og.restore();
  }
  let fbRip = null;
  function flashbackCut(t, k) {   // the ripple + the wash to white
    if (!fbRip) { fbRip = document.createElement('canvas'); fbRip.width = W; fbRip.height = H; }
    const g = fbRip.getContext('2d'), q = W / 1080, amp = 34 * q * k, m = amp + 2; g.globalCompositeOperation = 'copy'; g.drawImage(out, 0, 0);
    const st = Math.max(2, Math.round(4 * q));
    for (let y = 0; y < H; y += st) { const dx = amp * (0.7 * Math.sin(y / (74 * q) + t * 17) + 0.3 * Math.sin(y / (31 * q) - t * 23)); og.drawImage(fbRip, 0, y, W, st, -m + dx, y, W + 2 * m, st); }
    og.fillStyle = `rgba(255,248,234,${(0.94 * k).toFixed(3)})`; og.fillRect(0, 0, W, H);
  }
  let lastT = 0, lastFr = -9, lastShot = null, lodShot = null;
  const eyeKeys = story.actions.filter((a) => a.a === 'eyes').sort((a, b) => a.t - b.t), storyEyes = (t) => { let v = true; for (const k of eyeKeys) if (k.t <= t) v = k.on; return v; };   // {a: 'eyes', t, on}
  const houseLights = pointLights.filter((l) => l.userData.house !== undefined); let lastHouse = 1;
  const lampKeys = story.actions.filter((a) => a.a === 'lamps').sort((a, b) => a.t - b.t), lampAt = (t) => { let v = 1; for (const k of lampKeys) if (k.t <= t) v = lerp(v, k.k, clamp01((t - k.t) / (k.d || 0.01))); return v; };   // {a: 'lamps', t, k, d}: turns all lamps of the map down (0 in full daylight: nobody sees them, and a frame takes a third less time)
  const depthOnly = new THREE.MeshBasicMaterial({ colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 });
  function renderFrame(t) {
    setFoliageTime(t); setWaterTime(t);
    lastT = t;
    lt = lightingAt(t); setBloomTime(t, lt.bloomGlow || 0, lt.bloomWind ?? 1);
    skyMat.uniforms.night.value = lt.night; skyMat.uniforms.gold.value = lt.gold || 0; skyMat.uniforms.red.value = lt.red || 0; skyMat.uniforms.time.value = t; skyMat.uniforms.rich.value = lt.rich || 0; skyMat.uniforms.dawn.value = lt.dawn || 0; if (lt.sunDir) skyMat.uniforms.sunD.value.set(...lt.sunDir); skyMat.uniforms.veil.value = lt.veil || 0; skyMat.uniforms.veilCol.value.copy(lt.fog); if (lt.eye) skyMat.uniforms.eye.value.set(...lt.eye);
    sun.intensity = lt.sun; sun.color.copy(lt.sunCol);
    hemi.intensity = lt.amb; hemi.color.copy(lt.sky); hemi.groundColor.copy(lt.gnd);
    scene.fog.color.copy(lt.fog); scene.fog.near = lt.near; scene.fog.far = lt.far;
    renderer.toneMappingExposure = lt.exp;
    if (envs) { scene.environment = envs[lt.night > 0.5 ? 1 : 0]; scene.environmentIntensity = lt.env; }
    for (const m of mistSprites) {
      const u = m.userData;
      m.position.set(u.x + Math.sin(t * u.sp + u.ph) * 1.6, u.y + Math.sin(t * 0.4 + u.ph) * 0.15, u.z + Math.cos(t * u.sp * 0.7 + u.ph) * 1.2);
      m.material.opacity = (story.mist.opacity ?? 0.22) * lt.mist;
      m.material.color.setRGB(...(story.mist.color || [0.6, 0.7, 0.75])).multiplyScalar(1 - 0.62 * lt.night); // sprites are unlit: dim them at night
      m.visible = lt.mist > 0.01;
    }
    for (const l of lampLights) l.intensity = 260 * lt.lamps;
    if (lampKeys.length) lt.house *= lampAt(t);
    if (lt.house !== lastHouse) { lastHouse = lt.house; for (const l of houseLights) l.intensity = l.userData.house * lt.house; }
    for (const sp of mapInfo.spinners) { sp.grp.rotation.set(0, 0, 0); sp.grp.rotateOnAxis(sp.axis, t * sp.rpm * Math.PI / 30); }
    for (const fl of mapInfo.flicker) fl.L.intensity = lt.house * fl.base * (0.78 + 0.12 * Math.sin(t * 17 + fl.ph) + 0.1 * Math.sin(t * 31 + fl.ph * 2.3));
    for (const m of mapInfo.flames) {
      const u = m.userData, k = ((t * u.sp / u.h) + u.ph) % 1;            // 0 = born at the base .. 1 = gone at the top
      const sway = Math.sin(t * 6 + u.wob) * 0.12 * k;
      m.position.set(u.c[0] + Math.cos(u.a) * u.r * (1 - k * 0.8) + sway, u.c[1] + k * u.h, u.c[2] + Math.sin(u.a) * u.r * (1 - k * 0.8) + sway * 0.6);
      const col = k < 0.35 ? [1, 0.93 - k * 0.4, 0.62 - k * 1.2] : [1, 0.79 - (k - 0.35) * 0.9, 0.2 - (k - 0.35) * 0.3];
      m.material.color.setRGB(col[0], Math.max(0.15, col[1]), Math.max(0.05, col[2]));
      m.material.opacity = Math.min(1, (1 - k) * 1.6) * (0.75 + 0.25 * Math.sin(t * 23 + u.wob));
      m.scale.setScalar(u.sz * (k < 0.2 ? 0.6 + k * 2 : 1 - (k - 0.2) * 0.9));
    }
    for (const m of mapInfo.drips) {
      const u = m.userData, k = ((t * u.sp / u.h) + u.ph) % 1;
      m.position.set(u.x, u.y0 - k * k * u.h, u.z);                          // falls, speeding up
      m.material.opacity = (1 - k) * u.op;
      m.scale.set(u.sz * 0.7, u.sz * (1 + k * 1.4), 1);                       // stretches into a drip as it falls
    }
    for (const e of mapInfo.eyes) {   // open slowly, stare, blink once or twice, close
      const u = e.userData, k = ((t + u.ph) % u.per) / u.per / u.on, tt = (t + u.ph) % u.per; let o = k > 1 ? 0 : Math.min(1, k * 9) * Math.min(1, (1 - k) * 12); if (o > 0) { const b = (tt * 0.61 + u.ph) % 1.7; if (b < 0.13) o *= Math.abs(b - 0.065) / 0.065; }
      const show = o > 0.02 && (lt.night > 0.25 || lt.red > 0.5) && storyEyes(t); e.visible = show; if (show) for (const m of e.children) { m.scale.y = o; m.material.opacity = 0.35 + 0.65 * o; }
    }
    for (const m of mapInfo.motes) {
      const u = m.userData, k = ((t * u.sp / u.h) + u.ph) % 1;
      m.position.set(u.x + Math.sin(t * 0.7 + u.wob) * 0.4, u.y0 + k * u.h, u.z + Math.cos(t * 0.6 + u.wob) * 0.4);
      m.material.opacity = Math.sin(k * Math.PI) * (0.55 + 0.45 * Math.sin(t * 5 + u.wob * 3));
    }
    for (const g of mapInfo.glass) g.material.emissiveIntensity = 0.85 * lt.windows;
    let sparkIdx = 0;
    for (const sp of sparkles) sp.visible = false;
    for (const [id, a] of Object.entries(actors)) {
      const tr = tracks[id];
      const st = actorState(tr, t);
      const flt = a.spec.float; a.root.position.set(st.x, 0.2 + st.h + (flt ? flt.h + (flt.amp ?? 0.14) * Math.sin(t * (flt.f ?? 1.7) + a.seed) : 0), st.z);
      a.root.rotation.y = st.yaw * DEG;
      if (tr.grows) a.scale = growScale(tr, story.actors[id].scale || 1, t);
      a.root.scale.setScalar(a.scale);
      const ride = tr.rides.filter((r) => r.t <= t).pop();
      a.riding = ride && ride.on ? ride : null;
      const pose = zeroPose();
      if (flt) {   // glides: leans into the way it goes, arms trailing, no steps
        addPose(pose, idlePose(t, a.seed), 1);
        if (st.walking) { const g = clamp01(st.walkT / 0.35) * clamp01((st.walkEnd - t) / 0.35), k = 0.6 + 0.4 * clamp01(st.speed / 12); pose.leanX -= 0.26 * g * k; pose.rSx -= 0.5 * g * k; pose.lSx -= 0.5 * g * k; pose.neckX += 0.16 * g * k; }
      } else if (st.walking) {
        const ramp = clamp01(st.walkT / 0.12) * clamp01((st.walkEnd - t) / 0.12);
        const run = clamp01((st.speed - 9) / 6);
        addPose(pose, idlePose(t, a.seed), 1 - ramp);
        addPose(pose, walkPose(st.walkDist / (4.6 + run * 2.4) * Math.PI * 2), ramp * (1 + run * 0.35));
        pose.leanX -= 0.22 * run * ramp; pose.bob += Math.abs(Math.sin(st.walkDist / (4.6 + run * 2.4) * Math.PI * 2)) * 0.25 * run * ramp;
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
        if (t >= an.t0 && t < an.t1 + (an.cut ? 0 : 0.2)) {   // cut: the pose ends on a hard cut, no easing out
          const lt = t - an.t0;
          const ww = t < an.t1 ? (an.snap ? 1 : clamp01(lt / 0.15)) : clamp01(1 - (t - an.t1) / 0.2);
          if (an.pose) {   // a hand-made pose layered on top of whatever plays (a slow head turn, a phone at the ear)
            const w = t < an.t1 ? (an.snap ? 1 : smooth(clamp01(lt / an.ramp))) : clamp01(1 - (t - an.t1) / 0.2);
            for (const k in an.pose) pose[k] = lerp(pose[k], an.pose[k], w);
            continue;
          }
          const target = { ...zeroPose(), ...ANIMS[an.name](lt) };
          for (const k in pose) {
            if (an.arms && !/^(rS|lS|neck)/.test(k)) continue;
            if (/H[x]/.test(k) && st.walking) continue;
            if (/S[xz]/.test(k) && an.name === 'sad' && st.walking) continue;
            if (/S[xz]/.test(k) && an.name === 'sad') continue;
            pose[k] = lerp(pose[k], (k === 'bob' && st.walking) ? pose[k] : target[k], ww);
          }
        }
      }
      if (a.spec.armSpread) { pose.rSz += a.spec.armSpread; pose.lSz -= a.spec.armSpread; }   // arms rest a little out (skirts, coats)
      // +2 deg outward hang on every pose: an arm is never exactly parallel to the torso, so its faces can't Z-fight
      a.rS.rotation.set(pose.rSx, 0, pose.rSz + 0.035);
      a.lS.rotation.set(pose.lSx, 0, pose.lSz - 0.035);
      a.rH.rotation.set(pose.rHx, 0, 0);
      a.lH.rotation.set(pose.lHx, 0, 0);
      a.neck.rotation.set(pose.neckX, pose.neckY, 0);
      a.torsoPivot.rotation.set(pose.leanX, pose.twist, 0);
      a.body.position.y = pose.bob;
      a.body.rotation.x = pose.rootX || 0;   // whole-body tilt about the feet (knocked down, lying on the back)
      const f = stepAt(tr.faces, t).face;
      // lip sync: inside a 'talk' span the mouth follows the voice loudness (story.voiceEnv: 0..3 per frame)
      let talk = 0;
      if (tr.talks.some((k) => t >= k.t && t < k.t + k.d)) {
        const env = story.voiceEnv, i = Math.floor(t * (env?.fps || 30));
        talk = env ? (env.v[i] || 0) : [0, 2, 3, 1][Math.floor(t * 12) % 4];
      }
      if (talk > 0 || tr.talks.some((k) => t >= k.t && t < k.t + k.d)) {   // the head moves with the words too: a small nod on each syllable, a slow turn
        a.neck.rotation.x += 0.045 * talk - 0.03; a.neck.rotation.y += 0.06 * Math.sin(t * 2.7); a.neck.rotation.z = 0.035 * Math.sin(t * 1.9);
      } else a.neck.rotation.z = 0;
      const fk = f + '|' + talk;
      if (a.last.face !== fk) { a.faceMat.map = getFaceTex(a.spec.faceStyle || 'classic', f, talk); a.faceMat.needsUpdate = true; a.last.face = fk; }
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

    for (const a of Object.values(actors)) {
      if (!a.riding) continue;
      const host = actors[a.riding.on]; host.root.updateMatrixWorld(true);
      const o = a.riding.offset;
      const m = new THREE.Matrix4().compose(new THREE.Vector3(...o), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, (a.riding.yaw || 0) * DEG, 0)), new THREE.Vector3(1, 1, 1));
      m.premultiply(host.root.matrixWorld);
      m.decompose(a.root.position, a.root.quaternion, a.root.scale);
      a.root.scale.setScalar(a.scale);
    }
    for (const a of Object.values(actors)) a.root.updateMatrixWorld(true);
    updateProps(t);
    updateFx(t); updateShowers(t);

    let shot = story.shots[0];
    for (const s of story.shots) if (s.t <= t) shot = s;
    const u = (EASE[shot.ease] || EASE.inout)(clamp01((t - shot.t) / shot.d));
    const p0 = resolvePos(shot.from.pos, t), p1 = resolvePos(shot.to.pos, t);
    camera.position.lerpVectors(p0, p1, u);
    const lk = resolveLook(shot.from.look, t).lerp(resolveLook(shot.to.look, t), u);
    if (shot.orbit) {   // arc around the subject instead of sliding in a straight line (degrees over the shot)
      const v = camera.position.clone().sub(lk).applyAxisAngle(new THREE.Vector3(0, 1, 0), shot.orbit * u * DEG);
      camera.position.copy(lk).add(v);
    }
    const sh = shot.shake || 0.012;
    camera.position.x += noise(t, 1) * sh; camera.position.y += noise(t, 2) * sh;
    lk.x += noise(t, 3) * sh * 0.5; lk.y += noise(t, 4) * sh * 0.5;
    if (shot.hand) {    // handheld: slow, breathing sway
      const hA = shot.hand;
      camera.position.x += hA * (Math.sin(t * 1.7) * 0.6 + Math.sin(t * 3.1 + 1) * 0.4); camera.position.y += hA * 0.7 * Math.sin(t * 2.3 + 2);
      lk.x += hA * 0.5 * Math.sin(t * 1.3 + 0.5); lk.y += hA * 0.4 * Math.sin(t * 1.9 + 3);
    }
    let kick = 0;
    for (const k of camKicks) { const dt = t - k.t; if (dt >= 0 && dt < (k.d || 0.5)) kick += (k.amp || 0.3) * Math.pow(1 - dt / (k.d || 0.5), 2); }
    if (kick) { camera.position.x += kick * Math.sin(t * 71); camera.position.y += kick * Math.sin(t * 89 + 1); lk.y += kick * 0.6 * Math.sin(t * 63 + 2); }
    camera.fov = lerp(shot.fov[0], shot.fov[1], u) - kick * 2.5;   // punch in a touch on impact
    camera.updateProjectionMatrix();
    camera.lookAt(lk);
    if (shot.roll) camera.rotateZ(lerp(shot.roll[0], shot.roll[1], u) * DEG);   // dutch angle
    if (kick) camera.rotateZ(kick * 0.035 * Math.sin(t * 53 + 0.7));   // impacts rattle the frame (a little roll), not only slide it
    camFill.position.copy(camera.position); { const dd = camera.position.distanceTo(lk); camFill.intensity = Math.min(260, 1.6 * dd * dd) * Math.max(lt.night * (lt.fill ?? 1), lt.face || 0); } // same gentle fill at any distance
    sun.target.position.copy(lk);
    const sD = lt.sunDir ? _sd.set(...lt.sunDir).normalize() : sunDir;
    if (PBR) {   // move the shadow map in whole texels: shadow edges stay still while the camera moves
      const tx = 104 / sun.shadow.mapSize.x, X = _sx.crossVectors(_sy.set(0, 1, 0), sD).normalize(), Y = _sy.crossVectors(sD, X).normalize(), a = lk.dot(X), b = lk.dot(Y);
      sun.target.position.addScaledVector(X, Math.round(a / tx) * tx - a).addScaledVector(Y, Math.round(b / tx) * tx - b);
    }
    sun.position.copy(sun.target.position).addScaledVector(sD, 150);
    { const near = lt.sunZ !== undefined ? Math.max(1, 150 - Math.max(2, (sun.target.position.z - lt.sunZ) / Math.max(0.05, -sD.z))) : 1; if (Math.abs(sun.shadow.camera.near - near) > 0.01) { sun.shadow.camera.near = near; sun.shadow.camera.updateProjectionMatrix(); } }
    if (PBR) pickShadowLamps(shot, t);

    if (shot !== lodShot) { lodShot = shot; const a0 = resolvePos(shot.from.pos, t), b0 = resolvePos(shot.to.pos, t); foliageLOD([a0, a0.clone().lerp(b0, 0.5), b0, camera.position]); bloomLOD([a0, a0.clone().lerp(b0, 0.5), b0, camera.position], shot.bloomNear); }   // far lawns: fewer tufts
    updateStatueCams();
    cullLights();
    if (window.noDraw) { scene.updateMatrixWorld(true); return null; }   // overlap / state checks only need positions, not pictures
    const mk = window.PROF ? (n) => { renderer.getContext().finish(); const q = performance.now(); window.PROF[n] = (window.PROF[n] || 0) + q - window.PROF.t; window.PROF.t = q; } : null;   // tools/bench_frame.mjs
    mk && mk('move');
    if (map.wet) updateWet(t, (map.wet.amount ?? 0.35) * (lt.wet ?? 1), map.wet.spots, warmOnes, map.wet.dry);
    particles.update(t, camera);
    if (meteors) meteors(t, camera, lt.meteors * metAt(t), lt.eye || [0, 0.5, 0.86]);
    if (PBR) {
      // the lamps' shadow cubes are redrawn every second frame (nobody sees a 1/30 s lag), always after a jump in time
      const fr = Math.round(t * 30), fresh = fr !== lastFr + 1 || shot !== lastShot || fr % 2 === 0; lastFr = fr; lastShot = shot;
      for (const r of rigs) { r.shadow.autoUpdate = false; if (fresh) r.shadow.needsUpdate = true; }
      // depth first: the room's depth is laid down with an empty material, so every pixel is lit only once
      const bgAuto = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
      scene.overrideMaterial = depthOnly; camera.layers.set(1); renderer.render(scene, camera);
      scene.overrideMaterial = null; camera.layers.set(0); renderer.shadowMap.autoUpdate = bgAuto; mk && mk('depth');
      renderer.autoClear = false; renderer.render(scene, camera); renderer.autoClear = true;
    } else renderer.render(scene, camera);
    mk && mk('shadows + picture');

    // the emissive pass, step 1 (after the picture has been copied below): see emissiveBloom()
    // grade: warm, punchy, a little bloom (like the reference frames)
    og.filter = (look.grade || 'saturate(1.18) contrast(1.08) sepia(0.12)') + (lt.spook > 0.01 ? ` saturate(${1 - 0.38 * lt.spook}) hue-rotate(${-10 * lt.spook}deg) contrast(${1 + 0.1 * lt.spook})` : '') + (lt.memory > 0.01 ? ` sepia(${0.55 * lt.memory}) brightness(${1 + 0.06 * lt.memory})` : '');
    if (shot.feed) og.filter = 'saturate(0.62) contrast(1.12) brightness(1.18)';   // feed: seen through a cheap night camera
    og.drawImage(renderer.domElement, 0, 0);
    og.filter = 'none';
    gg.filter = 'blur(10px) brightness(1.15)'; gg.clearRect(0, 0, glow.width, glow.height); gg.drawImage(out, 0, 0, glow.width, glow.height);
    og.save(); og.globalCompositeOperation = 'screen'; og.globalAlpha = look.bloom ?? (PBR ? 0.1 : 0.22); og.drawImage(glow, 0, 0, W, H); og.restore();
    mk && mk('copy, bloom');
    if (PBR) { emissiveBloom(); mk && mk('emissive'); if (volumetric) volumetric(og, camera, sun, [...pointLights, ...rigs].filter((l) => l.visible && l.intensity > 0), { k: lt.vol * volAt(t), lampK: lt.volLamp * volAt(t), maxD: lt.volD, t, floorY: Math.min(camera.position.y, sun.target.position.y) - 5 }); colourGrade(t); }
    mk && mk('air + grade');
    const fb = fbKeys.length && fbOn(t), fbk = fbKeys.length ? fbCut(t) : 0;
    if (fb) flashbackLook(t);
    const vg = og.createRadialGradient(W / 2, H / 2, H * 0.38, W / 2, H / 2, H * 0.78);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(0,0,0,${0.25 + 0.4 * (lt.spook || 0)})`);
    if (!fb) { og.fillStyle = vg; og.fillRect(0, 0, W, H); }   // (a flashback has light edges, not dark ones)
    const eg = drawEdgeGlow(t);
    if (eg) { og.save(); og.filter = 'blur(3px)'; og.drawImage(eg, 0, 0, W, H); og.restore(); }
    for (const f of flashes) {
      const dt = t - f.t, d = f.d || 0.6;
      if (dt < 0 || dt >= d) continue;
      const k = (f.amp ?? 0.9) * (dt < 0.06 ? dt / 0.06 : Math.pow(1 - (dt - 0.06) / (d - 0.06), 2));
      og.fillStyle = `rgba(${(f.color || [255, 255, 255]).join(',')},${k.toFixed(3)})`; og.fillRect(0, 0, W, H);
    }
    if (fbk > 0.004) flashbackCut(t, fbk);
    if (shot.feed) {   // scan lines, grain, a cold tint, then the app's frame on top (shot.feed = the overlay picture)
      og.fillStyle = 'rgba(40,90,140,0.13)'; og.fillRect(0, 0, W, H);
      og.fillStyle = 'rgba(0,0,0,0.10)'; for (let y = 0; y < H; y += 6) og.fillRect(0, y, W, 2);
      const gR = rng(Math.floor(t * 15) + 1); for (let i = 0; i < 2600; i++) { const v = gR(); og.fillStyle = v < 0.5 ? 'rgba(0,0,0,0.13)' : 'rgba(255,255,255,0.10)'; og.fillRect(gR() * W, gR() * H, 3, 3); }
      const roll = ((t * 0.23) % 1) * H; og.fillStyle = 'rgba(255,255,255,0.035)'; og.fillRect(0, roll, W, 90);
      if (IMAGES[shot.feed]) og.drawImage(IMAGES[shot.feed], 0, 0, W, H);
    }
    let cap = null;
    for (const c of story.captions) if (c.t <= t) cap = c;
    drawCaption(og, cap, t);
    const url = out.toDataURL('image/jpeg', 0.93); mk && mk('look, captions, jpeg'); return url;
  }

  window.renderFrame = renderFrame;
  window.__dbg = { renderer, scene, camera, THREE, sun, rigs, look, pointLights };   // for profiling
  window.storyInfo = { duration: story.duration, fps: story.fps, title: story.title };
  // QA helper: where every actor and visible prop is at time t (after renderFrame(t))
  // QA helper: bodies passing through each other at the current frame (call after renderFrame(t)).
  // characters = upright cylinders (r 0.85, 5 tall); props = their world AABB. Props attached to an actor are skipped for that actor.
  // ---- Z-fighting scan: two DIFFERENT-looking surfaces in the same plane, facing the same way, overlapping = flicker.
  // Returns [{a, b, area, at:[x,y,z]}] for everything visible now (map + props in their pose + actors' layered clothes).
  // Decals with polygonOffset (faces, signs) are skipped: they are offset on purpose.
  window.qaZFight = (minArea = 0.004, profile = false) => {
    scene.updateMatrixWorld(true);
    const label = (o) => { let n = o, part = ''; while (n) { if (!part && n.userData.part) part = n.userData.part; if (n.userData.label) return n.userData.label + (part ? '/' + part : ''); n = n.parent; } return '?'; };
    const sig = (m) => [m.color ? m.color.getHexString() : '', m.map ? m.map.uuid : '', m.roughness, m.opacity, m.transparent].join('|');
    const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), n = new THREE.Vector3();
    const collect = (o, out) => {
      const mat = Array.isArray(o.material) ? o.material[0] : o.material;
      if (!mat || mat.polygonOffset || (mat.transparent && mat.opacity < 0.1) || mat.depthWrite === false) return;
      const pos = o.geometry.attributes.position; if (!pos) return;
      const idx = o.geometry.index, cnt = idx ? idx.count : pos.count, lab = label(o), sg = sig(mat), mw = o.matrixWorld;
      for (let i = 0; i < cnt; i += 3) {
        const ia = idx ? idx.getX(i) : i, ib = idx ? idx.getX(i + 1) : i + 1, ic = idx ? idx.getX(i + 2) : i + 2;
        A.fromBufferAttribute(pos, ia).applyMatrix4(mw); B.fromBufferAttribute(pos, ib).applyMatrix4(mw); C.fromBufferAttribute(pos, ic).applyMatrix4(mw);
        e1.subVectors(B, A); e2.subVectors(C, A); n.crossVectors(e1, e2); const ar = n.length() / 2;
        if (ar < 2e-3) continue;
        n.normalize(); const d = n.dot(A);
        if (n.y < -0.9 && Math.max(A.y, B.y, C.y) < 0.85) continue;   // undersides at floor level: no camera ever sees them
        out.push({ lab, sg, tex: !!mat.map, n: n.clone(), d, p: [A.clone(), B.clone(), C.clone()], lo: [Math.min(A.x, B.x, C.x), Math.min(A.y, B.y, C.y), Math.min(A.z, B.z, C.z)], hi: [Math.max(A.x, B.x, C.x), Math.max(A.y, B.y, C.y), Math.max(A.z, B.z, C.z)], key: `${Math.round(n.x * 40)},${Math.round(n.y * 40)},${Math.round(n.z * 40)}`, db: Math.round(d / 0.01) });
      }
    };
    const bucketise = (list) => { const m = new Map(); for (const t of list) { const k = t.key + '|' + t.db; if (!m.has(k)) m.set(k, []); m.get(k).push(t); } return m; };
    const fresh = !window._zfStatic;
    if (fresh) {   // the map never moves: collect it once
      const st = []; scene.traverse((o) => { if (o.isMesh && o.userData.label && o.userData.label.startsWith('map#')) collect(o, st); });
      window._zfStatic = { tris: st, buckets: bucketise(st) };
    }
    const dyn = [];
    const at = new THREE.Vector3();   // skip what stands off stage or on another set: no camera sees it, and it was most of the work
    scene.traverseVisible((o) => { if (o.isMesh && !o.isInstancedMesh && !(o.userData.label || '').startsWith('map#')) { at.setFromMatrixPosition(o.matrixWorld); if (at.distanceTo(camera.position) < 150) collect(o, dyn); } });
    const ranks = new Map([...new Set(dyn.map((t) => t.lab + t.sg))].sort().map((k, i) => [k, i])); for (const t of dyn) t.rank = ranks.get(t.lab + t.sg);   // compare numbers, not glued strings, per pair
    const dynB = bucketise(dyn);
    if (profile) {
      const by = {}; for (const t of dyn) by[t.lab] = (by[t.lab] || 0) + 1;
      const top = (o) => Object.entries(o).sort((x, y) => y[1] - x[1]).slice(0, 12);
      const bk = {}; for (const [k, l] of dynB) bk[k + ' ' + l[0].lab] = l.length;
      return { dyn: dyn.length, stat: window._zfStatic.tris.length, by: top(by), buckets: top(bk) };
    }
    const clip = (poly, a, b) => {
      const out = [], side = (p) => (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]);
      for (let i = 0; i < poly.length; i++) {
        const P = poly[i], Q = poly[(i + 1) % poly.length], sp = side(P), sq = side(Q);
        if (sp >= 0) out.push(P);
        if ((sp >= 0) !== (sq >= 0)) { const u = sp / (sp - sq); out.push([P[0] + (Q[0] - P[0]) * u, P[1] + (Q[1] - P[1]) * u]); }
      }
      return out;
    };
    const area2 = (poly) => { let s = 0; for (let i = 0; i < poly.length; i++) { const P = poly[i], Q = poly[(i + 1) % poly.length]; s += P[0] * Q[1] - Q[0] * P[1]; } return s / 2; };
    const hits = new Map(), U = new THREE.Vector3(), V = new THREE.Vector3(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0);
    const test = (t, s) => {
      for (let i = 0; i < 3; i++) if (t.lo[i] > s.hi[i] + 0.005 || s.lo[i] > t.hi[i] + 0.005) return;   // boxes apart: cannot touch (cheap, and skips almost every pair)
      if (s === t || (s.sg === t.sg && !t.tex) || s.n.dot(t.n) < 0.9995) return;   // same textured material still flickers (UVs differ)
      if (Math.max(...s.p.map((P) => Math.abs(t.n.dot(P) - t.d))) > 0.004) return;   // real distance of s from t's plane (not origin offsets)
      U.copy(Math.abs(t.n.x) < 0.9 ? X : Y).cross(t.n).normalize(); V.crossVectors(t.n, U);
      const to2 = (P) => [P.dot(U), P.dot(V)];
      let pa = t.p.map(to2), pb = s.p.map(to2);
      // quick reject on 2D bounding boxes
      if (Math.max(...pa.map((q) => q[0])) < Math.min(...pb.map((q) => q[0])) || Math.max(...pb.map((q) => q[0])) < Math.min(...pa.map((q) => q[0])) ||
          Math.max(...pa.map((q) => q[1])) < Math.min(...pb.map((q) => q[1])) || Math.max(...pb.map((q) => q[1])) < Math.min(...pa.map((q) => q[1]))) return;
      if (area2(pa) < 0) pa = pa.reverse(); if (area2(pb) < 0) pb = pb.reverse();
      let poly = pb; for (let i = 0; i < 3 && poly.length; i++) poly = clip(poly, pa[i], pa[(i + 1) % 3]);
      const ar = poly.length > 2 ? Math.abs(area2(poly)) : 0;
      if (ar < 1e-4) return;
      const key = [t.lab + ' [' + t.sg.split('|')[0] + ']', s.lab + ' [' + s.sg.split('|')[0] + ']'].sort().join(' <> ');
      const h = hits.get(key) || { a: key, area: 0, at: null };
      h.area += ar;
      if (!h.n) { h.n = [t.n.x, t.n.y, t.n.z].map((v) => +v.toFixed(3)); h.dd = [t.d, s.d].map((v) => +v.toFixed(4)); h.tri = [t.p.map((P) => [P.x, P.y, P.z].map((v) => +v.toFixed(3))), s.p.map((P) => [P.x, P.y, P.z].map((v) => +v.toFixed(3)))]; }
      if (!h.at) { const c = poly.reduce((m, p) => [m[0] + p[0] / poly.length, m[1] + p[1] / poly.length], [0, 0]); const w = U.clone().multiplyScalar(c[0]).addScaledVector(V, c[1]).addScaledVector(t.n, t.d); h.at = [w.x, w.y, w.z].map((v) => +v.toFixed(2)); }
      hits.set(key, h);
    };
    const near = (t, buckets, fn) => { for (const k of [t.db - 1, t.db, t.db + 1]) { const l = buckets.get(t.key + '|' + k); if (l) for (const s of l) fn(s); } };
    for (const t of dyn) { near(t, window._zfStatic.buckets, (s) => test(t, s)); near(t, dynB, (s) => { if (s.rank < t.rank || (s.rank === t.rank && s !== t)) test(t, s); }); }
    if (fresh) for (const t of window._zfStatic.tris) near(t, window._zfStatic.buckets, (s) => { if (s.sg < t.sg) test(t, s); });
    return [...hits.values()].filter((h) => h.area >= minArea).map((h) => ({ ...h, area: +h.area.toFixed(3) }));
  };
  window.qaOverlaps = () => {
    const out = [], R = 0.85, cam = camera.position;
    const vis = Object.entries(actors).filter(([, a]) => a.root.visible !== false && a.root.position.distanceTo(cam) < 45 && a.root.position.z < 500);   // skip actors parked off-stage (z 600)
    // characters vs characters: each is a footprint rectangle 4 wide (arms) x 1.2 deep, turned to its yaw (2D SAT test)
    const rect = (a) => { const y = a.root.rotation.y, c = Math.cos(y), s = Math.sin(y), p = a.root.position;
      return { c: [p.x, p.z], ax: [[c, -s], [s, c]], h: [2.0, 0.6], y: p.y }; };
    const sepDepth = (A, B) => {   // smallest penetration along the 4 axes (<= 0 means apart)
      let best = 1e9;
      for (const ax of [...A.ax, ...B.ax]) {
        const proj = (R) => Math.abs(R.ax[0][0] * ax[0] + R.ax[0][1] * ax[1]) * R.h[0] + Math.abs(R.ax[1][0] * ax[0] + R.ax[1][1] * ax[1]) * R.h[1];
        const d = Math.abs((A.c[0] - B.c[0]) * ax[0] + (A.c[1] - B.c[1]) * ax[1]);
        best = Math.min(best, proj(A) + proj(B) - d);
      }
      return best;
    };
    for (let i = 0; i < vis.length; i++) for (let j = i + 1; j < vis.length; j++) {
      const [ia, a] = vis[i], [ib, b] = vis[j];
      if (a.riding?.on === ib || b.riding?.on === ia) continue;   // a carried child is meant to touch the carrier
      const A = rect(a), B = rect(b), pen = sepDepth(A, B);
      if (pen > 0.05 && Math.abs(A.y - B.y) < 4.5) out.push(`${ia}~${ib} ${pen.toFixed(2)}`);
    }
    for (const [pid, P] of Object.entries(props)) {
      if (!P.holder.visible || ['prints', 'flash'].includes(pid)) continue;   // the flashlight's AABB includes its light cone
      const st = propState(P, lastT);
      const box = new THREE.Box3().setFromObject(P.holder);
      if (box.isEmpty()) continue;
      for (const [aid, a] of vis) {
        if (st.attach && st.attach.actor === aid) continue;
        const p = a.root.position;
        const cx = Math.max(box.min.x, Math.min(p.x, box.max.x)), cz = Math.max(box.min.z, Math.min(p.z, box.max.z));
        const d = Math.hypot(p.x - cx, p.z - cz);
        if (d < R && box.max.y > p.y + 0.3 && box.min.y < p.y + 4.8) out.push(`${pid}>${aid} ${(R - d).toFixed(2)}`);
      }
    }
    return out;
  };
  // QA helper: hands, arms and heads passing through things at the current frame (exact boxes): other people, the own other arm / chest / lap, props, the map.
  // returns [{a, b, d (depth), at}]; map = the parts of the map json (only blocks near the actors are tested)
  window.qaHands = (map = []) => {
    scene.updateMatrixWorld(true); const v3 = (x, y, z) => new THREE.Vector3(x, y, z), cam = camera.position;
    const box = (m4, c, h) => { const e = m4.elements, X = [v3(e[0], e[1], e[2]), v3(e[4], e[5], e[6]), v3(e[8], e[9], e[10])], H = [0, 1, 2].map((i) => h[i] * X[i].length()); X.forEach((q) => q.normalize()); return { c: v3(...c).applyMatrix4(m4), X, H, r: Math.hypot(...H) }; };
    const pen = (A, B) => { const D = v3().subVectors(B.c, A.c); if (D.length() > A.r + B.r) return 0; let best = 1e9; const ax = [...A.X, ...B.X]; for (const p of A.X) for (const q of B.X) { const k = v3().crossVectors(p, q); if (k.length() > 0.05) ax.push(k.normalize()); }
      for (const n of ax) { let s = 0; for (let i = 0; i < 3; i++) s += A.H[i] * Math.abs(A.X[i].dot(n)) + B.H[i] * Math.abs(B.X[i].dot(n)); const d = s - Math.abs(D.dot(n)); if (d <= 0) return 0; best = Math.min(best, d); } return best; };
    const vis = Object.entries(actors).filter(([, a]) => a.root.visible !== false && a.root.position.distanceTo(cam) < 40 && a.root.position.z < 500), P = [], out = [];
    for (const [id, a] of vis) P.push({ id, arm: [['R', a.rS], ['L', a.lS]].map(([n, p]) => ({ n, b: box(p.matrixWorld, [0, -0.5, 0], [0.5, 1, 0.49]) })), torso: box(a.torsoPivot.matrixWorld, [0, 1, 0], [1, 1, 0.5]), head: box(a.head.matrixWorld, [0, 0, 0], [0.58, 0.6, 0.58]), legs: [a.rH, a.lH].map((p) => box(p.matrixWorld, [0, -1, 0], [0.49, 1, 0.49])) });
    const add = (a, b, d, lim, B) => { if (d > lim) out.push({ a, b, d: +d.toFixed(2), at: [B.c.x, B.c.y, B.c.z].map((q) => +q.toFixed(1)) }); };
    for (const p of P) {
      add(p.id + ' R-arm', 'own L-arm', pen(p.arm[0].b, p.arm[1].b), 0.02, p.arm[0].b);
      for (const m of p.arm) { add(`${p.id} ${m.n}-arm`, 'own chest', pen(m.b, p.torso), 0.16, m.b); add(`${p.id} ${m.n}-arm`, 'own head', pen(m.b, p.head), 0.03, m.b); p.legs.forEach((l) => add(`${p.id} ${m.n}-arm`, 'own leg', pen(m.b, l), 0.14, m.b));
        for (const q of P) if (q !== p) { for (const n of q.arm) if (p.id < q.id) add(`${p.id} ${m.n}-arm`, `${q.id} ${n.n}-arm`, pen(m.b, n.b), 0.02, m.b); add(`${p.id} ${m.n}-arm`, q.id + ' chest', pen(m.b, q.torso), 0.02, m.b); add(`${p.id} ${m.n}-arm`, q.id + ' head', pen(m.b, q.head), 0.02, m.b); } } }
    for (const [pid, Pr] of Object.entries(props)) {
      if (!Pr.holder.visible) continue; const st = propState(Pr, lastT); let best = {};
      Pr.holder.traverseVisible((o) => { if (!o.isMesh || !o.geometry) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); const bb = g.boundingBox, c = bb.getCenter(v3()), h = bb.getSize(v3()).multiplyScalar(0.5), k = /Lathe|Cylinder|Sphere|Torus|Cone/.test(g.type) ? 0.82 : 1; const B = box(o.matrixWorld, [c.x, c.y, c.z], [h.x * k, h.y * (k < 1 ? 0.96 : 1), h.z * k]);
        for (const p of P) { for (const m of p.arm) { const d = pen(m.b, B), key = `${p.id} ${m.n}-arm`; if (d > (best[key]?.d || 0)) best[key] = { d, B }; } const d = pen(p.head, B), key = p.id + ' head'; if (d > (best[key]?.d || 0)) best[key] = { d, B }; } });
      for (const [k, q] of Object.entries(best)) add(k, `prop ${pid}${st.attach && k.startsWith(st.attach.actor + ' ') ? ' (held)' : ''}`, q.d, st.attach && k.startsWith(st.attach.actor + ' ') ? 0.12 : 0.03, q.B);
    }
    const E = new THREE.Euler(), Q = new THREE.Quaternion(), M = new THREE.Matrix4();
    for (const q of map) { if (/Floor|Tile|Grass|Baseplate|Path/.test(q.name || '')) continue; const s = q.size; let near = false; for (const p of P) if (Math.hypot(q.pos[0] - p.torso.c.x, q.pos[2] - p.torso.c.z) < 4 + Math.hypot(...s) / 2) near = true; if (!near) continue;
      E.set(...(q.rot || [0, 0, 0]).map((r) => r * DEG), 'XYZ'); M.compose(v3(...q.pos), Q.setFromEuler(E), v3(1, 1, 1)); const k = q.shape === 'Block' ? 0.5 : 0.41, B = box(M, [0, 0, 0], s.map((r) => r * k));
      for (const p of P) { for (const m of p.arm) add(`${p.id} ${m.n}-arm`, 'map ' + q.name, pen(m.b, B), 0.03, m.b); add(p.id + ' head', 'map ' + q.name, pen(p.head, B), 0.03, p.head); } }
    return out;
  };
  window.sceneState = () => ({ actors: Object.fromEntries(Object.entries(actors).map(([id, a]) => [id, [a.root.position.x, a.root.position.z, a.root.rotation.y / DEG].map((v) => +v.toFixed(2))])), ay: Object.fromEntries(Object.entries(actors).map(([id, a]) => [id, +a.root.position.y.toFixed(2)])), props: Object.fromEntries(Object.entries(props).filter(([, p]) => p.holder.visible).map(([id]) => { const v = propWorld(id, [0, 0, 0]); return [id, [v.x, v.y, v.z].map((q) => +q.toFixed(2))]; })) });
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
