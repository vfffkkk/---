import os, glob, json, random
import numpy as np
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageDraw

MOD_ID = "ornateblocks"
TEX_DIR = f"src/main/resources/assets/{MOD_ID}/textures/block"
CACHE_DIR = "tools/pattern_cache"
STYLES_JSON = "tools/styles_manifest.json"
SIZE = 128

PALETTES = [
    [(244, 239, 224), (168, 192, 226), (56, 94, 162), (24, 44, 92)],     # Шантильи синий и крем
    [(118, 22, 34), (186, 62, 58), (228, 188, 108), (255, 238, 182)],    # Императорский бордо и золото
    [(24, 44, 84), (58, 92, 152), (218, 194, 142), (248, 242, 224)],     # Королевский сапфир и жемчуг
    [(226, 174, 186), (242, 208, 216), (252, 246, 248), (142, 72, 92)],  # Пудровый гипюр
    [(22, 58, 46), (48, 104, 82), (206, 178, 112), (246, 234, 188)],     # Изумрудная парча
    [(238, 230, 214), (176, 162, 144), (88, 80, 76), (36, 32, 34)],      # Аристократический графит
    [(58, 28, 72), (112, 64, 134), (216, 196, 228), (248, 244, 252)],    # Сливовый бархат и серебро
    [(242, 234, 214), (214, 192, 146), (164, 132, 74), (96, 72, 36)],    # Слоновая кость и бронза
]

