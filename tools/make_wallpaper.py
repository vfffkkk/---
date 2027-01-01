import os, glob, json, random
import numpy as np
from PIL import Image, ImageOps
import sys
sys.path.append("tools")
from generator import PALETTES, stylize_minecraft, TEX_DIR, CACHE_DIR, SIZE

BS_DIR = "src/main/resources/assets/ornateblocks/blockstates"

def seamless_wallpaper_field(im, crop_box, out_size=128):
    """Создаёт 100% бесшовное полотно обоев, где линии плавно перетекают через все 4 границы блока."""
    sub = im.crop(crop_box).convert("L")
    half = out_size // 2
    q = sub.resize((half, half), Image.Resampling.LANCZOS)

    # Зеркальный раппорт гарантирует, что левый край = правому, а верхний = нижнему без обрыва ветвей
    full = Image.new("L", (out_size, out_size))
    full.paste(q, (0, 0))
    full.paste(ImageOps.mirror(q), (half, 0))
    full.paste(ImageOps.flip(q), (0, half))
    full.paste(ImageOps.flip(ImageOps.mirror(q)), (half, half))

    arr = np.asarray(full, dtype=np.float32)
    lo, hi = np.percentile(arr, 4), np.percentile(arr, 96)
    if hi - lo < 5.0:
        return np.full((out_size, out_size), 0.5, dtype=np.float32)
    return np.clip((arr - lo) / (hi - lo), 0.0, 1.0)

kept = json.load(open("tools/selected_styles.json"))
files = sorted(glob.glob(f"{CACHE_DIR}/*.png"))
sources = [Image.open(f) for f in files]

print(f"Создание бесшовных обоев с непрерывным переходом узора для {len(kept)} пар...")
for pos, idx in enumerate(kept):
    rng = random.Random(2030000 + idx)
    src = sources[(idx - 1) % len(sources)]
    w, h = src.size
    crop_sz = rng.randint(int(w * 0.45), int(w * 0.80))
    cx = rng.randint(0, w - crop_sz)
    cy = rng.randint(0, h - crop_sz)
    base_src = src.rotate(rng.choice([0, 90, 180, 270]))

    pal = list(PALETTES[(idx + rng.randint(0, 3)) % len(PALETTES)])
    if rng.random() < 0.45:
        pal = pal[::-1]

    # 1. Основной блок (tile) — бесшовные обои
    t_name = f"style_{idx:03d}_tile"
    norm_tile = seamless_wallpaper_field(base_src, (cx, cy, cx + crop_sz, cy + crop_sz), SIZE)
    stylize_minecraft(norm_tile, pal, calm=False).save(os.path.join(TEX_DIR, f"{t_name}.png"))

    # 2. Компаньон (frieze) — бесшовные обои-компаньон (полосы только у 5 избранных пар)
    f_name = f"style_{idx:03d}_frieze"
    comp_src = sources[(idx * 11 + 7) % len(sources)]
    cw, ch = comp_src.size
    csz2 = int(cw * rng.uniform(0.45, 0.80))
    cx2 = rng.randint(0, cw - csz2)
    cy2 = rng.randint(0, ch - csz2)
    norm_comp = seamless_wallpaper_field(comp_src.rotate(rng.choice([0, 90, 180, 270])), (cx2, cy2, cx2 + csz2, cy2 + csz2), SIZE)

    is_striped = (pos in (5, 38, 74, 112, 150))
    if is_striped:
        xx, _ = np.meshgrid(np.arange(SIZE, dtype=np.float32), np.arange(SIZE, dtype=np.float32))
        norm_comp = np.clip((0.5 + 0.5 * np.cos(xx * (2 * np.pi / 16.0))) * 0.5 + norm_comp * 0.4, 0.0, 1.0)
        stylize_minecraft(norm_comp, pal, calm=True).save(os.path.join(TEX_DIR, f"{f_name}.png"))
    else:
        stylize_minecraft(norm_comp, pal, calm=(pos % 3 == 0)).save(os.path.join(TEX_DIR, f"{f_name}.png"))

    # 3. Настраиваем бесшовный blockstate (для полосатых — строгая вертикаль, для узорных — плавная стыковка)
    for bname, allow_rot in [(t_name, True), (f_name, not is_striped)]:
        m_ref = f"ornateblocks:block/{bname}"
        if allow_rot:
            bs = {"variants": {"": [{"model": m_ref}, {"model": m_ref, "y": 180}]}}
        else:
            bs = {"variants": {"": {"model": m_ref}}}
        with open(os.path.join(BS_DIR, f"{bname}.json"), "w", encoding="utf-8") as fp:
            json.dump(bs, fp, indent=2)

print("Готово! Все узоры теперь бесшовно перетекают друг в друга на стенах.")
