"""Story 09 pictures: the TV weather forecast screens (70% / 100% chance of gold). Run from the repo root."""
import math
import random
from PIL import Image, ImageDraw, ImageFont

D = 'stories/09_gold_rain/assets'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def font(s):
    return ImageFont.truetype(FB, s)


def coin(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 140, 30))
    d.ellipse([x - r * 0.86, y - r * 0.86, x + r * 0.86, y + r * 0.86], fill=(250, 200, 60))
    d.ellipse([x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62], fill=(255, 224, 110))
    d.ellipse([x - r * 0.5, y - r * 0.55, x - r * 0.1, y - r * 0.15], fill=(255, 250, 220))


def cloud(d, x, y, s, fill):
    for dx, dy, r in ((-0.55, 0.1, 0.38), (-0.12, -0.18, 0.5), (0.38, 0.0, 0.42), (0.0, 0.18, 0.4)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=fill)


def screen(pct, out):
    W, H = 1280, 760
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):                                            # studio-blue gradient
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(20 + 30 * k), int(70 + 60 * k), int(170 + 50 * k)))
    d.rectangle([0, 0, W, 96], fill=(14, 36, 96))                  # top bar
    d.text((36, 18), 'WEATHER 9', font=font(52), fill=(255, 255, 255))
    d.rounded_rectangle([W - 210, 18, W - 36, 78], 12, fill=(220, 40, 50))
    d.text((W - 184, 24), 'LIVE', font=font(42), fill=(255, 255, 255))
    d.text((60, 130), 'TOMORROW', font=font(86), fill=(255, 255, 255))
    cloud(d, 1040, 270, 230, (255, 214, 70))                         # a big yellow cloud raining coins
    cloud(d, 1040, 260, 206, (255, 236, 140))
    rnd = random.Random(pct)
    for k in range(9 if pct < 100 else 16):
        coin(d, 900 + rnd.random() * 300, 420 + rnd.random() * 230, 24 + rnd.random() * 8)
    d.text((60, 250), f'{pct}%', font=font(200 if pct >= 100 else 240), fill=(255, 222, 70), stroke_width=6, stroke_fill=(120, 70, 10))
    d.text((70, 520), 'CHANCE OF GOLD', font=font(76), fill=(255, 255, 255), stroke_width=3, stroke_fill=(14, 36, 96))
    d.rectangle([0, H - 80, W, H], fill=(14, 36, 96))              # ticker
    d.text((30, H - 66), 'BRING YOUR BUCKETS  *  UMBRELLAS UPSIDE DOWN  *  ', font=font(40), fill=(255, 214, 70))
    im.save(out, quality=92)


screen(70, f'{D}/forecast_70.jpg')
screen(100, f'{D}/forecast_100.jpg')
print('assets written')
