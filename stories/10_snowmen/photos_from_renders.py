"""Story 10: turn the rendered stills (places_sheet run on sheets/photo_scenes.json) into Mrs. Holloway's old snapshots and the
painting.  usage: python3 stories/10_snowmen/photos_from_renders.py <dir with still_0.25.jpg ... still_2.75.jpg>"""
import random
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

src = sys.argv[1]
D = 'stories/10_snowmen/assets'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
YEARS = (1970, 1984, 1997, 2011, 2025)
for k in range(5):
    im = Image.open(f'{src}/still_{k * 0.5 + 0.25:.2f}.jpg').convert('RGB')
    W, H = im.size
    top = int(H * 0.27)
    im = im.crop((0, top, W, top + int(W * 0.75)))
    age = (1.0, 0.75, 0.5, 0.25, 0.0)[k]                      # how old the print is
    sep = ImageOps.colorize(ImageOps.grayscale(im), (52, 34, 20), (246, 228, 196))
    im = Image.blend(im, sep, age * 0.85)
    im = ImageEnhance.Contrast(im).enhance(1.0 - 0.25 * age)
    im = ImageEnhance.Brightness(im).enhance(1.0 + 0.08 * age)
    im = im.filter(ImageFilter.GaussianBlur(0.6 + 1.4 * age))
    rnd = random.Random(k)
    g = ImageDraw.Draw(im)
    for _ in range(int(400 * age)):                            # dust and scratches on the old ones
        x, y = rnd.random() * im.width, rnd.random() * im.height
        g.point((x, y), fill=(250, 244, 230))
    for _ in range(int(6 * age)):
        x = rnd.random() * im.width
        g.line([(x, 0), (x + rnd.uniform(-20, 20), im.height)], fill=(236, 226, 206), width=1)
    b = 40
    out = Image.new('RGB', (im.width + 2 * b, im.height + 2 * b + 40), (248, 244, 232) if k > 0 else (232, 222, 196))
    out.paste(im, (b, b))
    ImageDraw.Draw(out).text((out.width - b - 20, out.height - 34), str(YEARS[k]), font=ImageFont.truetype(FB, 36), fill=(170, 70, 40), anchor='rm')
    out.save(f'{D}/photo_{k}.jpg', quality=90)
# the painting: a portrait of Bartholomew in oils
im = Image.open(f'{src}/still_2.75.jpg').convert('RGB')
W, H = im.size
im = im.crop((0, int(H * 0.14), W, int(H * 0.14) + int(W * 1.2)))
im = im.filter(ImageFilter.ModeFilter(9)).filter(ImageFilter.SMOOTH_MORE)
im = ImageOps.posterize(im, 5)
im = ImageEnhance.Color(im).enhance(1.25)
canvas = Image.effect_noise(im.size, 18).convert('RGB')
im = Image.blend(im, ImageOps.colorize(ImageOps.grayscale(canvas), (120, 110, 100), (250, 246, 236)), 0.12)
im.save(f'{D}/painting.jpg', quality=90)
print('photos + painting written')
