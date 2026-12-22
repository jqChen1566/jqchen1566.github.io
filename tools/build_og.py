import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "og-home.png"
FONT_DIR = Path(r"C:\Windows\Fonts")

W, H = 1200, 630


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bezier(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
        y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
        pts.append((x, y))
    return pts


def rotate(points, angle_deg, origin):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    ox, oy = origin
    return [(ox + x * ca - y * sa, oy + x * sa + y * ca) for x, y in points]


def ellipse_points(rx, ry, angle_deg, origin, n=160):
    base = [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return rotate(base, angle_deg, origin)


def main():
    bg_a, bg_b = (11, 22, 38), (16, 38, 58)
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        c = lerp(bg_a, bg_b, y / (H - 1))
        for x in range(W):
            px[x, y] = c

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    draw.rounded_rectangle((28, 28, W - 28, H - 28), radius=32, outline=(36, 74, 96, 255), width=2)

    cx, cy = 958, 315

    dashed_r = 214
    for i in range(0, 360, 9):
        start = i
        draw.arc((cx - dashed_r, cy - dashed_r, cx + dashed_r, cy + dashed_r), start=start, end=start + 3, fill=(45, 212, 191, 90), width=2)

    for rx, ry, ang, alpha in ((232, 80, -28, 92), (232, 80, 32, 70)):
        pts = ellipse_points(rx, ry, ang, (cx, cy))
        draw.line(pts + [pts[0]], fill=(45, 212, 191, alpha), width=2, joint="curve")

    scale = 1.9
    half1 = bezier((0, 0), (24 * scale, -34 * scale), (22 * scale, -86 * scale), (0, -114 * scale))
    half2 = bezier((0, -114 * scale), (-22 * scale, -86 * scale), (-24 * scale, -34 * scale), (0, 0))
    petal = half1 + half2[1:]
    for ang in range(0, 360, 60):
        pts = rotate(petal, ang, (cx, cy))
        draw.polygon(pts, fill=(45, 212, 191, 34))
        draw.line(pts + [pts[0]], fill=(45, 212, 191, 150), width=2)

    draw.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=(45, 212, 191, 235))
    draw.ellipse((cx + 154 - 8, cy - 92 - 8, cx + 154 + 8, cy - 92 + 8), fill=(147, 197, 253, 255))
    draw.ellipse((cx - 180 - 6, cy + 68 - 6, cx - 180 + 6, cy + 68 + 6), fill=(45, 212, 191, 230))
    draw.ellipse((cx + 122 - 5, cy + 142 - 5, cx + 122 + 5, cy + 142 + 5), fill=(45, 212, 191, 190))

    img = Image.alpha_composite(img.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(img)

    f_overline = font("segoeuib.ttf", 20)
    f_name = font("georgiab.ttf", 86)
    f_cn = font("msyhbd.ttc", 34)
    f_affil = font("segoeui.ttf", 25)
    f_sub = font("segoeui.ttf", 22)
    f_sub_b = font("segoeuib.ttf", 22)
    f_tag = font("segoeuib.ttf", 22)
    f_link = font("segoeuib.ttf", 24)
    f_small = font("segoeui.ttf", 20)

    ink = (241, 245, 249)
    secondary = (148, 163, 184)
    teal = (45, 212, 191)

    draw.rounded_rectangle((64, 54, 114, 60), radius=3, fill=teal)
    draw.text((64, 96), "UNDERGRADUATE RESEARCHER · COMPUTATIONAL CHEMISTRY", font=f_overline, fill=teal, anchor="ls")

    name = "Jianqi Chen"
    draw.text((64, 198), name, font=f_name, fill=ink, anchor="ls")
    name_w = draw.textlength(name, font=f_name)
    draw.text((64 + name_w + 24, 192), "陈建棋", font=f_cn, fill=teal, anchor="ls")

    draw.text((64, 248), "College of Chemistry and Materials Science, Jinan University", font=f_affil, fill=(203, 213, 225), anchor="ls")
    draw.text((64, 286), "Li Group", font=f_sub_b, fill=teal, anchor="ls")
    li_w = draw.textlength("Li Group", font=f_sub_b)
    draw.text((64 + li_w, 286), " · Prof. Juan Li", font=f_sub, fill=secondary, anchor="ls")

    tags = [
        "Lanthanides, actinides & heavy elements",
        "Cheminformatics",
        "Transition-metal catalysis",
    ]
    y = 330
    for tag in tags:
        tw = draw.textlength(tag, font=f_tag)
        box = (64, y, 64 + int(tw) + 40, y + 42)
        draw.rounded_rectangle(box, radius=21, fill=(45, 212, 191, 28), outline=(45, 212, 191, 100), width=2)
        draw.text((64 + 20, y + 11), tag, font=f_tag, fill=teal)
        y += 54

    draw.text((64, 556), "jqchen1566.github.io", font=f_link, fill=teal, anchor="ls")
    url_w = draw.textlength("jqchen1566.github.io", font=f_link)
    draw.text((64 + url_w + 22, 556), "ORCID 0009-0007-4731-6044", font=f_small, fill=secondary, anchor="ls")

    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"written {OUT} {OUT.stat().st_size} bytes")


main()
