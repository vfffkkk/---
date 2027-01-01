
def apply_side_stained_glass(img_rgb, pal):
    rgba = img_rgb.convert("RGBA")
    mask = Image.new("L", (CANVAS, CANVAS), 255)
    md = ImageDraw.Draw(mask)
    side_w = int(CANVAS * 0.22)
    margin_y = int(CANVAS * 0.14)
    md.rectangle([16, margin_y, side_w, CANVAS - margin_y], fill=105)
    md.rectangle([CANVAS - side_w, margin_y, CANVAS - 16, CANVAS - margin_y], fill=105)
    rgba.putalpha(mask)

    d = ImageDraw.Draw(rgba)
    for x1, x2 in [(16, side_w), (CANVAS - side_w, CANVAS - 16)]:
        d.rectangle([x1, margin_y, x2, CANVAS - margin_y], outline=pal["thread"] + (255,), width=5)
        mid_x = (x1 + x2) // 2
        d.line([(mid_x, margin_y), (mid_x, CANVAS - margin_y)], fill=pal["outline"] + (230,), width=3)
        for ry in range(margin_y + 40, CANVAS - margin_y - 20, 64):
            d.line([(x1, ry), (x2, ry)], fill=pal["outline"] + (230,), width=3)
    return rgba

def render_style_trio(style_idx, rng):
    theme = rng.choices(
        ["chantilly_lace", "guipure_scroll", "imperial_brocade", "filigree_arabesque", "forest", "silk_calm"],
        weights=[30, 25, 18, 12, 10, 5]
    )[0]

    pal = generate_palette(rng, theme)
    petals = rng.choice([6, 8, 10, 12])
    seed_base = style_idx * 1000
    variant = style_idx % 3

    img_tile = Image.new("RGB", (CANVAS, CANVAS))
    draw_cellular_mesh(img_tile, pal, dense_net=(theme != "silk_calm"))
    d_tile = ImageDraw.Draw(img_tile)

    if theme in ("chantilly_lace", "forest"):
        v1 = build_vine_curve(0, 0, CANVAS, CANVAS, 36, 2, 0.2)
        v2 = build_vine_curve(0, CANVAS, CANVAS, 0, 36, 2, 1.7)
        draw_corded_curve(d_tile, v1, pal, width=6, picots=True)
        draw_corded_curve(d_tile, v2, pal, width=6, picots=True)
        draw_chantilly_scroll(d_tile, CANVAS * 0.22, CANVAS * 0.72, 74, 1, pal)
        draw_chantilly_scroll(d_tile, CANVAS * 0.78, CANVAS * 0.28, 74, -1, pal)
        draw_berry_cluster(d_tile, CANVAS * 0.55, CANVAS * 0.15, 0.65, 4, pal)
        draw_berry_cluster(d_tile, CANVAS * 0.15, CANVAS * 0.45, -0.55, 4, pal)
        for i in range(6):
            ang = i * (math.pi / 3) + 0.35
            draw_lace_leaf(d_tile, CANVAS * 0.28 + math.cos(ang) * 72, CANVAS * 0.28 + math.sin(ang) * 72, ang, 54, pal)
        draw_lace_flower(d_tile, CANVAS * 0.28, CANVAS * 0.28, 68, petals, pal, seed_base + 1)
        draw_lace_flower(d_tile, CANVAS * 0.74, CANVAS * 0.74, 64, petals, pal, seed_base + 2)
    elif theme == "guipure_scroll":
        for row in (0.25, 0.75):
            v = build_vine_curve(0, CANVAS * row, CANVAS, CANVAS * row, 42, 2, row * 3.1)
            draw_corded_curve(d_tile, v, pal, width=7, picots=True)
        for cx, cy, s in [(0.25, 0.25, 1), (0.75, 0.25, -1), (0.25, 0.75, -1), (0.75, 0.75, 1)]:
            draw_chantilly_scroll(d_tile, CANVAS * cx, CANVAS * cy, 62, s, pal)
            draw_lace_leaf(d_tile, CANVAS * cx, CANVAS * cy, s * 0.8, 56, pal)
        draw_lace_flower(d_tile, CANVAS * 0.5, CANVAS * 0.5, 72, petals, pal, seed_base + 3)
        draw_lace_flower(d_tile, 0, 0, 56, petals, pal, seed_base + 4)
    elif theme in ("imperial_brocade", "filigree_arabesque"):
        v1 = build_vine_curve(0, CANVAS * 0.5, CANVAS, CANVAS * 0.5, 30, 2, 0.0)
        v2 = build_vine_curve(CANVAS * 0.5, 0, CANVAS * 0.5, CANVAS, 30, 2, 1.5)
        draw_corded_curve(d_tile, v1, pal, width=5, picots=True)
        draw_corded_curve(d_tile, v2, pal, width=5, picots=True)
        draw_filigree_medallion(d_tile, CANVAS * 0.26, CANVAS * 0.26, 72, pal)
        draw_filigree_medallion(d_tile, CANVAS * 0.76, CANVAS * 0.76, 72, pal)
        draw_lace_flower(d_tile, CANVAS * 0.76, CANVAS * 0.26, 48, petals, pal, seed_base + 5)
        draw_lace_flower(d_tile, CANVAS * 0.26, CANVAS * 0.76, 48, petals, pal, seed_base + 6)
    else:
        subtle_pal = dict(pal)
        subtle_pal["thread"] = blend(pal["bg"], pal["thread"], 0.40)
        subtle_pal["outline"] = blend(pal["bg"], pal["outline"], 0.35)
        draw_filigree_medallion(d_tile, CANVAS * 0.5, CANVAS * 0.5, 64, subtle_pal)

    img_frieze = Image.new("RGB", (CANVAS, CANVAS))
    draw_cellular_mesh(img_frieze, pal, dense_net=True)
    d_frieze = ImageDraw.Draw(img_frieze)
    for bar_y in (28, CANVAS - 28):
        d_frieze.line([(0, bar_y), (CANVAS, bar_y)], fill=pal["outline"], width=8)
        d_frieze.line([(0, bar_y), (CANVAS, bar_y)], fill=pal["thread"], width=4)
    f_vine = build_vine_curve(0, CANVAS * 0.5, CANVAS, CANVAS * 0.5, 38, 2, 0.0)
    draw_corded_curve(d_frieze, f_vine, pal, width=6, picots=True)

    for k in range(4):
        lx = (k + 0.25) * (CANVAS / 4)
        dir_y = -1 if k % 2 == 0 else 1
        draw_lace_leaf(d_frieze, lx, CANVAS * 0.5, dir_y * 0.78, 48, pal)
        draw_chantilly_scroll(d_frieze, lx + 24, CANVAS * 0.5 + dir_y * 32, 34, dir_y, pal)
    draw_lace_flower(d_frieze, CANVAS * 0.25, CANVAS * 0.5, 52, petals, pal, seed_base + 11)
    draw_lace_flower(d_frieze, CANVAS * 0.75, CANVAS * 0.5, 52, petals, pal, seed_base + 12)

    img_plinth = Image.new("RGB", (CANVAS, CANVAS))
    draw_cellular_mesh(img_plinth, pal, dense_net=False)
    d_plinth = ImageDraw.Draw(img_plinth)

    img_emissive = None
    if variant == 2:
        img_emissive = Image.new("RGB", (CANVAS, CANVAS), (0, 0, 0))
        d_emissive = ImageDraw.Draw(img_emissive)
        glow_col = blend((0, 0, 0), pal["accent"], 0.90)
        for side_x in (42, CANVAS - 42):
            d_emissive.line([(side_x, 36), (side_x, CANVAS - 36)], fill=glow_col, width=8)
            for gy in (96, CANVAS // 2, CANVAS - 96):
                d_emissive.ellipse([side_x - 16, gy - 16, side_x + 16, gy + 16], fill=(255, 245, 215), outline=glow_col, width=4)

    for edge_y, sign in ((56, 1), (CANVAS - 56, -1)):
        d_plinth.line([(0, edge_y + sign * 36), (CANVAS, edge_y + sign * 36)], fill=pal["outline"], width=10)
        d_plinth.line([(0, edge_y + sign * 36), (CANVAS, edge_y + sign * 36)], fill=pal["thread"], width=5)
        scallop_count = 8
        step_x = CANVAS / scallop_count
        for s in range(scallop_count):
            sx = (s + 0.5) * step_x
            sy = edge_y + sign * 12
            draw_lace_flower(d_plinth, sx, sy, 28, 6, pal, seed_base + 20 + s)

    draw_filigree_medallion(d_plinth, CANVAS * 0.5, CANVAS * 0.5, 58, pal)
    draw_chantilly_scroll(d_plinth, CANVAS * 0.24, CANVAS * 0.5, 42, 1, pal)
    draw_chantilly_scroll(d_plinth, CANVAS * 0.76, CANVAS * 0.5, 42, -1, pal)

    if variant == 1:
        img_plinth = apply_side_stained_glass(img_plinth, pal)

    out_tile = img_tile.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out_frieze = img_frieze.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out_plinth = img_plinth.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out_emissive = img_emissive.resize((SIZE, SIZE), Image.Resampling.LANCZOS) if img_emissive else None

    return out_tile, out_frieze, out_plinth, out_emissive, theme, variant

def main():
    os.makedirs(TEX_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(STYLES_JSON), exist_ok=True)
    total_styles = 730
    manifest = []

    print(f"Генерация {total_styles} кружевных и жаккардовых троек...")
    for idx in range(1, total_styles + 1):
        rng = random.Random(2027000 + idx)
        style_name = f"style_{idx:03d}"
        tile_img, frieze_img, plinth_img, emissive_img, theme, variant = render_style_trio(idx, rng)

        tile_img.save(os.path.join(TEX_DIR, f"{style_name}_tile.png"))
        frieze_img.save(os.path.join(TEX_DIR, f"{style_name}_frieze.png"))
        plinth_img.save(os.path.join(TEX_DIR, f"{style_name}_plinth.png"))
        if emissive_img is not None:
            emissive_img.save(os.path.join(TEX_DIR, f"{style_name}_plinth_e.png"))

        manifest.append({"id": idx, "name": style_name, "theme": theme, "plinth_variant": variant})
        if idx % 100 == 0 or idx == total_styles:
            print(f"Готово: {idx}/{total_styles} стилей")

    with open(STYLES_JSON, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    sheet = Image.new("RGBA", (128 * 3 + 32, 132 * 20 + 16), (28, 28, 34, 255))
    for row in range(20):
        s_name = f"style_{row * 35 + 1:03d}"
        for col, kind in enumerate(["tile", "frieze", "plinth"]):
            im = Image.open(f"{TEX_DIR}/{s_name}_{kind}.png").convert("RGBA")
            sheet.paste(im, (col * 136 + 8, row * 132 + 8), im)
    sheet.save("preview_all.png")
    print("Готово! Открой preview_all.png в корне проекта.")

if __name__ == "__main__":
    main()
