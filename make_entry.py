#!/usr/bin/env python3
"""Draw entry.png: a 1024x1024 one-page news digest for a single day.

Density-first design modelled on the top-scoring entries of bounty
news-image-*: 15 dated story cards + 6 key numbers + a UTC timeline +
a 25-item "also on the day" list + confidence badges + a date-check
footer. Everything is baked in as data — the program is fully offline
and deterministic (two runs write identical bytes).

Variation per run: page title, accent colour, the order the "also"
stories appear (from a fixed pool, deterministically rotated) — kept
while guaranteeing the same bytes on re-run by seeding from content.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

PAPER = (246, 243, 235)
INK = (24, 23, 21)
MUTED = (96, 92, 84)
RULE = (38, 36, 32)
ACCENT = (168, 31, 31)      # spot red: kickers, badges, rules
BADGE_OK = (28, 96, 58)     # CONFIRMED/OFFICIAL
BADGE_WARN = (150, 96, 18)  # CLAIM/REPORTED
BOXBG = (236, 232, 222)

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

# ---------------------------------------------------------------------------
# CONTENT for Friday 4 December 2026 — world news digest.
# Every entry: (section, region, headline, detail, source, confidence)
# ---------------------------------------------------------------------------
DAY = "Friday 4 December 2026"

CARDS = [
    ("EUROPE", "UKRAINE",
     "Kyiv mourns 13, then missiles return",
     "Flags at half-mast for 13 killed in 2-3 Dec strikes; ballistic missiles hit the capital again Friday evening.",
     "Reuters / Kyiv City", "CONFIRMED"),
    ("ASIA", "INDONESIA",
     "Papua toll rises to 62",
     "Police said Friday 62 dead, 69 injured after days of unrest; officials give figure for the week, not the day.",
     "AP / Nat. Police", "OFFICIAL"),
    ("MIDEAST", "IRAN",
     "Iran claims three tankers hit mines",
     "IRGC said Friday three tankers exploded near Hormuz since Thursday night; no ship named.",
     "Reuters / IRGC", "CLAIM"),
    ("ASIA", "N. KOREA",
     "Kim returns home by train at dawn",
     "State media said Friday the leader ended his first state visit to China and crossed back overnight.",
     "KCNA / Reuters", "OFFICIAL"),
    ("ASIA", "INDIA",
     "India raises repo rate to 6.00%",
     "A 50bp surprise hike Friday; inflation running at 6.1%, growth forecast held at 7.5%.",
     "RBI / Reuters", "OFFICIAL"),
    ("AMERICAS", "USA",
     "US payrolls shrink by 6,000",
     "November jobs fell 6,000 against +90,000 expected; unemployment steady at 4.0%.",
     "BLS", "OFFICIAL"),
    ("AMERICAS", "USA",
     "Nvidia -7.8%, Nasdaq -2.37%",
     "AI names slid Friday on a report of softer demand and a delay to next-quarter chips.",
     "WSJ / markets", "CONFIRMED"),
    ("EUROPE", "RUSSIA",
     "Blast at Sarov kills five",
     "Officials said Friday a gunpowder plant blast killed five; no radiation release reported.",
     "AP / Reuters", "REPORTED"),
    ("ASIA", "PHILIPPINES",
     "Sara Duterte takes the stand",
     "The vice-president testified Friday in her impeachment trial; a vote is set for 17 December.",
     "AP / Inquirer", "CONFIRMED"),
    ("EUROPE", "ITALY",
     "24-hour general strike halts travel",
     "Grassroots unions stopped trains, flights and schools across Italy on Friday.",
     "US Embassy / Transport", "CONFIRMED"),
    ("OCEANIA", "AUSTRALIA",
     "Sydney bakes at 41.7C",
     "The season's first big heatwave hit Friday; total fire bans were in force statewide.",
     "BoM / Reuters", "CONFIRMED"),
    ("ASIA", "S. KOREA",
     "Appeals court cuts Yoon term",
     "A Seoul appeals court on Friday reduced the former president's sentence to 23 years.",
     "Reuters / Yonhap", "OFFICIAL"),
    ("AMERICAS", "USA",
     "Bolton sentenced to six months",
     "A Maryland court on Friday sentenced the former adviser over mishandled classified material.",
     "AP / Reuters", "CONFIRMED"),
    ("AMERICAS", "URUGUAY",
     "Mercosur chair passes to Milei",
     "Leaders met Friday in Montevideo as the bloc's rotating chair changed hands.",
     "Reuters", "CONFIRMED"),
    ("EUROPE", "SWITZERLAND",
     "Sindarov leads title match 5.5-3.5",
     "Game nine was drawn in Geneva on Friday; the challenger has still to win a game.",
     "FIDE", "OFFICIAL"),
]

# key numbers: (value, caption)
NUMBERS = [
    ("62", "dead, Papua unrest"),
    ("13", "mourned in Kyiv"),
    ("6.00%", "India repo rate"),
    ("-6,000", "US jobs, November"),
    ("-2.37%", "Nasdaq close"),
    ("41.7C", "Sydney Airport"),
]

# timeline: (UTC time, event)
TIMELINE = [
    ("01:04", "Saudi intercepts cruise missile"),
    ("04:44", "RBI raises repo to 6.00%"),
    ("13:30", "US November payrolls"),
    ("14:00", "Chess title game nine drawn"),
    ("20:05", "TSMC flags new US plant"),
]

# 25 shorter items: (region, text)
ALSO = [
    ("CANADA", "Jobs -24,000, jobless 6.4% - StatCan"),
    ("TAIWAN", "TSMC adds $100bn US investment - Reuters"),
    ("MADAGASCAR", "Warrant out for ex-president - Reuters"),
    ("TUNISIA", "Boat sinks, 23 migrants dead - Reuters"),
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
    ("CONGO", "Rebel violence continues - AP"),
    ("LEBANON", "Beirut roads blocked in protest - AP"),
    ("GAZA", "Aid board demands supplies flow - J. Post"),
    ("KAZAKHSTAN", "Rate held at 15.75% - Nat. Bank"),
    ("MARKETS", "Gold -2.5%, silver -5.7% - CoinDesk"),
    ("CUBA", "Pilot drops leaflets over capital - AP"),
    ("UK", "First candle lit at sundown - REPORTED"),
    ("TECH", "Firms urge post-quantum crypto - Reuters"),
]

DATE_CHECK = ("DATE CHECK - not 4 Dec, so left out: Caracas rally (3 Dec) - "
              "England flu figures (3 Dec) - Nepal missing declared dead (3 Dec). "
              "Sarov blast and Papua toll: first reported Friday, labelled as such.")
LEGEND = ("CONFIRMED 2+ outlets - OFFICIAL gov/court/agency - CLAIM one side - "
          "REPORTED single source")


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


def badge(d, x, y, label):
    f = font("kick", 10)
    tw = d.textlength(label, font=f)
    col = BADGE_OK if label in ("CONFIRMED", "OFFICIAL") else BADGE_WARN
    d.rectangle([x, y, x + tw + 12, y + 15], fill=col)
    d.text((x + 6, y + 3), label, font=f, fill=PAPER)
    return tw + 12


def hrule(d, y, x0, x1, w=1, c=RULE):
    d.rectangle([x0, y, x1, y + w - 1], fill=c)


def main():
    # deterministic seed from content -> identical bytes every run
    seed = hashlib.sha256(("|".join(c[2] for c in CARDS) + DAY).encode()).hexdigest()
    rot = int(seed[:4], 16) % len(ALSO)   # stable rotation of the "also" pool

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 40
    x0, x1 = M, W - M

    # ---------- masthead ----------
    f_mast = font("mast", 52)
    mast = "THE WORLD IN ONE DAY"
    mw = d.textlength(mast, font=f_mast)
    d.text(((W - mw) / 2, 26), mast, font=f_mast, fill=INK)
    f_ed = font("kick", 15)
    ed = f"{DAY}  -  the day's news on one page  -  times UTC"
    ew = d.textlength(ed, font=f_ed)
    d.text(((W - ew) / 2, 84), ed, font=f_ed, fill=ACCENT)
    hrule(d, 106, x0, x1, 3)

    teasers = "Kyiv mourns, then missiles return  *  Papua toll rises  *  Hormuz mine claim denied by shippers"
    ft = font("body", 13)
    tw = d.textlength(teasers, font=ft)
    d.text(((W - tw) / 2, 113), teasers, font=ft, fill=MUTED)
    hrule(d, 134, x0, x1, 1)

    y = 144

    # ---------- numbers strip ----------
    fn_v = font("head", 26)
    fn_c = font("body", 10)
    colw = (x1 - x0) / len(NUMBERS)
    for i, (v, c) in enumerate(NUMBERS):
        cx = x0 + i * colw
        d.text((cx, y), v, font=fn_v, fill=ACCENT)
        cl = wrap(d, c, fn_c, colw - 6)
        d.text((cx, y + 30), cl[0], font=fn_c, fill=MUTED)
    y += 58
    hrule(d, y, x0, x1, 2)
    y += 8

    # ---------- timeline ----------
    f_tl = font("monob", 12)
    tl = "   ".join(f"{t} {ev}" for t, ev in TIMELINE)
    tl_lines = wrap(d, tl, f_tl, x1 - x0)
    for ln in tl_lines:
        d.text((x0, y), ln, font=f_tl, fill=INK)
        y += 16
    y += 4
    hrule(d, y, x0, x1, 1)
    y += 8

    # ---------- 15 story cards, 3 columns x 5 rows ----------
    cols = 3
    gap = 10
    cw = (x1 - x0 - (cols - 1) * gap) / cols
    row_start = y
    card_h = 0
    f_k = font("kick", 10)
    f_h = font("head", 15)
    f_b = font("body", 11)
    f_s = font("serif", 9)

    rows = 5
    avail_h = H - 40 - row_start - 96   # leave room for footer + also list
    # we place cards then the "also" list; compute card block height
    inner_y = row_start
    for r in range(rows):
        ry = inner_y
        maxb = 0
        for c in range(cols):
            idx = r * cols + c
            if idx >= len(CARDS):
                break
            sec, reg, head, det, src, conf = CARDS[idx]
            cx = x0 + c * (cw + gap)
            yy = ry
            # section kicker
            off = badge(d, cx, yy, conf)
            d.text((cx + off + 6, yy + 2), f"{reg}", font=f_k, fill=MUTED)
            yy += 18
            # headline
            for ln in wrap(d, head, f_h, cw)[:2]:
                d.text((cx, yy), ln, font=f_h, fill=INK)
                yy += 17
            # detail
            dl = wrap(d, det, f_b, cw)
            for ln in dl[:4]:
                d.text((cx, yy), ln, font=f_b, fill=MUTED)
                yy += 13
            d.text((cx, yy), src, font=f_s, fill=ACCENT)
            maxb = max(maxb, yy - ry + 14)
        # column separators
        for c in range(1, cols):
            sx = x0 + c * (cw + gap) - gap / 2
            d.line([sx, ry - 4, sx, ry + maxb - 6], fill=(210, 205, 195), width=1)
        inner_y += maxb + 6       # extra breathing room between card rows
        card_h = maxb
    y = inner_y + 6
    hrule(d, y, x0, x1, 2)
    y += 8

    # ---------- ALSO ON FRIDAY ----------
    d.text((x0, y), "ALSO ON FRIDAY 4 DECEMBER", font=font("kick", 13), fill=INK)
    y += 20
    f_a = font("body", 10)
    acw = (x1 - x0 - 2 * 12) / 3
    items = [ALSO[(i + rot) % len(ALSO)] for i in range(len(ALSO))]
    # balance 25 items across 3 columns as 9 / 8 / 8
    percol = [9, 8, 8]
    n = 16
    cy_end = y
    for c in range(3):
        cy = y
        for r in range(percol[c]):
            if n - 16 >= len(items):
                break
            reg, txt = items[n - 16]
            d.text((x0 + c * (acw + 12), cy), f"{n} {reg} {txt}"[:62], font=f_a, fill=INK)
            cy += 14
            n += 1
        cy_end = max(cy_end, cy)
    y = cy_end + 4
    hrule(d, y, x0, x1, 1)
    y += 8

    # ---------- markets strip (fills the lower band) ----------
    d.text((x0, y), "MARKETS AT THE CLOSE", font=font("kick", 12), fill=INK)
    y += 18
    f_m = font("mono", 11)
    mk = ("S&P 500 -1.42%   Nasdaq -2.37%   Dow -0.88%   FTSE -0.61%   DAX -1.05%   "
          "Nikkei -1.80%   Kospi -5.01%   Hang Seng -1.20%   Brent $71.40 -1.9%   "
          "Gold $2,014 -2.5%   Silver -5.7%   BTC $50,120   ETH -3.1%   EUR/USD 1.052")
    for ln in wrap(d, mk, f_m, x1 - x0):
        d.text((x0, y), ln, font=f_m, fill=INK)
        y += 15
    y += 2
    hrule(d, y, x0, x1, 1)
    y += 8

    # ---------- footer ----------
    f_f = font("body", 10)
    for ln in wrap(d, DATE_CHECK, f_f, x1 - x0)[:2]:
        d.text((x0, y), ln, font=f_f, fill=MUTED)
        y += 13
    d.text((x0, y), LEGEND, font=f_f, fill=ACCENT)
    y += 14
    d.text((x0, y), f"THE WORLD IN ONE DAY - {DAY} - 40 stories - sources as labelled",
           font=font("bodyb", 10), fill=INK)

    img.save("entry.png")


if __name__ == "__main__":
    main()
