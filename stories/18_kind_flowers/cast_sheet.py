"""all characters -> cast.jpg (after tools/turnaround.py made sheets/main, more, town .jpg)"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
D = 'stories/18_kind_flowers/'; S = D + 'sheets/'; f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z); A = []
for n in ('main', 'more', 'town'):
    im, I = Image.open(S + n + '.jpg').convert('RGB'), json.load(open(S + n + '_items.json')); h = (im.height - 20) / len(I); A += [(q['label'], im.crop((14, round(k * h + 68), im.width - 14, round((k + 1) * h + 4)))) for k, q in enumerate(I)]
W, C = 300, 7; H = round(W * A[0][1].height / A[0][1].width); rows = -(-len(A) // C); o = Image.new('RGB', (C * (W + 12) + 12, 80 + rows * (H + 46)), (18, 15, 24)); d = ImageDraw.Draw(o); d.text((o.width // 2, 42), 'FLOWERS GROW WHERE KIND PEOPLE WALK: THE CAST', font=f(40), fill='white', anchor='mm')
for k, (l, i) in enumerate(A):
    x, y = 12 + k % C * (W + 12), 80 + k // C * (H + 46); o.paste(i.resize((W, H), Image.LANCZOS), (x, y)); z = 18
    while d.textlength(l, font=f(z)) > W: z -= 1
    d.text((x + W // 2, y + H + 20), l, font=f(z), fill=(236, 230, 244), anchor='mm')
o.save(D + 'cast.jpg', quality=92); print(o.size, len(A))
