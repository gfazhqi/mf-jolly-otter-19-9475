"""Illustration layer for the make.fun news page: flat-vector glyphs drawn with
PIL primitives (no bitmaps, fully deterministic) + a stylised world map with
numbered pins. Imported by make_entry.py."""

# ---- tiny flat glyphs, each drawn into a w x h box at (x,y) ----------------
# All are line/flat drawings in INK + ACCENT on PAPER. Deterministic.

def _c(ink, acc):
    return ink, acc


def g_rocket(d, x, y, w, h, ink, acc):
    # missile: body + nose + fins
    cx = x + w / 2
    d.polygon([(cx, y), (cx + w * .16, y + h * .30), (cx - w * .16, y + h * .30)], fill=ink)
    d.rectangle([cx - w * .12, y + h * .30, cx + w * .12, y + h * .78], fill=ink)
    d.polygon([(cx - w * .12, y + h * .60), (x, y + h), (cx - w * .12, y + h * .80)], fill=acc)
    d.polygon([(cx + w * .12, y + h * .60), (x + w, y + h), (cx + w * .12, y + h * .80)], fill=acc)
    d.polygon([(cx - w * .10, y + h * .78), (cx + w * .10, y + h * .78), (cx, y + h)], fill=acc)


def g_tanker(d, x, y, w, h, ink, acc):
    # ship hull + containers
    d.polygon([(x, y + h * .55), (x + w, y + h * .55), (x + w * .84, y + h), (x + w * .16, y + h)], fill=ink)
    for i in range(3):
        bx = x + w * (.12 + i * .26)
        d.rectangle([bx, y + h * .18, bx + w * .20, y + h * .52], fill=acc if i % 2 else ink)


def g_chartdown(d, x, y, w, h, ink, acc):
    # axis + descending line + arrow
    d.line([x, y + h, x + w, y + h], fill=ink, width=2)
    d.line([x, y, x, y + h], fill=ink, width=2)
    pts = [(x + w * .10, y + h * .25), (x + w * .40, y + h * .40),
           (x + w * .60, y + h * .35), (x + w * .82, y + h * .72)]
    d.line(pts, fill=acc, width=3, joint="curve")
    d.polygon([(x + w * .82, y + h * .72), (x + w * .78, y + h * .52),
               (x + w * .68, y + h * .70)], fill=acc)


def g_bank(d, x, y, w, h, ink, acc):
    # dollar/percent building: pediment + columns
    d.polygon([(x, y + h * .30), (x + w / 2, y), (x + w, y + h * .30)], fill=ink)
    d.rectangle([x, y + h * .32, x + w, y + h * .42], fill=acc)
    for i in range(4):
        bx = x + w * (.10 + i * .22)
        d.rectangle([bx, y + h * .44, bx + w * .10, y + h * .82], fill=ink)
    d.rectangle([x, y + h * .84, x + w, y + h], fill=ink)


def g_factory(d, x, y, w, h, ink, acc):
    # plant with chimney + puff
    d.rectangle([x + w * .10, y + h * .45, x + w, y + h], fill=ink)
    d.rectangle([x + w * .62, y + h * .12, x + w * .74, y + h * .45], fill=ink)
    for i in range(3):
        d.polygon([(x + w * .10 + i * w * .30, y + h * .45),
                   (x + w * .25 + i * w * .30, y + h * .25),
                   (x + w * .40 + i * w * .30, y + h * .45)], fill=acc if i % 2 else ink)
    d.ellipse([x + w * .64, y, x + w * .76, y + h * .12], fill=acc)


def g_thermometer(d, x, y, w, h, ink, acc):
    # heat: sun + thermometer
    d.ellipse([x, y, x + w * .55, y + h * .45], fill=acc)
    for a in range(8):
        import math
        ang = a * math.pi / 4
        x1 = x + w * .275 + math.cos(ang) * w * .34
        y1 = y + h * .225 + math.sin(ang) * h * .34
        x2 = x + w * .275 + math.cos(ang) * w * .46
        y2 = y + h * .225 + math.sin(ang) * h * .46
        d.line([x1, y1, x2, y2], fill=acc, width=2)
    d.rounded_rectangle([x + w * .68, y + h * .30, x + w * .82, y + h], radius=4, fill=ink)
    d.ellipse([x + w * .64, y + h * .82, x + w * .86, y + h], fill=acc)


