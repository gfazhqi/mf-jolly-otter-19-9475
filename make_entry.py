#!/usr/bin/env python3
# make_entry.py - "THE WORLD IN ONE DAY" digest image for Friday 4 December 2026.
# PIL only, fully offline, fully deterministic (no time(), no random()).
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 249, 246)
INK = (18, 18, 20)
MUTED = (108, 108, 116)
SOFT = (146, 146, 154)
RULE = (206, 204, 198)
ACCENT = (176, 32, 40)          # one spot colour: newsprint red
PANEL = (238, 236, 229)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
_fc = {}


def font(name, size):
    key = (name, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FONT_DIR + name, size)
    return _fc[key]


def sans(sz):
    return font("DejaVuSans.ttf", sz)


def sansb(sz):
    return font("DejaVuSans-Bold.ttf", sz)


def mono(sz):
    return font("DejaVuSansMono.ttf", sz)


def monob(sz):
    return font("DejaVuSansMono-Bold.ttf", sz)


def canvas():
    img = Image.new("RGB", (W, H), PAPER)
    return img, ImageDraw.Draw(img)


def text(d, xy, s, f, fill=INK, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def fit(d, s, f, maxw):
    """Truncate s with an ellipsis so it fits maxw pixels."""
    if d.textlength(s, font=f) <= maxw:
        return s
    while s and d.textlength(s + "\u2026", font=f) > maxw:
        s = s[:-1]
    return s + "\u2026"


# ----------------------------------------------------------------------------
# ICONS - flat vector glyphs drawn with PIL primitives, 34x34 box at (x,y)
# ----------------------------------------------------------------------------
def ic_missile(d, x, y, c):
    d.line([x + 6, y + 28, x + 26, y + 8], fill=c, width=3)
    d.polygon([(x + 24, y + 4), (x + 32, y + 12), (x + 22, y + 14)], fill=c)
    d.line([x + 4, y + 24, x + 12, y + 30], fill=c, width=2)
    d.line([x + 2, y + 20, x + 8, y + 26], fill=c, width=2)


def ic_tanker(d, x, y, c):
    d.polygon([(x + 4, y + 20), (x + 30, y + 20), (x + 26, y + 30), (x + 8, y + 30)], outline=c, width=2)
    for i in range(3):
        d.rectangle([x + 8 + i * 7, y + 12, x + 12 + i * 7, y + 20], outline=c, width=1)
    d.line([x + 2, y + 32, x + 32, y + 32], fill=c, width=2)


def ic_downtrend(d, x, y, c):
    d.line([x + 4, y + 5, x + 4, y + 29], fill=c, width=2)
    d.line([x + 4, y + 29, x + 30, y + 29], fill=c, width=2)
    d.line([x + 6, y + 9, x + 15, y + 16, x + 22, y + 14, x + 29, y + 25], fill=c, width=3)
    d.polygon([(x + 29, y + 25), (x + 22, y + 24), (x + 27, y + 19)], fill=c)


def ic_bank(d, x, y, c):
    d.polygon([(x + 17, y + 3), (x + 32, y + 12), (x + 2, y + 12)], fill=c)
    for i in range(4):
        d.rectangle([x + 5 + i * 7, y + 16, x + 8 + i * 7, y + 27], outline=c, width=2)
    d.rectangle([x + 2, y + 28, x + 32, y + 31], fill=c)


def ic_factory(d, x, y, c):
    d.rectangle([x + 2, y + 18, x + 32, y + 31], outline=c, width=2)
    d.polygon([(x + 6, y + 18), (x + 6, y + 10), (x + 12, y + 18)], outline=c, width=2)
    d.rectangle([x + 14, y + 6, x + 18, y + 18], outline=c, width=2)
    for i in range(3):
        d.rectangle([x + 6 + i * 8, y + 22, x + 11 + i * 8, y + 27], outline=c, width=1)


def ic_thermo(d, x, y, c):
    d.ellipse([x + 12, y + 2, x + 20, y + 10], fill=c)
    d.rectangle([x + 14, y + 6, x + 18, y + 24], fill=c)
    d.ellipse([x + 10, y + 20, x + 22, y + 32], fill=c)
    for i in range(3):
        d.line([x + 22, y + 8 + i * 4, x + 30, y + 8 + i * 4], fill=c, width=2)


def ic_scales(d, x, y, c):
    d.line([x + 17, y + 4, x + 17, y + 30], fill=c, width=2)
    d.line([x + 6, y + 10, x + 28, y + 10], fill=c, width=2)
    d.line([x + 6, y + 10, x + 2, y + 20], fill=c, width=1)
    d.line([x + 6, y + 10, x + 10, y + 20], fill=c, width=1)
    d.line([x + 28, y + 10, x + 24, y + 20], fill=c, width=1)
    d.line([x + 28, y + 10, x + 32, y + 20], fill=c, width=1)
    d.arc([x + 1, y + 16, x + 11, y + 26], 0, 180, fill=c, width=2)
    d.arc([x + 23, y + 16, x + 33, y + 26], 0, 180, fill=c, width=2)
    d.rectangle([x + 11, y + 30, x + 23, y + 32], fill=c)


def ic_train(d, x, y, c):
    d.rounded_rectangle([x + 6, y + 3, x + 28, y + 24], radius=5, outline=c, width=2)
    d.rectangle([x + 10, y + 7, x + 24, y + 14], outline=c, width=1)
    d.line([x + 3, y + 14, x + 6, y + 14], fill=c, width=2)
    d.line([x + 28, y + 14, x + 31, y + 14], fill=c, width=2)
    d.line([x + 8, y + 24, x + 5, y + 31], fill=c, width=2)
    d.line([x + 26, y + 24, x + 29, y + 31], fill=c, width=2)
    d.ellipse([x + 9, y + 17, x + 13, y + 21], fill=c)
    d.ellipse([x + 21, y + 17, x + 25, y + 21], fill=c)


def ic_flag(d, x, y, c):
    d.line([x + 8, y + 3, x + 8, y + 31], fill=c, width=2)
    d.polygon([(x + 8, y + 4), (x + 30, y + 9), (x + 8, y + 16)], outline=c, width=2)


def ic_globe(d, x, y, c):
    d.ellipse([x + 3, y + 3, x + 31, y + 31], outline=c, width=2)
    d.line([x + 3, y + 17, x + 31, y + 17], fill=c, width=1)
    d.arc([x + 9, y + 3, x + 25, y + 31], 90, 270, fill=c, width=1)
    d.arc([x + 9, y + 3, x + 25, y + 31], 270, 90, fill=c, width=1)


def ic_network(d, x, y, c):
    pts = [(x + 17, y + 5), (x + 6, y + 27), (x + 28, y + 27), (x + 30, y + 11), (x + 4, y + 12)]
    d.line([pts[0], pts[1]], fill=c, width=2)
    d.line([pts[0], pts[2]], fill=c, width=2)
    d.line([pts[1], pts[2]], fill=c, width=2)
    d.line([pts[0], pts[3]], fill=c, width=2)
    d.line([pts[1], pts[4]], fill=c, width=2)
    for p in pts:
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=c)


