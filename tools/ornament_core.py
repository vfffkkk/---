import numpy as np
from PIL import Image, ImageDraw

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
    return np.array([r * 255.0, g * 255.0, b * 255.0], dtype=np.float32)

def make_aristocratic_palette(rng):
    presets = [
        ((0.11, 0.08, 0.96), (0.61, 0.80, 0.62), (0.62, 0.90, 0.28), (0.58, 0.50, 0.85)),
        ((0.98, 0.82, 0.56), (0.12, 0.42, 0.95), (0.98, 0.92, 0.24), (0.11, 0.72, 1.00)),
        ((0.60, 0.78, 0.36), (0.11, 0.22, 0.94), (0.61, 0.92, 0.16), (0.12, 0.58, 0.96)),
        ((0.36, 0.62, 0.32), (0.14, 0.30, 0.92), (0.38, 0.85, 0.14), (0.11, 0.65, 0.95)),
        ((0.95, 0.26, 0.76), (0.96, 0.04, 0.98), (0.95, 0.55, 0.42), (0.93, 0.18, 0.94)),
        ((0.10, 0.14, 0.92), (0.09, 0.48, 0.68), (0.08, 0.65, 0.36), (0.11, 0.35, 0.86)),
        ((0.77, 0.48, 0.34), (0.80, 0.08, 0.94), (0.76, 0.72, 0.16), (0.12, 0.35, 0.92)),
        ((0.12, 0.06, 0.95), (0.62, 0.18, 0.24), (0.62, 0.25, 0.12), (0.11, 0.35, 0.72)),
    ]
    base = presets[rng.randrange(len(presets))]
    dh = rng.uniform(-0.025, 0.025)
    bg = hsv_to_rgb(base[0][0] + dh, np.clip(base[0][1] + rng.uniform(-0.06, 0.06), 0.04, 0.95), np.clip(base[0][2] + rng.uniform(-0.05, 0.05), 0.18, 0.98))
    thread = hsv_to_rgb(base[1][0] + dh, np.clip(base[1][1] + rng.uniform(-0.06, 0.06), 0.03, 0.95), np.clip(base[1][2] + rng.uniform(-0.04, 0.04), 0.20, 0.99))
    shadow = hsv_to_rgb(base[2][0] + dh, base[2][1], base[2][2])
    accent = hsv_to_rgb(base[3][0] + dh, base[3][1], base[3][2])
    return bg, thread, shadow, accent