def g_scales(d, x, y, w, h, ink, acc):
    # justice: scales
    d.line([x + w / 2, y, x + w / 2, y + h], fill=ink, width=2)
    d.line([x + w * .15, y + h * .16, x + w * .85, y + h * .16], fill=ink, width=2)
    for sx in (x + w * .15, x + w * .85):
        d.line([sx, y + h * .16, sx, y + h * .40], fill=ink, width=1)
        d.arc([sx - w * .15, y + h * .36, sx + w * .15, y + h * .58], 0, 180, fill=acc, width=2)
    d.rectangle([x + w * .30, y + h * .92, x + w * .70, y + h], fill=ink)


def g_train(d, x, y, w, h, ink, acc):
    # train front
    d.rounded_rectangle([x + w * .10, y, x + w * .90, y + h * .82], radius=6, fill=ink)
    d.rectangle([x + w * .22, y + h * .16, x + w * .50, y + h * .46], fill=acc)
    d.rectangle([x + w * .58, y + h * .16, x + w * .78, y + h * .46], fill=acc)
    d.ellipse([x + w * .16, y + h * .80, x + w * .34, y + h], fill=ink)
    d.ellipse([x + w * .66, y + h * .80, x + w * .84, y + h], fill=ink)


def g_flag(d, x, y, w, h, ink, acc):
    # protest / strike: flag on pole
    d.line([x + w * .18, y, x + w * .18, y + h], fill=ink, width=2)
    d.polygon([(x + w * .20, y + h * .05), (x + w, y + h * .22),
               (x + w * .20, y + h * .40)], fill=acc)


def g_globe(d, x, y, w, h, ink, acc):
    # world: circle + meridians
    d.ellipse([x, y, x + w, y + h], outline=ink, width=2)
    d.line([x + w / 2, y, x + w / 2, y + h], fill=acc, width=1)
    d.ellipse([x + w * .28, y * 1 + 0, x + w * .72, y + h], outline=ink, width=1)
    d.line([x, y + h / 2, x + w, y + h / 2], fill=acc, width=1)


def g_network(d, x, y, w, h, ink, acc):
    # tech: nodes + links
    nodes = [(x + w * .20, y + h * .30), (x + w * .80, y + h * .20),
             (x + w * .70, y + h * .80), (x + w * .25, y + h * .72)]
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            d.line([*nodes[i], *nodes[j]], fill=ink, width=1)
    for k, (nx, ny) in enumerate(nodes):
        r = w * .09
        d.ellipse([nx - r, ny - r, nx + r, ny + r], fill=acc if k == 0 else ink)


def g_boat(d, x, y, w, h, ink, acc):
    # migrant boat: hull + people
    d.polygon([(x, y + h * .60), (x + w, y + h * .60), (x + w * .82, y + h * .95), (x + w * .18, y + h * .95)], fill=ink)
    for i in range(3):
        bx = x + w * (.28 + i * .20)
        d.ellipse([bx, y + h * .30, bx + w * .09, y + h * .42], fill=acc)
        d.line([bx + w * .045, y + h * .42, bx + w * .045, y + h * .60], fill=acc, width=2)


def g_missile_intercept(d, x, y, w, h, ink, acc):
    # defence: upward trail + burst
    d.line([x + w * .15, y + h, x + w * .55, y + h * .35], fill=ink, width=3)
    for a in range(6):
        import math
        ang = a * math.pi / 3
        x1 = x + w * .62 + math.cos(ang) * w * .12
        y1 = y + h * .28 + math.sin(ang) * h * .12
        x2 = x + w * .62 + math.cos(ang) * w * .34
        y2 = y + h * .28 + math.sin(ang) * h * .34
        d.line([x1, y1, x2, y2], fill=acc, width=2)


