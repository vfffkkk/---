import os
import json

MOD_ID = "ornateblocks"
TOTAL_STYLES = 730
BASE_RES = f"src/main/resources/assets/{MOD_ID}"

os.makedirs(f"{BASE_RES}/blockstates", exist_ok=True)
os.makedirs(f"{BASE_RES}/models/block", exist_ok=True)
os.makedirs(f"{BASE_RES}/models/item", exist_ok=True)
os.makedirs(f"{BASE_RES}/lang", exist_ok=True)

lang_ru = {"itemGroup.ornateblocks.main": "Ornate Blocks — Узорные ткани и витражи"}
lang_en = {"itemGroup.ornateblocks.main": "Ornate Blocks"}

kinds = [
    ("tile", "Узорное полотно", "Ornate Tile"),
    ("frieze", "Узорный фриз", "Ornate Frieze"),
    ("plinth", "Узорный плинтус", "Ornate Plinth"),
]

for i in range(1, TOTAL_STYLES + 1):
    style_id = f"style_{i:03d}"
    variant = i % 3
    suffix_ru = " (Витражный)" if variant == 1 else (" (Светящийся)" if variant == 2 else "")
    suffix_en = " (Stained Glass)" if variant == 1 else (" (Glowing)" if variant == 2 else "")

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

        extra_ru = suffix_ru if kind == "plinth" else ""
        extra_en = suffix_en if kind == "plinth" else ""
        lang_ru[f"block.{MOD_ID}.{block_name}"] = f"{name_ru} #{i:03d}{extra_ru}"
        lang_en[f"block.{MOD_ID}.{block_name}"] = f"{name_en} #{i:03d}{extra_en}"

with open(f"{BASE_RES}/lang/ru_ru.json", "w", encoding="utf-8") as f:
    json.dump(lang_ru, f, indent=2, ensure_ascii=False)

with open(f"{BASE_RES}/lang/en_us.json", "w", encoding="utf-8") as f:
    json.dump(lang_en, f, indent=2, ensure_ascii=False)

print("Готово! Все 2190 JSON-файлов моделей, blockstates и переводов созданы.")