def build_ornament_field(res, family, rng, mode="tile"):
    lin = np.linspace(0, 2 * np.pi, res, endpoint=False, dtype=np.float32)
    x, y = np.meshgrid(lin, lin)

    k1 = rng.choice([2, 3, 4])
    k2 = rng.choice([3, 4, 6])
    w1 = rng.uniform(0.32, 0.58)
    w2 = rng.uniform(0.18, 0.36)

    dx = w1 * np.sin(k1 * y) * np.cos(k1 * x) + w2 * np.sin(2 * k1 * x - k1 * y)
    dy = -w1 * np.cos(k1 * y) * np.sin(k1 * x) + w2 * np.cos(k1 * x + 2 * k1 * y)

    if mode == "frieze":
        u = x + dx * 0.85
        v = y * 2.0 + dy * 0.75
        wave = np.cos(k1 * u + np.sin(k2 * u) * 0.7) * np.sin(v)
        scrolls = np.cos(k2 * u + wave * 2.2) * np.cos(2 * v)
        filigree = np.abs(np.sin(3 * k1 * u + scrolls * 2.5))
        field = 0.55 * scrolls + 0.30 * wave - 0.25 * filigree
        border_mask = np.exp(-((y - 0.55) ** 2) * 18.0) + np.exp(-((y - (2 * np.pi - 0.55)) ** 2) * 18.0)
        field = np.maximum(field, border_mask * 0.95)
        return np.clip(field * 0.5 + 0.5, 0.0, 1.0)

    if mode == "plinth":
        u = x * 2.0 + dx * 0.65
        v = y + dy * 0.65
        center_damask = np.cos(k1 * u) * np.cos(k2 * v) + 0.45 * np.cos(2 * k1 * u + np.sin(2 * k2 * v) * 1.8)
        scallop = np.cos(8 * x) * 0.22
        top_lace = np.exp(-((y - 0.75 - scallop) ** 2) * 9.0) * (0.65 + 0.35 * np.cos(16 * x))
        bot_lace = np.exp(-((y - (2 * np.pi - 0.75) + scallop) ** 2) * 9.0) * (0.65 + 0.35 * np.cos(16 * x))
        field = center_damask * 0.55 + np.maximum(top_lace, bot_lace) * 0.90
        return np.clip(field * 0.5 + 0.5, 0.0, 1.0)

    u = x + dx
    v = y + dy

    if family == "chantilly_lace":
        mesh = (np.abs(np.sin(14 * (x + y))) * np.abs(np.sin(14 * (x - y)))) ** 0.35
        medallion = np.cos(k1 * u) * np.cos(k1 * v)
        ribs = np.cos(12 * medallion + np.sin(k2 * u) * 2.0)
        petals = np.cos(k2 * u + np.sin(k2 * v) * 1.6) * np.cos(k2 * v - np.sin(k2 * u) * 1.6)
        lace_body = np.where(petals > 0.05, 0.68 + 0.28 * ribs, mesh * 0.48)
        cord = np.exp(-((petals - 0.05) ** 2) * 180.0) * 0.98
        field = np.maximum(lace_body, cord)
    elif family == "ogee_damask":
        ogee = np.cos(k1 * x + 0.85 * np.sin(k1 * y)) + np.cos(k1 * y + 0.85 * np.sin(k1 * x))
        inner = np.cos(k2 * u) * np.cos(k2 * v) + 0.5 * np.sin(2 * k2 * (u + v))
        field = 0.55 * np.tanh(ogee * 1.4) + 0.45 * inner
        field = field * 0.5 + 0.5
    elif family == "baroque_acanthus":
        swirl = np.sin(k1 * u + np.cos(k1 * v) * 2.1) * np.cos(k1 * v - np.sin(k1 * u) * 2.1)
        feather = np.cos(18 * (u - v) + swirl * 5.0)
        field = 0.62 * swirl + 0.28 * feather * np.abs(swirl)
        field = field * 0.5 + 0.5
    elif family == "venetian_guipure":
        net = np.abs(np.sin(10 * x) * np.sin(10 * y)) ** 0.4
        scroll = np.cos(k1 * u + np.sin(k2 * v) * 1.5) + np.cos(k1 * v - np.sin(k2 * u) * 1.5)
        ridges = np.cos(8 * scroll)
        field = np.where(scroll > 0.15, 0.72 + 0.25 * ridges, net * 0.42)
    else:
        sym_x = np.cos(k1 * x) + 0.5 * np.cos(2 * k1 * x)
        sym_y = np.cos(k1 * y) + 0.5 * np.cos(2 * k1 * y)
        cartouche = sym_x * sym_y + 0.45 * np.cos(k2 * u) * np.cos(k2 * v)
        detail = np.sin(10 * cartouche)
        field = 0.65 * np.tanh(cartouche) + 0.25 * detail
        field = field * 0.5 + 0.5

    return np.clip(field, 0.0, 1.0)

def shade_textile(field, bg, thread, shadow, accent):
    res = field.shape[0]
    gx = np.roll(field, -1, axis=1) - np.roll(field, 1, axis=1)
    gy = np.roll(field, -1, axis=0) - np.roll(field, 1, axis=0)
    relief = np.clip((gx + gy) * 2.4, -0.35, 0.35)

    idx = np.arange(res)
    xx, yy = np.meshgrid(idx, idx)
    weave = (((xx % 2) * 2 - 1) * 0.035 + ((yy % 2) * 2 - 1) * 0.035).astype(np.float32)

    t = np.clip(field[..., None], 0.0, 1.0)
    col = bg * (1.0 - t) + thread * t

    edge = np.clip(np.hypot(gx, gy) * 3.5, 0.0, 1.0)[..., None]
    col = col * (1.0 - edge * 0.45) + shadow * (edge * 0.45)

    crest = np.clip((field - 0.78) * 4.5, 0.0, 1.0)[..., None]
    col = col * (1.0 - crest * 0.55) + accent * (crest * 0.55)

    col = np.clip(col + (relief + weave)[..., None] * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(col, mode="RGB")
