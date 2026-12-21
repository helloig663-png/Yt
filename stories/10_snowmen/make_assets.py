"""Story 10 pictures: the TV forecast (warm front, Melting Day tomorrow) and Mrs. Holloway's snowman photos. Run from the repo root."""
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = 'stories/10_snowmen/assets'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def font(s):
    return ImageFont.truetype(FB, s)


def sun(d, x, y, r):
    for k in range(12):
        a = math.radians(k * 30)
        d.polygon([(x + math.cos(a - 0.12) * r * 1.15, y + math.sin(a - 0.12) * r * 1.15), (x + math.cos(a) * r * 1.7, y + math.sin(a) * r * 1.7),
                   (x + math.cos(a + 0.12) * r * 1.15, y + math.sin(a + 0.12) * r * 1.15)], fill=(255, 200, 40))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 214, 60), outline=(240, 150, 20), width=8)


def snowman(d, x, y, s, col=(250, 250, 250), melt=False):
    """a little snowman drawing, bottom at y"""
    for r, yy in ((0.5, -0.5), (0.36, -1.28), (0.26, -1.86)):
        rr = r * s
        cy = y + yy * s
        if melt:
            d.ellipse([x - rr * 1.25, cy - rr * 0.8, x + rr * 1.25, cy + rr * 0.9], fill=col)
        else:
            d.ellipse([x - rr, cy - rr, x + rr, cy + rr], fill=col)
    d.polygon([(x, y - 1.86 * s), (x + 0.3 * s, y - 1.82 * s), (x, y - 1.78 * s)], fill=(240, 120, 30))
    for dx in (-0.08, 0.08):
        d.ellipse([x + dx * s - 0.03 * s, y - 1.95 * s, x + dx * s + 0.03 * s, y - 1.89 * s], fill=(20, 20, 20))


def forecast(out):
    W, H = 1280, 760
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(230 - 40 * k), int(120 - 50 * k), int(40 + 20 * k)))     # hot orange
    d.rectangle([0, 0, W, 96], fill=(14, 36, 96))
    d.text((36, 18), 'WEATHER 5', font=font(52), fill=(255, 255, 255))
    d.rounded_rectangle([W - 260, 18, W - 36, 78], 12, fill=(220, 40, 50))
    d.text((W - 238, 24), 'ALERT', font=font(42), fill=(255, 255, 255))
    d.text((60, 120), 'WARM FRONT', font=font(70), fill=(255, 255, 255), stroke_width=3, stroke_fill=(120, 40, 10))
    sun(d, 1010, 300, 110)
    for k, x in enumerate((900, 1000, 1100, 1200)):                      # melting snowmen under the sun
        snowman(d, x, 670, 72, melt=True)
        d.ellipse([x - 52, 662, x + 52, 680], fill=(120, 180, 230))
    d.text((60, 250), 'MELTING DAY', font=font(110), fill=(255, 236, 120), stroke_width=6, stroke_fill=(120, 40, 10))
    d.text((70, 400), 'TOMORROW', font=font(110), fill=(255, 255, 255), stroke_width=6, stroke_fill=(120, 40, 10))
    d.rounded_rectangle([60, 560, 560, 660], 16, fill=(255, 255, 255))
    d.text((84, 572), 'HIGH 61°F', font=font(70), fill=(220, 50, 40))
    d.rectangle([0, H - 80, W, H], fill=(14, 36, 96))
    d.text((30, H - 66), 'SAY GOODBYE TO YOUR SNOWMEN  *  TWO MONTHS EARLY  *  ', font=font(38), fill=(255, 214, 70))
    im.save(out, quality=92)


