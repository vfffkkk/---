
def draw_lace_flower(draw, cx, cy, radius, petals, pal, seed):
    rng = random.Random(seed)
    rot0 = rng.uniform(0, math.pi)

    def _render(dx, dy):
        x0, y0 = cx + dx, cy + dy
        if x0 < -radius * 1.6 or x0 > CANVAS + radius * 1.6 or y0 < -radius * 1.6 or y0 > CANVAS + radius * 1.6:
            return
        scallops = petals * 3
        for s in range(scallops):
            sa = rot0 + (2 * math.pi * s) / scallops
            sx = x0 + math.cos(sa) * (radius * 0.92)
            sy = y0 + math.sin(sa) * (radius * 0.92)
            sr = radius * 0.16
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=pal["bg"], outline=pal["outline"], width=2)

        for i in range(petals):
            ang = rot0 + (2 * math.pi * i) / petals
            perp = ang + math.pi / 2
            p_len = radius * 0.92
            p_w = radius * 0.36
            poly = [
                (x0, y0),
                (x0 + math.cos(ang) * p_len * 0.45 + math.cos(perp) * p_w, y0 + math.sin(ang) * p_len * 0.45 + math.sin(perp) * p_w),
                (x0 + math.cos(ang) * p_len * 0.85 + math.cos(perp) * p_w * 0.55, y0 + math.sin(ang) * p_len * 0.85 + math.sin(perp) * p_w * 0.55),
                (x0 + math.cos(ang) * p_len, y0 + math.sin(ang) * p_len),
                (x0 + math.cos(ang) * p_len * 0.85 - math.cos(perp) * p_w * 0.55, y0 + math.sin(ang) * p_len * 0.85 - math.sin(perp) * p_w * 0.55),
                (x0 + math.cos(ang) * p_len * 0.45 - math.cos(perp) * p_w, y0 + math.sin(ang) * p_len * 0.45 - math.sin(perp) * p_w),
            ]
            draw.polygon(poly, fill=pal["bg"], outline=pal["outline"])
            for fan in (-0.22, -0.11, 0.0, 0.11, 0.22):
                fa = ang + fan
                draw.line([(x0, y0), (x0 + math.cos(fa) * p_len * 0.82, y0 + math.sin(fa) * p_len * 0.82)], fill=pal["thread"], width=2)
            for dot_f in (0.55, 0.72):
                for side in (-1, 1):
                    dpx = x0 + math.cos(ang) * p_len * dot_f + math.cos(perp) * p_w * 0.55 * side
                    dpy = y0 + math.sin(ang) * p_len * dot_f + math.sin(perp) * p_w * 0.55 * side
                    draw.ellipse([dpx - 2, dpy - 2, dpx + 2, dpy + 2], fill=pal["outline"])

        in_r = radius * 0.52
        for i in range(petals):
            ang = rot0 + math.pi / petals + (2 * math.pi * i) / petals
            px = x0 + math.cos(ang) * (in_r * 0.48)
            py = y0 + math.sin(ang) * (in_r * 0.48)
            pr = in_r * 0.44
            draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=pal["accent"], outline=pal["outline"], width=3)

        cr = radius * 0.24
        draw.ellipse([x0 - cr, y0 - cr, x0 + cr, y0 + cr], fill=pal["outline"])
        for k in range(8):
            ka = (2 * math.pi * k) / 8
            kx = x0 + math.cos(ka) * (cr * 0.62)
            ky = y0 + math.sin(ka) * (cr * 0.62)
            draw.ellipse([kx - 2, ky - 2, kx + 2, ky + 2], fill=pal["bg"])

    draw_tiled(_render)

def draw_lace_leaf(draw, x, y, angle, length, pal):
    def _render(dx, dy):
        x0, y0 = x + dx, y + dy
        if x0 < -length * 1.6 or x0 > CANVAS + length * 1.6 or y0 < -length * 1.6 or y0 > CANVAS + length * 1.6:
            return
        perp = angle + math.pi / 2
        w = length * 0.38
        p_start = (x0, y0)
        p_l1 = (x0 + math.cos(angle) * length * 0.35 + math.cos(perp) * w, y0 + math.sin(angle) * length * 0.35 + math.sin(perp) * w)
        p_l2 = (x0 + math.cos(angle) * length * 0.72 + math.cos(perp) * w * 0.65, y0 + math.sin(angle) * length * 0.72 + math.sin(perp) * w * 0.65)
        p_tip = (x0 + math.cos(angle) * length, y0 + math.sin(angle) * length)
        p_r2 = (x0 + math.cos(angle) * length * 0.72 - math.cos(perp) * w * 0.65, y0 + math.sin(angle) * length * 0.72 - math.sin(perp) * w * 0.65)
        p_r1 = (x0 + math.cos(angle) * length * 0.35 - math.cos(perp) * w, y0 + math.sin(angle) * length * 0.35 - math.sin(perp) * w)
        draw.polygon([p_start, p_l1, p_l2, p_tip, p_r2, p_r1], fill=pal["bg"], outline=pal["outline"])
        draw.line([p_start, p_tip], fill=pal["outline"], width=3)
        for frac in (0.22, 0.36, 0.50, 0.64, 0.78):
            bx = x0 + math.cos(angle) * (length * frac)
            by = y0 + math.sin(angle) * (length * frac)
            span = w * (1.0 - abs(frac - 0.42) * 1.15)
            for side in (-1, 1):
                sx = bx + math.cos(angle + side * 0.75) * span
                sy = by + math.sin(angle + side * 0.75) * span
                draw.line([(bx, by), (sx, sy)], fill=pal["thread"], width=2)
    draw_tiled(_render)

