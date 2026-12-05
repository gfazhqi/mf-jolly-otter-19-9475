#!/usr/bin/env python3
"""make_entry.py -- draw entry.png: a 1024x1024 "one day of world news" page.

Fully offline and deterministic: all content is baked in as data, and the
only "randomness" is a rotation seeded from a hash of that content, so two
runs write byte-identical PNGs (no clock, no random()).

Run:  python3 make_entry.py    ->  entry.png   (in the current directory)
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---- palette: paper, ink, and ONE spot colour (printer's red) --------------
PAPER = (246, 243, 235)
INK = (24, 23, 21)
MUTED = (96, 92, 84)
ACCENT = (168, 31, 31)          # the single spot colour
BADGE_OK = (28, 96, 58)         # CONFIRMED / OFFICIAL
BADGE_WARN = (150, 96, 18)      # CLAIM / REPORTED
HAIR = (208, 203, 193)

FONTS = {
    "mast": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "head": "/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "kick": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "body": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf",
    "bodyb": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "monob": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}
_fcache = {}


def font(role, size):
    key = (role, size)
    if key not in _fcache:
        _fcache[key] = ImageFont.truetype(FONTS[role], size)
    return _fcache[key]


DAY = "Friday 4 December 2026"

# ---- helpers ---------------------------------------------------------------


def wrap(d, s, f, maxw):
    """Greedy word wrap; returns a list of lines fitting maxw pixels."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def hrule(d, y, x0, x1, w=1, c=INK):
    d.rectangle([x0, y, x1, y + w - 1], fill=c)


# ---- content: 6 key numbers (value, caption) -------------------------------
NUMBERS = [
    ("62", "dead, Papua unrest"),
    ("13", "mourned in Kyiv"),
    ("6.00%", "India repo rate"),
    ("-6,000", "US jobs, Nov"),
    ("-2.37%", "Nasdaq close"),
    ("41.7C", "Sydney max"),
]

# ---- content: UTC timeline (time, event) -----------------------------------
TIMELINE = [
    ("01:04", "Saudi downs cruise missile"),
    ("04:44", "RBI hikes repo to 6.00%"),
    ("13:30", "US Nov payrolls -6,000"),
    ("14:00", "Chess title game 9 drawn"),
    ("20:05", "TSMC flags new US plant"),
]


def band_numbers(d, y, x0, x1):
    colw = (x1 - x0) / len(NUMBERS)
    fv, fc = font("head", 26), font("body", 10)
    for i, (v, cap) in enumerate(NUMBERS):
        cx = x0 + i * colw
        d.text((cx, y), v, font=fv, fill=ACCENT)
        d.text((cx, y + 30), wrap(d, cap, fc, colw - 6)[0], font=fc, fill=MUTED)
    y += 58
    hrule(d, y, x0, x1, 2)
    return y + 8


def band_timeline(d, y, x0, x1):
    f = font("monob", 12)
    parts = [f"{t} {ev}" for t, ev in TIMELINE]
    line = " | ".join(parts)
    for ln in wrap(d, line, f, x1 - x0):
        d.text((x0, y), ln, font=f, fill=INK)
        y += 16
    y += 4
    hrule(d, y, x0, x1, 1)
    return y + 8

# ---- content: 15 featured story cards --------------------------------------
# (region, headline, detail, source, confidence)
CARDS = [
    ("UKRAINE", "Kyiv mourns 13, missiles return",
     "Flags at half-mast for 13 killed in 2-3 Dec strikes; ballistic missiles hit the capital again Friday night.",
     "Reuters / Kyiv City", "CONFIRMED"),
    ("INDONESIA", "Papua unrest toll rises to 62",
     "National police said Friday 62 dead, 69 hurt after days of unrest; the figure is for the week.",
     "AP / Nat. Police", "OFFICIAL"),
    ("IRAN", "IRGC claims three tankers mined",
     "The Guards said Friday three tankers exploded near Hormuz since Thursday night; no ship was named.",
     "Reuters / IRGC", "CLAIM"),
    ("N. KOREA", "Kim back home by train at dawn",
     "State media said Friday the leader ended his first state visit to China and crossed back overnight.",
     "KCNA / Reuters", "OFFICIAL"),
    ("INDIA", "RBI surprises with 50bp hike",
     "The repo rate rose to 6.00% on Friday; inflation runs at 6.1% and the year's growth forecast held at 7.5%.",
     "RBI / Reuters", "OFFICIAL"),
    ("USA", "US payrolls shrink by 6,000",
     "November jobs fell 6,000 against +90,000 expected; unemployment stayed at 4.0%.",
     "BLS", "OFFICIAL"),
    ("USA", "Nvidia -7.8%, Nasdaq -2.37%",
     "AI names slid Friday on a report of softer demand and a delay to next-quarter chips.",
     "WSJ / markets", "CONFIRMED"),
    ("RUSSIA", "Blast at Sarov plant kills five",
     "Officials said Friday a gunpowder plant explosion killed five; no radiation release was reported.",
     "AP / Reuters", "REPORTED"),
    ("PHILIPPINES", "Sara Duterte takes the stand",
     "The vice-president testified Friday in her impeachment trial; a Senate vote is set for 17 December.",
     "AP / Inquirer", "CONFIRMED"),
    ("ITALY", "24-hour strike halts travel",
     "Grassroots unions stopped trains, flights and schools across Italy on Friday.",
     "US Embassy / Transport", "CONFIRMED"),
    ("AUSTRALIA", "Sydney bakes at 41.7C",
     "The season's first heatwave hit Friday; total fire bans were in force statewide.",
     "BoM / Reuters", "CONFIRMED"),
    ("S. KOREA", "Appeals court cuts Yoon term",
     "A Seoul appeals court on Friday reduced the former president's sentence to 23 years.",
     "Reuters / Yonhap", "OFFICIAL"),
    ("USA", "Bolton sentenced to six months",
     "A Maryland court on Friday sentenced the former adviser over mishandled classified material.",
     "AP / Reuters", "CONFIRMED"),
    ("URUGUAY", "Mercosur chair passes to Milei",
     "Leaders met Friday in Montevideo as the bloc's rotating chairmanship changed hands.",
     "Reuters", "CONFIRMED"),
    ("SWITZERLAND", "Chess title match 5.5-3.5",
     "Game nine was drawn in Geneva on Friday; the challenger has still to win a game.",
     "FIDE", "OFFICIAL"),
]