def photo(k, out):
    """an old snapshot: Mrs. Holloway (younger every step back) beside her snowmen, the newest photo has the most snowmen"""
    years = (1970, 1984, 1997, 2011, 2025)
    W, H = 560, 440
    rnd = random.Random(k)
    im = Image.new('RGB', (W, H), (236, 240, 246))
    d = ImageDraw.Draw(im)
    for y in range(H):                                                   # winter sky to snow
        k2 = y / H
        d.line([(0, y), (W, y)], fill=(int(176 + 50 * k2), int(196 + 40 * k2), int(226 + 20 * k2)))
    d.rectangle([0, 300, W, H], fill=(244, 246, 250))
    n = 1 + k * 2
    for j in range(n - 1, -1, -1):
        x = 260 + j * 52 + rnd.uniform(-6, 6)
        snowman(d, x, 330 - (j % 2) * 10, 120 if j == 0 else 90)
    # Bartholomew (the first one, nearest her) always has his red scarf
    d.rectangle([260 - 24, 330 - 1.58 * 120, 260 + 24, 330 - 1.5 * 120], fill=(214, 40, 48))
    hx = 120                                                              # Mrs. Holloway: a figure in sweaters, younger the older the photo
    age = (7, 21, 34, 48, 62)[k]
    hair = (90, 60, 40) if age < 40 else ((150, 140, 140) if age < 55 else (236, 236, 240))
    s = 0.6 + 0.4 * min(1, age / 21)
    d.rectangle([hx - 40 * s, 330 - 190 * s, hx + 40 * s, 330 - 90 * s], fill=((222, 168, 50), (160, 40, 64), (40, 140, 150), (150, 150, 156), (150, 150, 156))[k])
    d.rectangle([hx - 30 * s, 330 - 90 * s, hx + 30 * s, 330], fill=(110, 80, 60))
    d.rectangle([hx - 28 * s, 330 - 245 * s, hx + 28 * s, 330 - 190 * s], fill=(242, 214, 196))
    d.ellipse([hx - 34 * s, 330 - 270 * s, hx + 34 * s, 330 - 222 * s], fill=hair)
    d.rectangle([hx + 40 * s, 330 - 180 * s, 230, 330 - 168 * s], fill=(242, 214, 196))   # her arm round the snowman
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    # age it: sepia for the old ones, faded colour for the newer ones
    f = (1.0, 0.75, 0.5, 0.25, 0.0)[k]
    px = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            sr, sg, sb = min(255, int(r * 0.39 + g * 0.77 + b * 0.19)), min(255, int(r * 0.35 + g * 0.69 + b * 0.17)), min(255, int(r * 0.27 + g * 0.53 + b * 0.13))
            px[x, y] = (int(r + (sr - r) * f), int(g + (sg - g) * f), int(b + (sb - b) * f))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(250, 248, 240), width=18)
    d.text((W - 120, H - 50), str(years[k]), font=font(28), fill=(200, 80, 40))
    im.save(out, quality=90)


forecast(f'{D}/forecast_melt.jpg')
# (the wall photos are rendered: photos_from_renders.py)
print('assets written')


# ---- playing cards (faces + the red back) and the freezer box label
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SUIT = {'H': ('\u2665', (200, 24, 36)), 'D': ('\u2666', (200, 24, 36)), 'S': ('\u2660', (20, 20, 26)), 'C': ('\u2663', (20, 20, 26))}


