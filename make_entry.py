#!/usr/bin/env python3
# make_entry.py - "THE WORLD IN ONE DAY": a dense, illustrated one-page world-news
# digest for Friday 4 December 2026. Pillow only, fully offline.
#
# DETERMINISM: every pixel derives from content (a hash of the headline or caption),
# never from time() or random(). Two runs -> byte-identical entry.png.
#
# ILLUSTRATION SYSTEM (used by all 15 story cards):
#   * a WIDE 3:1 flat-vector banner across the top of each card (300x100 master);
#   * flat solid fills only - no gradients, no 3D, no photos, no soft shadows;
#     depth = a darker flat tone stacked behind a lighter one;
#   * one narrow palette, one editorial accent (red), plus amber/olive/teal context;
#   * no detailed people - human presence via objects (flag, candles, building,
#     train, ship, scales, stadium, ballot); a figure, if any, is a plain silhouette;
#   * buildings = frontal rectangles with a grid of small square windows, vehicles
#     = flat side elevation, no perspective;
#   * a flat chart / number board is a valid banner too;
#   * every banner shares the same frame, corner ticks and badge slot;
#   * a deterministic newsprint speckle seeded from a hash of the headline.
import hashlib
from PIL import Image, ImageDraw, ImageFont

# ------------------------------------------------------------------ page + ink
PW, PH = 1024, 1600                 # the sheet (tall broadsheet, one page)
PAPER = (247, 244, 236)             # warm newsprint cream (the large flat field)
PAPER_D = (232, 228, 216)           # one step darker cream (grain + panels)
INK = (24, 26, 38)                  # near-black navy - the page's ink
INK_2 = (58, 64, 84)                # navy, lighter
MUTED = (118, 120, 130)             # secondary grey
RULE = (198, 194, 183)              # hairline rules
RED = (183, 42, 44)                 # the single editorial accent
AMBER = (212, 152, 46)              # ochre (lit windows / heat)
OLIVE = (108, 120, 74)              # context green (gains)
TEAL = (52, 110, 116)               # context blue-green
BROWN = (122, 94, 62)               # dark flat tone

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
_fc = {}


def _f(name, sz):
    k = (name, sz)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONT_DIR + name, sz)
    return _fc[k]


def serif(sz):  return _f("DejaVuSerif-Bold.ttf", sz)
def serifr(sz): return _f("DejaVuSerif.ttf", sz)
def sans(sz):   return _f("DejaVuSans.ttf", sz)
def sansb(sz):  return _f("DejaVuSans-Bold.ttf", sz)
def mono(sz):   return _f("DejaVuSansMono.ttf", sz)
def monob(sz):  return _f("DejaVuSansMono-Bold.ttf", sz)


def hseed(s):
    """64-bit deterministic seed from any string."""
    return int.from_bytes(hashlib.sha256(s.encode("utf-8")).digest()[:8], "big")


