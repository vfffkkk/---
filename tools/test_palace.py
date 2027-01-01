import numpy as np
from PIL import Image, ImageFilter

def render_palace_pattern(seed, mode, bg_rgb, thread_rgb, gold_rgb, dark_rgb):
    rng = np.random.default_rng(seed)
    N = 512
    lin = np.linspace(0, 2 * np.pi, N, endpoint=False, dtype=np.float32)
    x, y = np.meshgrid(lin, lin)

    # Строим симметричную дворцовую матрицу (8-кратная / 4-кратная зеркальная симметрия)
    sx = np.abs(np.sin(x))
    sy = np.abs(np.sin(y))
    u = np.minimum(sx, sy)
    v = np.maximum(sx, sy)

    if mode == "baroque_damask":
        # Витиеватый барочный дамаск с остроконечными пальметтами и завитками
        w1 = np.cos(3 * u + 2.2 * np.sin(4 * v)) + np.cos(3 * v + 2.2 * np.sin(4 * u))
        w2 = np.sin(6 * (u + v) + 1.8 * w1) * np.cos(6 * (u - v))
        w3 = np.cos(14 * u * v + 3.0 * w2)
        val = 0.45 * w1 + 0.35 * w2 + 0.20 * w3
    elif mode == "venetian_lace":
        # Плотное венецианское кружево с тончайшей ажурной решёткой и кордоне
        net = np.abs(np.sin(24 * x) * np.sin(24 * y)) ** 0.25
        scroll = np.cos(4 * x + 1.6 * np.sin(4 * y)) * np.cos(4 * y - 1.6 * np.sin(4 * x))
        filigree = np.cos(16 * scroll + 2.5 * np.sin(8 * (x + y)))
        lace = np.where(scroll > -0.1, 0.55 + 0.45 * filigree, net * 0.35)
        cord = np.exp(-((scroll + 0.1) ** 2) * 140.0) * 1.0
        val = np.maximum(lace, cord) * 2.0 - 1.0
    elif mode == "imperial_brocade":
        # Императорская парча с многослойными медальонами и золотым шитьём
        r = np.hypot(x - np.pi, y - np.pi)
        ang = np.arctan2(y - np.pi, x - np.pi)
        med = np.cos(8 * ang) * np.sin(4 * r) + np.cos(16 * ang + 2.0 * np.sin(6 * r)) * 0.5
        tile = np.cos(2 * x) * np.cos(2 * y) + 0.5 * np.cos(6 * x + np.sin(6 * y) * 1.5)
        val = 0.55 * tile + 0.45 * med
    else:
        # Готический/аристократический филигранный арабеск
        a1 = np.sin(4 * x + np.cos(8 * y) * 1.3) + np.sin(4 * y + np.cos(8 * x) * 1.3)
        a2 = np.cos(12 * (x - y) + a1 * 2.4) * np.sin(12 * (x + y) - a1 * 2.4)
        val = 0.6 * np.tanh(a1) + 0.4 * a2

    # Превращаем непрерывное поле в чёткие графические слои вышивки (без пластикового размытия!)
    norm = np.clip((val + 1.0) * 0.5, 0.0, 1.0)
    layer_base = (norm > 0.42).astype(np.float32)
    layer_mid = (norm > 0.60).astype(np.float32)
    layer_gold = (norm > 0.78).astype(np.float32)
    # Тонкий тёмный контур вокруг каждого элемента вышивки
    contour = ((norm > 0.38) & (norm <= 0.44)).astype(np.float32)

    # Тонкая фактура переплетения нитей ткани
    idx = np.arange(N)
    xx, yy = np.meshgrid(idx, idx)
    weave = (((xx + yy) % 2) * 0.04 - 0.02).astype(np.float32)

    img = np.zeros((N, N, 3), dtype=np.float32)
    img[:] = bg_rgb
    img = img * (1.0 - layer_base[..., None]) + np.array(thread_rgb) * layer_base[..., None]
    img = img * (1.0 - layer_mid[..., None] * 0.65) + np.array(gold_rgb) * (layer_mid[..., None] * 0.65)
    img = img * (1.0 - layer_gold[..., None]) + np.array(gold_rgb) * layer_gold[..., None]
    img = img * (1.0 - contour[..., None] * 0.85) + np.array(dark_rgb) * (contour[..., None] * 0.85)
    img = np.clip(img + weave[..., None] * 255.0, 0, 255).astype(np.uint8)

    return Image.fromarray(img).resize((128, 128), Image.Resampling.LANCZOS)

styles = [
    ("baroque_damask", (246, 241, 228), (44, 78, 146), (118, 156, 218), (18, 34, 72)),
    ("venetian_lace", (232, 182, 194), (254, 248, 250), (242, 214, 224), (138, 66, 86)),
    ("imperial_brocade", (118, 18, 32), (218, 178, 98), (255, 240, 188), (58, 6, 14)),
    ("arabesque", (22, 46, 84), (228, 216, 186), (252, 244, 216), (10, 20, 44)),
]

sheet = Image.new("RGB", (128 * 4 + 40, 128 + 16), (22, 22, 26))
for i, (m, bg, th, gd, dk) in enumerate(styles):
    im = render_palace_pattern(100 + i, m, bg, th, gd, dk)
    sheet.paste(im, (i * 136 + 8, 8))

sheet.save("test_palace.png")
print("Готово! Открой test_palace.png в корне проекта.")