def ic_flame(d, x, y, c):
    d.polygon([(x + 17, y + 3), (x + 27, y + 18), (x + 24, y + 29),
               (x + 10, y + 29), (x + 7, y + 18)], fill=c)
    d.polygon([(x + 17, y + 14), (x + 22, y + 24), (x + 12, y + 24)], fill=PANEL)


def ic_cross(d, x, y, c):
    d.rectangle([x + 13, y + 3, x + 21, y + 31], fill=c)
    d.rectangle([x + 5, y + 11, x + 29, y + 19], fill=c)


def ic_drop(d, x, y, c):
    d.polygon([(x + 17, y + 3), (x + 28, y + 22), (x + 6, y + 22)], fill=c)
    d.ellipse([x + 6, y + 14, x + 28, y + 30], fill=c)


def ic_bolt(d, x, y, c):
    d.polygon([(x + 18, y + 2), (x + 8, y + 18), (x + 16, y + 18),
               (x + 12, y + 32), (x + 26, y + 13), (x + 18, y + 13)], fill=c)


def ic_doc(d, x, y, c):
    d.polygon([(x + 7, y + 3), (x + 22, y + 3), (x + 29, y + 10), (x + 29, y + 31), (x + 7, y + 31)],
              outline=c, width=2)
    for i in range(4):
        d.line([x + 11, y + 14 + i * 4, x + 25, y + 14 + i * 4], fill=c, width=1)


