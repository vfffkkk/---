import os, glob, json, random
import numpy as np
from PIL import Image, ImageFilter
import sys
sys.path.append("tools")
from generator import PALETTES, stylize_minecraft, TEX_DIR, CACHE_DIR, SIZE

CTM_DIR = "src/main/resources/assets/ornateblocks/optifine/ctm"
os.makedirs(CTM_DIR, exist_ok=True)

def seamless_field(im, crop_box, target_size):
    sub = im.crop(crop_box).resize((target_size, target_size), Image.Resampling.LANCZOS).convert("L")
    arr = np.asarray(sub, dtype=np.float32)
    blur = np.asarray(sub.filter(ImageFilter.GaussianBlur(radius=max(8, target_size // 6))), dtype=np.float32)
    flat = arr - blur + 128.0

    shifted = np.roll(np.roll(flat, target_size // 2, axis=0), target_size // 2, axis=1)
    lin = np.linspace(-1.0, 1.0, target_size, dtype=np.float32)
    w = np.cos(lin * (np.pi / 2.0)) ** 1.3
    mask = np.outer(w, w)
    blended = flat * mask + shifted * (1.0 - mask)

    lo, hi = np.percentile(blended, 3), np.percentile(blended, 97)
    return np.clip((blended - lo) / max(1.0, hi - lo), 0.0, 1.0)

def render_block_set(src, crop_box, pal, block_name, calm=False, stripe=False):
    # 1. Большое 2x2 панно (256x256) для Continuity — чтобы стена из блоков складывалась в единый большой узор
    big_norm = seamless_field(src, crop_box, SIZE * 2)
    if stripe:
        idx = np.arange(SIZE * 2, dtype=np.float32)
        xx, _ = np.meshgrid(idx, idx)
        big_norm = np.clip((0.5 + 0.5 * np.cos(xx * (2 * np.pi / 16.0))) * 0.52 + big_norm * 0.38, 0.0, 1.0)

    # 2. Базовая текстура блока (128x128) — сбалансированный 2x2 мини-раппорт, чтобы без CTM стена тоже выглядела гармонично
    mini = big_norm[::2, ::2]  # 128x128 из целого 256x256 (в 2 раза больше деталей, без обрезанных кусков!)
    base_img = stylize_minecraft(mini, pal, calm=calm)
    base_img.save(os.path.join(TEX_DIR, f"{block_name}.png"))

    # 3. Нарезаем 256x256 на 4 бесшовные плитки (0, 1, 2, 3) для метода repeat 2x2 в Continuity
    block_ctm = os.path.join(CTM_DIR, block_name)
    os.makedirs(block_ctm, exist_ok=True)
    tile_idx = 0
    for row in range(2):
        for col in range(2):
            sub_norm = big_norm[row*SIZE:(row+1)*SIZE, col*SIZE:(col+1)*SIZE]
            sub_img = stylize_minecraft(sub_norm, pal, calm=calm)
            sub_img.save(os.path.join(block_ctm, f"{tile_idx}.png"))
            tile_idx += 1

    with open(os.path.join(block_ctm, f"{block_name}.properties"), "w", encoding="utf-8") as f:
        f.write(f"matchBlocks=ornateblocks:{block_name}\nmethod=repeat\nwidth=2\nheight=2\ntiles=0-3\n")

kept = json.load(open("tools/selected_styles.json"))
files = sorted(glob.glob(f"{CACHE_DIR}/*.png"))
sources = [Image.open(f) for f in files]

print(f"Создание гармоничного раппорта и 2x2 CTM-панно для {len(kept)} пар...")
for pos, idx in enumerate(kept):
    rng = random.Random(2030000 + idx)
    src = sources[(idx - 1) % len(sources)]
    w, h = src.size
    crop_sz = rng.randint(int(w * 0.55), int(w * 0.90))
    cx = rng.randint(0, w - crop_sz)
    cy = rng.randint(0, h - crop_sz)
    base_src = src.rotate(rng.choice([0, 90, 180, 270]))

    pal = list(PALETTES[(idx + rng.randint(0, 3)) % len(PALETTES)])
    if rng.random() < 0.45:
        pal = pal[::-1]

    render_block_set(base_src, (cx, cy, cx + crop_sz, cy + crop_sz), pal, f"style_{idx:03d}_tile", calm=False, stripe=False)

    comp_src = sources[(idx * 11 + 7) % len(sources)]
    cw, ch = comp_src.size
    csz2 = int(cw * rng.uniform(0.55, 0.88))
    cx2 = rng.randint(0, cw - csz2)
    cy2 = rng.randint(0, ch - csz2)
    comp_rot = comp_src.rotate(rng.choice([0, 90, 180, 270]))

    use_stripes = (pos in (5, 38, 74, 112, 150))
    render_block_set(comp_rot, (cx2, cy2, cx2 + csz2, cy2 + csz2), pal, f"style_{idx:03d}_frieze", calm=(use_stripes or pos % 3 == 0), stripe=use_stripes)

    if pos % 30 == 0 or pos == len(kept) - 1:
        print(f"Готово: {pos + 1}/{len(kept)} пар")
