"""Render the Unity Squad skill cards: one card per skill of a skills-only pack, and a hero image.

Skill cards are a different card type from the agent cards of make_cards.py: cut corners instead
of round ones, and a pixel emblem drawn here instead of a mascot sprite.

Card facts are read from the repo, not typed here:
  - name and size (lines)   -> plugins/<plugin>/skills/<name>/SKILL.md
Emblem, colour, platform and the short sentences per card live in skill_cards.json.

Usage (from the repo root):  python tools/cards/make_skill_cards.py
Needs Pillow and the same fonts as make_cards.py.
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
import make_cards as mc                                            # shared fonts, colours and text helpers
from make_cards import W, H, SS, NAVY, INK, PAPER, MUTED, font, mix, gradient, fit, wrap

CFG = json.load(open(os.path.join(os.path.dirname(__file__), "skill_cards.json"), encoding="utf-8"))
OUT = mc.OUT
OUTLINE, WHITE, YELLOW, SCREEN = (20, 16, 44), (245, 243, 255), (253, 218, 23), (26, 22, 54)
ART = (44, 118, 706, 548)
SCALE = 11


# ---------- facts from the repo ----------
def facts():
    out = {}
    for i, name in enumerate(CFG["order"]):
        path = os.path.join(mc.ROOT, "plugins", CFG["plugin"], "skills", name, "SKILL.md")
        text = open(path, encoding="utf-8").read()
        m = re.search(r"^name:\s*\"?([\w-]+)\"?\s*$", text, re.M)
        assert m and m.group(1) == name, f"SKILL.md name disagrees for {name}"
        card = CFG["cards"][name]
        out[name] = {"no": i + 1, "name": name, "lines": len(text.splitlines()), **card, "color": tuple(card["color"])}
    return out


# ---------- shapes ----------
def cut(x0, y0, x1, y1, c):
    """A rectangle with its four corners cut off."""
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def cut_mask(size, c):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(cut(0, 0, size[0] - 1, size[1] - 1, c), fill=255)
    return m


# ---------- pixel emblems, drawn on a 32 x 32 grid ----------
GLYPHS = {"A": ["010", "101", "111", "101", "101"], "P": ["110", "101", "110", "100", "100"], "K": ["101", "101", "110", "101", "101"]}


def emblem(kind, color):
    light, dark = mix(color, (255, 255, 255), 0.45), mix(color, NAVY, 0.45)
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == "book":                                              # a book whose cover shows three linked modules
        d.rectangle([5, 3, 26, 28], fill=OUTLINE)
        d.rectangle([6, 4, 25, 27], fill=color)
        d.rectangle([6, 4, 8, 27], fill=dark)
        d.rectangle([9, 4, 25, 4], fill=light)
        d.rectangle([9, 25, 25, 27], fill=WHITE)
        d.line([(9, 26), (25, 26)], fill=(196, 192, 228))
        d.line([(14, 10), (20, 10)], fill=light)
        d.line([(13, 12), (16, 17)], fill=light)
        d.line([(21, 12), (18, 17)], fill=light)
        for x, y in ((11, 8), (19, 8), (15, 16)):
            d.rectangle([x, y, x + 3, y + 3], fill=WHITE)
        d.rectangle([20, 27, 24, 31], fill=OUTLINE)
        d.rectangle([21, 27, 23, 30], fill=YELLOW)
        d.point((22, 30), fill=OUTLINE)
    elif kind == "shield":                                          # a shield with a check mark
        d.polygon([(16, 2), (26, 6), (26, 16), (23, 23), (16, 29), (9, 23), (6, 16), (6, 6)], fill=OUTLINE)
        d.polygon([(16, 4), (24, 7), (24, 16), (21, 22), (16, 27), (11, 22), (8, 16), (8, 7)], fill=color)
        d.polygon([(16, 4), (8, 7), (8, 16), (11, 22), (16, 27)], fill=light)
        for dy, col in ((1, OUTLINE), (0, WHITE)):
            d.line([(11, 14 + dy), (14, 17 + dy)], fill=col, width=2)
            d.line([(14, 17 + dy), (21, 10 + dy)], fill=col, width=2)
    elif kind == "phone":                                           # a phone with a notch, a dashed safe area and a touch
        d.rounded_rectangle([8, 1, 23, 30], 3, fill=OUTLINE)
        d.rounded_rectangle([9, 2, 22, 29], 2, fill=color)
        d.rectangle([10, 2, 21, 2], fill=light)
        d.rectangle([10, 4, 21, 26], fill=SCREEN)
        d.rectangle([14, 4, 17, 5], fill=color)
        for x in range(11, 21, 2):
            d.point((x, 8), fill=WHITE)
            d.point((x, 23), fill=WHITE)
        for y in range(8, 24, 2):
            d.point((11, y), fill=WHITE)
            d.point((20, y), fill=WHITE)
        d.ellipse([13, 13, 18, 18], outline=YELLOW)
        d.rectangle([15, 15, 16, 16], fill=YELLOW)
        d.rectangle([14, 28, 17, 28], fill=WHITE)
    elif kind == "box":                                             # a sealed package marked APK, with the signing key above it
        d.rectangle([4, 11, 27, 29], fill=OUTLINE)
        d.rectangle([5, 12, 26, 28], fill=color)
        d.rectangle([5, 12, 26, 15], fill=light)
        d.rectangle([5, 16, 26, 16], fill=dark)
        d.rectangle([14, 12, 17, 18], fill=WHITE)
        for i, ch in enumerate("APK"):
            for r, row in enumerate(GLYPHS[ch]):
                for c, bit in enumerate(row):
                    if bit == "1":
                        d.point((10 + i * 4 + c, 21 + r), fill=WHITE)
        d.ellipse([4, 1, 11, 8], fill=OUTLINE)
        d.ellipse([5, 2, 10, 7], fill=YELLOW)
        d.rectangle([7, 4, 8, 5], fill=OUTLINE)
        d.rectangle([10, 3, 24, 6], fill=OUTLINE)
        d.rectangle([11, 4, 23, 5], fill=YELLOW)
        d.rectangle([18, 6, 19, 8], fill=OUTLINE)
        d.rectangle([22, 6, 23, 8], fill=OUTLINE)
        d.point((18, 6), fill=YELLOW)
        d.point((22, 6), fill=YELLOW)
        d.point((22, 7), fill=YELLOW)
    else:
        raise ValueError(kind)
    return im.resize((32 * SCALE, 32 * SCALE), Image.NEAREST)        # integer scale, nearest only


def art_window(size, color):
    """Blueprint: a colour gradient, a drawing grid, a glow and a diamond frame behind the emblem."""
    w, h = size
    im = gradient(size, mix(NAVY, color, 0.28), mix(NAVY, color, 0.78)).convert("RGBA")
    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w * 0.22, h * 0.10, w * 0.78, h * 0.90], fill=(255, 255, 255, 80))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(w * 0.08))).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")                                  # RGBA draw on an RGB image blends
    step = 24 * SS
    for i, x in enumerate(range(0, w, step)):
        d.line([(x, 0), (x, h)], fill=(255, 255, 255, 44 if i % 4 == 0 else 18), width=SS)
    for i, y in enumerate(range(0, h, step)):
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 44 if i % 4 == 0 else 18), width=SS)
    cx, cy, r = w / 2, h / 2, h * 0.47
    for k, alpha in ((1.0, 120), (0.86, 50)):
        d.polygon([(cx, cy - r * k), (cx + r * k, cy), (cx, cy + r * k), (cx - r * k, cy)], outline=(255, 255, 255, alpha), width=2 * SS)
    b, m = 26 * SS, 16 * SS                                         # two corner brackets, like a technical drawing;
    for sx, sy in ((-1, 1), (1, -1)):                               # the type tag takes the top-left corner
        x, y = (m if sx == 1 else w - m), (m if sy == 1 else h - m)
        d.line([(x, y), (x + sx * b, y)], fill=(255, 255, 255, 170), width=2 * SS)
        d.line([(x, y), (x, y + sy * b)], fill=(255, 255, 255, 170), width=2 * SS)
    return im.convert("RGBA")


def card_base(a):
    """Everything except the emblem, at final size."""
    c = a["color"]
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    frame = gradient((W * SS, H * SS), mix(c, (255, 255, 255), 0.25), mix(c, NAVY, 0.45)).convert("RGBA")
    big.paste(frame, (0, 0), cut_mask((W * SS, H * SS), 46 * SS))
    d = ImageDraw.Draw(big)
    d.polygon(cut(16 * SS, 16 * SS, (W - 16) * SS, (H - 16) * SS, 36 * SS), fill=NAVY)
    x0, y0, x1, y1 = [v * SS for v in ART]
    win = art_window((x1 - x0, y1 - y0), c)
    big.paste(win, (x0, y0), cut_mask(win.size, 20 * SS))
    d.line(cut(x0, y0, x1, y1, 20 * SS) + [(x0 + 20 * SS, y0)], fill=(233, 228, 255), width=4 * SS, joint="curve")
    d.polygon(cut(44 * SS, 562 * SS, 706 * SS, 612 * SS, 12 * SS), fill=c)
    d.polygon(cut(44 * SS, 626 * SS, 706 * SS, 902 * SS, 18 * SS), fill=PAPER)
    for i in range(3):
        px = 44 + i * 224
        d.polygon(cut(px * SS, 916 * SS, (px + 214) * SS, 984 * SS, 12 * SS), fill=(36, 31, 71), outline=mix(c, NAVY, 0.3), width=2 * SS)
    d.polygon([(72 * SS, 30 * SS), (108 * SS, 66 * SS), (72 * SS, 102 * SS), (36 * SS, 66 * SS)], fill=c)       # diamond badge
    d.polygon(cut(58 * SS, 132 * SS, 150 * SS, 166 * SS, 8 * SS), fill=NAVY)                                   # type tag
    im = big.reduce(SS)
    d = ImageDraw.Draw(im)
    L = CFG["labels"]
    num = f"{a['no']:02d}"
    d.text((72, 67), num, font=font("display", 34), fill=NAVY, anchor="mm")
    f = fit(d, a["name"].upper(), "display", 470, 62)
    d.text((124, 66), a["name"].upper(), font=f, fill="white", anchor="lm")
    d.text((706, 66), f"{num}/{len(CFG['order']):02d}", font=font("label", 20), fill=MUTED, anchor="rm")
    d.text((104, 150), CFG["tag"], font=font("label", 20), fill=mix(c, (255, 255, 255), 0.55), anchor="mm")
    f = fit(d, a["banner"].upper(), "label", 630, 28)
    d.text((375, 588), a["banner"].upper(), font=f, fill=NAVY, anchor="mm")
    dark = mix(c, NAVY, 0.6)
    fb = font("body", 27)
    blocks = [(L[key], wrap(d, a[key], fb, 618)) for key in ("when", "teaches")]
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
    pills = ((L["runs"], CFG["runs_in"]), (L["platform"], a["platform"]), (L["size"], f"{a['lines']} lines"))
    for i, (label, val) in enumerate(pills):
        cx = 44 + i * 224 + 107
        d.text((cx, 934), label, font=font("label", 16), fill=MUTED, anchor="mm")
        f = fit(d, val.upper(), "display", 196, 32)
        d.text((cx, 962), val.upper(), font=f, fill="white", anchor="mm")
    f = font("label", 18)
    d.text((48, 1010), f"{CFG['title']} · {CFG['subtitle']} · {CFG['series']}", font=f, fill=MUTED, anchor="lm")
    d.text((702, 1010), CFG["plugin"], font=f, fill=MUTED, anchor="rm")
    return im


def place_emblem(card, emb):
    x = (W - emb.width) // 2
    y = (ART[1] + ART[3] - emb.height) // 2
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    shadow.paste(Image.new("RGBA", emb.size, (10, 8, 30, 110)), (x + 8, y + 10), emb)
    card.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(7)))
    card.alpha_composite(emb, (x, y))
    return card


def render_card(a):
    return place_emblem(card_base(a), emblem(a["emblem"], a["color"]))


def render_card_gif(a, path, sweep_frames=9):
    """A light band crosses the art window, then the card rests."""
    still = render_card(a)
    x0, y0, x1, y1 = ART
    window = Image.new("L", still.size, 0)
    ImageDraw.Draw(window).polygon(cut(x0, y0, x1, y1, 20), fill=255)
    frames, band, lean = [], 110, 150
    for i in range(sweep_frames):
        left = x0 - band - lean + (x1 - x0 + band + lean) * i / (sweep_frames - 1)
        light = Image.new("L", still.size, 0)
        ImageDraw.Draw(light).polygon([(left + lean, y0), (left + lean + band, y0), (left + band, y1), (left, y1)], fill=120)
        light = Image.composite(light.filter(ImageFilter.GaussianBlur(14)), Image.new("L", still.size, 0), window)
        fr = still.copy()
        fr.alpha_composite(Image.merge("RGBA", [Image.new("L", still.size, 255)] * 3 + [light]))
        frames.append(fr)
    frames.append(still)
    out = []
    for fr in frames:
        fr = fr.reduce(2)
        bg = Image.new("RGB", fr.size, (255, 255, 255))
        bg.paste(fr, (0, 0), fr)
        out.append(bg)
    pal = out[-1].quantize(colors=192, method=Image.MEDIANCUT, dither=Image.NONE)
    q = [f.quantize(palette=pal, dither=Image.NONE) for f in out]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[70] * sweep_frames + [1800], loop=0, optimize=False)


def render_hero(size, cards):
    w, h = size
    im = gradient(size, (30, 22, 66), (12, 10, 28))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, w, 48):
        d.line([(x, 0), (x, h)], fill=(255, 255, 255, 12))
    for y in range(0, h, 48):
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 12))
    im = im.convert("RGBA")
    d = ImageDraw.Draw(im)
    ft = fit(d, CFG["title"], "title", w * 0.5, 110)
    d.text((w / 2, h * 0.115), CFG["title"], font=ft, fill="white", anchor="mm", stroke_width=5, stroke_fill=(40, 16, 96))
    fs = fit(d, CFG["for_label"], "display", w * 0.5, 44)
    d.text((w / 2, h * 0.215), CFG["for_label"], font=fs, fill=(143, 248, 255), anchor="mm")
    n, ch = len(cards), h * 0.56
    cw = ch * W / H
    xa, xb = w * 0.07 + cw / 2, w * 0.93 - cw / 2
    for i, c in enumerate(cards):
        t = i / (n - 1)
        t_img = c.resize((round(cw), round(ch)), Image.LANCZOS).rotate(9 - 18 * t, resample=Image.BICUBIC, expand=True)
        cx, cy = xa + t * (xb - xa), h * 0.62 + abs(t - 0.5) * 2 * h * 0.035
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", t_img.size, (0, 0, 0, 150)), (round(cx - t_img.width / 2 + h * 0.012), round(cy - t_img.height / 2 + h * 0.02)), t_img)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(h * 0.015)))
        im.alpha_composite(t_img, (round(cx - t_img.width / 2), round(cy - t_img.height / 2)))
    return im.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    cards = []
    for name, a in facts().items():
        card = render_card(a)
        card.save(os.path.join(OUT, f"skill-{name}.png"))
        render_card_gif(a, os.path.join(OUT, f"skill-{name}.gif"))
        cards.append(card)
    render_hero((1600, 900), cards).save(os.path.join(OUT, "skills-hero.png"))
    for name in sorted(os.listdir(OUT)):
        if name.startswith("skill"):
            print(f"{name:34s} {os.path.getsize(os.path.join(OUT, name)) // 1024:5d} KB")


if __name__ == "__main__":
    main()
