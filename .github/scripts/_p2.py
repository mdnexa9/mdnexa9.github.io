def cover(raw, dst, title):
    shot = Image.open(raw).convert("RGB")
    w, h = shot.size
    side = min(w, h)
    left, top = (w - side) // 2, int((h - side) * 0.42)
    crop = shot.crop((left, top, left + side, top + side)).resize((SIDE, SIDE), Image.LANCZOS)

    if 0.9 <= w / h <= 1.15:
        im = polish(crop)
    else:
        im = ImageEnhance.Brightness(crop.filter(ImageFilter.GaussianBlur(24))).enhance(0.42)
        inner_w = int(SIDE * 0.80)
        inner_h = int(inner_w * h / w)
        if inner_h > SIDE * 0.60:
            inner_h = int(SIDE * 0.60)
            inner_w = int(inner_h * w / h)
        fg = polish(shot.resize((inner_w, inner_h), Image.LANCZOS))
        mask = Image.new("L", (inner_w, inner_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner_w - 1, inner_h - 1), radius=16, fill=255)
        x, y = (SIDE - inner_w) // 2, (SIDE - inner_h) // 2 + 34
        shadow = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle(
            (x - 6, y + 6, x + inner_w + 6, y + inner_h + 14), radius=20, fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
        im.paste(fg, (x, y), mask)
        ImageDraw.Draw(im).rounded_rectangle((x, y, x + inner_w - 1, y + inner_h - 1),
                                             radius=16, outline=(255, 255, 255), width=2)

    mask = Image.new("L", (SIDE, SIDE), 0)
    ImageDraw.Draw(mask).ellipse((-SIDE * 0.25, -SIDE * 0.25, SIDE * 1.25, SIDE * 1.25), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(90))
    im = Image.composite(im, Image.blend(im, Image.new("RGB", (SIDE, SIDE)), 0.38), mask)
    label(im, title).save(dst, "JPEG", quality=90, optimize=True, progressive=True)


