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

def blend(c1, c2, alpha):
    return tuple(int(c1[i] * (1 - alpha) + c2[i] * alpha) for i in range(3))

def generate_palette(rng, theme):
    mode = rng.choice([
        "chantilly_blue", "ivory_noir", "rose_guipure", "imperial_gold",
        "emerald_moss", "royal_sapphire", "vintage_cream", "plum_silver"
    ])
    if theme == "forest":
        mode = rng.choice(["emerald_moss", "forest_gold", "pine_cream"])

    if mode == "chantilly_blue":
        bg = (248, 245, 232)
        thread = hsv_to_rgb(rng.uniform(0.58, 0.63), rng.uniform(0.68, 0.85), rng.uniform(0.55, 0.72))
        outline = hsv_to_rgb(0.61, 0.88, 0.34)
        accent = hsv_to_rgb(0.57, 0.55, 0.84)
    elif mode == "ivory_noir":
        bg = (244, 239, 228)
        thread = (48, 52, 64)
        outline = (24, 26, 34)
        accent = (110, 118, 138)
    elif mode == "rose_guipure":
        h = rng.uniform(0.93, 0.98)
        bg = hsv_to_rgb(h, rng.uniform(0.28, 0.44), rng.uniform(0.66, 0.78))
        thread = (252, 246, 248)
        outline = hsv_to_rgb(h, 0.68, 0.38)
        accent = hsv_to_rgb(h, 0.22, 0.92)
    elif mode == "imperial_gold":
        h = rng.uniform(0.98, 1.02)
        bg = hsv_to_rgb(h, rng.uniform(0.76, 0.88), rng.uniform(0.58, 0.74))
        thread = hsv_to_rgb(0.12, rng.uniform(0.32, 0.50), 0.96)
        outline = hsv_to_rgb(h, 0.92, 0.28)
        accent = (255, 236, 175)
    elif mode in ("emerald_moss", "forest_gold", "pine_cream"):
        if mode == "pine_cream":
            bg = (242, 245, 235)
            thread = hsv_to_rgb(rng.uniform(0.32, 0.40), 0.68, 0.44)
            outline = hsv_to_rgb(0.36, 0.82, 0.22)
            accent = hsv_to_rgb(0.28, 0.55, 0.68)
        else:
            h = rng.uniform(0.30, 0.42)
            bg = hsv_to_rgb(h, rng.uniform(0.48, 0.68), rng.uniform(0.26, 0.42))
            thread = hsv_to_rgb(rng.uniform(0.15, 0.24), 0.24, 0.94)
            outline = hsv_to_rgb(h, 0.85, 0.14)
            accent = hsv_to_rgb(0.12, 0.65, 0.92)
    elif mode == "royal_sapphire":
        h = rng.uniform(0.59, 0.65)
        bg = hsv_to_rgb(h, 0.78, 0.42)
        thread = (242, 236, 215)
        outline = hsv_to_rgb(h, 0.92, 0.18)
        accent = hsv_to_rgb(0.12, 0.55, 0.92)
    elif mode == "vintage_cream":
        bg = (238, 228, 210)
        thread = (138, 108, 78)
        outline = (82, 60, 42)
        accent = (182, 152, 118)
    else:
        h = rng.uniform(0.76, 0.85)
        bg = hsv_to_rgb(h, 0.46, 0.36)
        thread = (242, 238, 248)
        outline = hsv_to_rgb(h, 0.75, 0.18)
        accent = hsv_to_rgb(h, 0.25, 0.84)

    return {
        "bg": bg,
        "bg_dark": blend(bg, (0, 0, 0), 0.14),
        "bg_light": blend(bg, (255, 255, 255), 0.12),
        "thread": thread,
        "outline": outline,
        "accent": accent,
    }

def draw_tiled(draw_fn, *args, **kwargs):
    for dx in (-CANVAS, 0, CANVAS):
        for dy in (-CANVAS, 0, CANVAS):
            draw_fn(dx, dy, *args, **kwargs)

def draw_cellular_mesh(img, pal, dense_net=True):
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, CANVAS, CANVAS], fill=pal["bg"])
    step = 16 if dense_net else 24
    net_main = blend(pal["bg"], pal["thread"], 0.45)
    net_fine = blend(pal["bg"], pal["outline"], 0.28)
    for offset in range(-CANVAS, CANVAS * 2, step):
        draw.line([(offset, 0), (offset + CANVAS, CANVAS)], fill=net_fine, width=2)
        draw.line([(offset, CANVAS), (offset + CANVAS, 0)], fill=net_fine, width=2)
    half = step // 2
    for y in range(0, CANVAS + step, half):
        shift = half if (y // half) % 2 == 1 else 0
        for x in range(shift, CANVAS + step, step):
            draw.ellipse([x - 2, y - 2, x + 2, y + 2], fill=net_main)

def draw_corded_curve(draw, points, pal, width=6, picots=True):
    def _render(dx, dy):
        pts = [(px + dx, py + dy) for (px, py) in points]
        draw.line(pts, fill=pal["outline"], width=width + 4, joint="curve")
        draw.line(pts, fill=pal["thread"], width=width, joint="curve")
        if picots and len(pts) > 4:
            for i in range(2, len(pts) - 2, 3):
                x1, y1 = pts[i]
                x2, y2 = pts[i + 1]
                ang = math.atan2(y2 - y1, x2 - x1) + math.pi / 2
                px = x1 + math.cos(ang) * (width * 0.9)
                py = y1 + math.sin(ang) * (width * 0.9)
                draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=pal["outline"])
    draw_tiled(_render)

def build_vine_curve(x_start, y_start, x_end, y_end, amp, freq, phase, steps=44):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        bx = x_start + (x_end - x_start) * t
        by = y_start + (y_end - y_start) * t
        dx = -(y_end - y_start)
        dy = (x_end - x_start)
        length = math.hypot(dx, dy) or 1.0
        nx, ny = dx / length, dy / length
        wave = math.sin(t * math.pi * 2 * freq + phase) * amp
        pts.append((bx + nx * wave, by + ny * wave))
    return pts
