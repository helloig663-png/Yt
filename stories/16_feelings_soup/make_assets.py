"""Story 16 artwork -> assets/*.png|jpg.   usage (repo root): python3 stories/16_feelings_soup/make_assets.py"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT, F = 'stories/16_feelings_soup/assets/', 'shared/fonts/'
os.makedirs(OUT, exist_ok=True); R = random.Random(16)
FT = lambda n, s: ImageFont.truetype(F + n, s)
INK, RED, CREAM = (34, 30, 38), (206, 44, 44), (250, 244, 228)


def canvas(w, h, bg=(0, 0, 0, 0)):
    im = Image.new('RGBA', (w, h), bg); return im, ImageDraw.Draw(im)


def fit(d, s, font, wmax, z):
    while d.textlength(s, font=FT(font, z)) > wmax:
        z -= 4
    return FT(font, z)


def tomato():
    im, d = canvas(512, 512)
    d.ellipse((60, 110, 452, 470), fill=(216, 56, 46)); d.ellipse((60, 110, 300, 460), fill=(226, 74, 58)); d.ellipse((130, 190, 200, 260), fill=(250, 170, 150))
    for a in range(5):
        t = math.radians(-90 + 72 * a); d.polygon([(256, 150), (256 + 130 * math.cos(t) + 26 * math.sin(t), 150 + 84 * math.sin(t) - 22 * math.cos(t)), (256 + 130 * math.cos(t) - 26 * math.sin(t), 150 + 84 * math.sin(t) + 22 * math.cos(t))], fill=(82, 150, 66))
    d.line((256, 150, 270, 60), fill=(70, 126, 56), width=24)
    for q in range(48):                                                                # stitches round the edge
        t = q * math.tau / 48; d.line((256 + 200 * math.cos(t), 290 + 184 * math.sin(t), 256 + 212 * math.cos(t), 290 + 196 * math.sin(t)), fill=(160, 30, 30), width=7)
    im.save(OUT + 'tomato.png')


def patch(name, out, c=RED, font='gochi-hand.ttf'):
    im, d = canvas(640, 320); d.ellipse((8, 8, 632, 312), fill=c); d.ellipse((30, 30, 610, 290), fill=(252, 250, 244)); d.text((320, 158), name, font=fit(d, name, font, 470, 230), fill=c, anchor='mm', stroke_width=5, stroke_fill=c); im.save(OUT + out)


def number(n):
    im, d = canvas(512, 560); d.text((256, 280), n, font=FT('LilitaOne.ttf' if os.path.exists(F + 'LilitaOne.ttf') else FONT, 520), fill=(250, 206, 60), anchor='mm', stroke_width=20, stroke_fill=(250, 250, 246)); im.save(OUT + 'num7.png')


def coach():
    im, d = canvas(512, 512); d.ellipse((10, 10, 502, 502), fill=(250, 250, 246)); d.ellipse((34, 34, 478, 478), fill=(30, 50, 110)); d.text((256, 262), 'COACH', font=fit(d, 'COACH', FONT, 380, 220), fill=(250, 206, 60), anchor='mm', stroke_width=4, stroke_fill=(250, 206, 60)); im.save(OUT + 'coach.png')


def pizza_logo():
    im, d = canvas(512, 512); d.polygon([(256, 480), (70, 130), (442, 130)], fill=(250, 206, 90)); d.pieslice((40, 40, 472, 220), 180, 360, fill=(206, 140, 70)); d.rounded_rectangle((44, 108, 468, 168), 28, fill=(206, 140, 70))
    for x, y in ((180, 220), (310, 210), (250, 310), (262, 408)): d.ellipse((x - 38, y - 38, x + 38, y + 38), fill=(196, 50, 40))
    im.save(OUT + 'pizza_logo.png')


def monitor():
    im, d = canvas(768, 480, (12, 20, 20, 255)); y = 200; pts = []
    for x in range(0, 768, 4):
        u = (x % 256) / 256; v = -120 * math.exp(-((u - .42) / .018) ** 2) + 50 * math.exp(-((u - .47) / .016) ** 2) - 22 * math.exp(-((u - .25) / .04) ** 2) - 30 * math.exp(-((u - .7) / .05) ** 2); pts.append((x, y + v))
    d.line(pts, fill=(110, 255, 140), width=9, joint='curve'); d.text((60, 390), '72', font=FT(FONT, 130), fill=(110, 255, 140), anchor='lm'); d.text((708, 390), '98%', font=FT(FONT, 96), fill=(90, 200, 255), anchor='rm'); im.save(OUT + 'monitor.png')


def heart(d, x, y, r, c):
    d.ellipse((x - r, y - r * .9, x, y + r * .1), fill=c); d.ellipse((x, y - r * .9, x + r, y + r * .1), fill=c); d.polygon([(x - r * .95, y - r * .2), (x + r * .95, y - r * .2), (x, y + r)], fill=c)


def recipe():
    im, d = canvas(780, 1020, (255, 250, 232, 255)); f = 'gochi-hand.ttf'
    for k in range(12): d.line((50, 220 + 66 * k, 730, 220 + 66 * k), fill=(196, 214, 232), width=3)
    d.line((110, 0, 110, 1020), fill=(240, 160, 160), width=4); d.text((420, 110), 'SOUP', font=FT(f, 150), fill=(206, 60, 50), anchor='mm')
    for k, s in enumerate(('12 carrots', '8 potatoes', '3 onions', '1 bag of stars', 'a pinch of salt', '', 'stir slowly.', 'think of the', 'children.')): d.text((140, 206 + 66 * k), s, font=FT(f, 74), fill=(50, 60, 110), anchor='ls' if False else 'lm')
    heart(d, 640, 860, 54, (214, 60, 70))
    for x, y, r in ((620, 330, 60), (240, 900, 40)): d.ellipse((x - r, y - r, x + r, y + r), outline=(230, 170, 90), width=9)
    im.save(OUT + 'recipe.png')


def poem():
    im, d = canvas(780, 1020, (255, 250, 240, 255)); f = 'gochi-hand.ttf'
    for k in range(13): d.line((40, 200 + 62 * k, 740, 200 + 62 * k), fill=(200, 216, 234), width=3)
    d.text((390, 100), 'Ode to Soup', font=fit(d, 'Ode to Soup', f, 640, 130), fill=(206, 50, 80), anchor='mm')
    for k, s in enumerate(('Roses are red,', 'soup is hot,', 'I like you', 'quite a lot.', '', 'by Coach')): d.text((80, 262 + 108 * k), s, font=FT(f, 96), fill=(40, 46, 80), anchor='lm')
    for x, y, r in ((640, 300, 50), (600, 760, 70), (680, 900, 36)): heart(d, x, y, r, (230, 70, 100))
    im.save(OUT + 'poem.png')


FONT = next(f for f in ('LilitaOne.ttf', 'lilita-one.ttf', 'fredoka.ttf', 'oswald.ttf') if os.path.exists(F + f))
if __name__ == '__main__':
    tomato(); patch('Cobb', 'patch_cobb.png'); number('7'); coach(); pizza_logo(); monitor(); recipe(); poem(); print('assets:', ', '.join(sorted(os.listdir(OUT))), '| font', FONT)
