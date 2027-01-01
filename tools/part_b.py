from part_a import *

def draw_fleur_de_lis(d, cx, cy, scale, pal):
    """Аристократическая королевская лилия с прожилками и обводкой."""
    def _r(dx, dy):
        x0, y0 = cx + dx, cy + dy
        if x0 < -scale * 1.5 or x0 > CANVAS + scale * 1.5 or y0 < -scale * 1.5 or y0 > CANVAS + scale * 1.5:
            return
        # Центральный лепесток
        top = [
            (x0, y0 - scale),
            (x0 + scale * 0.24, y0 - scale * 0.42),
            (x0 + scale * 0.12, y0 + scale * 0.25),
            (x0 - scale * 0.12, y0 + scale * 0.25),
            (x0 - scale * 0.24, y0 - scale * 0.42),
        ]
        d.polygon(top, fill=pal["main"], outline=pal["dark"])
        d.line([(x0, y0 - scale * 0.85), (x0, y0 + scale * 0.20)], fill=pal["light"], width=3)

        # Боковые изогнутые лепестки
        for side in (-1, 1):
            wing = [
                (x0 + side * scale * 0.10, y0 + scale * 0.10),
                (x0 + side * scale * 0.56, y0 - scale * 0.34),
                (x0 + side * scale * 0.84, y0 - scale * 0.10),
                (x0 + side * scale * 0.68, y0 + scale * 0.32),
                (x0 + side * scale * 0.28, y0 + scale * 0.24),
            ]
            d.polygon(wing, fill=pal["main"], outline=pal["dark"])
            d.line([(x0 + side * scale * 0.18, y0 + scale * 0.12), (x0 + side * scale * 0.68, y0 - scale * 0.12)], fill=pal["light"], width=2)

        # Перевязь и нижние трилистники
        d.rectangle([x0 - scale * 0.34, y0 + scale * 0.22, x0 + scale * 0.34, y0 + scale * 0.36], fill=pal["light"], outline=pal["dark"], width=3)
        d.polygon([(x0, y0 + scale * 0.72), (x0 + scale * 0.22, y0 + scale * 0.36), (x0 - scale * 0.22, y0 + scale * 0.36)], fill=pal["main"], outline=pal["dark"])
    tiled(_r)

def draw_aristocratic_rosette(d, cx, cy, r, petals, pal):
    """Многослойная кружевная розетка с веерной штриховкой и жемчужным ободом."""
    def _r(dx, dy):
        x0, y0 = cx + dx, cy + dy
        if x0 < -r * 1.5 or x0 > CANVAS + r * 1.5 or y0 < -r * 1.5 or y0 > CANVAS + r * 1.5:
            return
        # Внешнее кольцо фестонов
        for s in range(petals * 2):
            ang = (2 * math.pi * s) / (petals * 2)
            fx = x0 + math.cos(ang) * (r * 0.90)
            fy = y0 + math.sin(ang) * (r * 0.90)
            fr = r * 0.18
            d.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=pal["bg"], outline=pal["dark"], width=2)

        # Резные заострённые лепестки со штриховкой
        for i in range(petals):
            ang = (2 * math.pi * i) / petals
            perp = ang + math.pi / 2
            p1 = (x0, y0)
            p2 = (x0 + math.cos(ang)*r*0.48 + math.cos(perp)*r*0.32, y0 + math.sin(ang)*r*0.48 + math.sin(perp)*r*0.32)
            p3 = (x0 + math.cos(ang)*r*0.92, y0 + math.sin(ang)*r*0.92)
            p4 = (x0 + math.cos(ang)*r*0.48 - math.cos(perp)*r*0.32, y0 + math.sin(ang)*r*0.48 - math.sin(perp)*r*0.32)
            d.polygon([p1, p2, p3, p4], fill=pal["bg"], outline=pal["dark"])
            for f in (-0.18, -0.09, 0.0, 0.09, 0.18):
                fa = ang + f
                d.line([(x0, y0), (x0 + math.cos(fa)*r*0.82, y0 + math.sin(fa)*r*0.82)], fill=pal["main"], width=2)

        # Внутренний венец и жемчужный центр
        ir = r * 0.46
        for i in range(petals):
            ang = math.pi / petals + (2 * math.pi * i) / petals
            px = x0 + math.cos(ang) * (ir * 0.5)
            py = y0 + math.sin(ang) * (ir * 0.5)
            pr = ir * 0.42
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=pal["light"], outline=pal["dark"], width=2)
        cr = r * 0.22
        d.ellipse([x0 - cr, y0 - cr, x0 + cr, y0 + cr], fill=pal["dark"])
        d.ellipse([x0 - cr*0.45, y0 - cr*0.45, x0 + cr*0.45, y0 + cr*0.45], fill=pal["bg"])
    tiled(_r)

def draw_ogee_frame(d, cx, cy, w, h, pal):
    """Стрельчатый дамасский картуш (Ogee) из четырёх зеркальных кривых Безье."""
    left_top = bezier((cx, cy - h), (cx - w*0.18, cy - h*0.55), (cx - w, cy - h*0.45), (cx - w, cy))
    left_bot = bezier((cx - w, cy), (cx - w, cy + h*0.45), (cx - w*0.18, cy + h*0.55), (cx, cy + h))
    right_top = bezier((cx, cy - h), (cx + w*0.18, cy - h*0.55), (cx + w, cy - h*0.45), (cx + w, cy))
    right_bot = bezier((cx + w, cy), (cx + w, cy + h*0.45), (cx + w*0.18, cy + h*0.55), (cx, cy + h))
    for curve in (left_top, left_bot, right_top, right_bot):
        draw_lace_ribbon(d, curve, pal, width=6, pearls=True)

def draw_baroque_volute(d, cx, cy, scale, mirror_x, mirror_y, pal):
    """Барочная S-образная волюта с веерными листьями аканта."""
    sx = -1 if mirror_x else 1
    sy = -1 if mirror_y else 1
    pts = bezier(
        (cx, cy),
        (cx + sx * scale * 0.85, cy - sy * scale * 0.25),
        (cx + sx * scale * 0.20, cy + sy * scale * 0.95),
        (cx + sx * scale * 1.15, cy + sy * scale * 0.65)
    )
    draw_lace_ribbon(d, pts, pal, width=5, pearls=True)
    # Веерные штрихи вдоль изгиба волюты
    def _r(dx, dy):
        for i in range(4, len(pts) - 4, 2):
            px, py = pts[i][0] + dx, pts[i][1] + dy
            ox = px + sx * scale * 0.16
            oy = py - sy * scale * 0.16
            d.line([(px, py), (ox, oy)], fill=pal["main"], width=2)
            d.ellipse([ox - 2, oy - 2, ox + 2, oy + 2], fill=pal["dark"])
    tiled(_r)
