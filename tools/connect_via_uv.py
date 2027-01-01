import os, json

MOD_ID = "ornateblocks"
M_DIR = f"src/main/resources/assets/{MOD_ID}/models/block"
B_DIR = f"src/main/resources/assets/{MOD_ID}/blockstates"
kept = json.load(open("tools/selected_styles.json"))
striped = {5, 38, 74, 112, 150}

def make_model(tex, fu=False, fv=False):
    u1, u2 = (16, 0) if fu else (0, 16)
    v1, v2 = (16, 0) if fv else (0, 16)
    uv = list((u1, v1, u2, v2))
    faces = {d: {"uv": uv, "texture": "#all", "cullface": d} for d in ("down", "up", "north", "south", "west", "east")}
    return {
        "parent": "minecraft:block/block",
        "textures": {"all": tex, "particle": tex},
        "elements": [{"from": list((0, 0, 0)), "to": list((16, 16, 16)), "faces": faces}]
    }

for pos, idx in enumerate(kept):
    for kind in ("tile", "frieze"):
        bn = f"style_{idx:03d}_{kind}"
        tx = f"{MOD_ID}:block/{bn}"
        json.dump(make_model(tx, False, False), open(f"{M_DIR}/{bn}.json", "w"), indent=2)
        if kind == "frieze" and pos in striped:
            bs = {"variants": {"": {"model": tx}}}
        else:
            for suf, fu, fv in (("hu", True, False), ("hv", False, True), ("huv", True, True)):
                json.dump(make_model(tx, fu, fv), open(f"{M_DIR}/{bn}_{suf}.json", "w"), indent=2)
            bs = {"variants": {"": [{"model": tx}, {"model": f"{tx}_hu"}, {"model": f"{tx}_hv"}, {"model": f"{tx}_huv"}]}}
        json.dump(bs, open(f"{B_DIR}/{bn}.json", "w"), indent=2)

print("Готово! UV-модели и blockstates успешно обновлены.")
