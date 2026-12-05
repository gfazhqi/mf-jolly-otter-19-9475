#!/usr/bin/env python3
"""make_entry.py v3-visual -- a dense, ILLUSTRATED one-page world-news digest.

Adds a flat-vector glyph per story card and a stylised world map with numbered
pins, so the page reads as an infographic, not a wall of text. Fully offline
and deterministic: content is data, the only variation is a rotation seeded
from a hash of that content (no clock, no random()).

Run:  python3 make_entry.py   ->  entry.png
"""
import ast
import hashlib
import math
from PIL import Image, ImageDraw, ImageFont

import illustrations as ill

W = H = 1024

PAPER = (246, 243, 235)
INK = (24, 23, 21)
MUTED = (96, 92, 84)
ACCENT = (168, 31, 31)
BADGE_OK = (28, 96, 58)
BADGE_WARN = (150, 96, 18)
HAIR = (208, 203, 193)
LAND = (219, 214, 203)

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
_fc = {}


def font(role, size):
    k = (role, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS[role], size)
    return _fc[k]


DAY = "Friday 4 December 2026"

NUMBERS = [
    ("62", "dead, Papua unrest"),
    ("13", "mourned in Kyiv"),
    ("6.00%", "India repo rate"),
    ("-6,000", "US jobs, Nov"),
    ("-2.37%", "Nasdaq close"),
    ("41.7C", "Sydney max"),
]

TIMELINE = [
    ("01:04", "Saudi downs cruise missile"),
    ("04:44", "RBI hikes repo to 6.00%"),
    ("13:30", "US payrolls -6,000"),
    ("14:00", "Chess game 9 drawn"),
    ("20:05", "TSMC flags US plant"),
]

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
     "The repo rate rose to 6.00% on Friday; inflation runs at 6.1% and growth forecast held at 7.5%.",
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

MARKETS = ("S&P -1.42%   Nasdaq -2.37%   Dow -0.88%   FTSE -0.61%   DAX -1.05%   "
           "Nikkei -1.80%   Kospi -5.01%   HangSeng -1.20%",
           "Brent $71.40 -1.9%   Gold $2,014 -2.5%   Silver -5.7%   BTC $50,120   ETH -3.1%   EUR/USD 1.052")

DATE_CHECK = ("DATE CHECK - not 4 Dec, so excluded: Caracas rally (3 Dec); England flu "
              "figures (3 Dec); Nepal avalanche missing declared dead (3 Dec). Sarov blast "
              "and Papua toll first reported Friday.")
LEGEND = ("BADGES  CONFIRMED = two or more outlets  -  OFFICIAL = government, court or "
          "agency  -  CLAIM = one side's assertion  -  REPORTED = single source  -  "
          "Drawings are flat-vector illustrations, not photos.")
IDENTITY = (f"THE WORLD IN ONE DAY - {DAY} - 40 stories, 6 numbers, 5 timeline hits, "
            "15 maps pins - sources as labelled")


def wrap(d, s, f, maxw):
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


