import os, glob, json, random
import numpy as np
from PIL import Image
import sys
sys.path.append("tools")
from generator import PALETTES, stylize_minecraft, TEX_DIR, CACHE_DIR, SIZE

CTM_DIR = "src/main/resources/assets/ornateblocks/optifine/ctm"
os.makedirs(CTM_DIR, exist_ok=True)

def make_seamless_canvas(im, crop_box, out_size):
    """Создаёт бесшовное цельное полотно без деления на 4 части и без потери яркости."""
    sub = im.crop(crop_box).resize((out_size, out_size), Image.Resampling.LANCZOS).convert("L")
    arr = np.asarray(sub, dtype=np.float32)

    # Плавный периодический сдвиг для бесшовного перехода между краями
    shifted = np.roll(np.roll(arr, out_size // 2, axis=0), out_size // 2, axis=1)
    lin = np.linspace(-1.0, 1.0, out_size, dtype=np.float32)
    w = np.cos(lin * (np.pi / 2.0)) ** 1.4
    mask = np.outer(w, w)
    blended = arr * mask + shifted * (1.0 - mask)

    lo, hi = np.percentile(blended, 4), np.percentile(blended, 96)
    if hi - lo < 5.0:
        return np.full((out_size, out_size), 0.5, dtype=np.float32)
    return np.clip((blended - lo) / (hi - lo), 0.0, 1.0)

def save_block_and_ctm(src, crop_box, pal, block_name, calm=False, stripe=False):
    # Цельное полотно 256x256 (на 4 соседних блока в стене!)
    big_norm = make_seamless_canvas(src, crop_box, SIZE * 2)
    if stripe:
        xx, _ = np.meshgrid(np.arange(SIZE * 2, dtype=np.float32), np.arange(SIZE * 2, dtype=np.float32))
        big_norm = np.clip((0.5 + 0.5 * np.cos(xx * (2 * np.pi / 16.0))) * 0.5 + big_norm * 0.4, 0.0, 1.0)

    # 1. Базовая текстура (128x128) — цельный верхний-левый фрагмент (никаких 4 квадратиков внутри!)
    base_norm = big_norm[:SIZE, :SIZE]
    stylize_minecraft(base_norm, pal, calm=calm).save(os.path.join(TEX_DIR, f"{block_name}.png"))

    # 2. Нарезка 256x256 на 4 соседних блока (0, 1, 2, 3) для Continuity, чтобы стена складывалась в единый рисунок
    b_dir = os.path.join(CTM_DIR, block_name)
    os.makedirs(b_dir, exist_ok=True)
    idx_tile = 0
    for r in range(2):
        for c in range(2):
            tile_norm = big_norm[r*SIZE:(r+1)*SIZE, c*SIZE:(c+1)*SIZE]
            stylize_minecraft(tile_norm, pal, calm=calm).save(os.path.join(b_dir, f"{idx_tile}.png"))
            idx_tile += 1

    with open(os.path.join(b_dir, f"{block_name}.properties"), "w", encoding="utf-8") as f:
        f.write(f"matchBlocks=ornateblocks:{block_name}\nmethod=repeat\nwidth=2\nheight=2\ntiles=0-3\n")

kept = json.load(open("tools/selected_styles.json"))
files = sorted(glob.glob(f"{CACHE_DIR}/*.png"))
sources = [Image.open(f) for f in files]

print(f"Генерация цельных узоров и 2x2 соединения стен для {len(kept)} пар...")
for pos, idx in enumerate(kept):
    rng = random.Random(2030000 + idx)
    src = sources[(idx - 1) % len(sources)]
    w, h = src.size
    crop_sz = rng.randint(int(w * 0.50), int(w * 0.85))
    cx = rng.randint(0, w - crop_sz)
    cy = rng.randint(0, h - crop_sz)
    base_src = src.rotate(rng.choice([0, 90, 180, 270]))

    pal = list(PALETTES[(idx + rng.randint(0, 3)) % len(PALETTES)])
    if rng.random() < 0.45:
        pal = pal[::-1]

    save_block_and_ctm(base_src, (cx, cy, cx + crop_sz, cy + crop_sz), pal, f"style_{idx:03d}_tile", calm=False, stripe=False)

    comp_src = sources[(idx * 11 + 7) % len(sources)]
    cw, ch = comp_src.size
    csz2 = int(cw * rng.uniform(0.50, 0.85))
    cx2 = rng.randint(0, cw - csz2)
    cy2 = rng.randint(0, ch - csz2)
    comp_rot = comp_src.rotate(rng.choice([0, 90, 180, 270]))

    use_stripes = (pos in (5, 38, 74, 112, 150))
    save_block_and_ctm(comp_rot, (cx2, cy2, cx2 + csz2, cy2 + csz2), pal, f"style_{idx:03d}_frieze", calm=(use_stripes or pos % 3 == 0), stripe=use_stripes)

    if pos % 30 == 0 or pos == len(kept) - 1:
        print(f"Готово: {pos + 1}/{len(kept)} пар")