def card_face(code, out):
    rank, s = code[:-1], code[-1]
    sym, col = SUIT[s]
    W, H = 420, 600
    im = Image.new('RGB', (W, H), (252, 252, 248))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, W - 5, H - 5], 26, outline=(170, 170, 176), width=4)
    for (x, y, rot) in ((26, 18, 0), (W - 26, H - 18, 180)):
        layer = Image.new('RGBA', (110, 170), (0, 0, 0, 0))
        g = ImageDraw.Draw(layer)
        g.text((55, 0), rank, font=ImageFont.truetype(FB, 64), fill=col, anchor='mt')
        g.text((55, 72), sym, font=ImageFont.truetype(FR, 60), fill=col, anchor='mt')
        layer = layer.rotate(rot)
        im.paste(layer, (x - 26 if rot == 0 else x - 84, y if rot == 0 else y - 170), layer)
    if rank in ('K', 'Q', 'J'):                                       # a court card: a framed picture with the letter and a crown
        d.rectangle([90, 120, W - 90, H - 120], outline=col, width=6, fill=(250, 236, 200))
        d.polygon([(150, 250), (170, 190), (195, 235), (210, 175), (225, 235), (250, 190), (270, 250)], fill=(236, 186, 48), outline=(140, 90, 20))
        d.text((W / 2, 330), rank, font=ImageFont.truetype(FB, 150), fill=col, anchor='mm')
        d.text((W / 2, 430), sym, font=ImageFont.truetype(FR, 80), fill=col, anchor='mm')
    elif rank == 'A':
        d.text((W / 2, H / 2), sym, font=ImageFont.truetype(FR, 260), fill=col, anchor='mm')
    else:
        n = int(rank)
        cols = [(W * 0.34, W * 0.66)] if n > 3 else [(W / 2,)]
        rows = max(1, (n + 1) // 2 if n > 3 else n)
        k = 0
        for r in range(rows):
            for x in (cols[0]):
                if k >= n:
                    break
                y = 130 + r * (340 / max(1, rows - 1)) if rows > 1 else H / 2
                d.text((x, y), sym, font=ImageFont.truetype(FR, 80), fill=col, anchor='mm')
                k += 1
    im.save(out, quality=92)


def card_back(out):
    W, H = 420, 600
    im = Image.new('RGB', (W, H), (252, 252, 248))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([16, 16, W - 17, H - 17], 20, fill=(176, 26, 38))
    for x in range(30, W - 20, 28):
        for y in range(30, H - 20, 28):
            d.polygon([(x, y - 12), (x + 12, y), (x, y + 12), (x - 12, y)], outline=(236, 200, 120), width=2)
    d.rounded_rectangle([16, 16, W - 17, H - 17], 20, outline=(250, 250, 250), width=8)
    d.ellipse([W / 2 - 70, H / 2 - 70, W / 2 + 70, H / 2 + 70], fill=(176, 26, 38), outline=(250, 250, 250), width=6)
    d.text((W / 2, H / 2), '*', font=ImageFont.truetype(FB, 140), fill=(250, 250, 250), anchor='mm')
    im.save(out, quality=92)


def freezer_box(out):
    """the side of the freezer's shipping box: brand, a printed picture of the chest freezer, a snowflake, handling marks"""
    W, H = 520, 540
    im = Image.new('RGB', (W, H), (196, 160, 112))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 90], fill=(20, 70, 150))
    d.text((W / 2, 46), 'ARCTIC KING', font=font(54), fill=(255, 255, 255), anchor='mm')
    # the freezer picture: a white chest freezer in 3/4 with a lid, a handle and a green light
    d.polygon([(110, 220), (380, 220), (430, 180), (160, 180)], fill=(236, 240, 246), outline=(120, 130, 150))
    d.polygon([(110, 220), (380, 220), (380, 400), (110, 400)], fill=(250, 252, 255), outline=(120, 130, 150))
    d.polygon([(380, 220), (430, 180), (430, 360), (380, 400)], fill=(214, 220, 230), outline=(120, 130, 150))
    d.rectangle([200, 232, 290, 244], fill=(150, 156, 166))
    d.rectangle([118, 380, 372, 396], fill=(170, 176, 186))
    d.ellipse([340, 232, 356, 248], fill=(60, 200, 90))
    for k in range(6):                                                     # a big snowflake
        a = math.radians(k * 60)
        d.line([(440, 130), (440 + math.cos(a) * 34, 130 + math.sin(a) * 34)], fill=(40, 120, 220), width=6)
    d.text((W / 2, 440), 'CHEST FREEZER  500 L', font=font(34), fill=(20, 40, 90), anchor='mm')
    d.text((W / 2, 488), 'KEEPS EVERYTHING FROZEN', font=font(24), fill=(20, 40, 90), anchor='mm')
    for x in (40, W - 40):                                                 # this way up arrows
        d.polygon([(x, 120), (x - 18, 150), (x + 18, 150)], fill=(30, 30, 34))
        d.rectangle([x - 6, 150, x + 6, 180], fill=(30, 30, 34))
    im.save(out, quality=92)


for c in ('AH', 'KS', 'QD', 'JC', '10H', '7D', 'AS', '9C', 'KH'):
    card_face(c, f'{D}/card_{c}.jpg')
card_back(f'{D}/card_back.jpg')
freezer_box(f'{D}/freezer_box.jpg')
print('cards + box written')