def draw_chantilly_scroll(draw, cx, cy, radius, spin, pal):
    def _render(dx, dy):
        x0, y0 = cx + dx, cy + dy
        if x0 < -radius * 1.8 or x0 > CANVAS + radius * 1.8 or y0 < -radius * 1.8 or y0 > CANVAS + radius * 1.8:
            return
        pts = []
        steps = 48
        for i in range(steps + 1):
            t = i / steps
            ang = spin * (t * math.pi * 2.8)
            r = radius * (0.14 + 0.86 * t)
            px = x0 + math.cos(ang) * r
            py = y0 + math.sin(ang) * r
            pts.append((px, py))
            if i > 10 and i % 2 == 0:
                out_r = r + radius * 0.28 * t
                ox = x0 + math.cos(ang) * out_r
                oy = y0 + math.sin(ang) * out_r
                draw.line([(px, py), (ox, oy)], fill=pal["thread"], width=2)
                draw.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill=pal["bg"], outline=pal["outline"], width=2)
        draw.line(pts, fill=pal["outline"], width=8, joint="curve")
        draw.line(pts, fill=pal["thread"], width=4, joint="curve")
        draw.ellipse([x0 - 8, y0 - 8, x0 + 8, y0 + 8], fill=pal["accent"], outline=pal["outline"], width=3)
    draw_tiled(_render)

def draw_berry_cluster(draw, x, y, angle, count, pal):
    def _render(dx, dy):
        x0, y0 = x + dx, y + dy
        if x0 < -120 or x0 > CANVAS + 120 or y0 < -120 or y0 > CANVAS + 120:
            return
        stem_len = count * 22
        draw.line([(x0, y0), (x0 + math.cos(angle) * stem_len, y0 + math.sin(angle) * stem_len)], fill=pal["outline"], width=4)
        for i in range(1, count + 1):
            t = i / count
            bx = x0 + math.cos(angle) * (stem_len * t)
            by = y0 + math.sin(angle) * (stem_len * t)
            side = 1 if i % 2 == 0 else -1
            ba = angle + side * 0.85
            jx = bx + math.cos(ba) * 20
            jy = by + math.sin(ba) * 20
            draw.line([(bx, by), (jx, jy)], fill=pal["outline"], width=3)
            draw.ellipse([jx - 9, jy - 9, jx + 9, jy + 9], fill=pal["bg"], outline=pal["outline"], width=3)
            draw.ellipse([jx - 4, jy - 4, jx + 4, jy + 4], fill=pal["thread"])
    draw_tiled(_render)

def draw_filigree_medallion(draw, cx, cy, radius, pal):
    def _render(dx, dy):
        x0, y0 = cx + dx, cy + dy
        if x0 < -radius * 1.6 or x0 > CANVAS + radius * 1.6 or y0 < -radius * 1.6 or y0 > CANVAS + radius * 1.6:
            return
        draw.ellipse([x0 - radius, y0 - radius, x0 + radius, y0 + radius], fill=pal["bg"], outline=pal["outline"], width=5)
        r2 = radius * 0.84
        draw.ellipse([x0 - r2, y0 - r2, x0 + r2, y0 + r2], outline=pal["thread"], width=3)
        for i in range(24):
            a = (2 * math.pi * i) / 24
            draw.line([(x0 + math.cos(a) * r2, y0 + math.sin(a) * r2), (x0 + math.cos(a) * radius, y0 + math.sin(a) * radius)], fill=pal["thread"], width=2)
        r3 = radius * 0.62
        for i in range(8):
            a = (2 * math.pi * i) / 8
            px = x0 + math.cos(a) * (r3 * 0.52)
            py = y0 + math.sin(a) * (r3 * 0.52)
            pr = r3 * 0.42
            draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=pal["accent"], outline=pal["outline"], width=2)
        draw.ellipse([x0 - 12, y0 - 12, x0 + 12, y0 + 12], fill=pal["outline"])
    draw_tiled(_render)
