import urllib.parse
import urllib.request
from PIL import Image
from io import BytesIO

prompts = [
    "seamless macro photography of intricate cream and royal blue chantilly guipure lace fabric, fine diamond tulle mesh, layered floral embroidery, top down view, ultra detailed",
    "seamless macro photography of imperial crimson red and gold silk jacquard brocade fabric, ornate peony flowers, cloud scrolls, woven satin threads, top down view",
    "seamless macro photography of pastel blush pink bridal guipure lace, 3d embroidered flowers with veined leaves, delicate honeycomb tulle net, top down view",
    "seamless macro photography of deep emerald green and antique gold baroque damask silk tapestry, acanthus leaves, royal medallions, top down view"
]

sl = chr(47)
base = "https:" + sl + sl + "image.pollinations.ai" + sl + "prompt" + sl

sheet = Image.new("RGB", (536, 536), (24, 24, 28))
for i, p in enumerate(prompts):
    print(f"Генерация {i+1}/4...")
    url = base + urllib.parse.quote(p) + f"?width=512&height=512&seed={100+i}&nologo=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        im = Image.open(BytesIO(resp.read())).convert("RGB")
    sheet.paste(im.resize((256, 256), Image.Resampling.LANCZOS), ((i % 2) * 264 + 8, (i // 2) * 264 + 8))

sheet.save("test_ai.png")
print("Готово! Открой test_ai.png в корне проекта.")