GLYPHS = {
    "missile": g_rocket, "tanker": g_tanker, "chartdown": g_chartdown,
    "bank": g_bank, "factory": g_factory, "heat": g_thermometer,
    "scales": g_scales, "train": g_train, "flag": g_flag, "globe": g_globe,
    "network": g_network, "boat": g_boat, "defence": g_missile_intercept,
}


# theme -> glyph for each card, all distinct themes where the story allows
CARD_GLYPHS = [
    "missile",    # 1 Ukraine missiles return
    "globe",      # 2 Papua unrest
    "tanker",     # 3 Hormuz tankers
    "train",      # 4 Kim train home
    "bank",       # 5 RBI rate
    "chartdown",  # 6 US payrolls
    "network",    # 7 Nvidia / tech
    "factory",    # 8 Sarov blast
    "flag",       # 9 Duterte trial (protest/stand)
    "flag",       # 10 Italy strike
    "heat",       # 11 Sydney heat
    "scales",     # 12 Yoon court
    "scales",     # 13 Bolton sentence
    "boat",       # 14 Mercosur summit (leaders met - port city)
    "globe",      # 15 Chess title (tournament)
]


# ---- stylised world map with numbered pins --------------------------------
# low-poly continent blobs on a 100x54 grid, then scaled. Approximate.
# Each polygon is a list of (lon, lat) in a -180..180 / -60..80 frame.
CONTINENTS = [
    # North America
    [(-168, 65), (-140, 70), (-125, 60), (-100, 50), (-80, 45), (-70, 42),
     (-60, 47), (-75, 30), (-90, 20), (-105, 22), (-115, 30), (-130, 40),
     (-150, 58), (-168, 65)],
    # South America
    [(-80, 10), (-60, 8), (-35, -8), (-40, -22), (-55, -35), (-68, -52),
     (-75, -45), (-72, -20), (-80, -5), (-80, 10)],
    # Europe + Africa (joined)
    [(-10, 60), (10, 62), (30, 60), (40, 55), (35, 45), (20, 40), (32, 30),
     (43, 12), (52, -15), (35, -34), (18, -34), (10, -5), (0, 6), (-18, 15),
     (-10, 30), (-10, 60)],
    # Asia
    [(40, 55), (80, 60), (120, 55), (145, 55), (170, 62), (150, 45), (140, 30),
     (120, 22), (100, 12), (80, 8), (70, 25), (55, 30), (45, 40), (40, 55)],
    # Australia
    [(113, -20), (135, -14), (153, -27), (145, -40), (125, -35), (113, -28), (113, -20)],
]

# pin coordinates (lon, lat) for the 15 cards, in card order
PINS = [
    (30, 50), (137, -4), (56, 27), (126, 39), (78, 22),        # 1-5
    (-97, 38), (-97, 38), (43, 54), (122, 12), (12, 42),       # 6-10
    (151, -33), (127, 37), (-77, 39), (-56, -33), (7, 46),     # 11-15
]


def _map_xy(lon, lat, x, y, w, h):
    mx = x + (lon + 180) / 360 * w
    my = y + (80 - lat) / 140 * h
    return mx, my


def draw_map(d, x, y, w, h, ink, acc, paper, hair):
    """Draw the stylised world map with numbered pins into box (x,y,w,h)."""
    d.rectangle([x, y, x + w, y + h], fill=paper, outline=hair)
    for cont in CONTINENTS:
        pts = [_map_xy(lon, lat, x, y, w, h) for lon, lat in cont]
        d.polygon(pts, fill=(220, 216, 206), outline=hair)
    # pins
    for i, (lon, lat) in enumerate(PINS):
        px, py = _map_xy(lon, lat, x, y, w, h)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=acc)
        f = _pin_font()
        t = str(i + 1)
        tw = d.textlength(t, font=f)
        d.text((px - tw / 2, py - 5), t, font=f, fill=(255, 255, 255))


_pf = None
def _pin_font():
    global _pf
    if _pf is None:
        from PIL import ImageFont
        _pf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 9)
    return _pf