def true_seamless_crop(im, crop_box, out_size=128):
    """Бесшовное сведение краёв без зеркальных углов (как в блоках Chisel)."""
    sub = im.crop(crop_box).resize((out_size, out_size), Image.Resampling.LANCZOS).convert("L")
    arr = np.asarray(sub, dtype=np.float32)
    # Сдвигаем на половину тайла и плавно смешиваем по центру, чтобы края 100% сошлись
    shifted = np.roll(np.roll(arr, out_size // 2, axis=0), out_size // 2, axis=1)
    lin = np.linspace(0, 1, out_size, dtype=np.float32)
    wx = 1.0 - np.abs(2.0 * lin - 1.0)
    wy = 1.0 - np.abs(2.0 * lin - 1.0)
    mask = np.outer(wy, wx) ** 1.6
    blended = arr * mask + shifted * (1.0 - mask)
    lo, hi = np.percentile(blended, 4), np.percentile(blended, 96)
    norm = np.clip((blended - lo) / max(1.0, hi - lo), 0.0, 1.0)
    return norm

def stylize_minecraft(norm, pal, calm=False):
    """Квантует в чёткие пиксельные оттенки Minecraft 128x128 с контурной обводкой."""
    if calm:
        norm = 0.22 + norm * 0.48
    # 8 ступеней оттенков вместо фото-шума
    levels = np.floor(norm * 7.99) / 7.0
    # Добавляем лёгкую шахматную фактуру ткани (1 пиксель)
    idx = np.arange(SIZE)
    xx, yy = np.meshgrid(idx, idx)
    dither = (((xx + yy) % 2) * 0.04 - 0.02).astype(np.float32)
    t = np.clip(levels + dither, 0.0, 1.0)

    c0, c1, c2, c3 = [np.array(c, dtype=np.float32) for c in pal]
    out = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    m1 = t < 0.34
    m2 = (t >= 0.34) & (t < 0.68)
    m3 = t >= 0.68
    out[m1] = c0 + (c1 - c0) * (t[m1, None] / 0.34)
    out[m2] = c1 + (c2 - c1) * ((t[m2, None] - 0.34) / 0.34)
    out[m3] = c2 + (c3 - c2) * ((t[m3, None] - 0.68) / 0.32)

    # Чёткий пиксельный контур на перепадах рельефа
    gx = np.abs(np.roll(norm, -1, axis=1) - norm)
    gy = np.abs(np.roll(norm, -1, axis=0) - norm)
    edge = (gx + gy) > 0.24
    out[edge] = out[edge] * 0.55

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")

def add_mc_trim(img, pal, mode="frieze"):
    d = ImageDraw.Draw(img)
    c_bg, c_mid, c_hi, c_dk = pal
    if mode == "frieze":
        for y0, y1 in [(0, 10), (SIZE - 10, SIZE - 1)]:
            d.rectangle([0, y0, SIZE - 1, y1], fill=c_mid)
            d.line([(0, y0), (SIZE, y0)], fill=c_dk, width=1)
            d.line([(0, y1), (SIZE, y1)], fill=c_dk, width=1)
            for x in range(0, SIZE, 8):
                d.rectangle([x + 2, y0 + 3, x + 5, y1 - 3], fill=c_hi)
    elif mode == "plinth":
        for y0, y1 in [(0, 14), (SIZE - 14, SIZE - 1)]:
            d.rectangle([0, y0, SIZE - 1, y1], fill=c_dk)
            d.rectangle([0, y0 + 2, SIZE - 1, y1 - 2], fill=c_hi)
            for x in range(0, SIZE, 6):
                d.point((x + 2, (y0 + y1) // 2), fill=c_dk)

def apply_side_glass(img, pal):
    rgba = img.convert("RGBA")
    mask = Image.new("L", (SIZE, SIZE), 255)
    md = ImageDraw.Draw(mask)
    md.rectangle([6, 18, 28, SIZE - 18], fill=110)
    md.rectangle([SIZE - 28, 18, SIZE - 6, SIZE - 18], fill=110)
    rgba.putalpha(mask)
    d = ImageDraw.Draw(rgba)
    for x1, x2 in [(6, 28), (SIZE - 28, SIZE - 6)]:
        d.rectangle([x1, 18, x2, SIZE - 18], outline=pal[3] + (255,), width=2)
        d.line([((x1 + x2)//2, 18), ((x1 + x2)//2, SIZE - 18)], fill=pal[2] + (240,), width=1)
        for ry in range(32, SIZE - 18, 16):
            d.line([(x1, ry), (x2, ry)], fill=pal[2] + (240,), width=1)
    return rgba

def main():
    os.makedirs(TEX_DIR, exist_ok=True)
    files = sorted(glob.glob(f"{CACHE_DIR}/*.png"))
    if not files:
        raise SystemExit("Сначала запусти python3 -u tools/fetch_patterns.py")

    sources = [Image.open(f) for f in files]
    manifest = []
    print(f"Генерация 730 троек в стиле Minecraft 128x128 из {len(sources)} музейных образцов...")

    for idx in range(1, 731):
        rng = random.Random(2030000 + idx)
        src = sources[(idx - 1) % len(sources)]
        w, h = src.size
        # Разный масштаб и участок для каждого из 730 стилей
        crop_sz = rng.randint(int(w * 0.45), int(w * 0.85))
        cx = rng.randint(0, w - crop_sz)
        cy = rng.randint(0, h - crop_sz)
        rot = rng.choice([0, 90, 180, 270])

        base_src = src.rotate(rot)
        norm_tile = true_seamless_crop(base_src, (cx, cy, cx + crop_sz, cy + crop_sz), SIZE)
        # Для фриза и плинтуса берём соседний фрагмент того же полотна, чтобы узор перекликался, но не дублировался 1-в-1
        cx2 = (cx + crop_sz // 3) % max(1, w - crop_sz)
        norm_trim = true_seamless_crop(base_src, (cx2, cy, cx2 + crop_sz, cy + crop_sz), SIZE)

        pal = list(PALETTES[(idx + rng.randint(0, 3)) % len(PALETTES)])
        if rng.random() < 0.45:
            pal = pal[::-1]  # Инверсия светлого/тёмного для ещё большего разнообразия

        calm_tile = (idx % 5 == 0)
        variant = idx % 3

        img_tile = stylize_minecraft(norm_tile, pal, calm=calm_tile)
        img_frieze = stylize_minecraft(norm_trim, pal, calm=False)
        add_mc_trim(img_frieze, pal, "frieze")

        img_plinth = stylize_minecraft(norm_trim, pal, calm=True)
        add_mc_trim(img_plinth, pal, "plinth")

        if variant == 1:
            img_plinth = apply_side_glass(img_plinth, pal)
        elif variant == 2:
            em = Image.new("RGB", (SIZE, SIZE), (0, 0, 0))
            de = ImageDraw.Draw(em)
            for sx in (10, SIZE - 10):
                de.line([(sx, 16), (sx, SIZE - 16)], fill=pal[2], width=2)
                for gy in (28, SIZE // 2, SIZE - 28):
                    de.rectangle([sx - 3, gy - 3, sx + 3, gy + 3], fill=pal[3])
            em.save(os.path.join(TEX_DIR, f"style_{idx:03d}_plinth_e.png"))

        name = f"style_{idx:03d}"
        img_tile.save(os.path.join(TEX_DIR, f"{name}_tile.png"))
        img_frieze.save(os.path.join(TEX_DIR, f"{name}_frieze.png"))
        img_plinth.save(os.path.join(TEX_DIR, f"{name}_plinth.png"))
        manifest.append({"id": idx, "name": name, "variant": variant})

        if idx % 100 == 0 or idx == 730:
            print(f"Готово: {idx}/730")

    with open(STYLES_JSON, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    sheet = Image.new("RGBA", (128 * 3 + 32, 132 * 20 + 16), (26, 26, 30, 255))
    for row in range(20):
        s_name = f"style_{row * 35 + 1:03d}"
        for col, kind in enumerate(["tile", "frieze", "plinth"]):
            im = Image.open(f"{TEX_DIR}/{s_name}_{kind}.png").convert("RGBA")
            sheet.paste(im, (col * 136 + 8, row * 132 + 8), im)
    sheet.save("preview_mc.png")
    print("Готово! Открой preview_mc.png в корне проекта.")

if __name__ == "__main__":
    main()

def add_mc_trim(img, pal, mode="frieze"):
    d = ImageDraw.Draw(img)
    c_bg, c_mid, c_hi, c_dk = pal
    if mode == "frieze":
        for y0, y1 in [(0, 10), (SIZE - 10, SIZE - 1)]:
            d.rectangle([0, y0, SIZE - 1, y1], fill=c_mid)
            d.line([(0, y0), (SIZE, y0)], fill=c_dk, width=1)
            d.line([(0, y1), (SIZE, y1)], fill=c_dk, width=1)
            for x in range(0, SIZE, 8):
                d.rectangle([x + 2, y0 + 3, x + 5, y1 - 3], fill=c_hi)
    elif mode == "plinth":
        for y0, y1 in [(0, 14), (SIZE - 14, SIZE - 1)]:
            d.rectangle([0, y0, SIZE - 1, y1], fill=c_dk)
            d.rectangle([0, y0 + 2, SIZE - 1, y1 - 2], fill=c_hi)
            for x in range(0, SIZE, 6):
                d.point((x + 2, (y0 + y1) // 2), fill=c_dk)

def apply_side_glass(img, pal):
    rgba = img.convert("RGBA")
    mask = Image.new("L", (SIZE, SIZE), 255)
    md = ImageDraw.Draw(mask)
    md.rectangle([6, 18, 28, SIZE - 18], fill=110)
    md.rectangle([SIZE - 28, 18, SIZE - 6, SIZE - 18], fill=110)
    rgba.putalpha(mask)
    d = ImageDraw.Draw(rgba)
    for x1, x2 in [(6, 28), (SIZE - 28, SIZE - 6)]:
        d.rectangle([x1, 18, x2, SIZE - 18], outline=pal[3] + (255,), width=2)
        d.line([((x1 + x2)//2, 18), ((x1 + x2)//2, SIZE - 18)], fill=pal[2] + (240,), width=1)
        for ry in range(32, SIZE - 18, 16):
            d.line([(x1, ry), (x2, ry)], fill=pal[2] + (240,), width=1)
    return rgba

def main():
    os.makedirs(TEX_DIR, exist_ok=True)
    files = sorted(glob.glob(f"{CACHE_DIR}/*.png"))
    if not files:
        raise SystemExit("Сначала запусти python3 -u tools/fetch_patterns.py")

    sources = [Image.open(f) for f in files]
    manifest = []
    print(f"Генерация 730 троек в стиле Minecraft 128x128 из {len(sources)} образцов...")

    for idx in range(1, 731):
        rng = random.Random(2030000 + idx)
        src = sources[(idx - 1) % len(sources)]
        w, h = src.size
        crop_sz = rng.randint(int(w * 0.45), int(w * 0.85))
        cx = rng.randint(0, w - crop_sz)
        cy = rng.randint(0, h - crop_sz)
        base_src = src.rotate(rng.choice([0, 90, 180, 270]))

        norm_tile = true_seamless_crop(base_src, (cx, cy, cx + crop_sz, cy + crop_sz), SIZE)
        cx2 = (cx + crop_sz // 3) % max(1, w - crop_sz)
        norm_trim = true_seamless_crop(base_src, (cx2, cy, cx2 + crop_sz, cy + crop_sz), SIZE)

        pal = list(PALETTES[(idx + rng.randint(0, 3)) % len(PALETTES)])
        if rng.random() < 0.45:
            pal = pal[::-1]

        variant = idx % 3
        img_tile = stylize_minecraft(norm_tile, pal, calm=(idx % 5 == 0))
        img_frieze = stylize_minecraft(norm_trim, pal, calm=False)
        add_mc_trim(img_frieze, pal, "frieze")
        img_plinth = stylize_minecraft(norm_trim, pal, calm=True)
        add_mc_trim(img_plinth, pal, "plinth")

        if variant == 1:
            img_plinth = apply_side_glass(img_plinth, pal)
        elif variant == 2:
            em = Image.new("RGB", (SIZE, SIZE), (0, 0, 0))
            de = ImageDraw.Draw(em)
            for sx in (10, SIZE - 10):
                de.line([(sx, 16), (sx, SIZE - 16)], fill=pal[2], width=2)
                for gy in (28, SIZE // 2, SIZE - 28):
                    de.rectangle([sx - 3, gy - 3, sx + 3, gy + 3], fill=pal[3])
            em.save(os.path.join(TEX_DIR, f"style_{idx:03d}_plinth_e.png"))

        name = f"style_{idx:03d}"
        img_tile.save(os.path.join(TEX_DIR, f"{name}_tile.png"))
        img_frieze.save(os.path.join(TEX_DIR, f"{name}_frieze.png"))
        img_plinth.save(os.path.join(TEX_DIR, f"{name}_plinth.png"))
        manifest.append({"id": idx, "name": name, "variant": variant})
        if idx % 100 == 0 or idx == 730:
            print(f"Готово: {idx}/730")

    with open(STYLES_JSON, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    sheet = Image.new("RGBA", (128 * 3 + 32, 132 * 20 + 16), (26, 26, 30, 255))
    for row in range(20):
        s_name = f"style_{row * 35 + 1:03d}"
        for col, kind in enumerate(["tile", "frieze", "plinth"]):
            im = Image.open(f"{TEX_DIR}/{s_name}_{kind}.png").convert("RGBA")
            sheet.paste(im, (col * 136 + 8, row * 132 + 8), im)
    sheet.save("preview_mc.png")
    print("Готово! Открой preview_mc.png в корне проекта.")

if __name__ == "__main__":
    main()
