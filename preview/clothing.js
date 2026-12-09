// Classic Roblox 2D clothing templates (585 x 559 Shirt/Pants layout), drawn procedurally.
// The same canvases are (1) wrapped onto the R6 boxes in the preview and (2) exported as PNGs
// (roblox/clothing/*.png) that you can upload and use as Shirt.ShirtTemplate / Pants.PantsTemplate.
export const TW = 585, TH = 559;

// [x, y, w, h] of every face. Face names are from the character's point of view:
// F = front (-Z), B = back, R = character's right (+X), L = left, U = up, D = down.
export const REG = {
  torso: { U: [231, 8, 128, 64], F: [231, 74, 128, 128], R: [165, 74, 64, 128], L: [361, 74, 64, 128], B: [427, 74, 128, 128], D: [231, 204, 128, 64] },
  right: { U: [217, 289, 64, 64], L: [19, 355, 64, 128], B: [85, 355, 64, 128], R: [151, 355, 64, 128], F: [217, 355, 64, 128], D: [217, 485, 64, 64] },
  left: { U: [308, 289, 64, 64], F: [308, 355, 64, 128], L: [374, 355, 64, 128], B: [440, 355, 64, 128], R: [506, 355, 64, 128], D: [308, 485, 64, 64] },
};
const SIDES = ['F', 'R', 'B', 'L'];

const css = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
const shade = (c, k) => c.map((v) => Math.max(0, Math.min(255, v * k)));

function rng(seed) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

function withClip(g, r, fn) {
  g.save(); g.beginPath(); g.rect(r[0], r[1], r[2], r[3]); g.clip(); fn(); g.restore();
}

