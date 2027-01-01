import urllib.request
import json
from PIL import Image, ImageOps, ImageEnhance
from io import BytesIO

s = chr(47)
host = "https:" + s + s + "commons.wikimedia.org" + s + "w" + s + "api.php"

queries = [
    "chantilly lace pattern",
    "damask fabric pattern",
    "brocade silk floral",
    "guipure lace floral"
]

urls = []
for q in queries:
    api = f"{host}?action=query&generator=search&gsrsearch=filetype:bitmap+{q.replace(' ', '+')}&gsrnamespace=6&gsrlimit=4&prop=imageinfo&iiprop=url&iiurlwidth=512&format=json"
    req = urllib.request.Request(api, headers={"User-Agent": "OrnateBlocksModBuilder/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        for p in pages.values():
            info = p.get("imageinfo", [{}])[0]
            u = info.get("thumburl") or info.get("url")
            if u and u not in urls:
                urls.append(u)
            if len(urls) >= 4:
                break
    if len(urls) >= 4:
        break

sheet = Image.new("RGB", (536, 536), (24, 24, 28))
for idx, u in enumerate(urls[:4]):
    print(f"Загрузка реального образца {idx+1}/4...")
    req = urllib.request.Request(u, headers={"User-Agent": "OrnateBlocksModBuilder/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        im = Image.open(BytesIO(r.read())).convert("RGB")
    im = ImageOps.fit(im, (256, 256), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    sheet.paste(im, ((idx % 2) * 264 + 8, (idx // 2) * 264 + 8))

sheet.save("test_real.png")
print("Готово! Открой test_real.png в корне проекта.")
