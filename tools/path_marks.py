"""Series 117 Path marks -> shared/marks/mark_<path>.png (glowing mark, transparent) and badge_<path>.png (enamel + gold badge).
Designs follow the user's icon set (Destruction, The Hunt, Erudition, Preservation, Abundance, Harmony) plus the Enigmata
hooded eye. Run from the repo root: python3 tools/path_marks.py [--sheet out.jpg]"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

N = 1024          # output size
SS = 3            # supersampling
OUT = 'shared/marks'
COL = {'destruction': (255, 104, 60), 'hunt': (60, 204, 186), 'erudition': (88, 152, 255), 'preservation': (240, 180, 64),
       'abundance': (92, 206, 92), 'harmony': (246, 120, 186), 'enigmata': (168, 124, 255)}
ACCENT = {'destruction': (255, 206, 180), 'hunt': (190, 255, 246), 'erudition': (226, 236, 255), 'preservation': (255, 228, 160),
          'abundance': (196, 255, 196), 'harmony': (255, 214, 236), 'enigmata': (236, 226, 255)}


def P(x, y, S):   # [-1,1] coords (y down) -> pixels
    return ((x + 1) / 2 * S, (y + 1) / 2 * S)


def arc_pts(cx, cy, r, a0, a1, n=90, ry=None):
    ry = ry or r
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * k / n)) * r, cy + math.sin(math.radians(a0 + (a1 - a0) * k / n)) * ry) for k in range(n + 1)]


def quad(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (k / n for k in range(n + 1))]


def symbol(path):
    """list of (kind, data, role): kind line (polyline) / fill (polygon) / dot (cx, cy, r); role 'main' or 'accent'"""
    S = []
    L = lambda pts, role='main', w=1.0: S.append(('line', pts, role, w))
    F = lambda pts, role='main': S.append(('fill', pts, role, 1))
    D = lambda x, y, r, role='accent': S.append(('dot', (x, y, r), role, 1))
    if path == 'destruction':
        L(arc_pts(0, 0, 0.62, -60, 75)); L(arc_pts(0, 0, 0.62, 110, 250))
        L([(0.06, -0.78), (-0.12, -0.36), (0.1, -0.12), (-0.08, 0.14), (0.12, 0.36), (-0.06, 0.8)], w=0.9)
        D(0.0, 0.0, 0.1)
        for ang, d in ((-135, 0.86), (-40, 0.86), (40, 0.86)):
            a = math.radians(ang); cx, cy = math.cos(a) * d, math.sin(a) * d
            tip = (math.cos(a) * (d - 0.12), math.sin(a) * (d - 0.12)); b = a + math.pi / 2
            F([tip, (cx + math.cos(b) * 0.09 + math.cos(a) * 0.05, cy + math.sin(b) * 0.09 + math.sin(a) * 0.05),
               (cx - math.cos(b) * 0.09 + math.cos(a) * 0.05, cy - math.sin(b) * 0.09 + math.sin(a) * 0.05)])
    elif path == 'hunt':
        L(arc_pts(0, 0, 0.6, 0, 360, 160)); L(arc_pts(0, 0, 0.28, 0, 360, 100)); D(0, 0, 0.09)
        L([(-0.66, 0.66), (0.62, -0.62)], w=0.9)
        F([(0.78, -0.78), (0.5, -0.66), (0.66, -0.5)])                                  # arrowhead
        for k in range(3):
            o = -0.6 + k * 0.1
            L([(o, -o), (o - 0.14, -o - 0.02)], w=0.7); L([(o, -o), (o + 0.02, -o + 0.14)], w=0.7)   # fletching
    elif path == 'erudition':
        for s in (-1, 1):
            L([(0, 0.62), (s * 0.18, 0.52), (s * 0.66, 0.54), (s * 0.66, -0.02), (s * 0.2, -0.06), (0, 0.04)])
            for y in (0.14, 0.26):
                L([(s * 0.14, y + 0.02), (s * 0.5, y - 0.03)], 'main', 0.55)
        L([(0, 0.04), (0, 0.62)], w=0.6)
        F([(0, -0.82), (0.07, -0.5), (0.3, -0.43), (0.07, -0.36), (0, -0.08), (-0.07, -0.36), (-0.3, -0.43), (-0.07, -0.5)], 'accent')
    elif path == 'preservation':
        def shield(sc, dy=0.0):
            return [(x * sc, y * sc + dy) for x, y in ([(0, -0.78), (0.6, -0.56)] + quad((0.6, -0.56), (0.62, 0.3), (0, 0.84))[1:]
                                                     + quad((0, 0.84), (-0.62, 0.3), (-0.6, -0.56))[1:] + [(0, -0.78)])]
        L(shield(1.0)); L(shield(0.66, 0.02))
        F(shield(0.3, 0.02), 'accent')
    elif path == 'abundance':
        L([(0, 0.76), (0, -0.2)]); L([(-0.44, 0.76), (0.44, 0.76)])
        for s in (-1, 1):
            L(quad((0, 0.22), (s * 0.46, 0.22), (s * 0.54, -0.28)) + quad((s * 0.54, -0.28), (s * 0.2, -0.18), (0, 0.22))[1:], w=0.9)
        F(arc_pts(0, -0.42, 0.15, 0, 180, 30) + [(0, -0.8)], 'accent')                     # the drop
    elif path == 'harmony':
        for cx, cy in ((0, -0.3), (-0.3, 0.2), (0.3, 0.2)):
            L(arc_pts(cx, cy, 0.4, 0, 360, 140))
        S.append(('dot', (-0.05, 0.16, 0.11), (255, 255, 255), 1)); S.append(('line', [(0.05, 0.16), (0.05, -0.2)], (255, 255, 255), 0.5))
        S.append(('fill', [(0.05, -0.2), (0.22, -0.1), (0.22, -0.02), (0.05, -0.1)], (255, 255, 255), 1))           # a music note in the middle
    elif path == 'enigmata':
        # the hooded eye (improved): a ring broken only at the bottom where a drip hangs, a solid hood draped over an almond eye,
        # a dark pupil with a glowing four-point star, the hood's inner fold, and shards breaking off the ring
        L(arc_pts(0, 0, 0.8, 100, 440, 220))
        F([(0, 0.7), (0.07, 0.84), (0, 1.0), (-0.07, 0.84)], 'main')                                    # the drip
        hood = quad((-0.7, 0.3), (-0.58, -0.56), (0, -0.7)) + quad((0, -0.7), (0.58, -0.56), (0.7, 0.3))[1:]
        inner = quad((0.52, 0.22), (0.4, -0.28), (0, -0.36)) + quad((0, -0.36), (-0.4, -0.28), (-0.52, 0.22))[1:]
        F(hood + inner, (92, 52, 170))                                                                  # the hood (solid)
        L(hood); L(inner, 'main', 0.6)
        eye = quad((-0.5, 0.2), (0, -0.16), (0.5, 0.2)) + quad((0.5, 0.2), (0, 0.56), (-0.5, 0.2))[1:]
        F(eye, (246, 240, 255)); L(eye, 'accent', 0.8)
        F(arc_pts(0, 0.2, 0.19, 0, 360, 80), (22, 12, 40)); L(arc_pts(0, 0.2, 0.19, 0, 360, 80), 'main', 0.5)
        F([(0, 0.04), (0.04, 0.16), (0.15, 0.2), (0.04, 0.24), (0, 0.36), (-0.04, 0.24), (-0.15, 0.2), (-0.04, 0.16)], 'accent')
        for x, y, a in ((0.78, -0.62, 30), (-0.86, -0.42, -20), (0.9, 0.3, 70), (-0.7, 0.62, 140)):
            r = math.radians(a)
            F([(x + math.cos(r) * 0.09, y + math.sin(r) * 0.09), (x - math.sin(r) * 0.045, y + math.cos(r) * 0.045), (x - math.cos(r) * 0.07, y - math.sin(r) * 0.07)], 'accent')
    return S


def draw_symbol(S, size, col, acc, width, scale=1.0, off=(0, 0)):
    """three passes: wide soft glow, the coloured stroke, a light core. Returns RGBA at `size`."""
    big = size * SS

    def layer(wmul, colour, fill_ok=True, core=False, own=False):
        im = Image.new('RGBA', (big, big), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for kind, data, role, w in S:
            if isinstance(role, tuple):          # an element with its own colour (eye white, pupil, hood): main pass only
                if not own:
                    continue
                c = role
            else:
                c = acc if role == 'accent' and not core else colour
            if kind == 'line':
                pts = [P(x * scale + off[0], y * scale + off[1], big) for x, y in data]
                lw = max(1, int(width * w * wmul * big))
                d.line(pts, fill=c, width=lw, joint='curve')
                for q in (pts[0], pts[-1]):
                    d.ellipse([q[0] - lw / 2, q[1] - lw / 2, q[0] + lw / 2, q[1] + lw / 2], fill=c)
            elif kind == 'fill' and fill_ok:
                d.polygon([P(x * scale + off[0], y * scale + off[1], big) for x, y in data], fill=c)
            elif kind == 'dot' and fill_ok:
                x, y, r = data; cx, cy = P(x * scale + off[0], y * scale + off[1], big); rr = r * scale * big / 2 * (0.7 if core else 1)
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)
        return im.resize((size, size), Image.LANCZOS)

    glow = layer(2.6, col).filter(ImageFilter.GaussianBlur(size * 0.03))
    glow2 = layer(1.4, col).filter(ImageFilter.GaussianBlur(size * 0.01))
    main = layer(1.0, col, own=True)
    light = tuple(int(c + (255 - c) * 0.65) for c in col)
    core = layer(0.38, light, fill_ok=False, core=True)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    for im, a in ((glow, 0.55), (glow2, 0.8), (main, 1.0), (core, 0.9)):
        if a < 1:
            im.putalpha(Image.fromarray((np.asarray(im)[:, :, 3] * a).astype(np.uint8)))
        out = Image.alpha_composite(out, im)
    return out


def badge(path):
    """enamel medallion: bevelled gold rim (lit from the top left), deep navy enamel with a soft radial sheen and grain,
    the glowing symbol, a glassy highlight. Transparent outside the disc."""
    n = N
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x = (xx + 0.5) / n * 2 - 1; y = (yy + 0.5) / n * 2 - 1
    r = np.sqrt(x * x + y * y); ang = np.arctan2(y, x)
    light = np.cos(ang - math.radians(-135))                       # +1 facing the top-left light
    img = np.zeros((n, n, 4), np.float32)
    R0, R1, R2 = 0.97, 0.86, 0.8                                    # outer rim, inner rim edge, enamel edge
    gold_d, gold_l = np.array([150, 104, 30]), np.array([255, 226, 140])
    rim = (r <= R0) & (r > R2)
    bevel = np.where(r > R1, light, -light)                         # outer bevel catches the light, inner bevel opposite
    t = np.clip(0.55 + 0.45 * bevel * np.where(r > R1, 1, 0.8), 0, 1)
    t += 0.12 * np.sin(r * 90)                                      # fine machined rings
    gold = gold_d[None, None] + (gold_l - gold_d)[None, None] * np.clip(t, 0, 1)[..., None]
    img[rim, :3] = gold[rim]; img[rim, 3] = 255
    en = r <= R2
    navy_c, navy_e = np.array([34, 40, 86]), np.array([10, 12, 30])
    k = np.clip(r / R2, 0, 1) ** 1.6
    rng = np.random.default_rng(7); grain = rng.normal(0, 3.0, (n, n))
    enamel = navy_c[None, None] * (1 - k[..., None]) + navy_e[None, None] * k[..., None] + grain[..., None]
    img[en, :3] = enamel[en]; img[en, 3] = 255
    # soft inner shadow under the rim
    sh = np.clip(1 - (R2 - r) / 0.06, 0, 1) * en
    img[..., :3] *= (1 - 0.45 * sh)[..., None]
    # anti-alias the outer edge
    img[..., 3] *= np.clip((R0 - r) * n / 2 + 0.5, 0, 1)
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA')
    sym = draw_symbol(symbol(path), n, COL[path], ACCENT[path], 0.05, scale=0.66)
    out = Image.alpha_composite(base, sym)
    # glassy highlight across the top-left of the enamel
    hl = Image.new('L', (n, n), 0); d = ImageDraw.Draw(hl)
    d.ellipse([n * 0.16, n * 0.1, n * 0.74, n * 0.5], fill=46)
    hl = hl.filter(ImageFilter.GaussianBlur(n * 0.04))
    mask = Image.fromarray((np.asarray(hl) * en).astype(np.uint8))
    white = Image.new('RGBA', (n, n), (255, 255, 255, 0)); white.putalpha(mask)
    return Image.alpha_composite(out, white)


def main():
    os.makedirs(OUT, exist_ok=True)
    for p in COL:
        draw_symbol(symbol(p), N, COL[p], ACCENT[p], 0.055, scale=0.82).save(f'{OUT}/mark_{p}.png')
        badge(p).save(f'{OUT}/badge_{p}.png')
    # a page of the Book of Paths: the six known marks on parchment (no Enigmata: nobody was supposed to know it)
    pg = Image.new('RGBA', (740, 1000), (246, 236, 206, 255))
    dp = ImageDraw.Draw(pg)
    rng = np.random.default_rng(3)
    for _ in range(2600):
        x, y = rng.integers(0, 740), rng.integers(0, 1000)
        dp.point((int(x), int(y)), fill=(226, 212, 176, 255))
    fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 46) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf') else ImageFont.load_default()
    small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 26) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf') else fnt
    dp.text((370, 70), 'THE PATHS', fill=(90, 50, 30, 255), font=fnt, anchor='mm')
    for k, p in enumerate(['destruction', 'hunt', 'erudition', 'preservation', 'abundance', 'harmony']):
        r_, c_ = divmod(k, 2)
        im = Image.open(f'{OUT}/mark_{p}.png').resize((250, 250), Image.LANCZOS)
        x, y = 70 + c_ * 340, 130 + r_ * 285
        pg.alpha_composite(im, (x, y))
        dp.text((x + 125, y + 258), 'The Hunt' if p == 'hunt' else p.capitalize(), fill=(90, 50, 30, 255), font=small, anchor='mm')
    pg.convert('RGB').save(f'{OUT}/page_paths.png')
    if '--sheet' in sys.argv:
        out = sys.argv[sys.argv.index('--sheet') + 1]
        tw = 300; names = list(COL)
        sheet = Image.new('RGB', (len(names) * tw + 20, 2 * (tw + 40) + 70), (16, 14, 26))
        d = ImageDraw.Draw(sheet)
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        d.text((sheet.width // 2, 30), 'SERIES 117 - THE PATH MARKS', fill=(240, 240, 250), font=f, anchor='mm')
        for i, p in enumerate(names):
            for row, kind in enumerate(('mark', 'badge')):
                im = Image.open(f'{OUT}/{kind}_{p}.png').resize((tw - 20, tw - 20), Image.LANCZOS)
                bg = Image.new('RGBA', im.size, (16, 14, 26, 255))
                sheet.paste(Image.alpha_composite(bg, im).convert('RGB'), (20 + i * tw, 60 + row * (tw + 40)))
            label = 'The Hunt' if p == 'hunt' else p.capitalize()
            d.text((10 + i * tw + tw // 2, 60 + 2 * (tw + 40) - 22), label, fill=(240, 240, 250), font=f, anchor='mm')
        sheet.save(out, quality=92)
        print('wrote', out)


if __name__ == '__main__':
    main()
