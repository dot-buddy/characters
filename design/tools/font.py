#!/usr/bin/env python3
# Dot Buddy Pixel (draft): 16 dots to the em, so it is sharp at 16 px and its multiples. 12-dot caps that share the Hangul strokes (2-dot stems, 1-dot bars), rounded outer corners like the characters' outlines.
# Dot Buddy Pixel Light (draft): the same letters with 1-dot stems, made from the Regular by tools (thin), for lines longer than a title.
# Dot Buddy Dots (draft): the same letters with every dot drawn on its own, as a variable font with two axes: ROND (0 square to 100 round) and wght (100 small dots to 900 dots that fill their cell).
#   Every letter is made of references to one glyph, "dot", so the axes only move that glyph and the 11,172 syllables stay small.
# <python with fontTools (and brotli for the .woff2)> design/tools/font.py  → design/font/DotBuddyPixel.ttf, DotBuddyPixel-Light.ttf, DotBuddyDots.ttf (each with a .woff2), DotBuddyDots.woff2
#   (capitals and lowercase, digits, marks and Hangul: all 11,172 syllables, put together by design/tools/hangul.py)
import calendar, os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import hangul
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables.TupleVariation import TupleVariation

from glyphs import G, LIGHT, CAP, GAP, SPACE, XH, DESC

U = 80                                      # one dot = 80 units, so caps are 960 units tall
EM = 16 * U                                 # 16 dots to the em: at 16 px (or 32, 48…) every dot lands on whole pixels
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "font")
# the date in the files: fixed, so a build that changes no letter makes the same files (set it when the version changes)
DATE = calendar.timegm((2026, 12, 10, 0, 0, 0)) + 2082844800   # seconds since 1904, as the head table counts
LICENSE = {'copyright': 'Copyright 2026 doldoldol21', 'licenseDescription': 'Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0). Selling this font or things made with it needs permission.',
           'licenseInfoURL': 'https://creativecommons.org/licenses/by-nc/4.0/'}

def rects(rows):
    # horizontal runs, merged downward when the same run continues on the next row
    runs = []
    for y, r in enumerate(rows):
        x = 0
        while x < len(r):
            if r[x] != '#': x += 1; continue
            x0 = x
            while x < len(r) and r[x] == '#': x += 1
            runs.append([x0, y, x - x0, 1])
    out = []
    for r in runs:
        m = next((o for o in out if o[0] == r[0] and o[2] == r[2] and o[1] + o[3] == r[1]), None)
        if m: m[3] += 1
        else: out.append(r)
    return out

def thin(rows, keep_dots=False):
    # Light: every 2-dot stem becomes 1 dot, bars stay. A run of exactly 2 dots in a row is a slice of a stem; keep the dot that
    # lines up with the row above (straight on, a bar's end or middle, a diagonal), otherwise the outer one (the left one in the middle).
    # keep_dots (marks, digits): a dot block of 4 or fewer dots, like a full stop, stays as it is rather than turning into a tick.
    w, out, small = len(rows[0]), [], set()
    if keep_dots:
        seen = set()
        for y0, r in enumerate(rows):
            for x0, c in enumerate(r):
                if c != '#' or (x0, y0) in seen: continue
                part, todo = [], [(x0, y0)]; seen.add((x0, y0))
                while todo:
                    x, y = todo.pop(); part.append((x, y))
                    for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                        if 0 <= ny < len(rows) and 0 <= nx < w and rows[ny][nx] == '#' and (nx, ny) not in seen: seen.add((nx, ny)); todo.append((nx, ny))
                if len(part) <= 4: small.update(part)
    for y, r in enumerate(rows):
        new, x = list(r), 0
        while x < w:
            if r[x] != '#': x += 1; continue
            x0 = x
            while x < w and r[x] == '#': x += 1
            if x - x0 != 2 or (x0, y) in small: continue
            above = out[-1] if out else '.' * w
            outer = x0 + 1 if (x0 + 1) > w / 2 else x0
            a0, a1 = above[x0] == '#', above[x0 + 1] == '#'
            if a0 or a1:
                s0 = e0 = x0 if a0 else x0 + 1
                while s0 > 0 and above[s0 - 1] == '#': s0 -= 1
                while e0 < w - 1 and above[e0 + 1] == '#': e0 += 1
                c = (s0 + e0) / 2
                if e0 - s0 < 2: keep = x0 if a0 and not a1 else x0 + 1 if a1 and not a0 else outer   # a stem going on straight down
                elif e0 == x0 + 1 and s0 < x0: keep = x0 + 1     # hanging from a bar's right end (ㄱ's corner)
                elif s0 == x0 and e0 > x0 + 1: keep = x0         # from its left end
                elif e0 == x0: keep = x0 + 1                     # the bar stops a dot short: a round corner (O), keep the outside
                elif s0 == x0 + 1: keep = x0
                elif abs(x0 - c) != abs(x0 + 1 - c): keep = x0 if abs(x0 - c) < abs(x0 + 1 - c) else x0 + 1   # from its middle (ㅈ, T)
                else: keep = outer
            else:                                                  # nothing above: follow a diagonal (a foot), else the outer side
                dl, dr = x0 > 0 and above[x0 - 1] == '#', x0 + 2 < w and above[x0 + 2] == '#'
                keep = (x0 if dl else x0 + 1) if dl != dr else outer
            new[x0 + 1 if keep == x0 else x0] = '.'
        out.append(''.join(new))
    return out