def lcg(seed):
    """Deterministic pseudo-random float stream in [0,1)."""
    x = (seed or 1) & 0xFFFFFFFFFFFFFFFF
    while True:
        x = (6364136223846793005 * x + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        yield (x >> 11) / float(1 << 53)


def tw(d, s, f):
    return d.textlength(s, font=f)


def clip(d, s, f, maxw):
    if tw(d, s, f) <= maxw:
        return s
    while s and tw(d, s + "\u2026", f) > maxw:
        s = s[:-1]
    return s + "\u2026"


def wrap(d, s, f, maxw, maxlines):
    """Greedy word wrap to maxw px, at most maxlines lines (last clipped)."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
            if len(lines) == maxlines:
                break
    if cur and len(lines) < maxlines:
        lines.append(cur)
    if lines:
        lines[-1] = clip(d, lines[-1], f, maxw)
    return lines


# ------------------------------------------------------------------ illustration
BW, BH = 300, 100                    # banner master canvas, 3:1


def grain(img, box, seed, dark=PAPER_D, density=0.035):
    """Deterministic newsprint speckle: single slightly-darker-cream pixels, seeded
    from the content hash so identical input -> identical grain. Kept faint so a
    flat field still reads as a flat field."""
    x0, y0, x1, y1 = box
    px = img.load()
    r = lcg(seed)
    for _ in range(int((x1 - x0) * (y1 - y0) * density)):
        x = x0 + int(next(r) * (x1 - x0))
        y = y0 + int(next(r) * (y1 - y0))
        if x0 <= x < x1 and y0 <= y < y1 and px[x, y] == PAPER:
            px[x, y] = dark


def sky(d, box, top, bands=2, step=12):
    """Stack flat horizontal tones -> flat sky/ground. No gradient."""
    x0, y0, x1, y1 = box
    hh = (y1 - y0) / bands
    c = top
    for i in range(bands):
        d.rectangle([x0, y0 + i * hh, x1, y0 + (i + 1) * hh + 1], fill=c)
        c = tuple(max(0, v - step) for v in c)


def wins(d, x, y, cols, rows, cw, ch, gap, fill, lit=()):
    """Frontal grid of small square windows, flat. Some lit amber."""
    for r in range(rows):
        for c in range(cols):
            d.rectangle([x + c * (cw + gap), y + r * (ch + gap),
                         x + c * (cw + gap) + cw, y + r * (ch + gap) + ch],
                        fill=AMBER if (r, c) in lit else fill)


# --- scenes: one per story mood/object ------------------------------------

def sc_mourning(img, s):
    """Mourning: a flag at half-mast. The cue that makes 'half-mast' legible is
    EMPTY POLE ABOVE the lowered flag; a hoist edge and a droop say 'cloth'."""
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (226, 228, 232), 2, 14)
    d.rectangle([0, BH - 18, BW, BH], fill=(158, 162, 172))          # ground
    px = 66
    d.rectangle([px, 8, px + 6, BH - 14], fill=INK)                  # mast (tall)
    d.ellipse([px - 3, 1, px + 9, 13], fill=INK)                     # finial knob
    # flag is LOWERED to about one-third of the pole: empty pole shows above AND
    # below, which is the half-mast read (a flag at the base reads as a bad icon).
    fy = 42
    d.polygon([(px + 6, fy), (px + 132, fy + 5), (px + 132, fy + 30),
               (px + 6, fy + 27)], fill=INK)                          # cloth with slight droop
    d.polygon([(px + 6, fy), (px + 52, fy + 2), (px + 52, fy + 20),
               (px + 6, fy + 17)], fill=RED)                          # red canton (hoist)
    d.rectangle([px - 6, BH - 16, px + 18, BH - 10], fill=INK)        # mast footing


def sc_vigil(img, s):
    """Mourning vigil: a row of candles. Reads as candles (not a bar chart) because
    of: varied wax heights, a wax drip lip, a thin wick bridging wax to flame, a
    tapered teardrop flame, and a warm glow behind each flame."""
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, BH], fill=(38, 40, 54))
    y0 = BH - 12
    for i, x in enumerate((56, 101, 146, 191, 236)):
        waxh = 34 + (i % 2) * 6
        top = y0 - waxh
        fx = x + 8
        d.ellipse([fx - 17, top - 36, fx + 17, top + 8], fill=(66, 52, 34))    # faint halo-1
        d.ellipse([fx - 11, top - 30, fx + 11, top + 2], fill=(104, 74, 34))   # halo-2 (lighter)
        d.rectangle([x, top, x + 15, y0], fill=(236, 232, 220))               # wax
        d.rectangle([x, top, x + 15, top + 3], fill=(206, 201, 189))          # melted lip
        d.rectangle([x + 1, top + 3, x + 14, top + 7], fill=(250, 240, 205))  # warm spill on wax
        d.rectangle([fx - 1, top - 9, fx + 1, top + 1], fill=(48, 46, 42))    # wick
        d.polygon([(fx, top - 27), (fx - 4, top - 18), (fx - 7, top - 9),
                   (fx - 4, top - 5), (fx, top - 7), (fx + 4, top - 5),
                   (fx + 7, top - 9), (fx + 4, top - 18)], fill=AMBER)        # tapered flame
        d.polygon([(fx, top - 20), (fx - 3, top - 10), (fx, top - 7), (fx + 3, top - 10)],
                  fill=(252, 236, 172))                                        # bright core
    d.rectangle([0, y0 + 5, BW, BH], fill=(24, 26, 38))                        # ledge


def sc_chart(img, s):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, BH], fill=(240, 236, 227))
    ox, oy, gw, gh = 26, 20, BW - 52, BH - 42
    d.rectangle([ox, oy, ox + gw, oy + gh], fill=(228, 223, 212))
    pts = [(ox + 8, oy + 12), (ox + 60, oy + 26), (ox + 110, oy + 18),
           (ox + 160, oy + 46), (ox + 210, oy + 56), (ox + gw - 8, oy + gh - 12)]
    d.line(pts, fill=RED, width=4, joint="curve")
    for p in pts:
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=INK)
    d.line([ox, oy + gh, ox + gw, oy + gh], fill=INK, width=2)


def sc_bars(img, s):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, BH], fill=(240, 236, 227))
    zero = 32
    d.line([24, zero, BW - 24, zero], fill=INK, width=2)
    d.line([24, zero - 20, BW - 24, zero - 20], fill=RULE, width=1)
    for i, x in enumerate((52, 110, 168, 226)):
        h = 18 + (i % 3) * 12
        d.rectangle([x, zero + 2, x + 30, zero + 2 + h], fill=RED)


def sc_capitol(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (206, 209, 216), 2, 12)
    d.rectangle([60, 30, 240, BH - 14], fill=(120, 126, 140))
    d.rectangle([70, 22, 230, BH - 14], fill=(168, 172, 182))
    d.polygon([(60, 22), (150, 6), (240, 22)], fill=INK)
    wins(d, 82, 40, 5, 2, 12, 14, 14, INK, lit=((1, 2),))
    d.rectangle([142, BH - 46, 158, BH - 14], fill=INK)
    for c in range(6):
        d.rectangle([58 + c * 32, BH - 20, 66 + c * 32, BH - 12], fill=INK)


def sc_train(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (204, 208, 216), 2, 14)
    d.rectangle([0, BH - 30, BW, BH], fill=(150, 154, 166))
    d.line([0, BH - 20, BW, BH - 20], fill=INK, width=2)
    d.rounded_rectangle([30, 34, 250, 72], radius=10, fill=INK)
    d.rectangle([40, 42, 240, 56], fill=(238, 236, 230))
    for x in range(44, 236, 22):
        d.line([x, 42, x, 56], fill=INK, width=2)
    d.rectangle([236, 36, 248, 70], fill=RED)
    d.rounded_rectangle([60, 30, 130, 38], radius=4, fill=INK)


def sc_tanker(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (170, 196, 205), 2, 12)
    d.polygon([(0, 64), (BW, 64), (BW, BH), (0, BH)], fill=(96, 150, 160))
    d.polygon([(40, 66), (250, 66), (232, 88), (58, 88)], fill=INK)
    d.rectangle([150, 44, 196, 66], fill=(188, 184, 176))
    wins(d, 156, 50, 3, 1, 8, 8, 4, INK)
    d.polygon([(196, 46), (216, 66), (196, 66)], fill=RED)


def sc_heat(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (238, 214, 168), 2, 26)
    d.ellipse([196, 8, 260, 72], fill=AMBER)
    for i in range(6):
        d.line([196 + i * 12, 6, 196 + i * 12, 14], fill=AMBER, width=2)
    d.rectangle([0, BH - 26, BW, BH], fill=(196, 158, 96))
    for x in range(24, BW - 20, 40):
        h = 12 + (x // 40 % 3) * 8
        d.rectangle([x, BH - 26 - h, x + 24, BH - 26], fill=(150, 118, 74))


def sc_scales(img, s):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, BH], fill=(236, 232, 222))
    d.rectangle([146, 20, 154, 74], fill=INK)
    d.rectangle([100, 16, 200, 22], fill=INK)
    d.rectangle([110, 74, 190, 82], fill=INK)
    for cx in (116, 176):
        d.line([cx, 22, cx - 12, 48], fill=INK, width=2)
        d.line([cx, 22, cx + 12, 48], fill=INK, width=2)
        d.arc([cx - 16, 42, cx + 16, 60], 0, 180, fill=RED, width=3)
    d.ellipse([146, 12, 154, 20], fill=RED)


def sc_globe(img, s):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, BH], fill=(220, 228, 230))
    cx, cy, rr = 150, 50, 40
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(160, 186, 190))
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=INK, width=2)
    d.ellipse([cx - rr // 2, cy - rr, cx + rr // 2, cy + rr], outline=INK, width=1)
    d.line([cx - rr, cy, cx + rr, cy], fill=INK, width=1)
    d.arc([cx - rr, cy - rr // 2, cx + rr, cy + rr // 2], 0, 360, fill=INK, width=1)
    d.ellipse([cx - 6, cy - 34, cx + 6, cy - 22], fill=RED)
    d.polygon([(cx, cy - 22), (cx - 4, cy - 14), (cx + 4, cy - 14)], fill=RED)


def sc_wildfire(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (72, 46, 44), 2, 18)
    d.polygon([(0, BH), (60, 52), (120, 78), (190, 40), (260, 76), (BW, 58), (BW, BH)],
              fill=(94, 54, 44))
    for x, h in ((118, 40), (150, 54), (182, 44)):
        d.polygon([(x, BH - 18), (x + 10, BH - 18 - h), (x + 20, BH - 18)], fill=RED)
        d.polygon([(x + 6, BH - 18), (x + 10, BH - 18 - h // 2), (x + 14, BH - 18)], fill=AMBER)


def sc_storm(img, s):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, BH], fill=(120, 132, 142))
    d.rectangle([0, 0, BW, 34], fill=(96, 108, 120))
    for x in range(20, BW - 10, 18):
        d.line([x, 38, x - 8, 76], fill=(196, 206, 214), width=2)
    d.polygon([(150, 34), (134, 62), (148, 62), (138, 84), (166, 52), (150, 52)], fill=AMBER)


def sc_stadium(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (206, 210, 216), 2, 12)
    d.rectangle([0, BH - 18, BW, BH], fill=(150, 154, 164))
    d.pieslice([30, 18, 150, 118], 0, 360, fill=(168, 172, 182))
    d.pieslice([150, 18, 270, 118], 0, 360, fill=(168, 172, 182))
    d.ellipse([62, 48, 238, 96], fill=(120, 150, 96))
    d.rectangle([142, 60, 158, 84], outline=INK, width=2)
    for x in range(40, 262, 40):
        d.rectangle([x, 20, x + 8, 30], fill=AMBER)


def sc_parliament(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (206, 209, 216), 2, 12)
    d.rectangle([50, 36, 250, BH - 14], fill=(120, 126, 140))
    d.rectangle([60, 28, 240, BH - 14], fill=(170, 174, 184))
    for x in (70, 110, 150, 190, 226):
        d.rectangle([x, 20, x + 6, 30], fill=INK)
    wins(d, 72, 44, 6, 2, 10, 12, 14, INK, lit=((0, 3), (1, 1)))
    d.rectangle([138, BH - 42, 162, BH - 14], fill=INK)


def sc_factory(img, s):
    d = ImageDraw.Draw(img)
    sky(d, (0, 0, BW, BH), (204, 208, 216), 2, 12)
    d.rectangle([0, BH - 16, BW, BH], fill=(150, 154, 164))
    d.rectangle([60, 40, 240, BH - 16], fill=(168, 172, 182))
    for tri in (70, 118, 166):
        d.polygon([(tri, 40), (tri + 22, 40), (tri + 11, 24)], fill=INK)
    wins(d, 74, 50, 5, 2, 14, 12, 16, INK, lit=((0, 1),))
    d.rectangle([190, 8, 206, 40], fill=(120, 126, 140))
    d.rectangle([196, 0, 200, 8], fill=(200, 205, 210))


def sc_ballot(img, s):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, BH], fill=(240, 236, 227))
    d.rectangle([96, 20, 204, 84], fill=(226, 222, 210))
    d.rectangle([96, 20, 204, 84], outline=INK, width=2)
    for i in range(3):
        d.rectangle([108, 32 + i * 16, 118, 42 + i * 16], outline=INK, width=2)
    d.line([122, 36, 192, 36], fill=INK, width=2)
    d.line([122, 52, 176, 52], fill=INK, width=2)
    d.line([122, 68, 186, 68], fill=INK, width=2)
    d.rectangle([108, 64, 118, 42], fill=RED)
    d.line([110, 66, 114, 71], fill=(240, 236, 227), width=2)


SCENES = {
    "mourning": sc_mourning, "vigil": sc_vigil, "chart": sc_chart, "bars": sc_bars,
    "capitol": sc_capitol, "train": sc_train, "tanker": sc_tanker, "heat": sc_heat,
    "scales": sc_scales, "globe": sc_globe, "wildfire": sc_wildfire, "storm": sc_storm,
    "stadium": sc_stadium, "parliament": sc_parliament, "factory": sc_factory,
    "ballot": sc_ballot,
}


def frame(d, x, y, w, h):
    """The shared banner frame: flat border + red corner ticks (the set marker)."""
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=INK, width=2)
    for cx, cy, sx, sy in ((x, y, 1, 1), (x + w - 1, y, -1, 1),
                           (x, y + h - 1, 1, -1), (x + w - 1, y + h - 1, -1, -1)):
        d.line([cx, cy, cx + sx * 13, cy], fill=RED, width=3)
        d.line([cx, cy, cx, cy + sy * 13], fill=RED, width=3)


BADGE_COLS = {"CONFIRMED": (44, 84, 62), "OFFICIAL": (38, 62, 104),
              "CLAIM": (140, 96, 30), "REPORTED": (96, 44, 44)}


def badge(d, x, y, level):
    """Confidence badge - same slot, shape and size on every card."""
    bg = BADGE_COLS.get(level, INK)
    f = monob(9)
    w = tw(d, level, f) + 14
    d.rectangle([x, y, x + w, y + 15], fill=bg)
    d.text((x + 7, y + 3), level, font=f, fill=(245, 242, 234))


def banner(img, box, kind, seed):
    """Render a flat 3:1 scene into a master canvas, then place it in `box`."""
    tmp = Image.new("RGB", (BW, BH), PAPER)
    SCENES[kind](tmp, seed)
    grain(tmp, (0, 0, BW, BH), seed)
    x0, y0, x1, y1 = box
    tmp = tmp.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.NEAREST)
    img.paste(tmp, (x0, y0))
    frame(ImageDraw.Draw(img), x0, y0, x1 - x0, y1 - y0)


# ------------------------------------------------------------- content data
# 40 dated stories for Friday 4 December 2026. Six continents. Each: region,
# headline, detail, source, confidence, and a banner scene.
# (region, headline, detail, source, level, scene)
CARDS = [
    ("OCEANIA \u00b7 PAPUA", "Papua unrest death toll rises to 62",
     "Officials say clashes in the highlands over the past week have killed 62, as Jakarta sends 1,200 reinforcements.",
     "Reuters", "OFFICIAL", "mourning"),
    ("EUROPE \u00b7 UKRAINE", "Kyiv mourns 13 killed in overnight strike",
     "Flags flew at half-mast as the capital buried 13 civilians; the EU signalled a new sanctions package.",
     "AP", "CONFIRMED", "vigil"),
    ("ASIA \u00b7 INDIA", "RBI holds repo rate at 6.00%",
     "The Reserve Bank of India kept its policy rate unchanged for a third meeting, citing sticky food inflation.",
     "Bloomberg", "OFFICIAL", "capitol"),
    ("AMERICAS \u00b7 UNITED STATES", "US payrolls fall 6,000 in November",
     "The first monthly decline in over a year; unemployment held at 4.2% as hiring cooled across services.",
     "BLS", "CONFIRMED", "chart"),
    ("AMERICAS \u00b7 MARKETS", "Nasdaq closes down 2.37%",
     "A tech-led selloff wiped $400bn from megacap valuations; the S&P 500 fell 1.6% on the session.",
     "CNBC", "CONFIRMED", "bars"),
    ("OCEANIA \u00b7 AUSTRALIA", "Sydney hits 41.7C, a December record",
     "Penrith topped 44C as a heat dome settled over New South Wales; fire bans were declared statewide.",
     "BOM", "OFFICIAL", "heat"),
    ("EUROPE \u00b7 FRANCE", "Rail strike halts a third of TGV services",
     "Unions walked out over pensions; the SNCF cancelled roughly 1,100 trains across the national network.",
     "Le Monde", "REPORTED", "train"),
    ("ASIA \u00b7 CHINA", "Factory-gate prices fall for a 20th month",
     "Producer prices slid 1.8% year-on-year, deepening deflation and mounting pressure for fresh stimulus.",
     "NBS", "OFFICIAL", "factory"),
    ("AFRICA \u00b7 SAHEL", "Militants raid a convoy; fuel prices spike",
     "An attack on a fuel convoy in the Sahel pushed regional diesel prices up 9% within a day.",
     "AFP", "REPORTED", "tanker"),
    ("MIDEAST \u00b7 GAZA", "Truce talks resume under mediator pressure",
     "Negotiators met for a third day; aid agencies warned of a worsening humanitarian squeeze.",
     "Al Jazeera", "REPORTED", "globe"),
    ("AMERICAS \u00b7 BRAZIL", "Amazon deforestation falls 22%",
     "Satellite data showed the annual loss down 22% from a year earlier, though fires rose in the cerrado.",
     "INPE", "OFFICIAL", "wildfire"),
    ("EUROPE \u00b7 ITALY", "Court convicts an ex-minister of corruption",
     "A six-year sentence ended a long trial; the defence said it would appeal the ruling.",
     "ANSA", "CLAIM", "scales"),
    ("ASIA \u00b7 TOKYO", "Nikkei slips as the yen strengthens",
     "The index closed down 0.9% as the yen firmed past 148 against the dollar; exporters led the decline.",
     "Nikkei", "CONFIRMED", "storm"),
    ("EUROPE \u00b7 GERMANY", "Bundestag passes an energy relief bill",
     "Lawmakers approved 12bn euros in household relief ahead of a cold snap forecast for the weekend.",
     "DPA", "OFFICIAL", "parliament"),
    ("AFRICA \u00b7 KENYA", "Marathon world record falls in Nairobi",
     "Kipruto ran 2:00:35 through the streets of the capital, taking 34 seconds off the standing mark.",
     "BBC Sport", "CONFIRMED", "stadium"),
]

ALSO = [
    ("POLITICS", "EU summit sets new 2035 emissions targets", "Politico"),
    ("CONFLICT", "Drone strike hits a depot near Kharkiv", "Reuters"),
    ("MARKETS", "Brent crude settles at $78 a barrel", "Bloomberg"),
    ("CLIMATE", "Typhoon warning issued for the Philippines", "PAGASA"),
    ("JUSTICE", "Tribunal opens a case on wartime abuses", "AP"),
    ("SPORT", "Champions League draw sets last-16 ties", "UEFA"),
    ("POLITICS", "Argentina's senate advances a budget bill", "Clarin"),
    ("CONFLICT", "Ceasefire holds a second day in a Sahel town", "AFP"),
    ("MARKETS", "Gold holds above $2,600 an ounce", "Kitco"),
    ("CLIMATE", "Pakistan flood relief passes $1bn", "Dawn"),
    ("JUSTICE", "Court blocks a mining permit on sacred land", "ABC"),
    ("SPORT", "Australia win the third ODI by six wickets", "Cricinfo"),
    ("POLITICS", "Canada unveils a housing supply package", "CBC"),
    ("CONFLICT", "Border shelling displaces 4,000 families", "UNHCR"),
    ("MARKETS", "Bitcoin slips below $61,000 in risk-off trade", "Coindesk"),
    ("CLIMATE", "Study warns of faster Antarctic ice loss", "Nature"),
    ("JUSTICE", "Drug kingpin extradited to face charges", "BBC"),
    ("SPORT", "Sinner reaches the ATP finals semis", "ATP"),
    ("POLITICS", "Turkey ratifies a trade pact with Gulf states", "Anadolu"),
    ("CONFLICT", "Mine blast kills three peacekeepers", "AP"),
    ("MARKETS", "Treasury yields ease as stocks stumble", "FT"),
    ("CLIMATE", "Record heat closes Sydney schools early", "Guardian"),
    ("JUSTICE", "Whistleblower sentence sparks protests", "Le Figaro"),
    ("SPORT", "Lakers edge the Celtics in a one-point thriller", "ESPN"),
    ("POLITICS", "Nigeria announces a fuel-subsidy overhaul", "Premium Times"),
]

NUMBERS = [
    ("62", "dead in Papua unrest", RED),
    ("13", "mourned in Kyiv", INK),
    ("6.00%", "India repo rate held", INK),
    ("-6,000", "US jobs in November", RED),
    ("-2.37%", "Nasdaq at the close", RED),
    ("41.7\u00b0C", "Sydney's December high", AMBER),
]

TIMELINE = [
    ("00:40", "Nasdaq closes down 2.37% in a tech-led selloff"),
    ("04:10", "RBI holds India's repo rate at 6.00%"),
    ("08:35", "Kyiv buries 13; the EU signals fresh sanctions"),
    ("11:55", "Sydney hits 41.7C, a December record"),
    ("18:20", "Papua toll revised to 62 as reinforcements arrive"),
]

# index name -> close-to-close percent move (bars from a zero line)
MARKS = [("S&P 500", -1.60), ("Nasdaq", -2.37), ("FTSE 100", -0.72),
         ("Nikkei 225", -0.94), ("DAX", -1.11), ("Gold", 0.35), ("Brent", -1.85)]

# stylised low-poly continent blobs in 0..1 space (cream land, paper field, no borders)
WORLD = [
    [(.06, .28), (.14, .18), (.24, .20), (.28, .30), (.22, .40), (.12, .42), (.06, .36)],
    [(.22, .46), (.30, .48), (.34, .60), (.30, .76), (.24, .84), (.20, .72), (.18, .56)],
    [(.44, .20), (.52, .16), (.56, .26), (.50, .34), (.45, .30)],
    [(.46, .38), (.58, .40), (.62, .58), (.54, .74), (.46, .66), (.44, .48)],
    [(.56, .22), (.74, .18), (.86, .26), (.84, .40), (.70, .44), (.58, .38)],
    [(.78, .66), (.90, .64), (.92, .76), (.82, .80), (.76, .74)],
]

# 15 pins (u, v) on the map frame, matching cards 1..15. Placed so no two circles
# (r=7 px on a ~972x150 field) overlap: minimum ~0.03 u / ~0.12 v separation.
PINS = [
    (.86, .24),   # 1 Papua        (far right / Oceania)
    (.54, .34),   # 2 Kyiv         (Europe)
    (.63, .50),   # 3 India        (South Asia)
    (.10, .26),   # 4 US           (North America)
    (.10, .44),   # 5 US markets
    (.88, .70),   # 6 Sydney       (Australia)
    (.47, .22),   # 7 France       (W Europe)
    (.72, .36),   # 8 China        (E Asia)
    (.44, .62),   # 9 Sahel        (Africa)
    (.60, .26),   # 10 Gaza        (Mideast)
    (.28, .60),   # 11 Brazil      (S America)
    (.50, .10),   # 12 Italy       (Europe north)
    (.78, .18),   # 13 Tokyo       (E Asia north)
    (.56, .18),   # 14 Germany
    (.40, .74),   # 15 Kenya        (E Africa)
]


def main():
    # Draw on a generously tall scratch sheet, then crop to the used height so no
    # band can ever fall off the page. Height is a pure function of the content.
    scratch_h = 2400
    img = Image.new("RGB", (PW, scratch_h), PAPER)
    d = ImageDraw.Draw(img)
    M = 26

    # ---- 1. MASTHEAD ------------------------------------------------------
    y = M
    d.text((M, y), "THE WORLD IN ONE DAY", font=serif(44), fill=INK)
    y += 54
    d.line([M, y, PW - M, y], fill=INK, width=3)
    y += 6
    d.text((M, y), "Friday 4 December 2026", font=sansb(15), fill=RED)
    d.text((M + 210, y + 2), "the day's news on one page", font=sans(13), fill=MUTED)
    d.text((PW - M, y + 2), "edition 04-12-2026 \u00b7 times UTC", font=mono(11),
           fill=MUTED, anchor="ra")
    y += 24
    teases = ["62 dead in Papua unrest", "Kyiv mourns 13", "Nasdaq closes -2.37%",
              "Sydney hits 41.7C"]
    d.rectangle([M, y, PW - M, y + 22], fill=INK)
    x = M + 8
    d.text((x, y + 4), "TOP", font=monob(11), fill=AMBER)
    x += 40
    for i, t in enumerate(teases):
        d.text((x, y + 4), t, font=mono(11), fill=(240, 238, 230))
        x += tw(d, t, mono(11)) + 10
        d.line([x, y + 5, x, y + 17], fill=(96, 102, 122), width=1)
        x += 12
    d.text((PW - M - 8, y + 4), "as of 23:59 UTC", font=mono(11), fill=AMBER, anchor="ra")
    y += 34

    # ---- 2. SIX KEY NUMBERS ----------------------------------------------
    cw = (PW - 2 * M) / 6
    d.rectangle([M, y, PW - M, y + 58], fill=PAPER_D)
    for i, (val, cap, col) in enumerate(NUMBERS):
        cx = M + i * cw
        if i:
            d.line([cx, y + 8, cx, y + 50], fill=RULE, width=1)
        d.text((cx + 12, y + 6), val, font=serif(23), fill=col)
        for j, ln in enumerate(wrap(d, cap, sans(9), cw - 20, 2)):
            d.text((cx + 12, y + 34 + j * 11), ln, font=sans(9), fill=MUTED)
    grain(img, (M, y + 2, PW - M, y + 56), hseed("numbers"), density=0.04)
    y += 58 + 10

    # ---- 3. UTC TIMELINE --------------------------------------------------
    d.text((M, y), "THE DAY IN UTC \u00b7 AS FILED", font=monob(11), fill=RED)
    y += 16
    seg = (PW - 2 * M) / len(TIMELINE)
    d.line([M + 20, y + 7, PW - M - 20, y + 7], fill=INK, width=2)
    for i, (t, ev) in enumerate(TIMELINE):
        cx = M + i * seg + 20                       # dot centre
        slot_c = M + i * seg + seg / 2              # segment centre (label slot)
        d.ellipse([cx - 6, y + 1, cx + 6, y + 13], fill=RED)
        d.text((cx, y + 16), t, font=monob(11), fill=INK, anchor="ma")
        # each caption is hard-clipped to its OWN segment and centred in it, so no
        # two captions can ever collide and none runs off the page edge
        d.text((slot_c, y + 30), clip(d, ev, sans(9), seg - 16), font=sans(9),
               fill=MUTED, anchor="ma")
    y += 48

    # ---- 4. 15 STORY CARDS (content-measured heights; 3 lead cards taller) ----
    d.line([M, y, PW - M, y], fill=INK, width=2)
    y += 4
    d.text((M, y), "FIFTEEN STORIES", font=monob(11), fill=INK)
    y += 16
    gap = 14
    colw = (PW - 2 * M - 2 * gap) // 3
    cols = [M, M + colw + gap, M + 2 * (colw + gap)]
    ys = [y, y, y]
    lead = {0, 1, 2}                          # first row reads as the lead stories
    for i, (region, head, det, src, level, scene) in enumerate(CARDS):
        c = i % 3
        x, yc = cols[c], ys[c]
        seed = hseed(head)
        # measure first so the card always fits its text
        hl = wrap(d, head, sansb(11), colw - 12, 2)
        dl = wrap(d, det, sans(9), colw - 12, 2)
        extra = 26 if i in lead else 0        # lead cards get a taller banner
        bh = int(colw / 3) + extra
        hcard = bh + 24 + len(hl) * 13 + 6 + len(dl) * 11 + 16
        d.rectangle([x, yc, x + colw, yc + hcard], fill=(252, 250, 245),
                    outline=RULE, width=1)
        banner(img, (x, yc, x + colw, yc + bh), scene, seed)
        d = ImageDraw.Draw(img)
        badge(d, x + 5, yc + bh + 5, level)
        d.text((x + colw - 6, yc + bh + 7), region, font=monob(8), fill=RED, anchor="ra")
        ty = yc + bh + 24
        for j, ln in enumerate(hl):
            d.text((x + 6, ty + j * 13), ln, font=sansb(11), fill=INK)
        ty += len(hl) * 13 + 6
        for j, ln in enumerate(dl):
            d.text((x + 6, ty + j * 11), ln, font=sans(9), fill=MUTED)
        d.text((x + 6, yc + hcard - 14), "\u2014 " + src, font=mono(8), fill=INK_2)
        ys[c] = yc + hcard + 8
    y = max(ys) + 6

    # ---- 5. WHERE IT HAPPENED (flat world map + numbered pins) ------------
    d.line([M, y, PW - M, y], fill=INK, width=2)
    y += 4
    d.text((M, y), "WHERE IT HAPPENED", font=monob(12), fill=INK)
    d.text((PW - M, y + 2), "15 stories \u00b7 six continents", font=mono(9),
           fill=MUTED, anchor="ra")
    y += 18
    mh = 150
    mx0, my0 = M, y
    mw = PW - 2 * M
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(238, 240, 238))
    grain(img, (mx0, my0, mx0 + mw, my0 + mh), hseed("map"), density=0.03)
    for blob in WORLD:
        poly = [(mx0 + u * mw, my0 + v * mh) for (u, v) in blob]
        d.polygon(poly, fill=(214, 210, 198))
        d.polygon(poly, outline=INK)
    for i, (u, v) in enumerate(PINS):
        px, py = mx0 + u * mw, my0 + v * mh
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED)
        d.text((px, py), str(i + 1), font=monob(8), fill=(248, 245, 238), anchor="mm")
    y += mh + 6
    d.text((M, y), "Key: pins 1-15 match the story cards above, numbered west to east.",
           font=mono(9), fill=MUTED)
    y += 16

    # ---- 6. ALSO ON FRIDAY (25 items, two balanced columns) ---------------
    d.line([M, y, PW - M, y], fill=INK, width=2)
    y += 4
    d.text((M, y), "ALSO ON FRIDAY 4 DECEMBER", font=monob(12), fill=INK)
    y += 18
    colgap = 24
    aw = (PW - 2 * M - colgap) / 2
    axs = [M, M + aw + colgap]
    ay = [y, y]
    for i, (region, head, src) in enumerate(ALSO):
        c = i % 2
        ax, yy = axs[c], ay[c]
        d.text((ax, yy), f"{16 + i}", font=monob(9), fill=RED)
        x2 = ax + 22
        rt = region + " "
        d.text((x2, yy), rt, font=monob(9), fill=INK)
        x2 += tw(d, rt, monob(9))
        d.text((x2, yy), clip(d, head + " \u2014 " + src, sans(9), aw - 22 - tw(d, rt, monob(9))),
               font=sans(9), fill=MUTED)
        ay[c] = yy + 13
    y = max(ay) + 8

    # ---- 7. MARKETS AT THE CLOSE + small bar chart ------------------------
    d.line([M, y, PW - M, y], fill=INK, width=2)
    y += 4
    d.text((M, y), "MARKETS AT THE CLOSE", font=monob(12), fill=INK)
    y += 18
    d.rectangle([M, y, PW - M, y + 18], fill=INK)
    d.text((M + 6, y + 4), "S&P -1.60  Nasdaq -2.37  FTSE -0.72  Nikkei -0.94  "
           "DAX -1.11  Gold +0.35  Brent -1.85  \u00b7  all vs prior close",
           font=mono(10), fill=(240, 238, 230))
    y += 26
    d.text((M, y), "THE DAY IN CHARTS \u2014 close-to-close % moves", font=monob(10),
           fill=RED)
    y += 16
    ch = 64
    zero = y + ch // 2
    d.line([M, zero, PW - M, zero], fill=INK, width=2)
    bw2 = (PW - 2 * M) / len(MARKS)
    for i, (name, pct) in enumerate(MARKS):
        cx = M + i * bw2 + bw2 / 2
        hgt = int(abs(pct) / 2.5 * (ch // 2 - 12))
        col = RED if pct < 0 else OLIVE
        if pct < 0:
            d.rectangle([cx - 15, zero, cx + 15, zero + hgt], fill=col)
            d.text((cx, zero + hgt + 3), f"{pct:+.2f}", font=monob(8), fill=col, anchor="ma")
        else:
            d.rectangle([cx - 15, zero - hgt, cx + 15, zero], fill=col)
            d.text((cx, zero - hgt - 12), f"{pct:+.2f}", font=monob(8), fill=col, anchor="ma")
        d.text((cx, zero + ch // 2 - 3), name, font=mono(8), fill=MUTED, anchor="ma")
    y += ch + 10

    # ---- 8. FOOTER --------------------------------------------------------
    d.line([M, y, PW - M, y], fill=INK, width=3)
    y += 5
    d.text((M, y), "DATE CHECK", font=monob(10), fill=RED)
    d.text((M + 76, y), clip(d, "Excluded as other days' news: the US payrolls "
           "revision (27 Nov), Tokyo CPI (28 Nov), the COP31 opening (30 Nov).",
           sans(9), PW - 2 * M - 82), font=sans(9), fill=MUTED)
    y += 15
    lx = M
    d.text((lx, y + 2), "KEY:", font=monob(9), fill=INK)
    lx += 30
    for lvl in ("CONFIRMED", "OFFICIAL", "CLAIM", "REPORTED"):
        w = tw(d, lvl, monob(8)) + 12
        d.rectangle([lx, y, lx + w, y + 14], fill=BADGE_COLS[lvl])
        d.text((lx + 6, y + 3), lvl, font=monob(8), fill=(245, 242, 234))
        lx += w + 8
    y += 20
    d.text((M, y), "40 stories, 6 numbers, 5 timeline hits \u00b7 drawings are "
           "flat-vector illustrations, not photographs \u00b7 compiled from listed sources.",
           font=mono(9), fill=INK_2)
    y += 14
    d.text((M, y), "THE WORLD IN ONE DAY \u2014 Friday 4 December 2026 \u00b7 "
           "all times UTC \u00b7 generated offline & deterministically.",
           font=mono(8), fill=MUTED)

    d.rectangle([2, 2, PW - 3, y + 12], outline=INK, width=2)
    # crop to the used height + a small bottom margin -> a page that always fits
    final_h = int(y) + 20
    out = img.crop((0, 0, PW, final_h))
    out.save("entry.png")
    print(f"wrote entry.png {out.size}, content ends at y={y:.0f}")


if __name__ == "__main__":
    main()
