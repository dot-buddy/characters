"""Hangul for Dot Buddy Pixel: every syllable is put together from its letters on a 14×14 dot grid.

The letters are drawn by rule into boxes (vertical strokes 2 dots, or 1 where the box is narrow; horizontal strokes 1 dot),
and the boxes move with the shape of the syllable: the vowel beside the first consonant (가), under it (고), both (과),
each with or without a final consonant. glyph(ch) returns the rows of one character as strings of '#' and '.'.
"""
N = 14
CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
JUNG = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
JONG = " ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"
VERT, HORI = set("ㅏㅐㅑㅒㅓㅔㅕㅖㅣ"), set("ㅗㅛㅜㅠㅡ")
MIX = {"ㅘ": "ㅗㅏ", "ㅙ": "ㅗㅐ", "ㅚ": "ㅗㅣ", "ㅝ": "ㅜㅓ", "ㅞ": "ㅜㅔ", "ㅟ": "ㅜㅣ", "ㅢ": "ㅡㅣ"}
TALL = set("ㄹㅋㅌㅎ")                                  # need 5 rows (three bars or a ring under a bar), so they keep the 2-row vowel
DOUBLE = {"ㄲ": "ㄱㄱ", "ㄸ": "ㄷㄷ", "ㅃ": "ㅂㅂ", "ㅆ": "ㅅㅅ", "ㅉ": "ㅈㅈ", "ㄳ": "ㄱㅅ", "ㄵ": "ㄴㅈ", "ㄶ": "ㄴㅎ", "ㄺ": "ㄹㄱ",
          "ㄻ": "ㄹㅁ", "ㄼ": "ㄹㅂ", "ㄽ": "ㄹㅅ", "ㄾ": "ㄹㅌ", "ㄿ": "ㄹㅍ", "ㅀ": "ㄹㅎ", "ㅄ": "ㅂㅅ"}

# boxes (x, y, w, h) per syllable shape: V = vowel beside, H = under, M = both; 1 = with a final consonant
LAYOUT = {
    "V0": dict(cho=(0, 1, 7, 12), v=(8, 0, 6, 14)),
    "V1": dict(cho=(0, 0, 7, 7), v=(8, 0, 6, 8), jong=(1, 9, 12, 5)),
    "H0": dict(cho=(2, 0, 10, 8), h=(0, 9, 14, 4)),
    "H1": dict(cho=(2, 0, 10, 5), h=(0, 6, 14, 2), jong=(2, 9, 10, 5)),
    "M0": dict(cho=(0, 0, 7, 7), h=(0, 8, 8, 4), v=(8, 0, 6, 14)),
    "M1": dict(cho=(0, 0, 7, 5), h=(0, 6, 8, 2), v=(8, 0, 6, 8), jong=(1, 9, 12, 5)),
}


class Grid:
    def __init__(self): self.on = set()
    def dot(self, x, y): self.on.add((x, y))
    def h(self, x0, x1, y):
        for x in range(x0, x1 + 1): self.dot(x, y)
    def v(self, x, y0, y1, w=2):
        for y in range(y0, y1 + 1):
            for k in range(w): self.dot(x + k, y)
    def rows(self, w=N): return ["".join("#" if (x, y) in self.on else "." for x in range(w)) for y in range(N)]