def band_teaser(d, y, x0, x1):
    """One-line ticker of three top-story teasers, under the masthead rule."""
    teaser = ("TOP: Kyiv mourns 13, then missiles return  *  "
              "Papua toll rises to 62  *  Hormuz mine claim denied by shippers")
    f = font("body", 13)
    d.text(((x0 + x1 - d.textlength(teaser, font=f)) / 2, y), teaser,
           font=f, fill=MUTED)
    hrule(d, y + 21, x0, x1, 1)
    return y + 30


def badge(d, x, y, label):
    """Solid confidence chip; returns its pixel width."""
    f = font("kick", 10)
    tw = d.textlength(label, font=f)
    col = BADGE_OK if label in ("CONFIRMED", "OFFICIAL") else BADGE_WARN
    d.rectangle([x, y, x + tw + 12, y + 15], fill=col)
    d.text((x + 6, y + 3), label, font=f, fill=PAPER)
    return tw + 12


def band_cards(d, y, x0, x1):
    """3 columns x 5 rows of story cards; returns the y after the block."""
    cols, gap = 3, 10
    cw = (x1 - x0 - (cols - 1) * gap) / cols
    f_h, f_b, f_s, f_k = (font("head", 15), font("body", 11),
                          font("serif", 9), font("kick", 10))
    for r in range(5):
        ry = y
        maxb = 0
        for c in range(cols):
            idx = r * cols + c
            reg, head, det, src, conf = CARDS[idx]
            cx, yy = x0 + c * (cw + gap), ry
            off = badge(d, cx, yy, conf)
            d.text((cx + off + 6, yy + 2), reg, font=f_k, fill=MUTED)
            yy += 18
            for ln in wrap(d, head, f_h, cw)[:2]:
                d.text((cx, yy), ln, font=f_h, fill=INK)
                yy += 17
            for ln in wrap(d, det, f_b, cw)[:4]:
                d.text((cx, yy), ln, font=f_b, fill=MUTED)
                yy += 13
            d.text((cx, yy), src, font=f_s, fill=ACCENT)
            maxb = max(maxb, yy - ry + 14)
        for c in range(1, cols):
            sx = x0 + c * (cw + gap) - gap / 2
            d.line([sx, ry - 2, sx, ry + maxb - 6], fill=HAIR, width=1)
        y = ry + maxb + 6
    return y


# ---- content: 25 more one-line items (16-40) --------------------------------
ALSO = [
    ("CANADA", "Jobs -24,000, jobless 6.4% - StatCan"),
    ("TAIWAN", "TSMC adds $100bn US investment - Reuters"),
    ("MADAGASCAR", "Warrant out for ex-president - Reuters"),
    ("TUNISIA", "Migrant boat sinks, 23 dead - Reuters"),
    ("PAKISTAN", "Offers to host Iran-US talks - Reuters"),
    ("IRAN", "President says ready to talk - Reuters"),
    ("MOZAMBIQUE", "Debt-relief talks advance - Reuters"),
    ("SOMALIA", "Cholera cases hit yearly high - WHO"),
    ("AUSTRALIA", "Woolworths hack hits 14m records - AAP"),
    ("AUSTRALIA", "Court: store discounts misled - Reuters"),
    ("S. KOREA", "Benchmark closes -5.01% - Yonhap"),
    ("CRYPTO", "Bitcoin tests $50,000 - CoinDesk"),
    ("SAUDI", "Cruise missile downed at 01:04 UTC - SPA"),
    ("PARIS", "40 nations target shadow fleet - Euronews"),
    ("SWITZERLAND", "OSCE ministers end Lugano meet - OSCE"),
    ("UN", "Urges human control of nuclear arms - AP"),
    ("PARIS", "Indigenous remains return home - AP"),
    ("CONGO", "Rebel violence continues in east - AP"),
    ("LEBANON", "Beirut roads blocked in protest - AP"),
    ("GAZA", "Aid board demands supplies flow - J. Post"),
    ("KAZAKHSTAN", "Rate held at 15.75% - Nat. Bank"),
    ("MARKETS", "Gold -2.5%, silver -5.7% - CoinDesk"),
    ("CUBA", "Pilot drops leaflets over capital - AP"),
    ("UK", "First candle lit at sundown - Reuters"),
    ("TECH", "Firms urge post-quantum crypto - Reuters"),
]

