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
for k in range(5):
    photo(k, f'{D}/photo_{k}.jpg')
print('assets written')
