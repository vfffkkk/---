import os, glob, json, random
import numpy as np
from PIL import Image
import sys
sys.path.append("tools")
from generator import PALETTES, stylize_minecraft, TEX_DIR, CACHE_DIR, SIZE

def clean_whole_crop(im, crop_box, out_size=128):
    sub = im.crop(crop_box).resize((out_size, out_size), Image.Resampling.LANCZOS).convert("L")
    arr = np.asarray(sub, dtype=np.float32)
    pad = 14
    lin = np.ones(out_size, dtype=np.float32)
    ramp = np.linspace(0.0, 1.0, pad, dtype=np.float32)
    lin[:pad] = ramp
    lin[-pad:] = ramp[::-1]
    mask = np.outer(lin, lin)
    edge_ref = 0.5 * (np.flip(arr, axis=0) + np.flip(arr, axis=1))
    blended = arr * mask + edge_ref * (1.0 - mask)
    lo, hi = np.percentile(blended, 4), np.percentile(blended, 96)
    return np.clip((blended - lo) / max(1.0, hi - lo), 0.0, 1.0)

def make_companion_pattern(base_norm, mode):
    """Создаёт узор-компаньон с другим ритмом, идеально подходящий к основному блоку."""
    idx = np.arange(SIZE, dtype=np.float32)
    xx, yy = np.meshgrid(idx, idx)

    if mode == 0:
        # Вертикальная шёлковая полоса с деликатным кружевным тиснением внутри
        stripe = 0.5 + 0.5 * np.cos(xx * (2 * np.pi / 16.0))
        return np.clip(stripe * 0.55 + base_norm * 0.35, 0.0, 1.0)
    elif mode == 1:
        # Диагональная ромбовидная сетка-канва с мелким орнаментом
        diag = np.abs(np.sin((xx + yy) * (np.pi / 16.0))) * np.abs(np.sin((xx - yy) * (np.pi / 16.0)))
        return np.clip(diag * 0.60 + base_norm * 0.30, 0.0, 1.0)
    else:
        # Мелкий раппорт (в 2 раза мельче основного узора) со спокойным контрастом
        small = np.tile(base_norm[::2, ::2], (2, 2))
        return np.clip(0.18 + small * 0.58, 0.0, 1.0)

kept = json.load(open("tools/selected_styles.json"))
files = sorted(glob.glob(f"{CACHE_DIR}/*.png"))
sources = [Image.open(f) for f in files]

print(f"Обновление {len(kept)} пар по принципу «Акцент + Компаньон»...")
for idx in kept:
    rng = random.Random(2030000 + idx)
    # Достаём ту же самую палитру, что и у tile
    _ = rng.randint(10, 20)
    _ = rng.randint(0, 10)
    _ = rng.randint(0, 10)
    _ = rng.choice([0, 90, 180, 270])
    pal = list(PALETTES[(idx + rng.randint(0, 3)) % len(PALETTES)])
    if rng.random() < 0.45:
        pal = pal[::-1]

    # Для второго блока берём другой образец из коллекции и превращаем его в компаньон
    comp_src = sources[(idx * 7 + 13) % len(sources)]
    w, h = comp_src.size
    csz = int(w * 0.65)
    norm_comp = clean_whole_crop(comp_src, ((w - csz)//2, (h - csz)//2, (w + csz)//2, (h + csz)//2), SIZE)
    final_norm = make_companion_pattern(norm_comp, idx % 3)

    img_companion = stylize_minecraft(final_norm, pal, calm=True)
    img_companion.save(os.path.join(TEX_DIR, f"style_{idx:03d}_frieze.png"))

print("Готово! Теперь каждый второй блок в паре имеет свой узор-компаньон в той же цветовой гамме.")