def calendar(out):
    W, H = 600, 800
    im = Image.new('RGB', (W, H), (250, 250, 248))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(150, 190, 230))                       # a winter picture: snowy hills, a snowman
    d.polygon([(0, 300), (0, 220), (200, 160), (420, 230), (600, 180), (600, 300)], fill=(244, 248, 252))
    snowman(d, 470, 280, 110)
    d.rectangle([0, 300, W, 370], fill=(30, 70, 150))
    d.text((W / 2, 335), 'JANUARY', font=font(52), fill=(255, 255, 255), anchor='mm')
    cw, ch = W / 7, 70
    for k, dn in enumerate('SMTWTFS'):
        d.text((cw * (k + 0.5), 392), dn, font=font(24), fill=(90, 90, 100), anchor='mm')
    day = 1
    for r in range(5):
        for c in range(7):
            if (r == 0 and c < 3) or day > 31:
                continue
            x, y = cw * c, 410 + r * ch
            d.rectangle([x + 2, y, x + cw - 2, y + ch - 4], outline=(200, 200, 206), width=2)
            d.text((x + 12, y + 6), str(day), font=font(22), fill=(50, 50, 60))
            if day < 20:                                                     # crossed off
                d.line([(x + 10, y + 10), (x + cw - 10, y + ch - 12)], fill=(200, 40, 50), width=5)
                d.line([(x + cw - 10, y + 10), (x + 10, y + ch - 12)], fill=(200, 40, 50), width=5)
            if day == 20:
                d.ellipse([x + 4, y + 2, x + cw - 4, y + ch - 6], outline=(200, 40, 50), width=6)
                d.text((x + cw / 2, y + ch - 20), 'TODAY', font=font(16), fill=(200, 40, 50), anchor='mm')
            day += 1
    nt = Image.new('RGB', (230, 200), (255, 236, 110))                       # the sticky note
    g = ImageDraw.Draw(nt)
    g.text((115, 50), 'MELTING DAY', font=font(28), fill=(30, 30, 40), anchor='mm')
    g.text((115, 110), 'MARCH 20', font=font(40), fill=(200, 40, 50), anchor='mm')
    g.text((115, 160), ':(', font=font(32), fill=(30, 30, 40), anchor='mm')
    nt = nt.resize((172, 150)).rotate(8, expand=True, fillcolor=(150, 190, 230))
    im.paste(nt, (24, 40))                                                # on the picture, clear of the month
    im.save(out, quality=92)


calendar(f'{D}/calendar.jpg')
print('calendar written')


def puddle(seed, out):
    """a puddle of melt water seen from above, transparent PNG: wet darker snow fading out, a glassy pool reflecting the blue sky,
    white highlight streaks, a few ripple rings. Soft ragged edges so it sinks into the snow."""
    import numpy as np
    rnd = random.Random(seed)
    W = 512
    yy, xx = np.mgrid[0:W, 0:W] / W - 0.5
    ang = np.arctan2(yy, xx)
    rad = np.hypot(xx, yy)
    edge = 0.36 + sum(rnd.uniform(0.01, 0.03) * np.sin(k * ang + rnd.uniform(0, 6)) for k in (2, 3, 5))
    wet = np.clip((edge + 0.09 - rad) / 0.09, 0, 1)                     # the wet halo
    pool = np.clip((edge - 0.03 - rad) / 0.05, 0, 1)                    # the water itself
    img = np.zeros((W, W, 4))
    wet_col = np.array([170, 180, 196]); water = np.array([96, 128, 166]); sky = np.array([170, 200, 235])
    grad = np.clip(0.5 + yy * 1.4, 0, 1)[..., None]
    water_col = water * (1 - grad) + sky * grad
    col = wet_col * (1 - pool[..., None]) + water_col * pool[..., None]
    img[..., :3] = col
    img[..., 3] = np.maximum(wet * 0.55, pool * 0.85) * 255
    im = Image.fromarray(img.astype('uint8'), 'RGBA')
    d = ImageDraw.Draw(im)
    for k in range(3):                                                   # soft sky reflections
        x0, y0 = W * rnd.uniform(0.35, 0.55), W * rnd.uniform(0.35, 0.55)
        d.ellipse([x0, y0, x0 + W * 0.14, y0 + W * 0.03], fill=(235, 245, 255, 110))
    im = im.filter(ImageFilter.GaussianBlur(2))
    im.save(out)


for k in range(4):
    puddle(k, f'{D}/puddle_{k}.png')
print('puddles written')