def light(ch, rows):
    return LIGHT[ch].split('|') if ch in LIGHT else thin(rows, keep_dots=not ch.isalpha())   # digits keep their dots too: 0's centre dot tells it from O and ㅇ

def pixel(rows, top_dots):
    # row 0 sits top_dots above the baseline: caps 12, Hangul 13 (its 14 rows reach one dot below), so both are centred on the same row
    pen = TTGlyphPen(None)
    for x, y, w, h in rects(rows):
        x0, x1 = x * U, (x + w) * U; top = (top_dots - y) * U; bot = (top_dots - y - h) * U
        pen.moveTo((x0, bot)); pen.lineTo((x0, top)); pen.lineTo((x1, top)); pen.lineTo((x1, bot)); pen.closePath()   # clockwise
    return pen.glyph()

def dots(rows, top_dots):
    pen = TTGlyphPen({'dot': None})
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == '#': pen.addComponent('dot', (1, 0, 0, 1, x * U, (top_dots - y - 1) * U))
    return pen.glyph()

# The dot: a square with its corners cut by quadratic curves, centred in its cell. h is half its width, r how far the curves reach in from each corner
# (0 square, h round). Twelve points in every master so the axes can move between them.
BIG, SMALL = U / 2, U / 5                   # half width at wght 900 (fills the cell, neighbours touch) and at wght 100
def dot_points(h, r):
    c = U / 2; x0, y0, x1, y1 = c - h, c - h, c + h, c + h
    return [(x0, y0 + r), (x0, y1 - r), (x0, y1), (x0 + r, y1), (x1 - r, y1), (x1, y1), (x1, y1 - r), (x1, y0 + r), (x1, y0), (x1 - r, y0), (x0 + r, y0), (x0, y0)]

def dot_glyph(h, r):
    p = [(round(x), round(y)) for x, y in dot_points(h, r)]
    pen = TTGlyphPen(None); pen.moveTo(p[0])
    for i in range(1, 12, 3): pen.lineTo(p[i]); pen.qCurveTo(p[i + 1], p[(i + 2) % 12])   # edge, then the corner curve
    pen.closePath(); return pen.glyph()

def dot_variations():
    # The default is round and full (ROND 100, wght 900). ROND toward 0 squares the corners, wght toward 100 shrinks the dot;
    # a third delta at both ends at once keeps the small square exact, since corner reach depends on size.
    def delta(h, r): return [(round(x - X), round(y - Y)) for (x, y), (X, Y) in zip(dot_points(h, r), dot_points(BIG, BIG))] + [(0, 0)] * 4
    sq, small = delta(BIG, 0), delta(SMALL, SMALL)
    both = [(a - b - c, d - e - f) for (a, d), (b, e), (c, f) in zip(delta(SMALL, 0), sq, small)]
    return [TupleVariation({'ROND': (-1, -1, 0)}, sq), TupleVariation({'wght': (-1, -1, 0)}, small),
            TupleVariation({'ROND': (-1, -1, 0), 'wght': (-1, -1, 0)}, both)]

