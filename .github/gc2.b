    glow(im, [gx - 110, gy - 110, gx + 110, gy + 110], (255, 190, 110), blur=46, alpha=90)
    d = ImageDraw.Draw(im)
    d.ellipse([gx - 34, gy - 34, gx + 34, gy + 34], fill=(38, 26, 34), outline=(120, 82, 56), width=5)
    d.ellipse([gx + 22, gy - 10, gx + 44, gy + 12], fill=(255, 210, 140))

    # hooded figure in the dark
    px, py = 720, 720
    glow(im, [px - 120, py - 120, px + 120, py + 120], (60, 220, 200), blur=48, alpha=70)
    d = ImageDraw.Draw(im)
    d.ellipse([px - 58, py + 26, px + 58, py + 62], fill=(0, 0, 0))
    d.polygon([(px, py - 72), (px + 62, py + 28), (px + 36, py + 56),
               (px - 36, py + 56), (px - 62, py + 28)], fill=(28, 130, 124))
    d.line([(px, py - 72), (px + 62, py + 28), (px + 36, py + 56),
            (px - 36, py + 56), (px - 62, py + 28), (px, py - 72)],
           fill=(160, 250, 240), width=5)
    d.ellipse([px - 23, py - 46, px + 23, py + 2], fill=(7, 12, 22))
    d.ellipse([px - 13, py - 28, px - 3, py - 16], fill=(180, 253, 255))
    d.ellipse([px + 3, py - 28, px + 13, py - 16], fill=(180, 253, 255))

    # sigil
    sx, sy = 400, 620
    glow(im, [sx - 80, sy - 80, sx + 80, sy + 80], (56, 232, 255), blur=34, alpha=120)
    d = ImageDraw.Draw(im)
    d.polygon([(sx, sy - 34), (sx + 24, sy), (sx, sy + 34), (sx - 24, sy)], fill=(180, 250, 255),
              outline=(56, 232, 255))

    # vignette
    vg = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(vg)
    vd.ellipse([-W * 0.35, -H * 0.55, W * 1.35, H * 1.55], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    dark.putalpha(Image.eval(vg, lambda v: int((255 - v) * 0.72)))
    im.alpha_composite(dark)

    # title
    d = ImageDraw.Draw(im)
    f1 = font(150)
    tw = d.textlength('GLOAM', font=f1)
    tx, ty = (W - tw) / 2, 96
    for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4)):
        d.text((tx + dx, ty + dy), 'GLOAM', font=f1, fill=(30, 160, 170))
    d.text((tx, ty), 'GLOAM', font=f1, fill=(226, 253, 255))
    f2 = font(32)
    sub = 'THREE FLOORS  ·  TWO SIGILS  ·  NO FOOTSTEPS'
    sw = d.textlength(sub, font=f2)
    d.text(((W - sw) / 2, 274), sub, font=f2, fill=(120, 200, 214))

    # bottom label
    f3 = font(30)
    d.rectangle([78, 800, 78 + 330, 804], fill=(56, 232, 255))
    d.text((82, 814), 'A FREE STEALTH GAME', font=f3, fill=(150, 214, 226))

    out = im.convert('RGB')
    out.resize((480, 360), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else 'cover.jpg',
                                               quality=86, optimize=True)


if __name__ == '__main__':
    main()
