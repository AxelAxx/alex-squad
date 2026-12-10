"""Render the XR Squad card pack: one trading card per agent, the pack wrapper and a hero image.

Card facts are read from the repo, not typed here:
  - name, model, effort, color  -> plugins/squad-unity-xr/agents/<name>.md frontmatter
  - role, "writes code"         -> the agent table in README.md
  - sprites and animations      -> assets/squad/manifest.json
Only the two short sentences per card and the pack wording live in cards.json.

Usage (from the repo root):  python tools/cards/make_cards.py
Needs Pillow. Fonts default to Windows system fonts; set CARD_FONT_DIR to use another folder
that has the same file names, or edit FONTS below.
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "cards")
FONT_DIR = os.environ.get("CARD_FONT_DIR", "C:/Windows/Fonts")
FONTS = {"display": ("bahnschrift.ttf", "Bold Condensed"), "label": ("bahnschrift.ttf", "Bold SemiCondensed"),
         "body": ("segoeui.ttf", None), "title": ("seguibli.ttf", None)}
W, H, SS = 750, 1050, 2
NAVY, INK, PAPER, MUTED = (21, 19, 45), (24, 22, 48), (243, 240, 255), (169, 163, 214)
COLORS = {"purple": (139, 92, 246), "red": (239, 68, 68), "orange": (249, 115, 22), "cyan": (6, 182, 212), "green": (34, 197, 94)}
CFG = json.load(open(os.path.join(os.path.dirname(__file__), "cards.json"), encoding="utf-8"))


def font(kind, size):
    name, var = FONTS[kind]
    f = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    if var:
        f.set_variation_by_name(var)
    return f


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- facts from the repo ----------
def frontmatter(agent):
    text = open(os.path.join(ROOT, "plugins", "squad-unity-xr", "agents", agent + ".md"), encoding="utf-8").read()
    block = text.split("---")[1]
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^(\w+):\s*(.+)$", block, re.M)}


def readme_table():
    rows = {}
    for line in open(os.path.join(ROOT, "README.md"), encoding="utf-8"):
        m = re.match(r"\|\s*(xr-[\w-]+)\s*\|\s*(.+?)\s*\|\s*(\w+)\s*/\s*(\w+)\s*\|\s*(.+?)\s*\|", line)
        if m:
            rows[m.group(1)] = {"role": m.group(2), "model": m.group(3), "effort": m.group(4), "code": m.group(5)}
    return rows


def facts():
    table = readme_table()
    manifest = json.load(open(os.path.join(ROOT, "assets", "squad", "manifest.json"), encoding="utf-8"))
    out = {}
    for i, agent in enumerate(CFG["order"]):
        fm = frontmatter(agent)
        row = table[agent]
        assert fm["name"] == agent
        assert (fm["model"], fm["effort"]) == (row["model"], row["effort"]), f"README and frontmatter disagree for {agent}"
        writes = any(t.strip() in ("Edit", "Write") for t in fm["tools"].split(","))
        assert writes == row["code"].lower().startswith("yes"), f"'writes code' disagrees with tools for {agent}"
        sprites = manifest["agents"][agent]
        work = sprites["animations"]["work"]
        out[agent] = {"no": i + 1, "name": agent, "role": row["role"], "model": fm["model"], "effort": fm["effort"],
                      "code": "yes" if writes else ("runs commands" if "Bash" in fm["tools"] and "run" in row["code"].lower() else "no"),
                      "color": COLORS[fm["color"]], "awake": os.path.join(ROOT, "assets", "squad", sprites["awake"]),
                      "sheet": os.path.join(ROOT, "assets", "squad", work["sheet"]), "frames": work["frames"],
                      "frame_ms": work["frame_ms"], **CFG["cards"][agent]}
    return out


# ---------- drawing helpers ----------
def gradient(size, top, bottom):
    w, h = size
    g = Image.new("RGB", (1, h))
    for y in range(h):
        g.putpixel((0, y), mix(top, bottom, y / max(1, h - 1)))
    return g.resize((w, h))


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius, fill=255)
    return m


def fit(draw, text, kind, max_w, size, min_size=14):
    while size > min_size and draw.textlength(text, font=font(kind, size)) > max_w:
        size -= 1
    f = font(kind, size)
    assert draw.textlength(text, font=f) <= max_w, f"text does not fit: {text!r}"
    return f


def wrap(draw, text, f, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    assert all(draw.textlength(l, font=f) <= max_w for l in lines), f"word too long: {text!r}"
    return lines


def sprite(path, scale, frame=None):
    im = Image.open(path).convert("RGBA")
    if frame is not None:
        im = im.crop((32 * frame, 0, 32 * frame + 32, 32))
    return im.resize((32 * scale, 32 * scale), Image.NEAREST)      # integer scale, nearest only


def art_window(size, color):
    """VR room: dark-to-colour gradient, a floor grid in perspective and a soft glow."""
    w, h = size
    im = gradient(size, mix(NAVY, color, 0.18), mix(color, (201, 168, 253), 0.45))
    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w * 0.2, h * 0.08, w * 0.8, h * 0.92], fill=(255, 255, 255, 70))
    im = Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(w * 0.08))).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")                                  # RGBA draw on an RGB image blends
    horizon = int(h * 0.62)
    for i in range(1, 9):                                           # floor lines get closer near the horizon
        y = horizon + int((h - horizon) * (i / 8) ** 1.8)
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 60), width=SS)
    for i in range(-8, 9):
        d.line([(w / 2 + i * w * 0.05, horizon), (w / 2 + i * w * 0.2, h)], fill=(255, 255, 255, 60), width=SS)
    for y in range(0, horizon, 6 * SS):                             # faint scanlines above the floor
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 14), width=SS)
    return im.convert("RGBA")


ART = (44, 118, 706, 548)


def card_base(a):
    """Everything except the sprite, at final size."""
    c = a["color"]
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    frame = gradient((W * SS, H * SS), mix(c, (255, 255, 255), 0.25), mix(c, NAVY, 0.45)).convert("RGBA")
    big.paste(frame, (0, 0), rounded_mask((W * SS, H * SS), 44 * SS))
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([16 * SS, 16 * SS, (W - 16) * SS, (H - 16) * SS], 30 * SS, fill=NAVY)
    x0, y0, x1, y1 = [v * SS for v in ART]
    win = art_window((x1 - x0, y1 - y0), c)
    big.paste(win, (x0, y0), rounded_mask(win.size, 18 * SS))
    d.rounded_rectangle([x0, y0, x1, y1], 18 * SS, outline=(233, 228, 255), width=4 * SS)
    d.rounded_rectangle([44 * SS, 562 * SS, 706 * SS, 612 * SS], 12 * SS, fill=c)
    d.rounded_rectangle([44 * SS, 626 * SS, 706 * SS, 902 * SS], 18 * SS, fill=PAPER)
    for i in range(3):
        px = 44 + i * 224
        d.rounded_rectangle([px * SS, 916 * SS, (px + 214) * SS, 984 * SS], 14 * SS, fill=(36, 31, 71), outline=mix(c, NAVY, 0.3), width=2 * SS)
    d.ellipse([40 * SS, 34 * SS, 104 * SS, 98 * SS], fill=c)
    im = big.reduce(SS)
    d = ImageDraw.Draw(im)
    L = CFG["labels"]
    # header
    num = f"{a['no']:02d}"
    f = font("display", 40)
    d.text((72, 67), num, font=f, fill=NAVY, anchor="mm")
    f = fit(d, a["name"].upper(), "display", 440, 62)
    d.text((120, 66), a["name"].upper(), font=f, fill="white", anchor="lm")
    f = font("label", 20)
    d.text((706, 66), f"{num}/{len(CFG['order']):02d}", font=f, fill=MUTED, anchor="rm")
    # role banner
    f = fit(d, a["role"].upper(), "label", 630, 28)
    d.text((375, 588), a["role"].upper(), font=f, fill=NAVY, anchor="mm")
    # text panel
    dark = mix(a["color"], NAVY, 0.55)
    fb = font("body", 27)
    blocks = [(L[key], wrap(d, a[key], fb, 618)) for key in ("when", "delivers")]
    total = sum(30 + 35 * len(lines) for _, lines in blocks) + 18 * (len(blocks) - 1)
    assert total <= 902 - 626 - 28, f"text overflows the panel on {a['name']}: {total}"
    y = 626 + (902 - 626 - total) // 2 - 2
    for label, lines in blocks:
        d.text((66, y), label, font=font("label", 21), fill=dark)
        y += 30
        for line in lines:
            d.text((66, y), line, font=fb, fill=INK)
            y += 35
        y += 18
    # stat pills
    for i, (key, val) in enumerate((("model", a["model"]), ("effort", a["effort"]), ("code", a["code"]))):
        cx = 44 + i * 224 + 107
        d.text((cx, 934), L[key], font=font("label", 16), fill=MUTED, anchor="mm")
        shown = (CFG.get("model_labels", {}).get(val, val) if key == "model" else val).upper()
        f = fit(d, shown, "display", 196, 32)
        d.text((cx, 962), shown, font=f, fill="white", anchor="mm")
    # footer
    f = font("label", 18)
    d.text((48, 1010), f"{CFG['title']} · {CFG['subtitle']} · {CFG['series']}", font=f, fill=MUTED, anchor="lm")
    d.text((702, 1010), "squad-unity-xr", font=f, fill=MUTED, anchor="rm")
    return im


SCALE = 12


def place_sprite(card, spr):
    x = (W - spr.width) // 2
    y = ART[3] - spr.height - 14
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([x + 60, ART[3] - 40, x + spr.width - 60, ART[3] - 12], fill=(10, 8, 30, 90))
    card.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
    card.alpha_composite(spr, (x, y))
    return card


def render_card(a):
    return place_sprite(card_base(a), sprite(a["awake"], SCALE))


def render_card_gif(a, path):
    base = card_base(a)
    frames = []
    for i in range(a["frames"]):
        fr = place_sprite(base.copy(), sprite(a["sheet"], SCALE, i)).reduce(2)     # box filter: sprite stays pixel-exact at x6
        bg = Image.new("RGB", fr.size, (255, 255, 255))
        bg.paste(fr, (0, 0), fr)
        frames.append(bg)
    pal = frames[0].quantize(colors=160, method=Image.MEDIANCUT, dither=Image.NONE)
    q = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=a["frame_ms"], loop=0, optimize=False)


# ---------- pack ----------
def render_pack(all_facts):
    lilac, violet, deep = (167, 139, 250), (109, 40, 217), (49, 22, 110)
    body = gradient((W * SS, H * SS), lilac, deep).convert("RGBA")
    shine = Image.new("RGBA", body.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    for off, wid, alpha in ((-200, 150, 46), (260, 60, 30), (520, 220, 40), (980, 90, 26)):
        sd.polygon([(off * SS, H * SS), ((off + wid) * SS, H * SS), ((off + wid + 520) * SS, 0), ((off + 520) * SS, 0)], fill=(255, 255, 255, alpha))
    big = Image.alpha_composite(body, shine.filter(ImageFilter.GaussianBlur(10 * SS))).convert("RGB")
    mask = Image.new("L", big.size, 0)
    md = ImageDraw.Draw(mask)
    tooth, n = 15, 25
    step = W / n
    pts = [(0, tooth * SS)]
    for i in range(n):                                              # crimped (zig-zag) top edge
        pts += [((i + 0.5) * step * SS, 0), ((i + 1) * step * SS, tooth * SS)]
    pts += [(W * SS, (H - tooth) * SS)]
    for i in range(n, 0, -1):                                       # and bottom edge
        pts += [((i - 0.5) * step * SS, H * SS), ((i - 1) * step * SS, (H - tooth) * SS)]
    md.polygon(pts, fill=255)
    d = ImageDraw.Draw(big, "RGBA")
    for band_y, edge in ((0, 78), (H - 78, H - 78)):                # heat-seal bands
        for x in range(0, W, 8):
            d.line([(x * SS, band_y * SS), (x * SS, (band_y + 78) * SS)], fill=(255, 255, 255, 46), width=2 * SS)
        d.line([(0, edge * SS), (W * SS, edge * SS)], fill=(30, 12, 70, 110), width=2 * SS)
    # display window for the squad
    wx0, wy0, wx1, wy1 = 46, 520, 704, 778
    win = art_window(((wx1 - wx0) * SS, (wy1 - wy0) * SS), (139, 92, 246))
    big.paste(win, (wx0 * SS, wy0 * SS), rounded_mask(win.size, 26 * SS))
    d.rounded_rectangle([wx0 * SS, wy0 * SS, wx1 * SS, wy1 * SS], 26 * SS, outline=(255, 255, 255), width=5 * SS)
    # starburst badge
    import math
    cx, cy, r1, r2 = 600, 438, 92, 74
    star = [((cx + (r1 if i % 2 == 0 else r2) * math.cos(i * math.pi / 14)) * SS, (cy + (r1 if i % 2 == 0 else r2) * math.sin(i * math.pi / 14)) * SS) for i in range(28)]
    d.polygon(star, fill=(253, 218, 23), outline=(60, 30, 120))
    big = big.convert("RGBA")
    big.putalpha(mask)
    im = big.reduce(SS)
    d = ImageDraw.Draw(im)
    d.text((375, 108), f"{CFG['series']}  ·  {CFG['count_label']}", font=font("label", 26), fill=(255, 255, 255), anchor="mm")
    ft = fit(d, CFG["title"], "title", 650, 150)
    for dx, dy, col in ((7, 8, (40, 16, 96)), (0, 0, (255, 255, 255))):          # drop shadow, then the title
        d.text((375 + dx, 232 + dy), CFG["title"], font=ft, fill=col, anchor="mm", stroke_width=6 if dx == 0 else 0, stroke_fill=(40, 16, 96))
    fs = fit(d, CFG["subtitle"], "display", 560, 70)
    d.text((375, 340), CFG["subtitle"], font=fs, fill=(143, 248, 255), anchor="mm", stroke_width=3, stroke_fill=(40, 16, 96))
    # badge text, rotated
    words = CFG["pack_label"].split()
    badge = Image.new("RGBA", (220, 140), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    fbadge = font("display", 40)
    for i, wd in enumerate(words):
        bd.text((110, 70 + (i - (len(words) - 1) / 2) * 40), wd, font=fbadge, fill=(49, 22, 110), anchor="mm")
    badge = badge.rotate(12, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(badge, (600 - badge.width // 2, 438 - badge.height // 2))
    d.text((66, 420), CFG["for_label"], font=font("label", 30), fill=(255, 255, 255), anchor="lm")
    d.text((66, 458), "squad-unity-xr", font=font("label", 24), fill=(226, 214, 255), anchor="lm")
    # the squad, in workflow order
    s = 4
    gap = (wx1 - wx0 - 5 * 32 * s) // 6
    for i, agent in enumerate(CFG["order"]):
        spr = sprite(all_facts[agent]["awake"], s)
        im.alpha_composite(spr, (wx0 + gap + i * (32 * s + gap), wy1 - 32 * s - 26))
    lines = [" · ".join(a.replace("xr-", "") for a in CFG["order"]).upper()]
    f = fit(d, lines[0], "label", 640, 24)
    d.text((375, 818), lines[0], font=f, fill=(255, 255, 255), anchor="mm")
    f = fit(d, CFG["disclaimer"], "body", 640, 19)
    d.text((375, 944), CFG["disclaimer"], font=f, fill=(226, 214, 255), anchor="mm")
    f = fit(d, "Five senior Unity XR subagents for Quest and PICO", "label", 640, 28)
    d.text((375, 880), "Five senior Unity XR subagents for Quest and PICO", font=f, fill=(255, 255, 255), anchor="mm")
    return im


# ---------- hero ----------
def render_hero(size, pack, cards):
    w, h = size
    im = gradient(size, (30, 22, 66), (12, 10, 28))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, w, 48):
        d.line([(x, 0), (x, h)], fill=(255, 255, 255, 12))
    for y in range(0, h, 48):
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 12))
    im = im.convert("RGBA")

    def drop(img, height, angle, centre):
        sc = height / img.height
        t = img.resize((round(img.width * sc), round(height)), Image.LANCZOS).rotate(angle, resample=Image.BICUBIC, expand=True)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        blk = Image.new("RGBA", t.size, (0, 0, 0, 150))
        sh.paste(blk, (round(centre[0] - t.width / 2 + h * 0.012), round(centre[1] - t.height / 2 + h * 0.02)), t)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(h * 0.015)))
        im.alpha_composite(t, (round(centre[0] - t.width / 2), round(centre[1] - t.height / 2)))

    n = len(cards)
    if w / h >= 1.3:                                                # wide: pack on the left, cards fanned on the right
        ch, x0, x1, cy, lift = h * 0.52, w * 0.34, w * 0.985, h * 0.54, h * 0.09
        pack_pos = (h * 0.76, 7, (w * 0.185, h * 0.50))
    else:                                                           # square or tall: pack on top, cards fanned below
        ch, x0, x1, cy, lift = h * 0.40, w * 0.03, w * 0.97, h * 0.74, h * 0.05
        pack_pos = (h * 0.50, -4, (w * 0.50, h * 0.27))
    cw = ch * W / H
    for i, c in enumerate(cards):
        t = i / (n - 1)
        drop(c, ch, 12 - 24 * t, (x0 + cw / 2 + t * (x1 - x0 - cw), cy + abs(t - 0.5) * 2 * lift))
    drop(pack, *pack_pos)
    return im.convert("RGB")


def main(only=None):
    os.makedirs(OUT, exist_ok=True)
    fx = facts()
    pack = render_pack(fx)
    pack.save(os.path.join(OUT, "pack.png"))
    cards = []
    for agent in CFG["order"]:
        if only and agent not in only:
            continue
        card = render_card(fx[agent])
        card.save(os.path.join(OUT, f"card-{agent}.png"))
        render_card_gif(fx[agent], os.path.join(OUT, f"card-{agent}.gif"))
        cards.append(card)
    if not only:
        render_hero((1600, 900), pack, cards).save(os.path.join(OUT, "hero.png"))
        render_hero((1200, 1200), pack, cards).save(os.path.join(OUT, "hero-square.png"))
    for name in sorted(os.listdir(OUT)):
        print(f"{name:32s} {os.path.getsize(os.path.join(OUT, name)) // 1024:5d} KB")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