MARKETS = ("S&P 500 -1.42%   Nasdaq -2.37%   Dow -0.88%   FTSE -0.61%   DAX -1.05%   "
           "Nikkei -1.80%   Kospi -5.01%   Hang Seng -1.20%",
           "Brent $71.40 -1.9%   Gold $2,014 -2.5%   Silver -5.7%   BTC $50,120   "
           "ETH -3.1%   EUR/USD 1.052")

DATE_CHECK = ("DATE CHECK - not 4 Dec, so excluded: Caracas rally (3 Dec); "
              "England flu figures (3 Dec); Nepal avalanche missing declared "
              "dead (3 Dec). Sarov blast and Papua toll first reported Friday.")

LEGEND = ("BADGES  CONFIRMED = two or more outlets  -  OFFICIAL = government, "
          "court or agency  -  CLAIM = one side's assertion  -  REPORTED = "
          "single source")

IDENTITY = f"THE WORLD IN ONE DAY - {DAY} - 40 stories, 6 numbers, 5 timeline hits - sources as labelled"


def band_also(d, y, x0, x1, items):
    """25 numbered one-line items (16-40) in 3 balanced columns."""
    d.text((x0, y), "ALSO ON FRIDAY 4 DECEMBER", font=font("kick", 13), fill=INK)
    y += 20
    f = font("body", 10)
    colw = (x1 - x0 - 2 * 12) / 3
    percol = [9, 8, 8]
    n = 16
    top = y
    for c in range(3):
        cy = top
        for _ in range(percol[c]):
            reg, txt = items[n - 16]
            line = f"{n} {reg} {txt}"
            while d.textlength(line, font=f) > colw - 8 and " " in txt:
                txt = txt.rsplit(" ", 1)[0]
            d.text((x0 + c * (colw + 12), cy), line, font=f, fill=INK)
            cy += 14
            n += 1
        y = max(y, cy)
    y += 4
    hrule(d, y, x0, x1, 1)
    return y + 8


def band_markets(d, y, x0, x1):
    d.text((x0, y), "MARKETS AT THE CLOSE", font=font("kick", 12), fill=INK)
    y += 18
    f = font("mono", 11)
    for ln in MARKETS:
        for sub in wrap(d, ln, f, x1 - x0):
            d.text((x0, y), sub, font=f, fill=INK)
            y += 15
    y += 2
    hrule(d, y, x0, x1, 1)
    return y + 8


def band_footer(d, y, x0, x1):
    f, fb = font("body", 10), font("bodyb", 10)
    for ln in wrap(d, DATE_CHECK, f, x1 - x0)[:2]:
        d.text((x0, y), ln, font=f, fill=MUTED)
        y += 13
    for ln in wrap(d, LEGEND, f, x1 - x0)[:2]:
        d.text((x0, y), ln, font=f, fill=ACCENT)
        y += 13
    d.text((x0, y), IDENTITY, font=fb, fill=INK)
    return y + 14


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 40
    x0, x1 = M, W - M

    # deterministic seed -> stable layout variants, identical bytes per run
    seed = hashlib.sha256(DAY.encode()).hexdigest()

    # ---- masthead ----
    f_mast = font("mast", 52)
    mast = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(mast, font=f_mast)) / 2, 26), mast,
           font=f_mast, fill=INK)
    f_ed = font("kick", 15)
    ed = f"{DAY}  -  the day's news on one page  -  times UTC"
    d.text(((W - d.textlength(ed, font=f_ed)) / 2, 84), ed,
           font=f_ed, fill=ACCENT)
    d.rectangle([x0, 106, x1, 108], fill=INK)

    y = band_teaser(d, 113, x0, x1)
    y = band_numbers(d, y, x0, x1)
    y = band_timeline(d, y, x0, x1)
    y = band_cards(d, y, x0, x1)
    d.rectangle([x0, y, x1, y + 1], fill=INK)
    y += 8

    # deterministic rotation of the "also" pool (seeded from content, not clock)
    rot = int(seed[:6], 16) % len(ALSO)
    items = [ALSO[(i + rot) % len(ALSO)] for i in range(len(ALSO))]

    y = band_also(d, y, x0, x1, items)
    y = band_markets(d, y, x0, x1)
    y = band_footer(d, y, x0, x1)

    assert y <= H - M, f"layout overflows: bottom {y} > {H - M}"

    img.save("entry.png")
    print(f"page complete: content bottom y={y}, canvas {W}x{H}, 15 cards + 25 also = 40 stories")


if __name__ == "__main__":
    main()
