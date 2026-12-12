// Channel art: put the channel name on the rendered banner and finish the profile picture.
// usage: node tools/compose_branding.mjs <banner_render.jpg> <avatar_render.jpg> <out_dir> [name=Ren_story] [tagline]
//        node tools/compose_branding.mjs --avatar <render.jpg> <size> <out.png>   (profile picture only, any square size)
// Banner 2560x1440 (text stays inside the centre 1546x423 every device shows), avatar 800x800 with a ring for the circle crop.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [bannerImg, avatarImg, outDir, name = 'Ren_story', tagline = 'In this world, anything can happen…'] = process.argv.slice(2);
const avatarOnly = bannerImg === '--avatar';
const font = fs.readFileSync(path.join(ROOT, 'preview/node_modules/@fontsource/fredoka-one/files/fredoka-one-latin-400-normal.woff2')).toString('base64');
const b64 = (f) => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const browser = await chromium.launch();
const page = await browser.newPage();
await page.setContent(`<style>@font-face{font-family:F;src:url(data:font/woff2;base64,${font})}</style><canvas id=c></canvas>`);
await page.evaluate(() => document.fonts.load('100px F'));
const draw = async (img, W, H, fn) => page.evaluate(async ({ img, W, H, fn, name, tagline }) => {
  const c = document.getElementById('c'); c.width = W; c.height = H; const g = c.getContext('2d');
  const im = new Image(); im.src = img; await im.decode(); g.drawImage(im, 0, 0, W, H);
  const outlined = (txt, x, y, size, fills, stroke, sw, align = 'left') => {
    g.font = `${size}px F`; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
    let w = 0; for (const [t] of fills) w += g.measureText(t).width;
    let cx = align === 'center' ? x - w / 2 : x;
    g.save(); g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowOffsetY = size * 0.07; g.shadowBlur = size * 0.08;
    g.lineWidth = sw; g.strokeStyle = stroke; let sx = cx; for (const [t] of fills) { g.strokeText(t, sx, y); sx += g.measureText(t).width; }
    g.restore(); for (const [t, col] of fills) { g.fillStyle = col; g.fillText(t, cx, y); cx += g.measureText(t).width; }
    return w;
  };
  if (fn === 'banner') {
    // name to the right of Ren, inside the safe strip (x 507..2053, y 508..931)
    const i = name.indexOf('_'), a = i > 0 ? name.slice(0, i) : name, b = i > 0 ? name.slice(i) : '';
    const X0 = 1015, size = 192;
    const w = outlined(name, X0, 760, size, [[a, '#ffd43b'], [b, '#ffffff']], '#1b1f3b', 26);
    outlined(tagline, X0 + w / 2, 858, 54, [[tagline, '#ffffff']], '#1b1f3b', 13, 'center');
  } else {
    // ring in Ren's colours just inside the circle YouTube crops to
    const k = W / 800;   // ring scales with the picture
    g.lineWidth = 22 * k; g.strokeStyle = '#ffd43b'; g.beginPath(); g.arc(W / 2, H / 2, W / 2 - 13 * k, 0, 7); g.stroke();
    g.lineWidth = 8 * k; g.strokeStyle = '#1e64c8'; g.beginPath(); g.arc(W / 2, H / 2, W / 2 - 28 * k, 0, 7); g.stroke();
  }
  return c.toDataURL('image/png');
}, { img, W, H, fn, name, tagline });
const save = (d, f) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); };
if (avatarOnly) {
  const [, img, size, out] = process.argv.slice(2);
  save(await draw(b64(img), +size, +size, 'avatar'), out);
} else {
  save(await draw(b64(bannerImg), 2560, 1440, 'banner'), path.join(outDir, 'banner_2560x1440.png'));
  save(await draw(b64(avatarImg), 800, 800, 'avatar'), path.join(outDir, 'profile_800x800.png'));
}
await browser.close();
console.log('done');
