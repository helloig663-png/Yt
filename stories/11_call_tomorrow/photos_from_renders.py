"""Crops the rendered stills into the family photos and the doorbell-camera frames (then run make_assets.py again).
  python3 places.py; places_sheet.py sheets/photo_<k>.json X/photo_<k>.jpg; places_sheet.py sheets/cam_<k>.json X/cam_<k>.jpg; this script"""
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
D, P = 'stories/11_call_tomorrow/assets/', 'preview/.places/'
for k in ('family', 'ren', 'bea'):
    im = Image.open(f'{P}photo_{k}/still_0.25.jpg').convert('RGB')
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.05)).enhance(0.92)
    im.resize((576, 720), Image.LANCZOS).save(f'{D}photo_{k}.jpg', quality=90)
for k in ('empty', 'walk', 'key', 'smile'):                                       # a cheap night camera: bluish, grainy, scan lines, bent edges
    im = Image.open(f'{P}cam_{k}/still_0.25.jpg').convert('RGB')
    a = np.asarray(im, float) / 255
    h, w, _ = a.shape
    y, x = np.mgrid[0:h, 0:w]
    u, v = (x / w - 0.5) * 2, (y / h - 0.5) * 2
    r2 = u * u + v * v
    f = 0.86 + 0.10 * r2                                                          # barrel lens
    sx, sy = np.clip(((u * f + 1) / 2 * w).astype(int), 0, w - 1), np.clip(((v * f + 1) / 2 * h).astype(int), 0, h - 1)
    a = a[sy, sx]
    g = a.mean(2, keepdims=True)
    a = (a * 0.62 + g * 0.38) ** 0.8 * np.array([0.9, 1.02, 1.1])
    a *= (1 - 0.32 * np.clip(r2 - 0.5, 0, 1.5))[..., None]
    a += np.random.default_rng(3).normal(0, 0.028, (h, w, 1))
    a[::3] *= 0.93
    Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f'{D}cam_{k}.jpg', quality=88)