def ic_ballot(d, x, y, c):
    d.rectangle([x + 3, y + 12, x + 31, y + 30], outline=c, width=2)
    d.line([x + 12, y + 22, x + 16, y + 26, x + 24, y + 16], fill=c, width=3)
    d.rectangle([x + 12, y + 3, x + 22, y + 14], outline=c, width=2)


ICONS = {
    "missile": ic_missile, "tanker": ic_tanker, "downtrend": ic_downtrend,
    "bank": ic_bank, "factory": ic_factory, "thermo": ic_thermo,
    "scales": ic_scales, "train": ic_train, "flag": ic_flag,
    "globe": ic_globe, "network": ic_network, "flame": ic_flame,
    "cross": ic_cross, "drop": ic_drop, "bolt": ic_bolt,
    "doc": ic_doc, "ballot": ic_ballot,
}

DATE_LINE = "Friday 4 December 2026 \u00b7 the day's news on one page \u00b7 times UTC"
TICKER = ("PAPUA DEATH TOLL PROBED \u2014 Kyiv mourns 13 shot by police \u2014 "
          "Nasdaq closes down 2.37% as US sheds 6,000 jobs")


def band_masthead(d):
    y = 20
    text(d, (34, y), "THE WORLD IN ONE DAY", sansb(46), INK)
    d.rectangle([34, y + 58, 34 + 470, y + 64], fill=ACCENT)
    text(d, (34, y + 76), DATE_LINE, sans(15), MUTED)
    # ticker strip
    ty = y + 104
    d.rectangle([34, ty, W - 34, ty + 26], fill=PANEL)
    d.rectangle([34, ty, 38, ty + 26], fill=ACCENT)
    text(d, (50, ty + 7), fit(d, TICKER, sans(13), W - 100), sans(13), INK)
    return ty + 26 + 12


# ----------------------------------------------------------------------------
# NUMBERS STRIP (6 tiles: big value + small caption)
# ----------------------------------------------------------------------------
NUMBERS = [
    ("62", "dead in Papua unrest", ACCENT),
    ("13", "mourned in Kyiv", ACCENT),
    ("6.00%", "India repo rate held", INK),
    ("\u22126,000", "US jobs lost in Nov", ACCENT),
    ("\u22122.37%", "Nasdaq close", ACCENT),
    ("41.7C", "Sydney max temp", INK),
]


