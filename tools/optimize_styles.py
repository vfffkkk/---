import os, glob, json
import numpy as np
from PIL import Image

MOD_ID = "ornateblocks"
TEX_DIR = f"src/main/resources/assets/{MOD_ID}/textures/block"
BASE_RES = f"src/main/resources/assets/{MOD_ID}"
BASE_DATA = f"src/main/resources/data/{MOD_ID}"

def get_signature(img_path):
    im = Image.open(img_path).convert("RGB")
    # Средний цвет + гистограмма оттенков и яркости + градиент узора
    small = np.asarray(im.resize((32, 32), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    mean_rgb = small.mean(axis=(0, 1))
    std_rgb = small.std(axis=(0, 1))
    gx = np.abs(np.diff(small.mean(axis=2), axis=1)).mean()
    gy = np.abs(np.diff(small.mean(axis=2), axis=0)).mean()
    # Грубый пространственный отпечаток 8x8 для сравнения композиции узора
    thumb = np.asarray(im.convert("L").resize((8, 8), Image.Resampling.BILINEAR), dtype=np.float32).flatten() / 255.0
    thumb = (thumb - thumb.mean()) / (thumb.std() + 1e-5)
    return mean_rgb, std_rgb, np.array([gx, gy]), thumb

kept_styles = []
signatures = []

for idx in range(1, 731):
    tile_path = os.path.join(TEX_DIR, f"style_{idx:03d}_tile.png")
    if not os.path.exists(tile_path):
        continue
    m_rgb, s_rgb, grad, thumb = get_signature(tile_path)

    is_duplicate = False
    for km_rgb, ks_rgb, kgrad, kthumb in signatures:
        color_dist = np.linalg.norm(m_rgb - km_rgb) + 0.5 * np.linalg.norm(s_rgb - ks_rgb)
        pattern_corr = np.dot(thumb, kthumb) / len(thumb)
        grad_diff = np.linalg.norm(grad - kgrad)
        # Если цвет очень близок И рисунок/плотность похожи — считаем дублем
        if color_dist < 0.085 and (pattern_corr > 0.35 or grad_diff < 0.018):
            is_duplicate = True
            break

    if not is_duplicate:
        kept_styles.append(idx)
        signatures.append((m_rgb, s_rgb, grad, thumb))

print(f"Отобрано уникальных стилей: {len(kept_styles)} из 730 (итого {len(kept_styles)*2} блоков вместо 2190).")

# Очищаем старые JSON-файлы и пересоздаём только для отобранных пар (tile + frieze)
for folder in [f"{BASE_RES}/blockstates", f"{BASE_RES}/models/block", f"{BASE_RES}/models/item", f"{BASE_DATA}/recipes", f"{BASE_DATA}/loot_tables/blocks"]:
    for f in glob.glob(f"{folder}/style_*"):
        os.remove(f)

# Удаляем все plinth текстуры и невошедшие в список дубликаты
kept_set = set(kept_styles)
for f in glob.glob(f"{TEX_DIR}/style_*.png"):
    fname = os.path.basename(f)
    s_num = int(fname.split("_")[1])
    if "_plinth" in fname or s_num not in kept_set:
        os.remove(f)

lang_ru = {"itemGroup.ornateblocks.main": "Ornate Blocks — Узорные ткани"}
lang_en = {"itemGroup.ornateblocks.main": "Ornate Blocks"}

kinds = [
    ("tile", "Узорное полотно", "Ornate Tile"),
    ("frieze", "Узорный фриз", "Ornate Frieze"),
]

for new_num, orig_idx in enumerate(kept_styles, start=1):
    style_id = f"style_{orig_idx:03d}"
    for kind, name_ru, name_en in kinds:
        block_name = f"{style_id}_{kind}"
        tex_ref = f"{MOD_ID}:block/{block_name}"
        model_ref = f"{MOD_ID}:block/{block_name}"

        with open(f"{BASE_RES}/blockstates/{block_name}.json", "w", encoding="utf-8") as f:
            json.dump({"variants": {"": {"model": model_ref}}}, f, indent=2)
        with open(f"{BASE_RES}/models/block/{block_name}.json", "w", encoding="utf-8") as f:
            json.dump({"parent": "minecraft:block/cube_all", "textures": {"all": tex_ref}}, f, indent=2)
        with open(f"{BASE_RES}/models/item/{block_name}.json", "w", encoding="utf-8") as f:
            json.dump({"parent": model_ref}, f, indent=2)

        with open(f"{BASE_DATA}/recipes/{block_name}.json", "w", encoding="utf-8") as f:
            json.dump({"type": "minecraft:stonecutting", "ingredient": {"item": "minecraft:smooth_stone"}, "result": f"{MOD_ID}:{block_name}", "count": 1}, f, indent=2)
        with open(f"{BASE_DATA}/loot_tables/blocks/{block_name}.json", "w", encoding="utf-8") as f:
            json.dump({"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MOD_ID}:{block_name}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]}, f, indent=2)

        lang_ru[f"block.{MOD_ID}.{block_name}"] = f"{name_ru} #{new_num:03d}"
        lang_en[f"block.{MOD_ID}.{block_name}"] = f"{name_en} #{new_num:03d}"

with open(f"{BASE_RES}/lang/ru_ru.json", "w", encoding="utf-8") as f:
    json.dump(lang_ru, f, indent=2, ensure_ascii=False)
with open(f"{BASE_RES}/lang/en_us.json", "w", encoding="utf-8") as f:
    json.dump(lang_en, f, indent=2, ensure_ascii=False)

with open("tools/selected_styles.json", "w", encoding="utf-8") as f:
    json.dump(kept_styles, f)