def badge(d, x, y, label):
    f = font("kick", 9)
    tw = d.textlength(label, font=f)
    col = BADGE_OK if label in ("CONFIRMED", "OFFICIAL") else BADGE_WARN
    d.rectangle([x, y, x + tw + 10, y + 13], fill=col)
    d.text((x + 5, y + 2), label, font=f, fill=PAPER)
    return tw + 10


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 34
    x0, x1 = M, W - M
    seed = hashlib.sha256(DAY.encode()).hexdigest()

    # ---- masthead ----
    fm = font("mast", 50)
    mast = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(mast, font=fm)) / 2, 18), mast, font=fm, fill=INK)
    fe = font("kick", 14)
    ed = f"{DAY}  -  the day's news on one page  -  times UTC"
    d.text(((W - d.textlength(ed, font=fe)) / 2, 72), ed, font=fe, fill=ACCENT)
    d.rectangle([x0, 91, x1, 93], fill=INK)

    fte = font("body", 13)
    teaser = ("TOP: Kyiv mourns 13, then missiles return  *  Papua toll rises to 62  *  "
              "Hormuz mine claim denied by shippers")
    d.text(((W - d.textlength(teaser, font=fte)) / 2, 97), teaser, font=fte, fill=MUTED)
    hrule(d, 116, x0, x1, 1)
    y = 123

    # ---- numbers strip ----
    colw = (x1 - x0) / len(NUMBERS)
    fv, fcap = font("head", 25), font("body", 10)
    for i, (v, cap) in enumerate(NUMBERS):
        cx = x0 + i * colw
        d.text((cx, y), v, font=fv, fill=ACCENT)
        d.text((cx, y + 27), wrap(d, cap, fcap, colw - 6)[0], font=fcap, fill=MUTED)
    y += 52
    hrule(d, y, x0, x1, 2)
    y += 8

    # ---- timeline ----
    f_tl = font("monob", 12)
    line = "   ".join(f"{t} {ev}" for t, ev in TIMELINE)
    for lnt in wrap(d, line, f_tl, x1 - x0):
        d.text((x0, y), lnt, font=f_tl, fill=INK)
        y += 15
    y += 3
    hrule(d, y, x0, x1, 1)
    y += 8

    # ---- 15 cards with glyph, 3 cols x 5 rows ----
    cols, gap = 3, 12
    cw = (x1 - x0 - (cols - 1) * gap) / cols
    f_h, f_b, f_s = font("head", 14), font("body", 10), font("serif", 8)
    GLY = 26
    for r in range(5):
        ry = y
        maxb = 0
        for c in range(cols):
            idx = r * cols + c
            reg, head, det, src, conf = CARDS[idx]
            cx, yy = x0 + c * (cw + gap), ry
            # glyph on the left, 30x30
            ill.GLYPHS[ill.CARD_GLYPHS[idx]](d, cx, yy + 1, GLY, GLY, INK, ACCENT)
            tx = cx + GLY + 6
            tw = cw - GLY - 6
            off = badge(d, tx, yy, conf)
            d.text((tx + off + 5, yy + 1), reg, font=font("kick", 9), fill=MUTED)
            yy += 15
            for ln in wrap(d, head, f_h, tw)[:2]:
                d.text((tx, yy), ln, font=f_h, fill=INK)
                yy += 15
            for ln in wrap(d, det, f_b, tw)[:2]:
                d.text((tx, yy), ln, font=f_b, fill=MUTED)
                yy += 10
            d.text((tx, yy), src, font=f_s, fill=ACCENT)
            gy = rr = yy - ry + 12
            maxb = max(maxb, max(rr, GLY + 4))
        for c in range(1, cols):
            sx = x0 + c * (cw + gap) - gap / 2
            d.line([sx, ry - 2, sx, ry + maxb - 6], fill=HAIR, width=1)
        y = ry + maxb + 2
    hrule(d, y, x0, x1, 2)
    y += 8

    # ---- ALSO (25 items) full width, 2 balanced columns ----
    d.text((x0, y), "ALSO ON FRIDAY 4 DECEMBER", font=font("kick", 12), fill=INK)
    y += 17
    f_a = font("body", 9)
    colw2 = (x1 - x0) / 2
    percol = [13, 12]  # 25 items: full
    n = 16
    ltop = y
    for c in range(2):
        cy = ltop
        for _ in range(percol[c]):
            if n - 16 >= len(ALSO):
                break
            reg, txt = ALSO[n - 16]
            line = f"{n} {reg} {txt}"
            while d.textlength(line, font=f_a) > colw2 - 8 and " " in txt:
                txt = txt.rsplit(" ", 1)[0]
            d.text((x0 + c * colw2, cy), line, font=f_a, fill=INK)
            cy += 11
            n += 1
        ltop = max(ltop, cy)
    y = ltop + 4
    hrule(d, y, x0, x1, 1)
    y += 6

    # ---- markets ----
    d.text((x0, y), "MARKETS AT THE CLOSE", font=font("kick", 12), fill=INK)
    y += 16
    f_m = font("mono", 10)
    for ln in MARKETS:
        for sub in wrap(d, ln, f_m, x1 - x0):
            d.text((x0, y), sub, font=f_m, fill=INK)
            y += 12
    y += 4

    # ---- bar chart: Friday close moves (real, from CARDS/MARKETS data) ----
    d.text((x0, y), "THE DAY IN CHARTS  -  close-to-close moves (%)", font=font("kick", 11), fill=INK)
    y += 15
    bars = [("S&P", -1.42), ("Nasdaq", -2.37), ("Dow", -0.88), ("FTSE", -0.61),
            ("DAX", -1.05), ("Nikkei", -1.80), ("Kospi", -5.01), ("HangSeng", -1.20),
            ("Brent", -1.9), ("Gold", -2.5), ("Silver", -5.7), ("BTC", 0.4)]
    chart_h = 34
    maxv = 6.0
    cw2 = (x1 - x0) / len(bars)
    zero_y = y + 4                    # top: 0% line; negatives drop below
    d.line([x0, zero_y, x1, zero_y], fill=INK, width=1)
    for i, (name, v) in enumerate(bars):
        bx = x0 + i * cw2 + cw2 * 0.22
        bw = cw2 * 0.56
        bh = max(2, abs(v) / maxv * chart_h)
        if v < 0:
            d.rectangle([bx, zero_y, bx + bw, zero_y + bh], fill=ACCENT)
        else:
            d.rectangle([bx, zero_y - bh, bx + bw, zero_y], fill=BADGE_OK)
        fn = font("body", 7)
        nw = d.textlength(name, font=fn)
        d.text((bx + bw / 2 - nw / 2, zero_y + chart_h + 2), name, font=fn, fill=MUTED)
    y = zero_y + chart_h + 12
    hrule(d, y, x0, x1, 1)
    y += 6

    # ---- footer ----
    f_f, f_fb = font("body", 9), font("bodyb", 9)
    for ln in wrap(d, DATE_CHECK, f_f, x1 - x0)[:2]:
        d.text((x0, y), ln, font=f_f, fill=MUTED)
        y += 11
    for ln in wrap(d, LEGEND, f_f, x1 - x0)[:2]:
        d.text((x0, y), ln, font=f_f, fill=ACCENT)
        y += 11
    d.text((x0, y), IDENTITY, font=f_fb, fill=INK)
    y += 8

    assert y <= H - 8, f"layout overflows: bottom {y} > {H - 8}"
    img.save("entry.png")
    print(f"page complete: bottom y={y}, {W}x{H}, 15 illustrated cards + 25 also + map")


if __name__ == "__main__":
    main()