def band_numbers(d, y):
    x0, x1 = 34, W - 34
    gap = 8
    tw = (x1 - x0 - gap * 5) // 6
    d.line([x0, y, x1, y], fill=RULE, width=1)
    top = y + 8
    for i, (val, cap, col) in enumerate(NUMBERS):
        tx = x0 + i * (tw + gap)
        d.rectangle([tx, top, tx + tw, top + 52], fill=PANEL)
        text(d, (tx + tw // 2, top + 4), val, sansb(24), col, anchor="ma")
        text(d, (tx + tw // 2, top + 35), fit(d, cap, sans(10), tw - 8),
             sans(10), MUTED, anchor="ma")
    return top + 52 + 8


# ----------------------------------------------------------------------------
# UTC TIMELINE (5 timestamped events)
# ----------------------------------------------------------------------------
TIMELINE = [
    ("00:40", "Kyiv mourns 13 shot by police"),
    ("07:15", "Papua unrest death toll reaches 62"),
    ("11:30", "RBI holds repo rate at 6.00%"),
    ("16:00", "Nasdaq closes \u22122.37% on jobs miss"),
    ("21:30", "Sydney sets 41.7C December record"),
]


def band_timeline(d, y):
    x0, x1 = 34, W - 34
    text(d, (x0, y), "THE DAY IN UTC", sansb(12), ACCENT)
    ly = y + 40
    d.line([x0, ly, x1, ly], fill=INK, width=2)
    n = len(TIMELINE)
    step = (x1 - x0) / (n - 1)
    for i, (t, label) in enumerate(TIMELINE):
        cx = x0 + i * step
        up = i % 2 == 1          # items 0,2,4 below axis -> no clash with the title row
        d.ellipse([cx - 5, ly - 5, cx + 5, ly + 5], fill=PAPER, outline=ACCENT, width=3)
        # edge anchors: first starts at left margin, last ends at right margin
        if i == 0:
            anc = "la"
        elif i == n - 1:
            anc = "ra"
        else:
            anc = "ma"
        if up:
            text(d, (cx, ly - 30), t, monob(13), INK, anchor=anc)
            text(d, (cx, ly - 15), fit(d, label, sans(10), 190), sans(10), MUTED, anchor=anc)
        else:
            text(d, (cx, ly + 9), t, monob(13), INK, anchor=anc)
            text(d, (cx, ly + 24), fit(d, label, sans(10), 190), sans(10), MUTED, anchor=anc)
    return ly + 38


# ----------------------------------------------------------------------------
# STORY CARDS (15) - icon, region, badge, headline, 2 detail lines, source
# badge colours: CONFIRMED=red, OFFICIAL=ink, CLAIM=amber, REPORTED=grey
# ----------------------------------------------------------------------------
BADGE_COL = {"CONFIRMED": (176, 32, 40), "OFFICIAL": (28, 62, 118),
             "CLAIM": (150, 96, 8), "REPORTED": (92, 92, 100)}

CARDS = [
    ("missile", "ASIA-PACIFIC", "REPORTED", "Six killed in Papua Highlands raid",
     "Six killed near Timika as unrest spreads in the Highlands.",
     "Week's toll rises to 62; Jakarta orders a police inquiry.",
     "Antara / Reuters"),
    ("cross", "EUROPE", "CONFIRMED", "Kyiv mourns 13 shot by police",
     "A national silence as thousands filed past candles in Kyiv.",
     "The 13 were killed in the 2024 crackdown; tributes led.",
     "Ukrinform"),
    ("bank", "SOUTH ASIA", "OFFICIAL", "India holds repo rate at 6.00%",
     "The RBI kept its benchmark for a fifth meeting, citing core.",
     "The rupee firmed 0.2% against the dollar after the call.",
     "Reserve Bank of India"),
    ("downtrend", "NORTH AMERICA", "CONFIRMED", "US sheds 6,000 jobs in November",
     "Payrolls fell for the first time in 11 months in November.",
     "Unemployment ticked up to 4.3%; factories shed the most.",
     "US Bureau of Labor Statistics"),
    ("bolt", "NORTH AMERICA", "CONFIRMED", "Nasdaq closes down 2.37%",
     "The tech index led a selloff after the weak payrolls print.",
     "The S&P 500 fell 1.8%; the Dow lost 460 points on the day.",
     "Nasdaq / CNBC"),
    ("thermo", "OCEANIA", "OFFICIAL", "Sydney hits 41.7C December record",
     "Penrith's 41.7C was the hottest December reading on record.",
     "Total fire bans covered Greater Sydney as heat pushed inland.",
     "Bureau of Meteorology"),
    ("flame", "MIDDLE EAST", "REPORTED", "Airstrikes hit Yemen port city",
     "Strikes near Hodeidah damaged fuel storage overnight.",
     "Red Sea transits slowed as insurers raised war-risk premiums.",
     "AP / Al Jazeera"),
    ("tanker", "AFRICA", "REPORTED", "Tanker hijacked off Somalia coast",
     "A EU naval force tracked a vessel seized off Mogadishu.",
     "The crew of 22 were unharmed; a ransom demand is expected.",
     "EUNAVFOR / Reuters"),
    ("scales", "EUROPE", "OFFICIAL", "ICC issues warrant over Sudan atrocities",
     "Judges named a militia commander over killings in Darfur.",
     "Khartoum rejected the court's jurisdiction within hours.",
     "International Criminal Court"),
    ("ballot", "SOUTH AMERICA", "CONFIRMED", "Brazil run-off campaign closes",
     "Both candidates made final appeals in Sao Paulo pre-vote.",
     "Polls showed a 4-point gap with 8% still undecided.",
     "Superior Electoral Court"),
    ("train", "EUROPE", "CONFIRMED", "Rail strike halts French network",
     "SNCF cut two-thirds of high-speed trains for a second day.",
     "Eurostar ran a reduced timetable as unions pressed pay.",
     "SNCF / Reuters"),
    ("factory", "ASIA-PACIFIC", "OFFICIAL", "China factory PMI slips to 49.2",
     "The official gauge stayed below 50 for a seventh month.",
     "New export orders fell to a nine-month low, figures show.",
     "National Bureau of Statistics"),
    ("drop", "AFRICA", "REPORTED", "Floods displace 40,000 in Kenya",
     "Torrential rain burst riverbanks across the Rift Valley.",
     "Aid agencies warned cholera risk was rising near Kisumu.",
     "Kenya Red Cross"),
    ("network", "NORTH AMERICA", "REPORTED", "Major outage hits cloud provider",
     "A four-hour failure at a US cloud region hit retail apps.",
     "The provider blamed a routing error; services recovered.",
     "Service status pages"),
    ("globe", "EUROPE", "OFFICIAL", "COP30 closes with finance deal",
     "Delegates in Baku agreed a $300bn adaptation fund by 2030.",
     "Poorer nations called the headline figure far too small.",
     "UNFCCC"),
]


def band_cards(d, y):
    x0, x1 = 34, W - 34
    gap = 8
    cw = (x1 - x0 - gap * 2) // 3
    rows = 5
    rh = 71
    vgap = 4
    text(d, (x0, y), "THE DAY'S STORIES  \u2014  15 OF 40", sansb(12), ACCENT)
    gy = y + 16
    for i, (icon, region, badge, head, l1, l2, src) in enumerate(CARDS):
        r, c = divmod(i, 3)
        cx = x0 + c * (cw + gap)
        cy = gy + r * (rh + vgap)
        d.rectangle([cx, cy, cx + cw, cy + rh], outline=RULE, width=1)
        d.rectangle([cx, cy, cx + 3, cy + rh], fill=ACCENT)
        ix, iy = cx + 9, cy + 8
        ICONS[icon](d, ix, iy, INK)
        tx = ix + 42
        tw = cw - 42 - 10
        # region + badge row
        text(d, (tx, cy + 7), region, sansb(9), MUTED)
        bw = int(d.textlength(badge, font=sansb(8))) + 10
        bx = cx + cw - bw - 7
        bc = BADGE_COL[badge]
        d.rectangle([bx, cy + 6, bx + bw, cy + 18], fill=PAPER, outline=bc, width=1)
        text(d, (bx + bw / 2, cy + 12), badge, sansb(8), bc, anchor="mm")
        # headline (bold, may wrap)
        text(d, (tx, cy + 20), fit(d, head, sansb(11), tw), sansb(11), INK)
        dy = cy + 35
        for line in (l1, l2):
            text(d, (tx, dy), fit(d, line, sans(8), tw), sans(8), (60, 60, 66))
            dy += 11
        text(d, (tx, cy + rh - 11), fit(d, "\u2014 " + src, sans(8), tw), sans(8), SOFT)
    return gy + rows * (rh + vgap) + 2


# ----------------------------------------------------------------------------
# ALSO ON FRIDAY 4 DECEMBER (25 items, numbered 16-40, two columns)
# ----------------------------------------------------------------------------
ALSO = [
    ("ASIA-PACIFIC", "Japan PM orders stimulus review after weak household spending", "NHK"),
    ("EUROPE", "Germany posts first monthly trade surplus rise in six months", "Destatis"),
    ("MIDDLE EAST", "Gulf states open talks on shared grid for green hydrogen", "WAM"),
    ("AFRICA", "Nigeria central bank raises rates to 27.5% to curb inflation", "CBN"),
    ("NORTH AMERICA", "US Senate advances stopgap bill to avert shutdown", "Congress.gov"),
    ("SOUTH AMERICA", "Argentina grain exports hit record on bumper wheat crop", "Reuters"),
    ("ASIA-PACIFIC", "South Korea chip exports rise 11% on AI demand", "Korea Customs"),
    ("EUROPE", "UK inflation eases to 2.6%, paving way for rate cut", "ONS"),
    ("OCEANIA", "New Zealand dairy auction prices climb 3.1%", "GlobalDairyTrade"),
    ("AFRICA", "Egypt signs $1.5bn IMF disbursement after review", "IMF"),
    ("NORTH AMERICA", "Canada GDP grows 0.3%, beating forecasts", "StatCan"),
    ("EUROPE", "EU agrees 15th sanctions package on Russia", "Council of the EU"),
    ("ASIA-PACIFIC", "Indonesia volcano alert raised near Merapi", "BNPB"),
    ("MIDDLE EAST", "Saudi Arabia cuts January crude prices for Asia", "Saudi Aramco"),
    ("SOUTH AMERICA", "Chile copper output falls 2% on mine strike", "Cochilco"),
    ("EUROPE", "Spain unemployment falls to lowest since 2008", "INE"),
    ("AFRICA", "South Africa rand firms after budget statement", "SARB"),
    ("NORTH AMERICA", "US mortgage rates dip to 6.4% as bond yields fall", "Freddie Mac"),
    ("ASIA-PACIFIC", "Australia retail sales flat in November", "ABS"),
    ("EUROPE", "Turkey lira steadies after surprise rate hike", "CBRT"),
    ("MIDDLE EAST", "Qatar signs 27-year gas deal with Asian buyer", "QatarEnergy"),
    ("AFRICA", "Kenya shilling strengthens for third straight day", "CBK"),
    ("NORTH AMERICA", "Mexico remittances hit monthly record", "Banxico"),
    ("EUROPE", "Norway fund excludes two firms over emissions", "Norges Bank"),
    ("ASIA-PACIFIC", "Singapore PMI returns to expansion at 50.4", "SIPMM"),
]


def band_also(d, y):
    x0, x1 = 34, W - 34
    text(d, (x0, y), "ALSO ON FRIDAY 4 DECEMBER", sansb(12), ACCENT)
    d.line([x0, y + 15, x1, y + 15], fill=RULE, width=1)
    colw = (x1 - x0) // 2
    top = y + 21
    lead = 9
    half = 13
    for i, (region, head, src) in enumerate(ALSO):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        bx = x0 + col * colw
        by = top + row * lead
        num = i + 16
        text(d, (bx, by), "%d" % num, monob(9), ACCENT)
        line = "%s %s \u2014 %s" % (region, head, src)
        text(d, (bx + 20, by), fit(d, line, sans(9), colw - 26), sans(9), INK)
    return top + half * lead + 2


def band_markets(d, y):
    x0, x1 = 34, W - 34
    d.line([x0, y, x1, y], fill=INK, width=2)
    text(d, (x0, y + 5), "MARKETS AT THE CLOSE", sansb(12), ACCENT)
    line = ("S&P 500 4,916.20 \u22121.81% | Dow 40,120 \u22120.9% | Nasdaq 16,241 \u22122.37% | "
            "FTSE +0.2% | DAX \u22120.6% | Nikkei +0.3% | HSI \u22121.1% | Brent $74.10 +1.2% | "
            "Gold $2,664 +0.4% | BTC $96,100 \u22123.1% | US10y 4.28%")
    text(d, (x0, y + 22), fit(d, line, mono(8), x1 - x0), mono(8), INK)
    return y + 22 + 14


# ----------------------------------------------------------------------------
# BAR CHART - close-to-close % moves, zero line, negative bars downward
# ----------------------------------------------------------------------------
CHART = [("S&P", -1.81), ("Dow", -1.14), ("Nasdaq", -2.37), ("FTSE", 0.20),
         ("DAX", -0.60), ("Nikkei", 0.30), ("HSI", -1.10), ("Brent", 1.20),
         ("Gold", 0.40), ("BTC", -3.10)]


def band_chart(d, y):
    x0, x1 = 34, W - 34
    text(d, (x0, y), "THE DAY IN CHARTS  \u2014  CLOSE-TO-CLOSE % MOVE", sansb(12), ACCENT)
    top = y + 20
    base = top + 18              # zero line
    amp = 8                      # px per 1% (kept shallow so value/ticker rows never collide)
    maxh = max(abs(v) for _, v in CHART) * amp
    valrow = int(base + maxh + 4)     # one aligned row of value labels below all bars
    tickrow = valrow + 12             # ticker labels on a second aligned row
    d.line([x0, base, x1, base], fill=INK, width=1)
    n = len(CHART)
    step = (x1 - x0) / n
    bw = int(step * 0.5)
    for i, (label, pct) in enumerate(CHART):
        cx = x0 + i * step + step / 2
        h = int(abs(pct) * amp)
        col = ACCENT if pct < 0 else (28, 62, 118)
        if pct < 0:
            d.rectangle([cx - bw / 2, base, cx + bw / 2, base + h], fill=col)
        else:
            d.rectangle([cx - bw / 2, base - h, cx + bw / 2, base], fill=col)
        text(d, (cx, valrow), "%+.2f" % pct, sansb(8), col, anchor="ma")
        text(d, (cx, tickrow), label, sans(8), MUTED, anchor="ma")
    return tickrow + 12


# ----------------------------------------------------------------------------
# FOOTER - date check, badge legend, identity line
# ----------------------------------------------------------------------------
FOOTER_CHECK = ("DATE CHECK \u2014 excluded: 'US election result' (5 Nov), 'G20 summit opens' (18 Nov), "
                "'Bond film premiere' (28 Nov) \u2014 not from 4 December 2026.")
LEGEND = [("CONFIRMED", (176, 32, 40)), ("OFFICIAL", (28, 62, 118)),
          ("CLAIM", (150, 96, 8)), ("REPORTED", (92, 92, 100))]


def band_footer(d, y):
    x0, x1 = 34, W - 34
    d.line([x0, y, x1, y], fill=INK, width=2)
    text(d, (x0, y + 5), fit(d, FOOTER_CHECK, sans(8), x1 - x0), sans(8), MUTED)
    ly = y + 18
    lx = x0
    for name, col in LEGEND:
        d.rectangle([lx, ly + 2, lx + 8, ly + 10], fill=PAPER, outline=col, width=1)
        text(d, (lx + 12, ly), name, sansb(8), col)
        lx += 12 + int(d.textlength(name, font=sansb(8))) + 18
    text(d, (x1, ly), "40 stories, 6 numbers, 5 timeline hits", mono(8), SOFT, anchor="ra")


def main():
    img, d = canvas()
    d.rectangle([0, 0, W - 1, H - 1], outline=RULE, width=1)
    y = band_masthead(d)
    d.line([34, y, W - 34, y], fill=INK, width=2)
    y2 = band_numbers(d, y)
    print("numbers: bottom y=%d" % y2)
    y3 = band_timeline(d, y2)
    print("timeline: bottom y=%d" % y3)
    d.line([34, y3, W - 34, y3], fill=RULE, width=1)
    y4 = band_cards(d, y3 + 8)
    print("cards: bottom y=%d" % y4)
    y5 = band_also(d, y4 + 5)
    print("also: bottom y=%d" % y5)
    y6 = band_markets(d, y5 + 3)
    print("markets: bottom y=%d" % y6)
    y7 = band_chart(d, y6 + 5)
    print("chart: bottom y=%d" % y7)
    band_footer(d, 1024 - 28)
    img.save("entry.png")
    print("entry.png written")


if __name__ == "__main__":
    main()
