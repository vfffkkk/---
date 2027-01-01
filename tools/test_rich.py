import math, random
from PIL import Image, ImageDraw

SIZE, SS = 128, 4
C = SIZE * SS

def blend(c1, c2, a):
    return tuple(int(c1[i]*(1-a) + c2[i]*a) for i in range(3))

def tiled(fn, *args, **kwargs):
    for dx in (-C, 0, C):
        for dy in (-C, 0, C):
            fn(dx, dy, *args, **kwargs)

def draw_rich_mesh(img, pal, density=12):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, C, C], fill=pal["bg"])
    c1 = blend(pal["bg"], pal["main"], 0.22)
    c2 = blend(pal["bg"], pal["dark"], 0.35)
    for off in range(-C, C*2, density):
        d.line([(off, 0), (off+C, C)], fill=c1, width=2)
        d.line([(off, C), (off+C, 0)], fill=c1, width=2)
    h = density // 2
    for y in range(0, C+density, h):
        sx = h if (y//h)%2 else 0
        for x in range(sx, C+density, density):
            d.ellipse([x-1, y-1, x+1, y+1], fill=c2)

def draw_peony_lace(d, cx, cy, r, pal, seed):
    rng = random.Random(seed)
    rot = rng.uniform(0, math.pi)
    def _r(dx, dy):
        x0, y0 = cx+dx, cy+dy
        if x0 < -r*1.5 or x0 > C+r*1.5 or y0 < -r*1.5 or y0 > C+r*1.5: return
        # Внешний резной кружевной венец (24 фестона с точками)
        for i in range(24):
            a = rot + 2*math.pi*i/24
            fx, fy = x0 + math.cos(a)*r*0.92, y0 + math.sin(a)*r*0.92
            d.ellipse([fx-r*0.14, fy-r*0.14, fx+r*0.14, fy+r*0.14], fill=pal["bg"], outline=pal["dark"], width=2)
            px, py = x0 + math.cos(a)*r*1.04, y0 + math.sin(a)*r*1.04
            d.ellipse([px-2, py-2, px+2, py+2], fill=pal["dark"])
        # 3 яруса многослойных лепестков со штриховкой и прожилками
        for layer, (cnt, rad_f, fill_c) in enumerate([(12, 0.86, pal["bg"]), (10, 0.64, pal["light"]), (8, 0.42, pal["main"])]):
            for i in range(cnt):
                a = rot + layer*0.26 + 2*math.pi*i/cnt
                perp = a + math.pi/2
                L, W = r*rad_f, r*rad_f*0.42
                poly = [
                    (x0, y0),
                    (x0+math.cos(a)*L*0.5+math.cos(perp)*W, y0+math.sin(a)*L*0.5+math.sin(perp)*W),
                    (x0+math.cos(a)*L, y0+math.sin(a)*L),
                    (x0+math.cos(a)*L*0.5-math.cos(perp)*W, y0+math.sin(a)*L*0.5-math.sin(perp)*W),
                ]
                d.polygon(poly, fill=fill_c, outline=pal["dark"])
                for f in (-0.16, 0, 0.16):
                    d.line([(x0, y0), (x0+math.cos(a+f)*L*0.85, y0+math.sin(a+f)*L*0.85)], fill=pal["dark"], width=2)
        d.ellipse([x0-r*0.16, y0-r*0.16, x0+r*0.16, y0+r*0.16], fill=pal["dark"])
        d.ellipse([x0-r*0.07, y0-r*0.07, x0+r*0.07, y0+r*0.07], fill=pal["bg"])
    tiled(_r)

def draw_acanthus_branch(d, x0, y0, angle, length, pal):
    def _r(dx, dy):
        sx, sy = x0+dx, y0+dy
        pts = []
        steps = 26
        for i in range(steps+1):
            t = i/steps
            cur_a = angle + math.sin(t*math.pi*1.5)*0.55
            px = sx + math.cos(cur_a)*length*t
            py = sy + math.sin(cur_a)*length*t
            pts.append((px, py))
            if i > 2 and i % 2 == 0:
                for side in (-1, 1):
                    la = cur_a + side*0.85
                    ll = length*0.24*(1.0 - t*0.45)
                    lx, ly = px + math.cos(la)*ll, py + math.sin(la)*ll
                    perp = la + math.pi/2
                    poly = [(px, py), (px+math.cos(la)*ll*0.5+math.cos(perp)*ll*0.35, py+math.sin(la)*ll*0.5+math.sin(perp)*ll*0.35), (lx, ly), (px+math.cos(la)*ll*0.5-math.cos(perp)*ll*0.35, py+math.sin(la)*ll*0.5-math.sin(perp)*ll*0.35)]
                    d.polygon(poly, fill=pal["main"], outline=pal["dark"])
                    d.line([(px, py), (lx, ly)], fill=pal["bg"], width=2)
        d.line(pts, fill=pal["dark"], width=7, joint="curve")
        d.line(pts, fill=pal["light"], width=3, joint="curve")
    tiled(_r)

pals = [
    {"bg": (248, 244, 232), "main": (38, 72, 138), "dark": (18, 36, 78), "light": (118, 154, 214)},
    {"bg": (128, 22, 36), "main": (236, 204, 136), "dark": (68, 8, 18), "light": (255, 242, 196)},
    {"bg": (234, 184, 196), "main": (252, 246, 248), "dark": (148, 76, 96), "light": (246, 218, 226)},
    {"bg": (24, 58, 48), "main": (218, 192, 128), "dark": (10, 30, 24), "light": (246, 232, 182)},
]

sheet = Image.new("RGB", (128*4 + 40, 128 + 16), (25, 25, 30))
for idx, pal in enumerate(pals):
    im = Image.new("RGB", (C, C))
    draw_rich_mesh(im, pal, density=12)
    d = ImageDraw.Draw(im)
    for k in range(8):
        ang = k * math.pi / 4
        draw_acanthus_branch(d, C*0.5, C*0.5, ang, 220, pal)
        draw_acanthus_branch(d, 0, 0, ang + 0.4, 190, pal)
    draw_peony_lace(d, C*0.5, C*0.5, 118, pal, idx*10+1)
    draw_peony_lace(d, 0, 0, 96, pal, idx*10+2)
    draw_peony_lace(d, C*0.5, 0, 64, pal, idx*10+3)
    draw_peony_lace(d, 0, C*0.5, 64, pal, idx*10+4)
    sheet.paste(im.resize((128, 128), Image.Resampling.LANCZOS), (idx*136 + 8, 8))

sheet.save("test_rich.png")
print("Готово! Открой test_rich.png в корне проекта.")
