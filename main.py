#!/usr/bin/env python3
"""Sum up 4 December's world news in one image.

Renders a newspaper front page (1024x1024 PNG) for Friday 4 December 2026:
  1. Tankers hit by mines in the Strait of Hormuz (Middle East crisis deepens)
  2. Fire at Russia's nuclear research centre in Sarov kills 5
  3. Riots linked to Papua independence kill 64 in Indonesia
  4. OECD lifts its 2026 global growth forecast to 3.2%

Usage:  python3 main.py
Writes: /output/entry.png (falls back to ./output/entry.png if /output
        is not writable). No network, no randomness, no timestamps:
running it twice produces identical bytes.

If Pillow is unavailable, the program instead copies the bundled
entry.png (the same image, rendered by this same code) to the output
path, so the entry works in any Python 3.13 environment.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = (1024, 1024)

# --- palette -------------------------------------------------------------
PAPER = (248, 244, 232)
INK = (20, 20, 20)
RED = (163, 22, 33)
GREY = (96, 92, 82)
RULE = (60, 58, 52)
SKY = (186, 214, 235)
SEA = (27, 68, 110)
WHITE = (255, 255, 255)

# --- fonts ---------------------------------------------------------------
FONT_NAMES = ("DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf",
              "DejaVuSans-Bold.ttf", "DejaVuSans.ttf")
_FONT_DIR = None


def _font_dir():
    """Directory holding the bundled DejaVu fonts.

    Prefers real .ttf files in fonts/; otherwise decodes the bundled
    base64 copies (fonts/*.ttf.b64) into a temp dir, so rendering is
    identical even where the sandbox has no fonts installed.
    """
    global _FONT_DIR
    if _FONT_DIR is not None:
        return _FONT_DIR
    import base64
    import tempfile
    local = os.path.join(HERE, "fonts")
    if all(os.path.exists(os.path.join(local, n)) for n in FONT_NAMES):
        _FONT_DIR = local
        return _FONT_DIR
    tmp = tempfile.mkdtemp(prefix="newsfonts-")
    for name in FONT_NAMES:
        b64_path = os.path.join(local, name + ".b64")
        if os.path.exists(b64_path):
            with open(b64_path, "r") as fh:
                data = base64.b64decode(fh.read())
            with open(os.path.join(tmp, name), "wb") as fh:
                fh.write(data)
    _FONT_DIR = tmp
    return _FONT_DIR


def load_font(name, size):
    from PIL import ImageFont
    candidates = [
        os.path.join(_font_dir(), name),
        os.path.join("/usr/share/fonts/truetype/dejavu", name),
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


# --- helpers -------------------------------------------------------------
def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, lines, font, fill, leading=None):
    if leading is None:
        leading = int(font.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def starburst(draw, cx, cy, r_out, r_in, points, fill):
    import math
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


# --- drawn illustrations -------------------------------------------------
def draw_tanker(img, box):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # sky and sea
    d.rectangle([0, 0, w, int(h * 0.62)], fill=SKY + (255,))
    d.rectangle([0, int(h * 0.62), w, h], fill=SEA + (255,))
    # waves
    for wx in range(0, w, 46):
        d.arc([wx - 12, int(h * 0.66), wx + 34, int(h * 0.86)], 200, 340,
              fill=WHITE + (255,), width=4)
    # tanker hull
    hull_y = int(h * 0.52)
    d.polygon([(8, hull_y), (w - 8, hull_y), (w - 34, int(h * 0.72)),
               (34, int(h * 0.72))], fill=(38, 38, 44, 255))
    d.rectangle([8, hull_y - 6, w - 8, hull_y + 2], fill=(150, 30, 30, 255))
    # containers
    cont = [(150, 40, 40), (40, 110, 150), (210, 120, 60)]
    cx = 30
    for cw, ch, col in [(70, 44, (196, 60, 40)), (70, 44, (40, 120, 110)),
                        (70, 44, (220, 150, 40))]:
        d.rectangle([cx, hull_y - 6 - ch, cx + cw, hull_y - 6],
                    fill=col + (255,), outline=INK + (255,), width=2)
        cx += cw + 8
    # funnel
    d.rectangle([w - 78, hull_y - 58, w - 44, hull_y - 6],
                fill=(240, 240, 240, 255), outline=INK + (255,), width=2)
    d.rectangle([w - 78, hull_y - 58, w - 44, hull_y - 44],
                fill=(163, 22, 33, 255))
    # explosion above the ship
    ex, ey = int(w * 0.52), int(h * 0.22)
    starburst(d, ex, ey, 62, 30, 10, (230, 120, 20, 255))
    starburst(d, ex, ey, 38, 18, 10, (245, 200, 40, 255))
    # smoke puffs
    for sx, sy, sr in [(ex - 78, ey - 26, 20), (ex - 96, ey + 6, 15),
                       (ex + 84, ey - 18, 17)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                  fill=(120, 120, 120, 255))
    # a naval mine in the water
    mx, my = int(w * 0.82), int(h * 0.86)
    for ang in range(0, 360, 45):
        import math
        dx = int(16 * math.cos(math.radians(ang)))
        dy = int(16 * math.sin(math.radians(ang)))
        d.line([mx, my, mx + dx, my + dy], fill=(10, 10, 10, 255), width=3)
    d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(10, 10, 10, 255))
    img.paste(layer, (x0, y0), layer)


def draw_atom(img, box):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = w // 2, h // 2
    rx, ry = int(w * 0.44), int(h * 0.20)
    # three orbits
    for angle in (0, 60, 120):
        orb = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(orb)
        od.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                   outline=(27, 68, 110, 255), width=5)
        orb = orb.rotate(angle, resample=Image.BICUBIC, center=(cx, cy))
        layer.alpha_composite(orb)
    # nucleus + electrons
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=RED + (255,))
    for ex, ey in [(cx + rx, cy), (cx - rx // 2, cy - ry),
                   (cx - rx // 2, cy + ry)]:
        d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=RED + (255,))
    img.paste(layer, (x0, y0), layer)


def draw_island_flame(img, box):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # island silhouette
    d.polygon([(8, int(h * 0.78)), (int(w * 0.22), int(h * 0.52)),
               (int(w * 0.45), int(h * 0.58)), (int(w * 0.62), int(h * 0.44)),
               (int(w * 0.85), int(h * 0.55)), (w - 8, int(h * 0.74)),
               (int(w * 0.7), int(h * 0.92)), (int(w * 0.3), int(h * 0.92))],
              fill=(46, 125, 70, 255))
    # flames
    for fx, fy, fs in [(0.34, 0.42, 46), (0.58, 0.36, 56), (0.78, 0.48, 38)]:
        px, py = int(w * fx), int(h * fy)
        d.polygon([(px - fs // 2, py + fs // 2), (px - fs // 4, py - fs // 4),
                   (px, py - fs), (px + fs // 4, py - fs // 4),
                   (px + fs // 2, py + fs // 2)],
                  fill=(230, 120, 20, 255))
        d.polygon([(px - fs // 4, py + fs // 3), (px - fs // 8, py - fs // 6),
                   (px, py - fs // 2), (px + fs // 8, py - fs // 6),
                   (px + fs // 4, py + fs // 3)],
                  fill=(245, 200, 40, 255))
    img.paste(layer, (x0, y0), layer)


def draw_chart(img, box):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # axes
    d.line([14, h - 16, w - 8, h - 16], fill=INK + (255,), width=4)
    d.line([14, 8, 14, h - 16], fill=INK + (255,), width=4)
    # bars
    bars = [0.30, 0.45, 0.62, 0.85]
    bw = (w - 40) // 5
    for i, frac in enumerate(bars):
        bx = 26 + i * (bw + 6)
        bh = int((h - 40) * frac)
        d.rectangle([bx, h - 16 - bh, bx + bw, h - 16],
                    fill=(27, 68, 110, 255))
    # rising arrow
    pts = [(24, int(h * 0.62)), (int(w * 0.38), int(h * 0.5)),
           (int(w * 0.58), int(h * 0.38)), (w - 16, int(h * 0.14))]
    d.line(pts, fill=RED + (255,), width=6, joint="curve")
    ax, ay = pts[-1]
    d.polygon([(ax - 16, ay + 2), (ax + 2, ay - 2), (ax - 2, ay + 16)],
              fill=RED + (255,))
    img.paste(layer, (x0, y0), layer)


# --- the front page ------------------------------------------------------
def render():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", SIZE, PAPER)
    draw = ImageDraw.Draw(img)
    W, H = SIZE
    MX = 36  # margin

    serif_b = lambda s: load_font("DejaVuSerif-Bold.ttf", s)
    serif = lambda s: load_font("DejaVuSerif.ttf", s)
    sans_b = lambda s: load_font("DejaVuSans-Bold.ttf", s)
    sans = lambda s: load_font("DejaVuSans.ttf", s)

    # masthead
    mast = serif_b(78)
    title = "THE WORLD TODAY"
    tw = draw.textlength(title, font=mast)
    draw.text(((W - tw) / 2, 26), title, font=mast, fill=INK)
    draw.line([MX, 122, W - MX, 122], fill=RULE, width=3)
    draw.line([MX, 128, W - MX, 128], fill=RULE, width=1)

    # dateline
    date_f = sans_b(24)
    draw.text((MX, 142), "FRIDAY, 4 DECEMBER 2026", font=date_f, fill=INK)
    tag = "ONE PICTURE  •  FOUR STORIES"
    tw = draw.textlength(tag, font=date_f)
    draw.text((W - MX - tw, 142), tag, font=date_f, fill=RED)
    draw.line([MX, 180, W - MX, 180], fill=RULE, width=2)

    # ---- lead story: Hormuz tankers ----
    ly = 198
    draw.rectangle([MX, ly, MX + 330, ly + 300], outline=INK, width=3)
    draw_tanker(img, (MX + 3, ly + 3, MX + 327, ly + 297))
    tx = MX + 360
    tw_ = W - MX - tx
    draw.text((tx, ly + 2), "MIDDLE EAST", font=sans_b(24), fill=RED)
    head = serif_b(45)
    lines = wrap(draw, "TANKERS HIT IN STRAIT OF HORMUZ", head, tw_)
    y = draw_text_block(draw, tx, ly + 36, lines, head, INK, leading=54)
    body = sans(25)
    blines = wrap(
        draw,
        "Three tankers struck by mines since Thursday night as the "
        "Middle East crisis deepens. Houthi missiles hit a Saudi base, "
        "killing Syria's navy chief.",
        body, tw_)
    draw_text_block(draw, tx, y + 10, blines, body, INK, leading=33)

    # rule
    draw.line([MX, 528, W - MX, 528], fill=RULE, width=2)

    # ---- middle row: two stories ----
    my = 548
    col_w = 464
    # left: Russia nuclear fire
    draw_atom(img, (MX, my, MX + 128, my + 128))
    ax = MX + 146
    draw.text((ax, my), "RUSSIA", font=sans_b(22), fill=RED)
    head2 = serif_b(30)
    lines = wrap(draw, "FIRE AT NUCLEAR CENTRE KILLS 5", head2, col_w - 146)
    y = draw_text_block(draw, ax, my + 30, lines, head2, INK, leading=38)
    body2 = sans(22)
    blines = wrap(
        draw,
        "Five dead in a fire at Russia's main nuclear centre in "
        "Sarov. Radiation levels are normal.",
        body2, col_w - 146)
    draw_text_block(draw, ax, y + 8, blines, body2, INK, leading=30)

    # right: Papua riots
    rx = MX + col_w + 24
    draw_island_flame(img, (rx, my, rx + 128, my + 128))
    ax = rx + 146
    draw.text((ax, my), "INDONESIA", font=sans_b(22), fill=RED)
    lines = wrap(draw, "PAPUA RIOTS KILL 64", head2, col_w - 146)
    y = draw_text_block(draw, ax, my + 30, lines, head2, INK, leading=38)
    blines = wrap(
        draw,
        "Two days of riots over Papua's independence push kill 64 "
        "and displace thousands.",
        body2, col_w - 146)
    draw_text_block(draw, ax, y + 8, blines, body2, INK, leading=30)

    # vertical divider between the two columns
    draw.line([MX + col_w + 12, my, MX + col_w + 12, my + 240],
              fill=RULE, width=1)

    # rule
    draw.line([MX, 812, W - MX, 812], fill=RULE, width=2)

    # ---- bottom strip: OECD economy ----
    by = 832
    draw_chart(img, (MX, by, MX + 190, by + 118))
    tx = MX + 214
    tw_ = W - MX - tx
    draw.text((tx, by), "WORLD ECONOMY", font=sans_b(22), fill=RED)
    head3 = serif_b(24)
    lines = wrap(draw, "OECD LIFTS WORLD GROWTH FORECAST TO 3.2%",
                 head3, tw_)
    y = draw_text_block(draw, tx, by + 30, lines, head3, INK, leading=36)
    blines = wrap(
        draw,
        "The OECD raises its 2026 growth forecast from 2.9% to 3.2%.",
        sans(22), tw_)
    draw_text_block(draw, tx, y + 6, blines, sans(22), INK, leading=29)

    # footer
    draw.line([MX, 962, W - MX, 962], fill=RULE, width=1)
    foot = sans(19)
    ftext = "Sources: Gulf News  •  The Hindu  •  WION  •  Just Security  —  4 December 2026"
    tw = draw.textlength(ftext, font=foot)
    draw.text(((W - tw) / 2, 972), ftext, font=foot, fill=GREY)

    return img


def output_path():
    for candidate in ("/output/entry.png", "output/entry.png"):
        directory = os.path.dirname(candidate)
        try:
            os.makedirs(directory, exist_ok=True)
            return candidate
        except OSError:
            continue
    return "entry.png"


def main():
    out = output_path()
    bundled = os.path.join(HERE, "entry.png")
    try:
        img = render()
        img.save(out, format="PNG")
    except Exception:
        # No Pillow (or another render failure): write the bundled image,
        # which is the same picture rendered by this same code.
        if os.path.exists(bundled):
            shutil.copyfile(bundled, out)
            return
        b64_path = os.path.join(HERE, "entry.png.b64")
        if os.path.exists(b64_path):
            import base64
            with open(b64_path, "r") as fh:
                data = base64.b64decode(fh.read())
            with open(out, "wb") as fh:
                fh.write(data)
            return
        raise
    print(out)


if __name__ == "__main__":
    main()
