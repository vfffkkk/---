import os
import math
import random
import json
from PIL import Image, ImageDraw

MOD_ID = "ornateblocks"
TEX_DIR = f"src/main/resources/assets/{MOD_ID}/textures/block"
STYLES_JSON = "tools/styles_manifest.json"
SIZE = 128
SS = 4
CANVAS = SIZE * SS

def hsv_to_rgb(h, s, v):
    h = h % 1.0
    i = int(h * 6.0)
    f = (h * 6.0) - i
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    i = i % 6
    if i == 0: r, g, b = v, t, p
    elif i == 1: r, g, b = q, v, p
    elif i == 2: r, g, b = p, v, t
    elif i == 3: r, g, b = p, q, v
    elif i == 4: r, g, b = t, p, v
    else: r, g, b = v, p, q
    return (int(r * 255), int(g * 255), int(b * 255))

def blend(c1, c2, a):
    return tuple(int(c1[i] * (1 - a) + c2[i] * a) for i in range(3))

def get_palette(rng):
    palettes = [
        ((248, 244, 232), (38, 72, 138), (18, 36, 78), (92, 132, 198)),    # Шантильи синий на кремовом
        ((132, 24, 38), (246, 224, 168), (74, 10, 20), (255, 242, 204)),   # Императорский бордо и золото
        ((26, 46, 88), (242, 234, 212), (12, 22, 48), (218, 188, 126)),    # Королевский сапфир и жемчуг
        ((232, 186, 196), (254, 250, 251), (156, 88, 106), (248, 226, 232)), # Пудровый гипюр
        ((28, 74, 58), (238, 226, 188), (14, 42, 32), (212, 184, 118)),    # Изумрудный дамаск и золото
        ((244, 238, 224), (54, 48, 46), (24, 20, 20), (146, 124, 92)),     # Аристократический графит и бронза
        ((68, 34, 78), (244, 236, 248), (36, 16, 44), (214, 184, 226)),    # Сливовый бархат и серебро
        ((246, 240, 224), (178, 142, 78), (112, 84, 38), (218, 188, 124)), # Слоновая кость и шампань
    ]
    bg, main, dark, light = palettes[rng.randrange(len(palettes))]
    shift = rng.randint(-12, 12)
    def tweak(c):
        return tuple(max(0, min(255, v + shift)) for v in c)
    return {
        "bg": tweak(bg),
        "main": tweak(main),
        "dark": tweak(dark),
        "light": tweak(light),
    }

def tiled(fn, *args, **kwargs):
    for dx in (-CANVAS, 0, CANVAS):
        for dy in (-CANVAS, 0, CANVAS):
            fn(dx, dy, *args, **kwargs)

def draw_tulle_background(img, pal, with_mesh=True):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, CANVAS, CANVAS], fill=pal["bg"])
    if not with_mesh:
        stripe = blend(pal["bg"], pal["light"], 0.18)
        for y in range(0, CANVAS, 8):
            d.line([(0, y), (CANVAS, y)], fill=stripe, width=2)
        return
    step = 16
    c_line = blend(pal["bg"], pal["main"], 0.24)
    c_dot = blend(pal["bg"], pal["dark"], 0.34)
    for off in range(-CANVAS, CANVAS * 2, step):
        d.line([(off, 0), (off + CANVAS, CANVAS)], fill=c_line, width=2)
        d.line([(off, CANVAS), (off + CANVAS, 0)], fill=c_line, width=2)
    half = step // 2
    for y in range(0, CANVAS + step, half):
        sx = half if (y // half) % 2 == 1 else 0
        for x in range(sx, CANVAS + step, step):
            d.point((x, y), fill=c_dot)

def bezier(p0, p1, p2, p3, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        y = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append((x, y))
    return pts

def draw_lace_ribbon(d, pts, pal, width=5, pearls=True):
    def _r(dx, dy):
        s = [(p[0] + dx, p[1] + dy) for p in pts]
        d.line(s, fill=pal["dark"], width=width + 4, joint="curve")
        d.line(s, fill=pal["main"], width=width, joint="curve")
        if pearls:
            for i in range(2, len(s) - 2, 3):
                ang = math.atan2(s[i+1][1] - s[i][1], s[i+1][0] - s[i][0]) + math.pi / 2
                px = s[i][0] + math.cos(ang) * (width * 0.95)
                py = s[i][1] + math.sin(ang) * (width * 0.95)
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=pal["dark"])
    tiled(_r)