// ---------------------------------------------------------------- fabric patterns
function fillFabric(g, r, spec, seed) {
  g.save(); g.beginPath(); g.rect(r[0], r[1], r[2], r[3]); g.clip();
  fillFabricInner(g, r, spec, seed);
  g.restore();
}
function fillFabricInner(g, r, spec, seed) {
  const R = rng(seed);
  const c = spec.color, c2 = spec.color2 || [255, 255, 255], c3 = spec.color3 || shade(c, 0.6);
  const [x, y, w, h] = r;
  g.fillStyle = css(c); g.fillRect(x, y, w, h);
  const p = spec.pattern || 'none';
  if (p === 'gingham') {
    const s = 9;
    for (let i = 0; i * s < w + s; i++) { g.fillStyle = css(c2, i % 2 ? 0.55 : 0); g.fillRect(x + i * s, y, s, h); }
    for (let j = 0; j * s < h + s; j++) { g.fillStyle = css(c2, j % 2 ? 0.55 : 0); g.fillRect(x, y + j * s, w, s); }
  } else if (p === 'floral') {
    for (let i = 0; i < (w * h) / 90; i++) {
      const fx = x + R() * w, fy = y + R() * h, rr = 2.2 + R() * 2.2;
      g.fillStyle = css(R() < 0.5 ? c2 : c3, 0.95);
      for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2 + R(); g.beginPath(); g.arc(fx + Math.cos(a) * rr, fy + Math.sin(a) * rr, rr * 0.75, 0, 7); g.fill(); }
      g.fillStyle = 'rgba(255,230,140,0.9)'; g.beginPath(); g.arc(fx, fy, rr * 0.5, 0, 7); g.fill();
    }
  } else if (p === 'stripes') {
    for (let j = 0; j < h; j += 14) { g.fillStyle = css(c2, 0.9); g.fillRect(x, y + j, w, 6); }
  } else if (p === 'knit') {
    const bands = [c, c2, c3, c, shade(c2, 0.8)];
    let yy = y, k = 0;
    while (yy < y + h) { const bh = 10 + ((k * 7) % 9); g.fillStyle = css(bands[k % bands.length]); g.fillRect(x, yy, w, bh); yy += bh; k++; }
    g.strokeStyle = 'rgba(0,0,0,0.13)'; g.lineWidth = 1.2;
    for (let j = 0; j < h; j += 4) for (let i = 0; i < w; i += 6) { g.beginPath(); g.moveTo(x + i, y + j); g.lineTo(x + i + 3, y + j + 3); g.lineTo(x + i + 6, y + j); g.stroke(); }
  } else if (p === 'denim') {
    g.strokeStyle = 'rgba(255,255,255,0.07)'; g.lineWidth = 1;
    for (let i = -h; i < w; i += 3) { g.beginPath(); g.moveTo(x + i, y + h); g.lineTo(x + i + h, y); g.stroke(); }
  }
  // fabric grain + soft shading
  for (let i = 0; i < (w * h) / 6; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '0,0,0' : '255,255,255'},${0.03 + R() * 0.04})`; g.fillRect(x + R() * w, y + R() * h, 1.5, 1.5); }
  const gr = g.createLinearGradient(0, y, 0, y + h);
  gr.addColorStop(0, 'rgba(255,255,255,0.06)'); gr.addColorStop(1, 'rgba(0,0,0,0.14)');
  g.fillStyle = gr; g.fillRect(x, y, w, h);
}

function cut(g, fn) { g.save(); g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; fn(); g.restore(); }

function seamLine(g, x1, y1, x2, y2, color = 'rgba(0,0,0,0.25)', wdt = 2) {
  g.strokeStyle = color; g.lineWidth = wdt; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
}

// ---------------------------------------------------------------- shirts
export function drawShirt(canvas, spec, seed = 1) {
  const g = canvas.getContext('2d');
  g.clearRect(0, 0, TW, TH);
  if (!spec || spec.style === 'none') { if (spec) drawWrist(g, spec); return canvas; } // body colours only (e.g. the classic noob)
  const style = spec.style || 'tee';
  const T = REG.torso;
  let k = 0;
  for (const f of Object.keys(T)) fillFabric(g, T[f], spec, seed + k++);
  const [fx, fy, fw, fh] = T.F, [bx, by, bw, bh] = T.B;
  const dark = shade(spec.color, 0.65);
  const sleeve = { tee: 0.42, dress: 0.36, tank: 0, long: 0.86, hoodie: 0.86, sweater: 0.86, shirt_tie: 0.86 }[style] ?? 0.42;
  // arms
  for (const arm of ['right', 'left']) {
    const A = REG[arm];
    if (sleeve > 0) {
      fillFabric(g, A.U, spec, seed + k++);
      for (const s of SIDES) {
        const r = A[s];
        const hh = Math.round(r[3] * sleeve);
        withClip(g, [r[0], r[1], r[2], hh], () => fillFabric(g, r, spec, seed + k++));
        g.fillStyle = css(shade(spec.color, sleeve > 0.6 ? 0.75 : 0.8)); g.fillRect(r[0], r[1] + hh - 6, r[2], 6); // hem / cuff
        seamLine(g, r[0], r[1] + hh - 6, r[0] + r[2], r[1] + hh - 6, 'rgba(0,0,0,0.25)', 1.5);
      }
    }
  }
  // necklines & details
  if (style === 'tank') {
    cut(g, () => {
      for (const [x, y, w] of [[fx, fy, fw], [bx, by, bw]]) {
        g.fillRect(x, y, 26, 30); g.fillRect(x + w - 26, y, 26, 30);
        g.beginPath(); g.ellipse(x + w / 2, y, 34, x === fx ? 34 : 18, 0, 0, Math.PI); g.fill();
      }
      g.fillRect(T.R[0], T.R[1], T.R[2], 34); g.fillRect(T.L[0], T.L[1], T.L[2], 34);
      const [ux, uy, uw, uh] = T.U; g.fillRect(ux, uy, 26, uh); g.fillRect(ux + uw - 26, uy, 26, uh); g.fillRect(ux + 50, uy, 28, uh);
    });
    g.strokeStyle = css(shade(spec.color, 0.8)); g.lineWidth = 3;
    g.beginPath(); g.ellipse(fx + fw / 2, fy, 34, 34, 0, 0, Math.PI); g.stroke();
  } else if (style === 'shirt_tie') {
    cut(g, () => { g.beginPath(); g.moveTo(fx + fw / 2 - 16, fy); g.lineTo(fx + fw / 2, fy + 18); g.lineTo(fx + fw / 2 + 16, fy); g.fill(); g.fillRect(T.U[0] + 46, T.U[1] + 16, 36, 32); });
    g.fillStyle = css(shade(spec.color, 0.92)); g.strokeStyle = 'rgba(0,0,0,0.3)'; g.lineWidth = 1.5;
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(fx + fw / 2, fy + 18); g.lineTo(fx + fw / 2 + s * 24, fy); g.lineTo(fx + fw / 2 + s * 20, fy + 24); g.closePath(); g.fill(); g.stroke(); }
    const tc = spec.color2 || [50, 70, 200];
    g.fillStyle = css(tc); g.beginPath(); g.moveTo(fx + fw / 2 - 6, fy + 18); g.lineTo(fx + fw / 2 + 6, fy + 18); g.lineTo(fx + fw / 2 + 9, fy + 98); g.lineTo(fx + fw / 2, fy + 110); g.lineTo(fx + fw / 2 - 9, fy + 98); g.closePath(); g.fill();
    g.strokeStyle = css(shade(tc, 0.6)); g.lineWidth = 1.5;
    for (let y = fy + 30; y < fy + 100; y += 10) seamLine(g, fx + fw / 2 - 7, y, fx + fw / 2 + 7, y + 5, css(shade(tc, 1.3), 0.6), 2);
    for (let y = fy + 30; y < fy + fh; y += 22) { g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.arc(fx + fw / 2 + 14, y, 2, 0, 7); g.fill(); }
  } else {
    // round neck (tee / dress / sweater / hoodie)
    cut(g, () => { g.beginPath(); g.ellipse(fx + fw / 2, fy, 22, 13, 0, 0, Math.PI); g.fill(); g.beginPath(); g.ellipse(T.U[0] + T.U[2] / 2, T.U[1] + T.U[3] / 2, 22, 16, 0, 0, 7); g.fill(); });
    g.strokeStyle = css(shade(spec.color, 0.72)); g.lineWidth = 4;
    g.beginPath(); g.ellipse(fx + fw / 2, fy, 24, 15, 0, 0, Math.PI); g.stroke();
  }
  if (style === 'hoodie') {
    g.strokeStyle = css(dark); g.lineWidth = 5;
    g.beginPath(); g.ellipse(fx + fw / 2, fy + 2, 34, 22, 0, 0, Math.PI); g.stroke();
    g.strokeStyle = 'rgba(245,245,245,0.9)'; g.lineWidth = 2.5;
    seamLine(g, fx + fw / 2 - 9, fy + 20, fx + fw / 2 - 11, fy + 50, 'rgba(240,240,240,0.9)', 2.5);
    seamLine(g, fx + fw / 2 + 9, fy + 20, fx + fw / 2 + 11, fy + 50, 'rgba(240,240,240,0.9)', 2.5);
    g.strokeStyle = css(dark); g.lineWidth = 2.5;
    g.beginPath(); g.moveTo(fx + 28, fy + fh - 8); g.lineTo(fx + 38, fy + 78); g.lineTo(fx + fw - 38, fy + 78); g.lineTo(fx + fw - 28, fy + fh - 8); g.stroke();
    g.fillStyle = css(dark, 0.5); g.beginPath(); g.ellipse(bx + bw / 2, by + 26, 40, 30, 0, 0, Math.PI); g.fill();
    g.fillStyle = css(dark); g.fillRect(fx, fy + fh - 10, fw, 10); g.fillRect(bx, by + bh - 10, bw, 10); g.fillRect(T.R[0], T.R[1] + T.R[3] - 10, T.R[2], 10); g.fillRect(T.L[0], T.L[1] + T.L[3] - 10, T.L[2], 10);
  }
  if (style === 'tee' && spec.logo) {
    g.fillStyle = css(spec.color2 || [255, 255, 255]); g.font = 'bold 44px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(spec.logo, fx + fw / 2, fy + fh / 2 + 4);
  }
  if (style === 'dress' && spec.apron) {
    g.fillStyle = 'rgba(250,250,250,0.96)';
    g.fillRect(fx + 30, fy + 40, fw - 60, fh - 40);
    g.fillRect(fx + 30, fy, 8, 40); g.fillRect(fx + fw - 38, fy, 8, 40);
    g.strokeStyle = 'rgba(0,0,0,0.15)'; g.lineWidth = 2; g.strokeRect(fx + 30, fy + 40, fw - 60, fh - 40);
  }
  if (style !== 'tank') {
    // side seams + a couple of folds on the front
    seamLine(g, fx + 30, fy + 60, fx + 40, fy + 110, 'rgba(0,0,0,0.08)', 3);
    seamLine(g, fx + fw - 34, fy + 70, fx + fw - 42, fy + 115, 'rgba(0,0,0,0.08)', 3);
  }
  drawWrist(g, spec);
  return canvas;
}

function drawWrist(g, spec) {
  // wristband / watch around the bottom of an arm: spec.wristband = { color, arm: 'left'|'right', buckle }
  if (spec.wristband) {
    const wb = spec.wristband, A = REG[wb.arm || 'left'];
    for (const s of SIDES) {
      const [x, y, w, h] = A[s];
      g.fillStyle = css(wb.color); g.fillRect(x, y + h - 30, w, 18);
      g.fillStyle = css(shade(wb.color, 0.7)); g.fillRect(x, y + h - 30, w, 3); g.fillRect(x, y + h - 15, w, 3);
    }
    if (wb.buckle) { const [x, y, w, h] = A.F; g.fillStyle = '#c9a84a'; g.fillRect(x + w / 2 - 8, y + h - 31, 16, 20); g.fillStyle = css(wb.color); g.fillRect(x + w / 2 - 4, y + h - 26, 8, 10); }
  }
  // handwritten words on the inside of the wrist: spec.wristText = { lines: [...], arm: 'right'|'left' }
  if (spec.wristText) {
    const wt = spec.wristText, [x, y, w, h] = REG[wt.arm || 'right'].F;
    const lines = wt.lines, lh = 15, top = y + h - 14 - lines.length * lh;
    g.fillStyle = 'rgba(20,16,24,0.92)'; g.font = 'bold 14px "Comic Sans MS", "Segoe Print", cursive';
    g.textAlign = 'center'; g.textBaseline = 'top';
    lines.forEach((ln, i) => g.fillText(ln, x + w / 2, top + i * lh, w - 6));
  }
}

// ---------------------------------------------------------------- pants (legs use the arm regions)
export function drawPants(canvas, spec, shoes, seed = 9) {
  const g = canvas.getContext('2d');
  g.clearRect(0, 0, TW, TH);
  if (!spec || spec.style === 'none') return canvas;
  const style = spec.style || 'pants';
  const fab = { ...spec, pattern: spec.pattern || (style === 'jeans' ? 'denim' : 'none') };
  const T = REG.torso;
  let k = 0;
  // waist band on the lower torso
  for (const f of ['F', 'R', 'B', 'L']) {
    const r = T[f]; const hh = 40;
    withClip(g, [r[0], r[1] + r[3] - hh, r[2], hh], () => fillFabric(g, r, fab, seed + k++));
    if (style !== 'skirt' && style !== 'longskirt') { g.fillStyle = 'rgba(40,30,25,0.95)'; g.fillRect(r[0], r[1] + r[3] - hh, r[2], 7); }
  }
  fillFabric(g, T.D, fab, seed + k++);
  const cover = { pants: 1, jeans: 1, shorts: 0.5, skirt: 0.42, longskirt: 0.86 }[style] ?? 1;
  for (const leg of ['right', 'left']) {
    const A = REG[leg];
    fillFabric(g, A.U, fab, seed + k++);
    for (const s of SIDES) {
      const r = A[s];
      const hh = Math.round(r[3] * cover);
      withClip(g, [r[0], r[1], r[2], hh], () => fillFabric(g, r, fab, seed + k++));
      if (cover < 1) { g.fillStyle = css(shade(fab.color, 0.75)); g.fillRect(r[0], r[1] + hh - 5, r[2], 5); }
      if (style === 'jeans' || style === 'pants') {
        seamLine(g, r[0] + r[2] / 2, r[1], r[0] + r[2] / 2, r[1] + hh, s === 'R' || s === 'L' ? 'rgba(230,180,90,0.5)' : 'rgba(0,0,0,0.12)', 1.5);
        g.fillStyle = 'rgba(0,0,0,0.08)'; g.fillRect(r[0], r[1] + hh * 0.5, r[2], 4); // knee
      }
      // shoes
      const sh = 16;
      g.fillStyle = css(shoes); g.fillRect(r[0], r[1] + r[3] - sh, r[2], sh);
      g.fillStyle = 'rgba(255,255,255,0.85)'; g.fillRect(r[0], r[1] + r[3] - 4, r[2], 4);
      g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(r[0], r[1] + r[3] - sh, r[2], 2);
    }
    g.fillStyle = css(shade(shoes, 0.8)); g.fillRect(...A.D);
  }
  return canvas;
}