def build(family, ps, version, draw, extra=None, style='Regular', weight=400, shape=lambda ch, rows: rows):
    # the no-break space is a space; zero-width spaces and joiners (pages use U+200B to allow line breaks) draw nothing,
    # so the browser doesn't fetch them from another font
    names, cmap, glyphs, metrics = ['.notdef', 'space', 'zerowidth'], {32: 'space', 0xA0: 'space'}, {}, {}
    cmap.update({c: 'zerowidth' for c in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF)})
    box = ['######'] + ['#....#'] * 10 + ['######']   # .notdef: an empty box, where a font has no letter
    glyphs['.notdef'] = draw(box, CAP); metrics['.notdef'] = ((len(box[0]) + GAP) * U, 0)
    glyphs['space'] = TTGlyphPen(None).glyph(); metrics['space'] = (SPACE * U, 0)
    glyphs['zerowidth'] = TTGlyphPen(None).glyph(); metrics['zerowidth'] = (0, 0)
    for n, (g, adv) in (extra or {}).items(): names.append(n); glyphs[n] = g; metrics[n] = (adv, 0)
    for ch, s in G.items():
        rows = s.split('|'); n = f'u{ord(ch):04X}'; names.append(n)
        glyphs[n] = draw(shape(ch, rows), CAP); metrics[n] = ((len(rows[0]) + GAP) * U, 0)
        cmap[ord(ch)] = n
    for ch in [chr(c) for c in range(0xAC00, 0xD7A4)] + [chr(c) for c in range(0x3131, 0x3164)]:   # Hangul: all 11,172 syllables and the letters on their own
        # Each syllable is as wide as its ink, with the same 2-dot gap as the Latin letters: a 14-dot cell left 3 to 4 empty dots between syllables
        n = f'u{ord(ch):04X}'; names.append(n); rows = hangul.glyph(ch)
        ink = [x for x in range(len(rows[0])) if any(r[x] == '#' for r in rows)]
        rows = [r[ink[0]:ink[-1] + 1] for r in rows]
        glyphs[n] = draw(shape(ch, rows), 13); metrics[n] = ((len(rows[0]) + GAP) * U, 0); cmap[ord(ch)] = n
    fb = FontBuilder(EM, isTTF=True)
    fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs); fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=(16 - DESC) * U, descent=-DESC * U)  # Hangul reaches 13 dots up, descenders 3 down: 13 + 3 = the 16-dot em
    names_ = {'familyName': family, 'styleName': 'Regular'} if style == 'Regular' else \
             {'familyName': f'{family} {style}', 'styleName': 'Regular', 'typographicFamily': family, 'typographicSubfamily': style}   # Light joins the family in CSS and apps, stays its own in old menus
    fb.setupNameTable({**names_, 'fullName': f'{family} {style}', 'version': f'Version {version} draft', 'uniqueFontIdentifier': f'{ps}-{style}-{version}', 'psName': f'{ps}-{style}', **LICENSE}, mac=False)
    fb.setupOS2(sTypoAscender=(16 - DESC) * U, sTypoDescender=-DESC * U, sTypoLineGap=0, usWinAscent=(16 - DESC) * U, usWinDescent=DESC * U, usWeightClass=weight, fsSelection=0x40, ulCodePageRange1=(1 << 0) | (1 << 19), sCapHeight=CAP * U, sxHeight=XH * U)
    fb.setupPost(); fb.setupHead(unitsPerEm=EM, fontRevision=float(version), created=DATE, modified=DATE)
    # dropout control: at sizes off the 16-px grid a 1-dot stroke can fall between pixels; this keeps it drawn (Windows)
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); fb.font['prep'] = prep
    fb.font['maxp'].maxStackElements = max(fb.font['maxp'].maxStackElements, 2)
    return fb, len(names) - 3 - len(extra or {})

def save(fb, file, n):
    # each font also as .woff2 for the web (about a tenth of the size), when brotli is there
    out = os.path.join(OUT, file); os.makedirs(OUT, exist_ok=True); fb.save(out); print(out, n, 'glyphs')
    try:
        from fontTools.ttLib import TTFont
        f = TTFont(out); f.flavor = 'woff2'; f.save(out[:-4] + '.woff2')
    except ImportError: print('no brotli: skipped the .woff2')
    return out

fb, n = build('Dot Buddy Pixel', 'DotBuddyPixel', '0.7', pixel)
save(fb, 'DotBuddyPixel.ttf', n)
fb, n = build('Dot Buddy Pixel', 'DotBuddyPixel', '0.7', pixel, style='Light', weight=300, shape=light)   # 1-dot stems, for longer lines
save(fb, 'DotBuddyPixel-Light.ttf', n)

fb, n = build('Dot Buddy Dots', 'DotBuddyDots', '0.3', dots, {'dot': (dot_glyph(BIG, BIG), U)})
fb.setupFvar([('ROND', 0, 100, 100, 'Roundness'), ('wght', 100, 900, 900, 'Weight')],
             [{'stylename': 'Regular', 'location': {'ROND': 100, 'wght': 900}}, {'stylename': 'Light', 'location': {'ROND': 100, 'wght': 400}},
              {'stylename': 'Square', 'location': {'ROND': 0, 'wght': 900}}, {'stylename': 'Square Light', 'location': {'ROND': 0, 'wght': 400}}])
fb.setupGvar({'dot': dot_variations()})
fb.setupStat([{'tag': 'ROND', 'name': 'Roundness', 'values': [{'value': 100, 'name': 'Round', 'flags': 0x2}, {'value': 0, 'name': 'Square'}]},
              {'tag': 'wght', 'name': 'Weight', 'values': [{'value': 900, 'name': 'Regular', 'flags': 0x2}, {'value': 400, 'name': 'Light'}]}])
save(fb, 'DotBuddyDots.ttf', n)
