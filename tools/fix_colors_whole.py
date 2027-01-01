import os, glob, json, random
import numpy as np
from PIL import Image
import sys
sys.path.append("tools")
from generator import PALETTES, stylize_minecraft, TEX_DIR, CACHE_DIR, SIZE

def whole_clean_crop(im, crop_box, out_size=128):
    # Цельный фрагмент 1x1 на весь блок (не делится на 4 части!)
    sub = im.crop(crop_box).resize((out_size, out_size), Image.Resampling.LANCZOS).convert("L")
    arr = np.asarray(sub, dtype=np.float32)
    lo, hi = np.percentile(arr, 5), np.percentile(arr, 95)
    if hi - lo < 5.0:
        return np.full((out_size, out_size), 0.5, dtype=np.float32)
    return np.clip((arr - lo) / (hi - lo), 0.0, 1.0)

kept = json.load(open("tools/selected_styles.json"))
files = sorted(glob.glob(f"{CACHE_DIR}/*.png"))
sources = [Image.open(f) for f in files]

print(f"Восстановление цельных цветных текстур для {len(kept)} пар...")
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

    norm_tile = whole_clean_crop(base_src, (cx, cy, cx + crop_sz, cy + crop_sz), SIZE)
    stylize_minecraft(norm_tile, pal, calm=False).save(os.path.join(TEX_DIR, f"style_{idx:03d}_tile.png"))

    comp_src = sources[(idx * 11 + 7) % len(sources)]
    cw, ch = comp_src.size
    csz2 = int(cw * rng.uniform(0.50, 0.85))
    cx2 = rng.randint(0, cw - csz2)
    cy2 = rng.randint(0, ch - csz2)
    norm_comp = whole_clean_crop(comp_src.rotate(rng.choice([0, 90, 180, 270])), (cx2, cy2, cx2 + csz2, cy2 + csz2), SIZE)

    if pos in (5, 38, 74, 112, 150):
        xx, _ = np.meshgrid(np.arange(SIZE, dtype=np.float32), np.arange(SIZE, dtype=np.float32))
        norm_comp = np.clip((0.5 + 0.5 * np.cos(xx * (2 * np.pi / 16.0))) * 0.5 + norm_comp * 0.4, 0.0, 1.0)
        stylize_minecraft(norm_comp, pal, calm=True).save(os.path.join(TEX_DIR, f"style_{idx:03d}_frieze.png"))
    else:
        stylize_minecraft(norm_comp, pal, calm=(pos % 3 == 0)).save(os.path.join(TEX_DIR, f"style_{idx:03d}_frieze.png"))

print("Проверка цвета:", Image.open(f"{TEX_DIR}/style_{kept[0]:03d}_tile.png").getextrema())
