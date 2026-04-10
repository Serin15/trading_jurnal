from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


SIZE = 1024
BG = "#081018"
ACCENT = "#00F08A"
ACCENT_2 = "#16C7FF"
ACCENT_3 = "#7AF7C1"
PAPER = "#EAF7F2"


def rounded_rect(draw, xy, radius, fill):
    draw.rounded_rectangle(xy, radius=radius, fill=fill)


def main() -> None:
    root = Path(__file__).resolve().parent
    assets = root / "assets"
    assets.mkdir(exist_ok=True)

    img = Image.new("RGBA", (SIZE, SIZE), BG)
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)

    rounded_rect(g, (92, 92, 932, 932), 210, (8, 19, 31, 255))
    rounded_rect(g, (128, 128, 896, 896), 180, (10, 28, 41, 255))

    # Outer glow arcs
    g.arc((120, 120, 904, 904), start=220, end=28, fill=ACCENT_2, width=28)
    g.arc((150, 150, 874, 874), start=212, end=36, fill=ACCENT, width=14)

    # Journal page block
    rounded_rect(g, (250, 210, 770, 842), 92, (234, 247, 242, 245))
    rounded_rect(g, (290, 250, 730, 802), 72, (246, 252, 249, 255))

    # Accent page edge
    rounded_rect(g, (690, 250, 730, 802), 20, (22, 199, 255, 255))

    # Chart bars / candles
    rounded_rect(g, (360, 560, 412, 712), 20, (9, 16, 22, 255))
    rounded_rect(g, (444, 496, 496, 712), 20, (0, 240, 138, 255))
    rounded_rect(g, (528, 430, 580, 712), 20, (22, 199, 255, 255))
    rounded_rect(g, (612, 356, 664, 712), 20, (122, 247, 193, 255))

    # Chart line arrow
    g.line((356, 470, 452, 430, 540, 360, 642, 280), fill=ACCENT, width=30, joint="curve")
    g.polygon([(642, 280), (612, 286), (650, 242), (682, 300)], fill=ACCENT)

    # Journal lines
    for y in (328, 382, 436):
        g.rounded_rectangle((350, y, 610, y + 18), radius=9, fill=(14, 32, 46, 180))

    # Spine / TJ monogram accent
    rounded_rect(g, (214, 250, 260, 802), 22, (0, 240, 138, 255))
    rounded_rect(g, (214, 250, 770, 290), 18, (0, 240, 138, 255))

    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img, glow)

    crisp = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(crisp)
    rounded_rect(d, (92, 92, 932, 932), 210, (7, 18, 29, 255))
    rounded_rect(d, (128, 128, 896, 896), 180, (10, 28, 41, 255))
    d.arc((120, 120, 904, 904), start=220, end=28, fill=ACCENT_2, width=28)
    d.arc((150, 150, 874, 874), start=212, end=36, fill=ACCENT, width=14)
    rounded_rect(d, (250, 210, 770, 842), 92, (234, 247, 242, 245))
    rounded_rect(d, (290, 250, 730, 802), 72, (246, 252, 249, 255))
    rounded_rect(d, (690, 250, 730, 802), 20, (22, 199, 255, 255))
    for y in (328, 382, 436):
        d.rounded_rectangle((350, y, 610, y + 18), radius=9, fill=(14, 32, 46, 180))
    rounded_rect(d, (360, 560, 412, 712), 20, (9, 16, 22, 255))
    rounded_rect(d, (444, 496, 496, 712), 20, (0, 240, 138, 255))
    rounded_rect(d, (528, 430, 580, 712), 20, (22, 199, 255, 255))
    rounded_rect(d, (612, 356, 664, 712), 20, (122, 247, 193, 255))
    d.line((356, 470, 452, 430, 540, 360, 642, 280), fill=ACCENT, width=30, joint="curve")
    d.polygon([(642, 280), (612, 286), (650, 242), (682, 300)], fill=ACCENT)
    rounded_rect(d, (214, 250, 260, 802), 22, (0, 240, 138, 255))
    rounded_rect(d, (214, 250, 770, 290), 18, (0, 240, 138, 255))

    img = Image.alpha_composite(img, crisp)

    png_path = assets / "trading-journal-logo.png"
    ico_path = assets / "trading-journal.ico"
    img.save(png_path)

    icon = img.resize((256, 256), Image.LANCZOS)
    icon.save(ico_path, sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])


if __name__ == "__main__":
    main()
