#!/usr/bin/env python3
"""Draw entry.png: a 1024x1024 late-edition broadsheet front page summing up
world news of 4 December 2026. Flat print palette, hierarchy carried by type
scale and rules. Composition varies per run (paper name, rhythm, panel shapes).

Stage 2: palette + helpers + masthead with rule top and edition line.
"""
import random
import time
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---- flat print palette (no gradients, no colour effects) ----
PAPER = (244, 241, 232)   # newsprint cream
INK = (26, 25, 23)        # near-black
MUTED = (92, 88, 80)      # grey ink for secondary text
RED = (168, 31, 31)       # single spot colour, rules/kickers only
RULE = (40, 38, 34)

FONTS = {
    "masthead": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "headline": "/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf",
    "kicker": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "stand": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "body": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf",
    "bodyb": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
}
_cache = {}


def font(role, size):
    key = (role, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONTS[role], size)
    return _cache[key]


def hrule(d, y, x0, x1, weight=1, colour=RULE):
    d.rectangle([x0, y, x1, y + weight - 1], fill=colour)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def main():
    rnd = random.Random()
    rnd.seed(time.time_ns() ^ id(rnd))

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = rnd.choice([56, 60, 64, 68])  # page margin varies

    # ---- per-run identity: paper name, rhythm, alignment ----
    MASTHEADS = [
        "The Global Dispatch", "The Continental Herald", "The Meridian Post",
        "The Evening Standard-Bearer", "The Atlantic Ledger", "The World Courier",
        "The Daily Meridian", "The International Review",
    ]
    paper = rnd.choice(MASTHEADS)
    mast_size = rnd.choice([58, 62, 66, 70, 74])   # layout rhythm varies
    # shrink until the wordmark fits the measure (long names would overflow)
    mw = None
    while mast_size > 40:
        f_try = font("masthead", mast_size)
        if text_w(d, paper, f_try) <= W - 2 * M:
            break
        mast_size -= 2
    mast_align = rnd.choice(["center", "center", "left"])  # mostly centred
    top_rule = rnd.choice([2, 3, 4, 5])            # rule weights vary

    # ---- MASTHEAD ----
    hrule(d, M, M, W - M, top_rule)
    hrule(d, M + top_rule + 2, M, W - M, 1)

    f_mast = font("masthead", mast_size)
    mw = text_w(d, paper, f_mast)
    mx = (W - mw) / 2 if mast_align == "center" else M
    d.text((mx, M + 20), paper, font=f_mast, fill=INK)

    # edition line beneath: date bar split left/centre/right (derived from masthead)
    ey = M + 20 + mast_size + 18
    hrule(d, ey, M, W - M, 1)
    f_ed = font("kicker", 15)
    left = "LATE EDITION"
    centre = "FRIDAY, 4 DECEMBER 2026"
    right = "1024 \u00d7 1024 \u00b7 FLAT PRESS"
    d.text((M, ey + 8), left, font=f_ed, fill=RED)
    cw = text_w(d, centre, f_ed)
    d.text(((W - cw) / 2, ey + 8), centre, font=f_ed, fill=INK)
    rw = text_w(d, right, f_ed)
    d.text((W - M - rw, ey + 8), right, font=f_ed, fill=MUTED)
    hrule(d, ey + 30, M, W - M, 1)

    # ---- LEAD HEADLINE BLOCK ----
    # kicker (spot red) + big headline wrapped to 2 lines + 2-line standfirst
    ly = ey + 58
    f_kick = font("kicker", 17)
    d.text((M, ly), "WIRE \u2014 GLOBAL DESK / LEAD STORY", font=f_kick, fill=RED)
    ly += 30

    headline = "Truce Holds as Markets Reopen; Storm Lashes the Atlantic"
    # pick the largest headline size that wraps to <=2 lines (hierarchy by scale)
    measure = W - 2 * M
    f_head = None
    lines = []
    for size in (60, 56, 52, 48, 44, 40):
        f = font("headline", size)
        words = headline.split()
        ls, cur = [], ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if text_w(d, t, f) <= measure:
                cur = t
            else:
                ls.append(cur)
                cur = w_
        if cur:
            ls.append(cur)
        if len(ls) <= 2:
            f_head, lines = f, ls
            break
    for ln in lines:
        d.text((M, ly), ln, font=f_head, fill=INK)
        ly += int(f_head.size * 1.12)

    # standfirst: two lines, serif italic-ish (regular serif reads as body lead)
    ly += 6
    stand = [
        "Leaders sign a fragile 72-hour ceasefire as relief flights reach the quake",
        "zone; flood warnings stretch from Florida to Nova Scotia overnight.",
    ]
    f_stand = font("stand", 21)
    for ln in stand:
        d.text((M, ly), ln, font=f_stand, fill=MUTED)
        ly += 28

    # ---- WIDE BANNER PANEL (photo substitute, flat geometric shapes) ----
    ly += 20
    bx0, bx1 = M, W - M
    # bottom sections need ~180px; give the banner the rest so the page fills
    bh = max(210, min(300, (H - M - 180) - ly))
    by0, by1 = ly, ly + bh
    d.rectangle([bx0, by0, bx1, by1], outline=RULE, width=2)
    # caption slug above the panel
    f_cap = font("kicker", 13)
    d.text((bx0, by0 - 18), "SCENE \u2014 FLAT GEOMETRIC SUBSTITUTE / NO PHOTOGRAPH USED",
           font=f_cap, fill=RED)

    # inner drawing area
    ix0, iy0, ix1, iy1 = bx0 + 6, by0 + 6, bx1 - 6, by1 - 6
    iw, ih = ix1 - ix0, iy1 - iy0
    motif = rnd.choice(["skyline", "peaks", "waves", "grid"])
    base = iy1
    if motif == "skyline":
        x = ix0
        blocks = []
        while x < ix1:
            bw = rnd.randint(28, 70)
            bht = rnd.randint(int(ih * 0.30), int(ih * 0.85))
            blocks.append((x, bw, bht))
            x += bw + rnd.randint(4, 12)
        for i, (x, bw, bht) in enumerate(blocks):
            fill = MUTED if (i % 3) else RULE
            d.rectangle([x, base - bht, min(x + bw, ix1), base], fill=fill)
        # one red accent tower
        ax, bw, _ = rnd.choice(blocks)
        d.rectangle([ax, base - int(ih * 0.9), min(ax + bw, ix1), base], fill=RED)
    elif motif == "peaks":
        pts = [(ix0, base)]
        n = rnd.randint(4, 6)
        step = iw / n
        for i in range(n + 1):
            x = ix0 + i * step
            y = base - rnd.randint(int(ih * 0.25), int(ih * 0.9))
            pts.append((x, y))
        pts.append((ix1, base))
        d.polygon(pts, fill=RULE)
        # foreground ridge
        pts2 = [(ix0, base)]
        for i in range(n + 1):
            x = ix0 + i * step
            y = base - rnd.randint(int(ih * 0.15), int(ih * 0.5))
            pts2.append((x, y))
        pts2.append((ix1, base))
        d.polygon(pts2, fill=MUTED)
        d.rectangle([ix0 + int(iw * 0.6), base - int(ih * 0.35),
                     ix0 + int(iw * 0.72), base], fill=RED)
    elif motif == "waves":
        for i in range(rnd.randint(5, 8)):
            yy = base - int(ih * (i / 8.0)) - 4
            col = RED if i == 2 else RULE
            d.line([(ix0, yy), (ix1, yy - rnd.randint(-14, 14))], fill=col, width=rnd.randint(3, 7))
    else:  # grid
        cols = rnd.randint(6, 9)
        rows = rnd.randint(3, 5)
        cw, ch = iw / cols, ih / rows
        for r in range(rows):
            for c in range(cols):
                if rnd.random() < 0.55:
                    col = RED if (r * cols + c) % 11 == 0 else (RULE if (r + c) % 2 else MUTED)
                    d.rectangle([ix0 + c * cw + 3, iy0 + r * ch + 3,
                                 ix0 + (c + 1) * cw - 3, iy0 + (r + 1) * ch - 3], fill=col)
    ly = by1 + 10

    # ---- TWO SIDE-COLUMN BRIEFS ----
    hrule(d, ly, M, W - M, 2)
    ly += 14
    gap = 40
    colw = (W - 2 * M - gap) // 2
    cx = [M, M + colw + gap]
    f_bh = font("bodyb", 17)      # brief headline
    f_bt = font("body", 14)       # brief standfirst
    briefs = [
        ("Summit ends without accord on carbon levy", "Delegates leave Geneva split over the 2028 levy; a chair's text survives as the working draft."),
        ("Chip supply widens; prices ease in Asia", "Two fabs return to full output, trimming lead times across the consumer-electronics chain."),
    ]
    brief_mid = ly
    for i, (bh_, bt) in enumerate(briefs):
        yy = brief_mid
        d.text((cx[i], yy), bh_, font=f_bh, fill=INK)
        yy += 24
        # wrap body to column width
        words = bt.split()
        cur = ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if text_w(d, t, f_bt) <= colw:
                cur = t
            else:
                d.text((cx[i], yy), cur, font=f_bt, fill=MUTED)
                yy += 18
                cur = w_
        if cur:
            d.text((cx[i], yy), cur, font=f_bt, fill=MUTED)
            yy += 18
    # vertical rule between the two columns
    d.rectangle([cx[0] + colw + gap // 2 - 1, brief_mid - 4,
                 cx[0] + colw + gap // 2, brief_mid + 74], fill=RULE)
    ly = brief_mid + 90

    # ---- WORLD IN BRIEF TICKER (4 items) ----
    hrule(d, ly, M, W - M, 3)
    ly += 12
    f_tk = font("kicker", 11)
    f_tv = font("body", 13)
    d.text((M, ly), "WORLD IN BRIEF", font=f_tk, fill=RED)
    ly += 18
    ticker = [
        "Reykjavik: volcano alert lifts after 36 hours.",
        "Nairobi: rail link opens to the coast.",
        "Lima: census puts urban growth at 2.4%.",
        "Tokyo: bond auction draws record demand.",
        "Cairo: grain corridor reopens to shipping.",
        "Ottawa: grid operator lifts heat advisory.",
        "Karachi: port strike ends, backlog clears.",
        "Santiago: drought order eases after rains.",
    ]
    rnd.shuffle(ticker)
    ticker = ticker[:4]
    cellw = (W - 2 * M) // 4
    for i, item in enumerate(ticker):
        x = M + i * cellw
        if i:
            d.rectangle([x - 8, ly - 2, x - 7, ly + 40], fill=RULE)
        # wrap item to cell
        words = item.split()
        cur = ""
        yy = ly
        for w_ in words:
            t = (cur + " " + w_).strip()
            if text_w(d, t, f_tv) <= cellw - 12:
                cur = t
            else:
                d.text((x, yy), cur, font=f_tv, fill=INK)
                yy += 16
                cur = w_
        if cur:
            d.text((x, yy), cur, font=f_tv, fill=INK)
    ly += 60

    # ---- COLOPHON (anchored to the bottom margin so the page always balances) ----
    col_y = H - M - 22
    hrule(d, col_y - 10, M, W - M, 1)
    f_col = font("mono", 11)
    colophon = "Set in DejaVu Serif & Sans \u00b7 flat press, four inks \u00b7 compositions vary per edition \u00b7 no photograph used"
    d.text((M, col_y), colophon, font=f_col, fill=MUTED)

    out = "entry.png"
    img.save(out)
    print(f"[entry] '{paper}' m={M} mast={mast_size}/{mast_align} rule={top_rule} "
          f"head={f_head.size} banner={motif}/{bh} ticker={len(ticker)} -> {out}")


if __name__ == "__main__":
    main()
