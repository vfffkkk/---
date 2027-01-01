import os
from PIL import Image
from huggingface_hub import InferenceClient

token = os.environ.get("HF_TOKEN")
if not token or not token.startswith("hf_"):
    raise SystemExit("Сначала выполни: export HF_TOKEN='твой_ключ_hf_...'")

client = InferenceClient(provider="hf-inference", token=token)
prompts = [
    "seamless macro photo of cream and royal blue chantilly guipure lace, diamond tulle mesh, floral embroidery, top down view",
    "seamless macro photo of crimson red and gold silk jacquard brocade, peony flowers, cloud scrolls, woven threads, top down",
    "seamless macro photo of pastel blush pink bridal guipure lace, 3d embroidered flowers with veined leaves, tulle net, top down",
    "seamless macro photo of emerald green and antique gold baroque damask silk tapestry, acanthus leaves, medallions, top down"
]

sheet = Image.new("RGB", (536, 536), (24, 24, 28))
for i, p in enumerate(prompts):
    print(f"Генерация {i+1}/4...")
    im = client.text_to_image(p, model="stabilityai/stable-diffusion-xl-base-1.0", width=512, height=512)
    sheet.paste(im.resize((256, 256), Image.Resampling.LANCZOS), ((i % 2) * 264 + 8, (i // 2) * 264 + 8))

sheet.save("test_ai.png")
print("Готово! Открой test_ai.png в корне проекта.")
