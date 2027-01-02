"""one big picture per prop -> props_big_1.jpg, props_big_2.jpg (after props.py made sheets/props1..7)"""
import json
from PIL import Image, ImageDraw, ImageFont
D = 'stories/18_kind_flowers/'; f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z); A = []
for n in range(1, 8):
    im, I = Image.open(f'{D}sheets/props{n}.jpg').convert('RGB'), json.load(open(f'{D}sheets/props{n}.json')); I = I if isinstance(I, list) else I['items']; h = (im.height - 20) / len(I)
    for k, q in enumerate(I): v = 0 if q['label'] not in ('SUPPER', "THE TEACHER'S LAWN MOWER") else 1; w = (im.width - 28) / 2; A.append((q['label'], im.crop((round(16 + v * w), round(k * h + 44), round(12 + (v + 1) * w), round((k + 1) * h + 2)))))
for p in (0, 1):
    B = A[p * 12:p * 12 + 12] if p == 0 else A[12:]; C, W = 4, 380; H = max(round(W * i.height / i.width) for _, i in B); rows = -(-len(B) // C); o = Image.new('RGB', (C * (W + 14) + 14, 78 + rows * (H + 52)), (18, 15, 24)); d = ImageDraw.Draw(o); d.text((o.width // 2, 40), f'PROPS {p + 1} OF 2', font=f(36), fill='white', anchor='mm')
    for k, (l, i) in enumerate(B): x, y = 14 + k % C * (W + 14), 78 + k // C * (H + 52); i = i.resize((W, round(W * i.height / i.width)), Image.LANCZOS); o.paste(i, (x, y + H - i.height)); d.text((x + W // 2, y + H + 22), l, font=f(20 if len(l) < 22 else 17), fill=(236, 230, 244), anchor='mm')
    o.save(f'{D}props_big_{p + 1}.jpg', quality=92); print(o.size, len(B))
