#!/usr/bin/env python3
# Dot Buddy Pixel (draft): 16 dots to the em, so it is sharp at 16 px and its multiples. 12-dot caps that share the Hangul strokes (2-dot stems, 1-dot bars), rounded outer corners like the characters' outlines.
# <python with fontTools> design/tools/font.py  → design/font/DotBuddyPixel.ttf (caps, digits, a few marks and Hangul: the 2,350 KS X 1001 syllables from design/tools/hangul.py; lowercase types caps)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import hangul
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

from glyphs import G, CAP, GAP, SPACE

U = 80                                      # one dot = 80 units, so caps are 960 units tall
EM = 16 * U                                 # 16 dots to the em: at 16 px (or 32, 48…) every dot lands on whole pixels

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

def glyph(rows, top_dots=CAP):
    # row 0 sits top_dots above the baseline: caps 12, Hangul 13 (its 14 rows reach one dot below), so both are centred on the same row
    pen = TTGlyphPen(None)
    for x, y, w, h in rects(rows):
        x0, x1 = x * U, (x + w) * U; top = (top_dots - y) * U; bot = (top_dots - y - h) * U
        pen.moveTo((x0, bot)); pen.lineTo((x0, top)); pen.lineTo((x1, top)); pen.lineTo((x1, bot)); pen.closePath()   # clockwise
    return pen.glyph()

names, cmap, glyphs, metrics = ['.notdef', 'space'], {32: 'space'}, {}, {}
glyphs['.notdef'] = TTGlyphPen(None).glyph(); metrics['.notdef'] = (6 * U, 0)
glyphs['space'] = TTGlyphPen(None).glyph(); metrics['space'] = (SPACE * U, 0)
for ch, s in G.items():
    rows = s.split('|'); n = f'u{ord(ch):04X}'; names.append(n)
    glyphs[n] = glyph(rows); metrics[n] = ((len(rows[0]) + GAP) * U, 0)
    cmap[ord(ch)] = n
    if ch.isalpha() and ch.isascii(): cmap[ord(ch.lower())] = n     # lowercase types the same caps in this draft
for ch in hangul.ksx1001() + [chr(c) for c in range(0x3131, 0x3164)]:   # Hangul: the 2,350 common syllables and the letters on their own
    n = f'u{ord(ch):04X}'; names.append(n)
    glyphs[n] = glyph(hangul.glyph(ch), 13); metrics[n] = ((hangul.N + GAP) * U, 0); cmap[ord(ch)] = n

fb = FontBuilder(EM, isTTF=True)
fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs); fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=14 * U, descent=-2 * U)            # Hangul reaches 13 dots up and 1 down; 14 + 2 = the 16-dot em
fb.setupNameTable({'familyName': 'Dot Buddy Pixel', 'styleName': 'Regular', 'version': 'Version 0.4 draft', 'uniqueFontIdentifier': 'DotBuddyPixel-Regular-0.4', 'psName': 'DotBuddyPixel-Regular',
                  'copyright': 'Copyright 2026 doldoldol21', 'licenseDescription': 'Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0). Selling this font or things made with it needs permission.',
                  'licenseInfoURL': 'https://creativecommons.org/licenses/by-nc/4.0/'})
fb.setupOS2(sTypoAscender=14 * U, sTypoDescender=-2 * U, sTypoLineGap=0, usWinAscent=14 * U, usWinDescent=2 * U, ulCodePageRange1=(1 << 0) | (1 << 19), sCapHeight=CAP * U, sxHeight=CAP * U)
fb.setupPost(); fb.setupHead(unitsPerEm=EM)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "font", "DotBuddyPixel.ttf"); os.makedirs(os.path.dirname(out), exist_ok=True); fb.save(out)
print(out, len(names) - 2, 'glyphs')