def consonant(g, c, box, sw=None):
    x, y, w, h = box
    if c in ("ㅆ", "ㅉ") and w < 9:                    # a narrow ㅆ ㅉ (beside a vowel): two stems that meet and stand on three feet
        if c == "ㅉ": g.h(x, x + w - 1, y); y += 1; h -= 1
        b = y + h - 1; g.v(x + 1, y, b - 2); g.v(x + 4, y, b - 2); g.h(x + 1, x + 5, b - 1)
        g.h(x, x + 1, b); g.dot(x + 3, b); g.h(x + 5, x + 6, b); return
    if c in ("ㅆ", "ㅉ"):                               # ㅆ ㅉ: the two halves touch, so the inner legs (and ㅉ's bars) meet
        hw = (w + 1) // 2                               # halves side by side: the inner legs meet only at the foot
        sw = 2 if hw >= 4 else 1                        # halves of 4 keep 2-dot stems: .##.##.
        consonant(g, DOUBLE[c][0], (x, y, hw, h), sw); consonant(g, DOUBLE[c][1], (x + w - hw, y, hw, h), sw); return
    if c in DOUBLE:                                     # two letters side by side, a dot apart
        a, b = DOUBLE[c]; hw = (w - 1) // 2
        def sw_of(l): return 2 if hw >= (5 if l in "ㅁㅂ" else 3) else 1   # 2-dot stems like every other letter; ㅁ ㅂ need 5 to keep a hole
        consonant(g, a, (x, y, hw, h), sw_of(a)); consonant(g, b, (x + w - hw, y, hw, h), sw_of(b)); return
    sw = sw or (2 if w >= 6 else 1)                     # vertical stroke width
    r, b, m = x + w - sw, y + h - 1, y + (h - 1) // 2   # right stroke x, bottom row, middle row
    if c == "ㄱ": g.h(x, x + w - 1, y); g.v(r, y, b, sw)
    elif c == "ㄴ": g.v(x, y, b, sw); g.h(x, x + w - 1, b)
    elif c == "ㄷ": g.h(x, x + w - 1, y); g.v(x, y, b, sw); g.h(x, x + w - 1, b)
    elif c == "ㄹ": g.h(x, x + w - 1, y); g.v(r, y, m, sw); g.h(x, x + w - 1, m); g.v(x, m, b, sw); g.h(x, x + w - 1, b)
    elif c == "ㅁ": g.h(x, x + w - 1, y); g.v(x, y, b, sw); g.v(r, y, b, sw); g.h(x, x + w - 1, b)
    elif c == "ㅂ": g.v(x, y, b, sw); g.v(r, y, b, sw); g.h(x, x + w - 1, m); g.h(x, x + w - 1, b)
    elif c == "ㅅ": hat(g, x, y, w, h, sw)
    elif c == "ㅇ": ring(g, x, y, w, h, sw)
    elif c == "ㅈ": g.h(x, x + w - 1, y); hat(g, x, y + 1, w, h - 1, sw)
    elif c == "ㅊ": tick(g, x, w, y); g.h(x, x + w - 1, y + 1); hat(g, x, y + 2, w, h - 2, sw)
    elif c == "ㅋ": g.h(x, x + w - 1, y); g.v(r, y, b, sw); g.h(x, r, m)
    elif c == "ㅌ": g.h(x, x + w - 1, y); g.v(x, y, b, sw); g.h(x, x + w - 1, m); g.h(x, x + w - 1, b)
    elif c == "ㅍ":
        g.h(x, x + w - 1, y); g.h(x, x + w - 1, b); i = max(1, w // 4)
        g.v(x + i, y, b, 1 if w < 8 else sw); g.v(x + w - i - (1 if w < 8 else sw), y, b, 1 if w < 8 else sw)
    elif c == "ㅎ": tick(g, x, w, y); g.h(x, x + w - 1, y + 1); ring(g, x + (1 if w > 4 else 0), y + 2, w - (2 if w > 4 else 0), h - 2, sw)
    else: raise KeyError(c)


def tick(g, x, w, y):                                    # the short stroke on top of ㅊ and ㅎ
    c = x + (w - 2) // 2; g.h(c, c + 1 if w > 3 else c, y)


def hat(g, x, y, w, h, sw):                              # ㅅ: a stem down the middle that opens into two legs at the bottom
    if h <= 1: g.h(x, x + w - 1, y); return
    s0 = x + (w - sw) // 2; se = s0 + sw - 1; R = x + w - 1
    k = min(1 if h <= 2 else 2 if h <= 3 else 3 if h <= 9 else 4, s0 - x + 1)   # rows that open
    legs, last = [], (s0, se)
    for i in range(1, k + 1):                            # where the legs reach on each opening row (eased: the first step is small)
        t = (i / k) ** 1.5; p = (s0 - int(t * (s0 - x) + 0.5), se + int(t * (R - se) + 0.5))
        if p != last: legs.append(p); last = p           # a row that would not move goes to the stem instead
    top = y + h - len(legs)
    g.v(s0, y, top - 1, sw) if top > y else None
    pl, pr = s0, se
    for i, (l, rr) in enumerate(legs):                   # each row's run touches the one above, so the legs never break into dots
        g.h(l, max(l + sw - 1, pl), top + i); g.h(min(rr - sw + 1, pr), rr, top + i); pl, pr = l, rr


def ring(g, x, y, w, h, sw):                             # ㅇ: an octagon, so it never reads as ㅁ
    if h < 3: g.h(x, x + w - 1, y); return
    if h > w + 2: y += (h - w - 2 + 1) // 2; h = w + 2        # in a tall box (이) a full-height ring reads as the digit 0: keep it near round
    if w < 6: sw = 1                                     # a small ring keeps a hole: 1-dot sides
    c = 2 if w >= 7 and h >= 4 else 0 if w <= 3 else 1   # how far the top and bottom are cut in at the corners (a 3-wide ring stays a box)
    sh = c == 2 and h >= 5                               # a shoulder row between the cut and the sides
    g.h(x + c, x + w - 1 - c, y); g.h(x + c, x + w - 1 - c, y + h - 1)
    if sh:
        for yy in (y + 1, y + h - 2): g.h(x + 1, x + sw, yy); g.h(x + w - 1 - sw, x + w - 2, yy)
    t, b = (y + 2, y + h - 3) if sh else (y + 1, y + h - 2)
    g.v(x, t, b, sw); g.v(x + w - sw, t, b, sw)


def vertical(g, c, box):                                 # ㅏ ㅐ ㅑ ㅒ ㅓ ㅔ ㅕ ㅖ ㅣ in a 6-wide box
    x, y, w, h = box; b = y + h - 1; m = y + (h - 1) // 2
    if c == "ㅣ": g.v(x + 2, y, b)
    elif c == "ㅏ": g.v(x + 1, y, b); g.h(x + 3, x + 4, m)
    elif c == "ㅑ": g.v(x + 1, y, b); g.h(x + 3, x + 4, m - 1); g.h(x + 3, x + 4, m + 1)
    elif c == "ㅓ": g.v(x + 3, y, b); g.h(x + 1, x + 2, m)
    elif c == "ㅕ": g.v(x + 3, y, b); g.h(x + 1, x + 2, m - 1); g.h(x + 1, x + 2, m + 1)
    elif c == "ㅐ": g.v(x, y, b); g.h(x + 2, x + 3, m); g.v(x + 4, y, b)
    elif c == "ㅒ": g.v(x, y, b); g.h(x + 2, x + 3, m - 1); g.h(x + 2, x + 3, m + 1); g.v(x + 4, y, b)
    elif c == "ㅔ": g.h(x, x + 1, m); g.v(x + 2, y, b, 1); g.v(x + 4, y, b)
    elif c == "ㅖ": g.h(x, x + 1, m - 1); g.h(x, x + 1, m + 1); g.v(x + 2, y, b, 1); g.v(x + 4, y, b)
    else: raise KeyError(c)


def horizontal(g, c, box):                               # ㅗ ㅛ ㅜ ㅠ ㅡ: the bar and its ticks
    x, y, w, h = box; b = y + h - 1; L, R = x + 1, x + w - 2
    cs = [x + (w - 2) // 2] if c in "ㅗㅜ" else [x + w // 3 - 1, x + w - w // 3 - 1]
    if c in "ㅗㅛ": g.h(L, R, b); [g.v(cx, y, b - 1) for cx in cs]
    elif c in "ㅜㅠ": g.h(L, R, y); [g.v(cx, y + 1, b) for cx in cs]
    elif c == "ㅡ": g.h(L, R, b if h <= 2 else y + h // 2)
    else: raise KeyError(c)


def syllable(ch):
    n = ord(ch) - 0xAC00; cho, jung, jong = CHO[n // 588], JUNG[n % 588 // 28], JONG[n % 28]
    shape = ("V" if jung in VERT else "H" if jung in HORI else "M") + ("1" if jong != " " else "0")
    L = dict(LAYOUT[shape]); g = Grid()
    if shape in ("H1", "M1") and cho not in TALL:         # a 4-row first consonant leaves the vowel 3 rows: a 2-dot stem on ㅗ ㅜ
        x, y, w, h = L["cho"]; L["cho"] = (x, y, w, 4); x, y, w, h = L["h"]; L["h"] = (x, 5, w, 3)
    if shape == "V0" and cho == "ㅇ":                      # 이 아 에: a 7-wide ring is either tall like the digit 0 or small like a Latin o,
        L["cho"] = (0, 2, 9, 10); x, y, w, h = L["v"]; L["v"] = (x + 2, y, w, h)   # so here it gets 9 dots: a round ㅇ
    if shape in ("V0", "V1") and cho in "ㅆㅉ":           # 써 짜 쌀: in 7 dots the two ㅅ share a foot and read as Ш; 10 dots give each its own
        x, y, w, h = L["cho"]; L["cho"] = (x, y, 10, h); x, y, w, h = L["v"]; L["v"] = (x + 3, y, w, h)
    consonant(g, cho, L["cho"])
    if shape[0] == "V": vertical(g, jung, L["v"])
    elif shape[0] == "H": horizontal(g, jung, L["h"])
    else: a, b = MIX[jung]; horizontal(g, a, L["h"]); vertical(g, b, L["v"])
    if jong != " ": consonant(g, jong, L["jong"])
    return g.rows(max(N, 1 + max(x for x, _ in g.on)))


def jamo(ch):                                            # ㄱ … ㅣ typed on their own (ㅋㅋ, ㅠㅠ)
    g = Grid()
    if ch in VERT: vertical(g, ch, (4, 0, 6, 14))
    elif ch in HORI: horizontal(g, ch, (0, 4, 14, 6))
    elif ch in MIX: a, b = MIX[ch]; horizontal(g, a, (0, 6, 8, 5)); vertical(g, b, (8, 0, 6, 14))
    else: consonant(g, ch, (2, 2, 10, 10))
    return g.rows()


def glyph(ch):
    if 0xAC00 <= ord(ch) <= 0xD7A3: return syllable(ch)
    if 0x3131 <= ord(ch) <= 0x3163: return jamo(ch)
    raise KeyError(ch)


def ksx1001():
    """The 2,350 syllables of KS X 1001 (what almost all Korean text uses)."""
    out = []
    for hi in range(0xB0, 0xC9):
        for lo in range(0xA1, 0xFF):
            try: out.append(bytes([hi, lo]).decode("euc-kr"))
            except UnicodeDecodeError: pass
    return [c for c in out if 0xAC00 <= ord(c) <= 0xD7A3]
