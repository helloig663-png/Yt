"""Story 17 artwork -> assets/*.png   python3 stories/17_one_hug/make_assets.py"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT, F = 'stories/17_one_hug/assets/', 'shared/fonts/'; os.makedirs(OUT, exist_ok=True); R = random.Random(17)
B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FT = lambda z, n=B: ImageFont.truetype(n, z)


def storm():
    """the weather on TV: a purple monster of a storm over the town"""
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (28, 66, 120)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, W, y), fill=(24 + y // 14, 60 + y // 10, 118 + y // 9))
    land = [(60, 210), (190, 130), (360, 150), (470, 90), (640, 120), (780, 90), (960, 170), (980, 380), (880, 520), (700, 560), (520, 540), (330, 590), (150, 520), (70, 380)]; d.polygon(land, fill=(92, 156, 96)); d.line(land + land[:1], fill=(240, 250, 240), width=6)
    sw = Image.new('RGBA', (W, H)); s = ImageDraw.Draw(sw)
    for arm in range(5):
        for k in range(150):
            t = k / 150; a = arm * 1.2566 + t * 4.4; r = 30 + 330 * t; x, y = 560 + r * math.cos(a), 320 + r * 0.72 * math.sin(a); w = 62 * (1 - t * 0.6); c = [(236, 240, 255), (190, 170, 250), (140, 90, 220)][k % 3]; s.ellipse((x - w, y - w * 0.8, x + w, y + w * 0.8), fill=c + (90,))
    sw = sw.filter(ImageFilter.GaussianBlur(9)); im.paste(sw, (0, 0), sw); d = ImageDraw.Draw(im); d.ellipse((530, 296, 590, 344), fill=(40, 30, 80))
    for _ in range(170):
        x, y, z = R.randrange(W), R.randrange(H - 110), R.choice((3, 4, 6)); d.ellipse((x, y, x + z, y + z), fill=(255, 255, 255))
    d.rectangle((0, H - 112, W, H), fill=(196, 30, 44)); d.rectangle((0, H - 118, W, H - 112), fill=(255, 220, 90)); d.text((W // 2, H - 56), 'BLIZZARD TONIGHT', font=FT(74), fill='white', anchor='mm')
    d.rounded_rectangle((34, 28, 330, 104), 14, fill=(255, 220, 90)); d.text((182, 66), 'WEATHER 5', font=FT(42), fill=(40, 40, 70), anchor='mm'); d.rounded_rectangle((760, 28, 990, 140), 14, fill=(30, 40, 90)); d.text((875, 84), '-40°', font=FT(76), fill=(170, 220, 255), anchor='mm'); im.save(OUT + 'storm.png')


def photo(name, fn, bg):
    im = Image.new('RGB', (512, 640), bg); d = ImageDraw.Draw(im); fn(d); im.save(OUT + name)


def kid_drawing(d):
    """on Ren's wall: Mom and Ren, a high five"""
    for y in range(0, 640, 40): d.line((0, y, 512, y), fill=(226, 236, 246), width=2)
    for x, s, c, h in ((150, 1.0, (250, 196, 90), (58, 40, 46)), (360, 0.8, (60, 120, 200), None)):
        y = 470; d.rectangle((x - 46 * s, y - 170 * s, x + 46 * s, y - 60 * s), fill=c); d.ellipse((x - 44 * s, y - 262 * s, x + 44 * s, y - 174 * s), fill=(250, 214, 90) if h is None else (240, 190, 150)); d.arc((x - 22, y - 240 * s, x + 22, y - 196 * s), 20, 160, fill=(40, 30, 40), width=5)
        for q in (-1, 1): d.ellipse((x + q * 16 - 4, y - 234 * s, x + q * 16 + 4, y - 226 * s), fill=(40, 30, 40)); d.line((x + q * 20, y - 60 * s, x + q * 20, y), fill=(80, 100, 150), width=16)
        if h: d.pieslice((x - 50, y - 272, x + 50, y - 176), 180, 360, fill=h)
    d.line((196, 330, 250, 240), fill=(240, 190, 150), width=18); d.line((322, 350, 262, 240), fill=(250, 214, 90), width=18)
    for a in range(8): t = a * 0.785; d.line((256 + 26 * math.cos(t), 222 + 26 * math.sin(t), 256 + 56 * math.cos(t), 222 + 56 * math.sin(t)), fill=(240, 90, 60), width=8)
    d.text((256, 560), 'ME + MOM', font=FT(54), fill=(220, 70, 90), anchor='mm')


def hug_poster(d):
    d.rectangle((0, 0, 512, 640), fill=(236, 92, 84)); d.polygon([(256, 470), (70, 290), (70, 200), (130, 140), (200, 140), (256, 196), (312, 140), (382, 140), (442, 200), (442, 290)], fill=(255, 236, 220)); d.text((256, 290), '365', font=FT(110), fill=(236, 92, 84), anchor='mm'); d.text((256, 530), 'ONE HUG = 365 DAYS', font=FT(38), fill='white', anchor='mm'); d.text((256, 72), 'HUG SAFELY', font=FT(56), fill='white', anchor='mm')


storm(); photo('drawing.png', kid_drawing, (252, 250, 244)); photo('poster.png', hug_poster, (236, 92, 84)); print(os.listdir(OUT))
