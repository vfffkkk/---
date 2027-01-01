import os, json, urllib.request
from io import BytesIO
from PIL import Image, ImageOps, ImageEnhance, ImageStat

CACHE_DIR = "tools/pattern_cache"
os.makedirs(CACHE_DIR, exist_ok=True)
s = chr(47)
host = "https:" + s + s + "commons.wikimedia.org" + s + "w" + s + "api.php"
queries = ["damask textile pattern", "silk brocade pattern", "chantilly lace", "guipure lace", "jacquard fabric floral", "baroque textile ornament", "floral tapestry pattern", "william morris textile pattern"]

seen, saved = set(), 0
for q in queries:
    api = f"{host}?action=query&generator=search&gsrsearch=filetype:bitmap+{q.replace(' ', '+')}&gsrnamespace=6&gsrlimit=14&prop=imageinfo&iiprop=url&iiurlwidth=640&format=json"
    try:
        req = urllib.request.Request(api, headers={"User-Agent": "OrnateBlocks/1.0"})
        with urllib.request.urlopen(req, timeout=25) as r:
            pages = json.loads(r.read().decode("utf-8")).get("query", {}).get("pages", {})
    except Exception:
        continue
    for p in pages.values():
        u = p.get("imageinfo", [{}])[0].get("thumburl")
        if not u or u in seen: continue
        seen.add(u)
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "OrnateBlocks/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                im = Image.open(BytesIO(r.read())).convert("RGB")
            if min(im.size) < 220: continue
            w, h = im.size
            crop = im.crop((int(w*0.15), int(h*0.15), int(w*0.85), int(h*0.85)))
            sq = ImageOps.fit(crop, (256, 256), Image.Resampling.LANCZOS)
            sq = ImageEnhance.Contrast(sq).enhance(1.18)
            stat = ImageStat.Stat(sq.convert("L"))
            if stat.stddev[0] < 18 or stat.mean[0] > 242: continue
            saved += 1
            sq.save(os.path.join(CACHE_DIR, f"pat_{saved:03d}.png"))
            if saved % 10 == 0: print(f"Скачано: {saved}")
            if saved >= 85: break
        except Exception: continue
    if saved >= 85: break
print(f"Готово! В кэше {saved} текстур.")
