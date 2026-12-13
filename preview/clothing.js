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
function fillFabricInner(g, r, spec, seed, flat = false) {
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
  } else if (p === 'knitfine') {
    g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 1.2;
    for (let j = 0; j < h; j += 4) for (let i = 0; i < w; i += 6) { g.beginPath(); g.moveTo(x + i, y + j); g.lineTo(x + i + 3, y + j + 3); g.lineTo(x + i + 6, y + j); g.stroke(); }
  } else if (p === 'polka') {
    g.fillStyle = css(c2, 0.95);
    for (let j = 0, row = 0; j < h + 12; j += 12, row++) for (let i = (row % 2) * 6; i < w + 12; i += 12) { g.beginPath(); g.arc(x + i, y + j, 3.2, 0, 7); g.fill(); }
  } else if (p === 'plaid') {
    for (let i = 0; i < w; i += 16) { g.fillStyle = css(c2, 0.45); g.fillRect(x + i, y, 6, h); g.fillStyle = css(c3, 0.5); g.fillRect(x + i + 9, y, 2, h); }
    for (let j = 0; j < h; j += 16) { g.fillStyle = css(c2, 0.45); g.fillRect(x, y + j, w, 6); g.fillStyle = css(c3, 0.5); g.fillRect(x, y + j + 9, w, 2); }
  } else if (p === 'argyle') {
    const dw = 16, dh = 22;
    for (let j = -1; j * dh < h + dh; j++) for (let i = -1; i * dw < w + dw; i++) {
      const ox = x + i * dw + (j % 2 ? dw / 2 : 0), oy = y + j * dh;
      g.fillStyle = css((i + j) % 2 ? c2 : c3, 0.85); g.beginPath(); g.moveTo(ox, oy); g.lineTo(ox + dw / 2, oy + dh / 2); g.lineTo(ox, oy + dh); g.lineTo(ox - dw / 2, oy + dh / 2); g.closePath(); g.fill();
    }
    g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 1;
    for (let i = -h; i < w + h; i += dw) { g.beginPath(); g.moveTo(x + i, y); g.lineTo(x + i + h * dw / dh / 1.4, y + h); g.stroke(); g.beginPath(); g.moveTo(x + i, y); g.lineTo(x + i - h * dw / dh / 1.4, y + h); g.stroke(); }
  } else if (p === 'stars') {   // pajama print: little 5-point stars
    const star = (px, py, r) => { g.beginPath(); for (let k = 0; k < 10; k++) { const rr = k % 2 ? r * 0.45 : r, a = -Math.PI / 2 + k * Math.PI / 5; g.lineTo(px + Math.cos(a) * rr, py + Math.sin(a) * rr); } g.closePath(); g.fill(); };
    g.fillStyle = css(c2, 0.95);
    for (let j = 0, row = 0; j < h + 22; j += 22, row++) for (let i = (row % 2) * 13; i < w + 26; i += 26) star(x + i + (R() - 0.5) * 6, y + j + (R() - 0.5) * 6, 4.5 + R() * 3);
  } else if (p === 'denim') {
    g.strokeStyle = 'rgba(255,255,255,0.07)'; g.lineWidth = 1;
    for (let i = -h; i < w; i += 3) { g.beginPath(); g.moveTo(x + i, y + h); g.lineTo(x + i + h, y); g.stroke(); }
  }
  // fabric grain + soft shading
  for (let i = 0; i < (w * h) / 6; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '0,0,0' : '255,255,255'},${0.03 + R() * 0.04})`; g.fillRect(x + R() * w, y + R() * h, 1.5, 1.5); }
  if (flat) return;   // tiling textures (3D layers): no top-to-bottom shading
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
  if (spec.apron) {
    g.fillStyle = Array.isArray(spec.apron) ? css(spec.apron) : 'rgba(250,250,250,0.96)';
    g.fillRect(fx + 30, fy + 40, fw - 60, fh - 40);
    g.fillRect(fx + 30, fy, 8, 40); g.fillRect(fx + fw - 38, fy, 8, 40);
    g.strokeStyle = 'rgba(0,0,0,0.15)'; g.lineWidth = 2; g.strokeRect(fx + 30, fy + 40, fw - 60, fh - 40);
  }
  if (style !== 'tank') {
    // side seams + a couple of folds on the front
    seamLine(g, fx + 30, fy + 60, fx + 40, fy + 110, 'rgba(0,0,0,0.08)', 3);
    seamLine(g, fx + fw - 34, fy + 70, fx + fw - 42, fy + 115, 'rgba(0,0,0,0.08)', 3);
  }
  drawDetails(g, spec, seed);
  drawWrist(g, spec);
  return canvas;
}

// Layered outfit details (all optional): jacket / cardigan / vest / pinafore over the shirt, collar, bowtie, necklace,
// bag strap, chest patch, belt. Lets every character get a distinct, catalog-style outfit.
function drawDetails(g, spec, seed) {
  const T = REG.torso, [fx, fy, fw, fh] = T.F;
  const over = spec.jacket || spec.cardigan;
  if (spec.vest) {
    const v = { color: spec.vest.color, color2: spec.vest.color2, color3: spec.vest.color3, pattern: spec.vest.pattern };
    for (const f of ['R', 'B', 'L']) fillFabric(g, T[f], v, seed + 31);
    withClip(g, T.F, () => { g.save(); g.beginPath(); g.rect(fx, fy, fw, fh); g.moveTo(fx + fw / 2 - 26, fy); g.lineTo(fx + fw / 2, fy + 46); g.lineTo(fx + fw / 2 + 26, fy); g.closePath(); g.clip('evenodd'); fillFabricInner(g, T.F, v, seed + 32); g.restore(); });
    g.strokeStyle = css(shade(v.color, 0.6)); g.lineWidth = 4; g.strokeRect(fx + 2, fy + fh - 8, fw - 4, 6);
  }
  if (spec.pinafore) {
    const v = spec.pinafore;
    for (const f of ['R', 'B', 'L']) withClip(g, [T[f][0], T[f][1] + 60, T[f][2], T[f][3] - 60], () => fillFabric(g, T[f], v, seed + 41));
    withClip(g, [fx + 28, fy + 28, fw - 56, fh - 28], () => fillFabric(g, T.F, v, seed + 42));
    withClip(g, [fx, fy + 60, fw, fh - 60], () => fillFabric(g, T.F, v, seed + 43));
    g.fillStyle = css(shade(v.color, 0.85)); for (const sx of [fx + 30, fx + fw - 44]) g.fillRect(sx, fy, 14, 30);
    const [bx, by, bw] = T.B; for (const sx of [bx + 30, bx + bw - 44]) g.fillRect(sx, by, 14, 62);
    g.fillStyle = '#e8c860'; for (const sx of [fx + 37, fx + fw - 37]) { g.beginPath(); g.arc(sx, fy + 34, 4, 0, 7); g.fill(); }
  }
  if (over) {
    const j = over, jc = { color: j.color, color2: j.color2, color3: j.color3, pattern: j.pattern || (spec.cardigan ? 'knitfine' : 'none') };
    const open = j.open !== false ? 30 : 0;
    for (const f of ['R', 'B', 'L', 'U']) fillFabric(g, T[f], jc, seed + 51);
    for (const side of [0, 1]) withClip(g, side ? [fx + fw / 2 + open / 2, fy, fw / 2 - open / 2, fh] : [fx, fy, fw / 2 - open / 2, fh], () => fillFabricInner(g, T.F, jc, seed + 52 + side));
    for (const arm of ['right', 'left']) { const A = REG[arm]; const sl = j.sleeves ? { ...jc, color: j.sleeves, pattern: 'none' } : jc;
      fillFabric(g, A.U, sl, seed + 55); for (const sd of SIDES) { const r = A[sd]; withClip(g, [r[0], r[1], r[2], r[3] * 0.86], () => fillFabricInner(g, r, sl, seed + 56)); g.fillStyle = css(shade(j.cuff || j.color, 0.8)); g.fillRect(r[0], r[1] + r[3] * 0.86 - 7, r[2], 7); } }
    g.strokeStyle = css(shade(j.color, 0.6)); g.lineWidth = 3;
    for (const ex of [fx + fw / 2 - open / 2, fx + fw / 2 + open / 2]) seamLine(g, ex, fy, ex, fy + fh, css(shade(j.color, 0.55)), 3);
    if (j.trim) { g.fillStyle = css(j.trim); g.fillRect(fx, fy + fh - 9, fw / 2 - open / 2, 9); g.fillRect(fx + fw / 2 + open / 2, fy + fh - 9, fw / 2 - open / 2, 9); }
    if (spec.cardigan) { g.fillStyle = css(j.buttons || [240, 230, 210]); for (let yy = fy + 22; yy < fy + fh - 10; yy += 24) { g.beginPath(); g.arc(fx + fw / 2 - open / 2 - 6, yy, 3.6, 0, 7); g.fill(); } }
    if (j.letter) { g.font = `900 34px "Source Sans 3", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 5; g.strokeStyle = css(j.letterEdge || [255, 255, 255]); g.strokeText(j.letter, fx + 30, fy + 40); g.fillStyle = css(j.letterColor || [240, 190, 40]); g.fillText(j.letter, fx + 30, fy + 40); }
  }
  if (spec.collar) { g.fillStyle = css(spec.collar); for (const sgn of [-1, 1]) { g.beginPath(); g.moveTo(fx + fw / 2, fy + 2); g.lineTo(fx + fw / 2 + sgn * 30, fy); g.lineTo(fx + fw / 2 + sgn * 22, fy + 22); g.closePath(); g.fill(); g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 1.5; g.stroke(); } }
  if (spec.bowtie) { g.fillStyle = css(spec.bowtie); const bx = fx + fw / 2, by = fy + 14; for (const sgn of [-1, 1]) { g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + sgn * 16, by - 9); g.lineTo(bx + sgn * 16, by + 9); g.closePath(); g.fill(); } g.beginPath(); g.arc(bx, by, 5, 0, 7); g.fill(); }
  if (spec.necklace) { g.fillStyle = css(spec.necklace); for (let k = 0; k <= 12; k++) { const a = Math.PI * (0.15 + 0.7 * k / 12); g.beginPath(); g.arc(fx + fw / 2 + Math.cos(a) * 30, fy + Math.sin(a) * 26, 3.2, 0, 7); g.fill(); } }
  if (spec.strap) { g.strokeStyle = css(spec.strap); g.lineWidth = 12; g.beginPath(); g.moveTo(fx + 8, fy); g.lineTo(fx + fw - 6, fy + fh); g.stroke(); const [bx, by, bw, bh] = T.B; g.beginPath(); g.moveTo(bx + bw - 8, by); g.lineTo(bx + 6, by + bh); g.stroke(); }
  if (spec.patch) {
    const pc = spec.patch, px = fx + fw * (pc.x ?? 0.72), py = fy + fh * (pc.y ?? 0.32);
    g.fillStyle = css(pc.color || [240, 80, 120]); g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 2;
    if (pc.kind === 'heart') { g.beginPath(); g.moveTo(px, py + 9); g.bezierCurveTo(px - 16, py - 4, px - 6, py - 14, px, py - 5); g.bezierCurveTo(px + 6, py - 14, px + 16, py - 4, px, py + 9); g.fill(); g.stroke(); }
    else if (pc.kind === 'star') { g.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 5 : 12, a = -Math.PI / 2 + k * Math.PI / 5; g.lineTo(px + Math.cos(a) * r, py + Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); }
    else if (pc.kind === 'envelope') { g.fillRect(px - 14, py - 9, 28, 18); g.strokeRect(px - 14, py - 9, 28, 18); g.beginPath(); g.moveTo(px - 14, py - 9); g.lineTo(px, py + 2); g.lineTo(px + 14, py - 9); g.strokeStyle = css(pc.ink || [180, 40, 40]); g.lineWidth = 2.5; g.stroke(); }
  }
  // extra layers: neckerchief, chest pocket (+ pen), pocket square, watch chain, sleeve garters
  if (spec.scarf) { const c = spec.scarf.color || spec.scarf, cx = fx + fw / 2;
    g.fillStyle = css(c); g.beginPath(); g.moveTo(cx - 30, fy); g.lineTo(cx + 30, fy); g.lineTo(cx, fy + 44); g.closePath(); g.fill();
    g.strokeStyle = css(shade(c, 0.6)); g.lineWidth = 2; g.stroke();
    if (spec.scarf.dots) { g.fillStyle = css(spec.scarf.dots); for (const [dx, dy] of [[-14, 8], [0, 10], [14, 8], [-7, 22], [7, 22], [0, 33]]) { g.beginPath(); g.arc(cx + dx, fy + dy, 2.6, 0, 7); g.fill(); } }
    g.fillStyle = css(shade(c, 0.85)); g.beginPath(); g.arc(cx, fy + 6, 7, 0, 7); g.fill();
    const [bx, by, bw] = T.B; g.fillStyle = css(c); g.fillRect(bx + bw / 2 - 30, by, 60, 12); }
  if (spec.pocket) { const pc = spec.pocket, px = fx + fw * (pc.x ?? 0.7), py = fy + fh * (pc.y ?? 0.28);
    if (pc.pen) { g.fillStyle = css(pc.pen); g.fillRect(px + 4, py - 12, 5, 16); g.fillStyle = '#d8d8d8'; g.fillRect(px + 4, py - 14, 5, 3); }
    g.fillStyle = css(pc.color); g.fillRect(px - 13, py, 26, 22); g.strokeStyle = css(shade(pc.color, 0.6)); g.lineWidth = 2; g.strokeRect(px - 13, py, 26, 22);
    seamLine(g, px - 13, py + 5, px + 13, py + 5, css(shade(pc.color, 0.7)), 1.5); }
  if (spec.pocketSquare) { const px = fx + fw * 0.72, py = fy + fh * 0.28; g.fillStyle = css(spec.pocketSquare);
    g.beginPath(); g.moveTo(px - 12, py); g.lineTo(px - 6, py - 12); g.lineTo(px, py - 4); g.lineTo(px + 6, py - 12); g.lineTo(px + 12, py); g.closePath(); g.fill();
    g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(px - 14, py, 28, 4); }
  if (spec.chain) { g.strokeStyle = css(spec.chain); g.lineWidth = 3; g.setLineDash([4, 3]);
    g.beginPath(); g.moveTo(fx + fw * 0.28, fy + fh * 0.62); g.quadraticCurveTo(fx + fw * 0.45, fy + fh * 0.8, fx + fw / 2, fy + fh * 0.66); g.stroke(); g.setLineDash([]);
    g.fillStyle = css(spec.chain); g.beginPath(); g.arc(fx + fw * 0.28, fy + fh * 0.6, 6, 0, 7); g.fill(); }
  if (spec.armbands) for (const arm of ['right', 'left']) for (const sd of SIDES) { const [x, y, w, h] = REG[arm][sd];
    g.fillStyle = css(spec.armbands); g.fillRect(x, y + h * 0.3, w, 8); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(x, y + h * 0.3 + 6, w, 2); }
  if (spec.belt) { const b = spec.belt; for (const f of ['F', 'R', 'B', 'L']) { const r = T[f]; g.fillStyle = css(b.color || [70, 44, 26]); g.fillRect(r[0], r[1] + r[3] - 12, r[2], 10); } g.fillStyle = css(b.buckle || [220, 190, 90]); g.fillRect(fx + fw / 2 - 8, fy + fh - 14, 16, 13); g.fillStyle = css(b.color || [70, 44, 26]); g.fillRect(fx + fw / 2 - 4, fy + fh - 10, 8, 5); }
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
      if (spec.stripe && (s === 'R' || s === 'L')) { g.fillStyle = css(spec.stripe); g.fillRect(r[0] + r[2] / 2 - 4, r[1], 8, hh); }
      if (spec.socks) { g.fillStyle = css(spec.socks); g.fillRect(r[0], r[1] + r[3] - 16 - (spec.socksHigh ? 44 : 18), r[2], spec.socksHigh ? 44 : 18); if (spec.socksStripe) { g.fillStyle = css(spec.socksStripe); g.fillRect(r[0], r[1] + r[3] - 16 - (spec.socksHigh ? 44 : 18) + 4, r[2], 5); } }
      if (spec.cuffs && cover >= 1) { g.fillStyle = css(shade(fab.color, 1.25)); g.fillRect(r[0], r[1] + r[3] - 30, r[2], 12); }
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

// 3D layered clothing: a tileable fabric swatch (128 px ≈ 2 studs, the same scale as the shirt template)
export function fabricSwatch(canvas, spec, seed = 3) {
  const g = canvas.getContext('2d');
  fillFabricInner(g, [0, 0, canvas.width, canvas.height], spec, seed, true);
  return canvas;
}
