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

def draw_mesh(img, pal, mode="diamond"):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, C, C], fill=pal["bg"])
    c1 = blend(pal["bg"], pal["main"], 0.20)
    c2 = blend(pal["bg"], pal["dark"], 0.34)
    if mode == "silk":
        for y in range(0, C, 6):
            d.line([(0, y), (C, y)], fill=c1, width=2)
        for x in range(0, C, 12):
            d.line([(x, 0), (x, C)], fill=blend(pal["bg"], pal["light"], 0.16), width=1)
        return
    step = 14 if mode == "fine" else 20
    for off in range(-C, C*2, step):
        d.line([(off, 0), (off+C, C)], fill=c1, width=2)
        d.line([(off, C), (off+C, 0)], fill=c1, width=2)
    h = step // 2
    for y in range(0, C+step, h):
        sx = h if (y//h)%2 else 0
        for x in range(sx, C+step, step):
            d.ellipse([x-1, y-1, x+1, y+1], fill=c2)

def draw_lace_band(d, pts, pal, w=6):
    def _r(dx, dy):
        s = [(p[0]+dx, p[1]+dy) for p in pts]
        d.line(s, fill=pal["dark"], width=w+5, joint="curve")
        d.line(s, fill=pal["main"], width=w, joint="curve")
        d.line(s, fill=pal["light"], width=max(1, w//3), joint="curve")
        for i in range(2, len(s)-2, 3):
            ang = math.atan2(s[i+1][1]-s[i][1], s[i+1][0]-s[i][0]) + math.pi/2
            for side in (-1, 1):
                px = s[i][0] + math.cos(ang)*(w*0.95)*side
                py = s[i][1] + math.sin(ang)*(w*0.95)*side
                d.ellipse([px-2, py-2, px+2, py+2], fill=pal["dark"])
    tiled(_r)

def draw_flower(d, cx, cy, r, petals, petal_shape, pal, rot=0.2):
    def _r(dx, dy):
        x0, y0 = cx+dx, cy+dy
        if x0 < -r*1.5 or x0 > C+r*1.5 or y0 < -r*1.5 or y0 > C+r*1.5: return
        scallops = petals * 3
        for s in range(scallops):
            a = rot + 2*math.pi*s/scallops
            fx, fy = x0 + math.cos(a)*r*0.92, y0 + math.sin(a)*r*0.92
            d.ellipse([fx-r*0.12, fy-r*0.12, fx+r*0.12, fy+r*0.12], fill=pal["bg"], outline=pal["dark"], width=2)
        for layer, (cnt, rf, fc) in enumerate([(petals, 0.88, pal["bg"]), (petals, 0.62, pal["light"]), (max(5, petals//2), 0.38, pal["main"])]):
            for i in range(cnt):
                a = rot + layer*0.31 + 2*math.pi*i/cnt
                perp = a + math.pi/2
                L, W = r*rf, r*rf*(0.48 if petal_shape == "round" else 0.34)
                if petal_shape == "pointed":
                    poly = [(x0, y0), (x0+math.cos(a)*L*0.45+math.cos(perp)*W, y0+math.sin(a)*L*0.45+math.sin(perp)*W), (x0+math.cos(a)*L, y0+math.sin(a)*L), (x0+math.cos(a)*L*0.45-math.cos(perp)*W, y0+math.sin(a)*L*0.45-math.sin(perp)*W)]
                else:
                    poly = [(x0, y0), (x0+math.cos(a)*L*0.4+math.cos(perp)*W, y0+math.sin(a)*L*0.4+math.sin(perp)*W), (x0+math.cos(a)*L*0.85+math.cos(perp)*W*0.7, y0+math.sin(a)*L*0.85+math.sin(perp)*W*0.7), (x0+math.cos(a)*L, y0+math.sin(a)*L), (x0+math.cos(a)*L*0.85-math.cos(perp)*W*0.7, y0+math.sin(a)*L*0.85-math.sin(perp)*W*0.7), (x0+math.cos(a)*L*0.4-math.cos(perp)*W, y0+math.sin(a)*L*0.4-math.sin(perp)*W)]
                d.polygon(poly, fill=fc, outline=pal["dark"])
                for f in (-0.15, 0, 0.15):
                    d.line([(x0, y0), (x0+math.cos(a+f)*L*0.82, y0+math.sin(a+f)*L*0.82)], fill=pal["dark"], width=2)
        d.ellipse([x0-r*0.16, y0-r*0.16, x0+r*0.16, y0+r*0.16], fill=pal["dark"])
        d.ellipse([x0-r*0.07, y0-r*0.07, x0+r*0.07, y0+r*0.07], fill=pal["bg"])
    tiled(_r)

def draw_vine_with_leaves(d, pts, pal, leaf_len=42):
    draw_lace_band(d, pts, pal, w=5)
    def _r(dx, dy):
        for i in range(3, len(pts)-3, 4):
            px, py = pts[i][0]+dx, pts[i][1]+dy
            ang = math.atan2(pts[i+1][1]-pts[i][1], pts[i+1][0]-pts[i][0])
            side = 1 if (i//4)%2 == 0 else -1
            la = ang + side*0.85
            perp = la + math.pi/2
            lx, ly = px + math.cos(la)*leaf_len, py + math.sin(la)*leaf_len
            poly = [(px, py), (px+math.cos(la)*leaf_len*0.45+math.cos(perp)*leaf_len*0.35, py+math.sin(la)*leaf_len*0.45+math.sin(perp)*leaf_len*0.35), (lx, ly), (px+math.cos(la)*leaf_len*0.45-math.cos(perp)*leaf_len*0.35, py+math.sin(la)*leaf_len*0.45-math.sin(perp)*leaf_len*0.35)]
            d.polygon(poly, fill=pal["main"], outline=pal["dark"])
            d.line([(px, py), (lx, ly)], fill=pal["bg"], width=2)
    tiled(_r)

def wave_pts(x0, y0, x1, y1, amp, freq, phase=0.0):
    pts = []
    for i in range(37):
        t = i/36
        bx, by = x0 + (x1-x0)*t, y0 + (y1-y0)*t
        nx, ny = -(y1-y0), (x1-x0)
        ln = math.hypot(nx, ny) or 1.0
        w = math.sin(t*math.pi*2*freq + phase)*amp
        pts.append((bx + nx/ln*w, by + ny/ln*w))
    return pts

pals = [
    {"bg": (248, 244, 232), "main": (38, 72, 138), "dark": (18, 36, 78), "light": (128, 164, 222)},
    {"bg": (126, 22, 36), "main": (236, 202, 132), "dark": (66, 8, 16), "light": (255, 242, 196)},
    {"bg": (28, 48, 92), "main": (238, 228, 202), "dark": (12, 22, 48), "light": (214, 184, 122)},
    {"bg": (234, 184, 196), "main": (252, 246, 248), "dark": (146, 74, 94), "light": (246, 218, 226)},
    {"bg": (24, 62, 50), "main": (218, 190, 124), "dark": (10, 32, 24), "light": (246, 232, 182)},
    {"bg": (244, 238, 224), "main": (58, 52, 50), "dark": (24, 20, 20), "light": (166, 146, 112)},
]

sheet = Image.new("RGB", (128*3 + 32, 128*2 + 24), (25, 25, 30))
for i, pal in enumerate(pals):
    im = Image.new("RGB", (C, C))
    draw_mesh(im, pal, "fine" if i%2==0 else "diamond")
    d = ImageDraw.Draw(im)
    if i == 0:  # 1. Ромбовидная кружевная решётка с медальонами
        draw_vine_with_leaves(d, wave_pts(0, 0, C, C, 24, 2), pal, 44)
        draw_vine_with_leaves(d, wave_pts(0, C, C, 0, 24, 2), pal, 44)
        draw_flower(d, C*0.5, 0, 74, 8, "pointed", pal, 0.0)
        draw_flower(d, 0, C*0.5, 74, 8, "pointed", pal, 0.0)
        draw_flower(d, C*0.5, C*0.5, 58, 12, "round", pal, 0.3)
    elif i == 1:  # 2. Вертикальный королевский дамаск с арками
        for cx in (0.25, 0.75):
            draw_vine_with_leaves(d, wave_pts(C*cx, 0, C*cx, C, 38, 2, cx*4), pal, 46)
        draw_flower(d, C*0.25, C*0.25, 86, 10, "pointed", pal, 0.1)
        draw_flower(d, C*0.75, C*0.75, 86, 10, "pointed", pal, 0.1)
        draw_flower(d, C*0.75, C*0.25, 54, 6, "round", pal, 0.5)
        draw_flower(d, C*0.25, C*0.75, 54, 6, "round", pal, 0.5)
    elif i == 2:  # 3. Асимметричная венецианская гирлянда шантильи
        draw_vine_with_leaves(d, wave_pts(0, C*0.2, C, C*0.8, 46, 2, 0.4), pal, 48)
        draw_vine_with_leaves(d, wave_pts(0, C*0.7, C, C*0.3, 42, 2, 1.9), pal, 42)
        draw_flower(d, C*0.28, C*0.34, 94, 14, "round", pal, 0.2)
        draw_flower(d, C*0.74, C*0.68, 82, 12, "round", pal, 0.7)
        draw_flower(d, C*0.72, C*0.22, 52, 8, "pointed", pal, 0.4)
    elif i == 3:  # 4. Плотная цветочная парча без пустот
        for gx in (0.25, 0.75):
            for gy in (0.25, 0.75):
                draw_flower(d, C*gx, C*gy, 88, 12, "round", pal, (gx+gy)*2)
        draw_flower(d, C*0.5, C*0.5, 76, 10, "pointed", pal, 0.0)
        draw_flower(d, 0, 0, 76, 10, "pointed", pal, 0.0)
    elif i == 4:  # 5. Горизонтальные барочные волны с бутонами
        for ry in (0.25, 0.75):
            draw_vine_with_leaves(d, wave_pts(0, C*ry, C, C*ry, 40, 2, ry*5), pal, 44)
        draw_flower(d, C*0.25, C*0.5, 78, 8, "pointed", pal, 0.2)
        draw_flower(d, C*0.75, C*0.5, 78, 8, "pointed", pal, 0.6)
        draw_flower(d, C*0.5, 0, 62, 10, "round", pal, 0.1)
    else:  # 6. Спокойный благородный шёлк-компаньон
        soft = {"bg": pal["bg"], "main": blend(pal["bg"], pal["main"], 0.32), "dark": blend(pal["bg"], pal["dark"], 0.28), "light": blend(pal["bg"], pal["light"], 0.32)}
        draw_vine_with_leaves(d, wave_pts(0, C*0.5, C, C*0.5, 32, 2, 0.0), soft, 36)
        draw_flower(d, C*0.5, C*0.5, 68, 8, "pointed", soft, 0.0)

    sheet.paste(im.resize((128, 128), Image.Resampling.LANCZOS), ((i%3)*136 + 8, (i//3)*136 + 8))

sheet.save("test_6styles.png")
print("Готово! Открой test_6styles.png в корне проекта.")
