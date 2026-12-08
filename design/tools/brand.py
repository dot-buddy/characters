#!/usr/bin/env python3
"""Logos and print-ready goods art, drawn from design/brand.json by its rules (BRAND.md explains them).

    [DOTBUDDY_SRC=<dot-buddy checkout>] <python with Pillow> design/tools/brand.py
        → design/brand/ (logos, styles/; with DOTBUDDY_SRC, whose fonts it borrows, also the social preview), design/goods/ (print files),
          the tables in BRAND.md

Nothing here is a colour or a spacing of its own: Pip's colours are sorted into brand.json's parts, a process says which
ink each part gets (a part it doesn't name follows its parent), the wordmark is Dot Buddy Pixel from glyphs.py, Pip is
scaled so his outline matches the wordmark's stems, and gaps are fractions of the cap height.
Run tools/mascot.py first when Pip's drawing changes.
"""
import json, os, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / 'tools'))
from glyphs import G, CAP, GAP, SPACE
import mascot

BRAND = json.loads((KIT / 'brand.json').read_text(encoding='utf-8'))
LOGO_PX, GOODS_PX = 8, 16                     # pixels per dot in the files (whole numbers keep every dot square)


def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


PART = {rgb(c): name for name, p in BRAND['parts'].items() for c in p['tones'].values()}
PARENT = {name: p['parent'] for name, p in BRAND['parts'].items() if 'parent' in p}


def ink(proc, part):
    """The ink a process gives a part: its own entry, else its parent's, else '*'. None = left blank, 'source' = as drawn."""
    p = part
    while p not in proc['parts'] and p in PARENT: p = PARENT[p]
    return proc['parts'].get(p, proc['parts'].get('*'))


def colour(proc, name):
    return rgb(proc['inks'][name] if name in proc['inks'] else BRAND['colors'][name]['hex'])


# --- drawings -----------------------------------------------------------------------------------------------------

def read(path):
    """A drawing as {(x, y): rgb}, trimmed: a PNG, or an SVG with one square per dot (the kit's svg/)."""
    f = KIT / path
    if f.suffix == '.svg':
        s = f.read_text(); dots = {}
        for fill, d in re.findall(r'fill="(#\w+)" d="([^"]+)"', s):
            for x, y, w in re.findall(r'M(\d+) (\d+)h(\d+)', d):
                dots.update({(int(x) + i, int(y)): rgb(fill) for i in range(int(w))})
    else:
        im = Image.open(f).convert('RGBA'); px = im.load()
        dots = {(x, y): px[x, y][:3] for y in range(im.height) for x in range(im.width) if px[x, y][3] >= 128}
    return trim(dots)


def load(path):
    """A Pip drawing: read() and check that every colour belongs to one of brand.json's parts."""
    dots = read(path)
    unknown = {c for c in dots.values() if c not in PART}
    if unknown:
        sys.exit(f'{path}: colours not in brand.json parts: ' + ', '.join('#%02x%02x%02x' % c for c in sorted(unknown)))
    return dots


def trim(dots):
    x0 = min(x for x, _ in dots); y0 = min(y for _, y in dots)
    return {(x - x0, y - y0): c for (x, y), c in dots.items()}


def size(dots):
    return (max(x for x, _ in dots) + 1, max(y for _, y in dots) + 1) if dots else (0, 0)


def outline(dots):
    """Pip's outline thickness: the line dots on the left of the widest stretch of body colour."""
    body = lambda p: p in dots and PART[dots[p]] not in ('line',)
    best = (0, 0, 0)
    for y in range(size(dots)[1]):
        x = 0
        while x < size(dots)[0]:
            if body((x, y)):
                x0 = x
                while body((x, y)): x += 1
                if x - x0 > best[0]: best = (x - x0, x0, y)     # the first widest row, above the arms
            x += 1
    _, x0, y = best; t = 0
    while (x0 - 1 - t, y) in dots and PART[dots[(x0 - 1 - t, y)]] == 'line': t += 1
    return t or 1


def stem():
    return len(re.match(r'#+', G['H'].split('|')[0]).group())    # the wordmark's vertical stroke


def word(text):
    cells, x = set(), 0
    for ch in text:
        if ch == ' ': x += SPACE; continue
        rows = G[ch].split('|')
        cells |= {(x + i, y) for y, r in enumerate(rows) for i, c in enumerate(r) if c == '#'}
        x += len(rows[0]) + GAP
    return cells, x - GAP


def inked(dots, proc, k=1):
    """Recolour a drawing for a process and scale it by k."""
    out = {}
    for (x, y), c in dots.items():
        i = ink(proc, PART[c])
        if i is None: continue
        c = c if i == 'source' else colour(proc, i)
        out.update({(x * k + dx, y * k + dy): c for dx in range(k) for dy in range(k)})
    return trim(out) if out else out


def halo(dots, c):
    """A 1-dot edge of colour c around a drawing, so a dark outline holds on a dark ground (as the app's emoji do)."""
    edge = {(x + dx, y + dy) for x, y in dots for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - set(dots)
    return trim({**{p: c for p in edge}, **dots})


def word_colour(proc):
    if 'word' in proc: return colour(proc, proc['word'])
    i = ink(proc, 'line')
    return colour(proc, 'navy') if i == 'source' else colour(proc, i)


# --- lockups ------------------------------------------------------------------------------------------------------

def art(spec, proc):
    """{(x, y): rgb} for a lockup name from brand.json, or for a picture path."""
    logo = BRAND['logo']; lk = logo['lockups'].get(spec, {'pip': spec, 'layout': 'symbol'})
    if lk['layout'] == 'wordmark':
        cells, _ = word(logo['text']); c = word_colour(proc)
        return {p: c for p in cells}
    pip = load(lk['pip'])
    edge = (lambda d: halo(d, colour(proc, proc['halo']))) if 'halo' in proc else (lambda d: d)
    if lk['layout'] == 'symbol':
        return edge(inked(pip, proc))
    k = max(1, round(stem() / outline(pip)))                   # outline as thick as the stems
    p = edge(inked(pip, proc, k)); pw, ph = size(p)
    cells, tw = word(logo['text']); c = word_colour(proc)
    gap = round(CAP * lk.get('gap_caps', logo['gap_caps']))
    out = dict(p)
    if lk['layout'] == 'stacked':
        W = max(pw, tw); out = {(x + (W - pw) // 2, y): v for (x, y), v in p.items()}
        out.update({(x + (W - tw) // 2, y + ph + gap): c for x, y in cells})
    else:                                                       # horizontal: the word centred on Pip's height
        out.update({(x + pw + gap, y + (ph - CAP) // 2): c for x, y in cells})
    return out


def picture(dots, px, pad=0, bg=None):
    w, h = size(dots)
    im = Image.new('RGBA', ((w + 2 * pad) * px, (h + 2 * pad) * px), bg + (255,) if bg else (0, 0, 0, 0))
    for (x, y), c in dots.items():
        im.paste(c + (255,), ((x + pad) * px, (y + pad) * px, (x + pad + 1) * px, (y + pad + 1) * px))
    return im


def svg(dots, path):
    w, h = size(dots); runs = {}
    for y in range(h):
        x = 0
        while x < w:
            c = dots.get((x, y))
            if c is None: x += 1; continue
            x0 = x
            while dots.get((x, y)) == c: x += 1
            runs.setdefault('#%02x%02x%02x' % c, []).append((x0, y, x - x0))
    body = ''.join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{n}v1h-{n}z" for x, y, n in rs)}"/>' for c, rs in runs.items())
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">{body}</svg>\n')


# --- outputs ------------------------------------------------------------------------------------------------------

def logos():
    out = KIT / 'brand'; out.mkdir(exist_ok=True); rows = []
    for name in BRAND['logo']['lockups']:
        for v in BRAND['logo']['variants']:
            proc = BRAND['processes'][v]; d = art(name, proc); f = f'dot-buddy-{name}-{v}'
            picture(d, LOGO_PX).save(out / f'{f}.png'); svg(d, out / f'{f}.svg')
            rows.append((name, v, size(d)))
    return rows


def goods():
    out = KIT / 'goods'; out.mkdir(exist_ok=True); clear = round(CAP * BRAND['logo']['clear_caps']); rows = []
    for g in BRAND['goods']:
        proc = BRAND['processes'][g['process']]; d = art(g['art'], proc)
        one = len(proc['inks']) == 1 and all(ink(proc, p) not in ('source',) for p in BRAND['parts'])
        printed = {p: (0, 0, 0) for p in d} if one else d             # one ink: the shop wants it in black
        picture(printed, GOODS_PX, clear).save(out / f'{g["name"]}.png')       # clear space inside: shops' editors place it at x 0, page width
        picture(d, GOODS_PX, clear, rgb(proc['paper'])).save(out / f'{g["name"]}-preview.png')
        rows.append((g, size(d)))
    return rows


def character(ref):
    """A character's dots: a built-in (svg/<id>.svg) or a pack folder (its first idle frame, chara.json's frame size)."""
    if '/' not in ref: return read(f'svg/{ref}.svg')
    d = KIT / ref; fw, fh = json.loads((d / 'chara.json').read_text(encoding='utf-8'))['frame']
    im = Image.open(d / 'idle.png').convert('RGBA').crop((0, 0, fw, fh)); px = im.load()
    return trim({(x, y): px[x, y][:3] for y in range(fh) for x in range(fw) if px[x, y][3] >= 128})


def subtitled(logo, lockup, px, sub):
    """The logo with a small line under the wordmark's right end (the gallery's CHARACTERS), in the wordmark's font."""
    lk = BRAND['logo']['lockups'][lockup]; pip = load(lk['pip'])
    k = max(1, round(stem() / outline(pip))); pw, ph = size(inked(pip, BRAND['processes']['full'], k))
    _, tw = word(BRAND['logo']['text']); gap = round(CAP * lk.get('gap_caps', BRAND['logo']['gap_caps']))
    right, bottom = (pw + gap + tw) * px, ((ph - CAP) // 2 + CAP) * px            # the wordmark's box, as art() places it
    cells, _ = word(sub['text']); im = picture({p: paint(sub['colour']) for p in cells}, sub['px'])
    top = bottom + round(CAP * px * sub['gap_caps'])
    out = Image.new('RGBA', (logo.width, max(logo.height, top + im.height)), (0, 0, 0, 0))
    out.paste(logo, (0, 0), logo); out.paste(im, (right - im.width, top), im)
    return out


def social():
    """Link previews from brand.json's social: the logo, a line in the body font and characters, centred on paper.
    Gaps are the wordmark's cap height: half of it under the logo (as in the stacked logo), one between the line and
    the characters and between characters. Needs DOTBUDDY_SRC for the body font."""
    src = os.environ.get('DOTBUDDY_SRC'); made = []
    for key, one in BRAND['social'].items():
        if not isinstance(one, dict) or key == 'common': continue
        s = {**BRAND['social']['common'], **one}
        font = Path(src or '.') / 'bin' / 'fonts' / f'{s["tagline_font"]}.ttf'
        if not src or not font.exists():
            print(f'social previews skipped: set DOTBUDDY_SRC to a dot-buddy checkout (for {font.name})'); return made
        W, H = s['size']; paper, ink = (rgb(BRAND['colors'][s[k]]['hex']) for k in ('paper', 'ink'))
        cap = CAP * s['logo_px']
        logo = picture(art(s['logo'], BRAND['processes']['full']), s['logo_px'])
        if 'subtitle' in s: logo = subtitled(logo, s['logo'], s['logo_px'], s['subtitle'])
        f = ImageFont.truetype(str(font), s['tagline_px']); lines = ['']
        text = BRAND['name']['tagline'] if s['tagline'] == 'name' else s['tagline']
        for w in text.split():                                       # wrap to the logo's width
            t = (lines[-1] + ' ' + w).strip()
            if f.getlength(t) <= logo.width or not lines[-1]: lines[-1] = t
            else: lines.append(w)
        lh = round(s['tagline_px'] * 1.5)
        chars = [picture(character(c), s['character_px']) for c in s['characters']]
        row_w, row_h = sum(c.width for c in chars) + cap * (len(chars) - 1), max(c.height for c in chars)
        total = logo.height + cap // 2 + lh * len(lines) + cap + row_h
        im = Image.new('RGB', (W, H), paper); d = ImageDraw.Draw(im); d.fontmode = '1'      # no smoothing: the font is pixels too
        y = (H - total) // 2
        im.paste(logo, ((W - logo.width) // 2, y), logo); y += logo.height + cap // 2
        for t in lines:
            d.text((W // 2, y + lh // 2), t, font=f, fill=ink, anchor='mm'); y += lh
        y += cap; x = (W - row_w) // 2
        for c in chars:
            im.paste(c, (x, y + row_h - c.height), c); x += c.width + cap                 # feet on one line
        im.save(KIT / s['file']); made.append((s['file'], im.size))
    return made


def sheet():
    """brand.json's sheet: the brand on one page. Left, the stacked logo, the tagline and Pip's faces; right, labelled
    rows of colours, type, logos and styles. Labels are the wordmark's glyphs at 2 px a dot; gaps are the cap height."""
    s = BRAND['sheet']; src = os.environ.get('DOTBUDDY_SRC')
    font = Path(src or '.') / 'bin' / 'fonts' / f'{s["text_font"]}.ttf'
    if not src or not font.exists():
        print(f'brand sheet skipped: set DOTBUDDY_SRC to a dot-buddy checkout (for {font.name})'); return None
    (W, H), M, P = s['size'], s['margin'], s['px']
    navy, soft = paint('navy'), paint(['navy', 'paper', .35])
    im = Image.new('RGB', (W, H), paint('paper')); d = ImageDraw.Draw(im); d.fontmode = '1'
    f = ImageFont.truetype(str(font), s['text_px']); lh = round(s['text_px'] * 1.5); cap = CAP * P; gap = cap // 2
    full, white = BRAND['processes']['full'], BRAND['processes']['white']

    def paste(p, x, y): im.paste(p, (x, y), p)

    def label(t, x, y, px=2):
        cells, _ = word(t); p = picture({q: navy for q in cells}, px); paste(p, x, y); return y + p.height + cap // 3

    def row(pics, x, y, g):
        h = max(p.height for p in pics)
        for p in pics: paste(p, x, y + (h - p.height) // 2); x += p.width + g
        return y + h

    # left: the stacked logo, the tagline under it, Pip's faces
    LW = (W - 3 * M) // 3
    logo = picture(art('stacked', full), P); paste(logo, M + (LW - logo.width) // 2, M); y = M + logo.height + cap
    lines = ['']
    for w in BRAND['name']['tagline'].split():
        t = (lines[-1] + ' ' + w).strip()
        if f.getlength(t) <= LW or not lines[-1]: lines[-1] = t
        else: lines.append(w)
    for t in lines: d.text((M + LW // 2, y + lh // 2), t, font=f, fill=navy, anchor='mm'); y += lh
    faces = [picture(read(p), 2) for p in s['faces']]
    fw = sum(p.width for p in faces) + gap * (len(faces) - 1); fh = max(p.height for p in faces); x = M + LW // 2 - fw // 2
    for p in faces: paste(p, x, y + gap + fh - p.height); x += p.width + gap       # feet on one line

    # right: colours, type, logos, styles
    X = M + LW + M; RW = W - M - X; y = label('COLOURS', X, M)
    names = list(BRAND['colors']); sw = (RW - gap * (len(names) - 1)) // len(names); sh = cap * 2
    for i, n in enumerate(names):
        x = X + i * (sw + gap)
        d.rectangle((x, y, x + sw - 1, y + sh - 1), fill=paint(n), outline=navy if n == s.get('edge', 'paper') else None, width=2)
        d.text((x, y + sh + gap // 2), n, font=f, fill=navy); d.text((x, y + sh + gap // 2 + lh), BRAND['colors'][n]['hex'].upper(), font=f, fill=soft)
    y += sh + gap // 2 + 2 * lh + cap
    y = label('TYPE', X, y)
    cells, _ = word(BRAND['type']['display']['family'].upper()); p = picture({q: navy for q in cells}, P); paste(p, X, y)
    y += p.height + gap // 2; d.text((X, y), f'{BRAND["type"]["body"]["family"]}  Body text 본문 글꼴 0123', font=f, fill=navy)
    y += lh + cap
    y = label('LOGO', X, y)
    h1, h2, sy = picture(art('horizontal', full), 2), picture(art('horizontal', white), 2), picture(art('symbol', full), P)
    bh = max(h1.height, sy.height); box = Image.new('RGBA', (h2.width + 2 * gap, bh), navy + (255,)); box.paste(h2, (gap, (bh - h2.height) // 2), h2)
    y = row([h1, box, sy], X, y, cap) + cap
    y = label('STYLES', X, y)
    for line in s['styles']:
        pics = []
        for name, px in line:
            dots, rnd, ground = styled(BRAND['styles'][name])
            pics.append(lamps(dots, ground, px, 8) if rnd else picture({q: c for q, (c, _, _) in dots.items()}, px))
        if sum(p.width for p in pics) + gap * (len(pics) - 1) > RW: sys.exit(f'sheet: styles {line} are wider than the column')
        y = row(pics, X, y, gap) + gap
    if y > H - M + gap: sys.exit('sheet: the right column runs past the margin')
    im.save(KIT / s['file']); return s['file'], im.size


# --- styles -------------------------------------------------------------------------------------------------------

TONE = {t: h for q in BRAND['parts'].values() for t, h in q['tones'].items()}
LAMP_PX = 16                                   # round styles: a lamp needs more pixels than a square dot to stay round


def paint(spec):
    """A style's colour: a brand colour, a part tone, '#rrggbb', or [a, b, t] (t of the way from a toward b)."""
    if isinstance(spec, list):
        a, b, t = paint(spec[0]), paint(spec[1]), spec[2]
        return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
    if spec.startswith('#'): return rgb(spec)
    return rgb(BRAND['colors'][spec]['hex'] if spec in BRAND['colors'] else TONE[spec])


def around(cells):
    return {(x + dx, y + dy) for x, y in cells for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - set(cells)


def styled(st):
    """A style as ({(x, y): (rgb, size, glint)}, round, ground). size and glint matter only for round lamps."""
    text = BRAND['logo']['text']; cells, tw = word(text); k = st['kind']
    sq = lambda d: ({p: (c, 1, None) for p, c in trim(d).items()}, False, None)
    if k == 'shadow':
        dx, dy = st.get('offset', [1, 1]); c, sh = paint(st['word']), paint(st['shadow'])
        return sq({**{(x + dx, y + dy): sh for x, y in cells}, **{p: c for p in cells}})
    if k == 'pip-letters':                                       # twice the size, so the 1-dot line matches Pip's
        body = {(x * 2 + i, y * 2 + j) for x, y in cells for i in (0, 1) for j in (0, 1)}; line = around(body)
        d = {p: paint(st['line']) for p in line}
        for x, y in body:
            d[(x, y)] = paint(st['light'] if (x, y - 1) in line else st['shade'] if (x, y + 1) in line else st['fill'])
        return sq(d)
    if k == 'bubble':
        L, I = paint(st['line']), paint(st['inside']); pad = CAP // 3; bw, bh = tw + 2 * pad, CAP + 2 * pad
        b = {}
        for x in range(bw):
            for y in range(bh):
                if x in (0, bw - 1) and y in (0, bh - 1): continue                       # clipped corners, as the app's
                edge = x in (0, bw - 1) or y in (0, bh - 1) or (x in (1, bw - 2) and y in (1, bh - 2))
                b[(x, y)] = L if edge else I
        m = bh // 2; tail = 3
        for i in range(1, tail + 1):                                                      # the tail points at Pip
            for j in range(m - tail - 1 + i, m + 1):
                b[(-i, j)] = L if j in (m - tail - 1 + i, m) or i == tail else I
        for j in range(m - tail, m): b[(0, j)] = I
        b.update({(x + pad, y + pad): paint(st['word']) for x, y in cells})
        pip = load(st['pip']); kk = max(1, round(stem() / outline(pip)))
        pd = inked(pip, BRAND['processes']['full'], kk); pw, ph = size(pd)
        d = dict(pd); d.update({(x + pw + tail + 2, y + (ph - bh) // 2 - pad): c for (x, y), c in b.items()})
        return sq(d)
    if k == 'board':
        lit, x0 = set(cells), 0; pip = {}
        if 'pip' in st:
            pip = load(st['pip']); pw, ph = size(pip); x0 = pw + 3
            lit = {(x + x0, y + (ph - CAP) // 2 + 1) for x, y in cells}
        w = x0 + tw; h = max(CAP, size(pip)[1]); m = 3 if 'frame' in st else 2
        grid = {(x, y) for x in range(-m, w + m) for y in range(-m, h + m) if not (x in (-m, w + m - 1) and y in (-m, h + m - 1))}
        d = {}
        if st.get('off') is not None:
            d.update({p: (paint(st['off']), st.get('off_size', .8), None) for p in grid})
        if 'frame' in st:
            a, b = (paint(c) for c in st['frame'])
            d.update({(x, y): (a if (x + y) % 2 else b, .8, None) for x, y in grid if x in (-m, w + m - 1) or y in (-m, h + m - 1)})
        if 'glow' in st:
            d.update({p: (paint(st['glow']), st['glow_size'], None) for p in around(lit) if p in grid})
        on, gl = paint(st['on']), (paint(st['gloss']) if 'gloss' in st else None)
        for x, y in lit:
            s = st.get('on_size', .8)
            if 'halftone' in st: a, b = st['halftone']; s = a + (b - a) * (y / (h - 1))
            d[(x, y)] = (on, s, gl)
        d.update({p: (c, .8, None) for p, c in pip.items()})
        xs = [x for x, _ in d]; ys = [y for _, y in d]
        d = {(x - min(xs), y - min(ys)): v for (x, y), v in d.items()}
        return d, True, (paint(st['ground']) if 'ground' in st else None)
    sys.exit(f'styles: unknown kind {k!r}')


def lamps(d, ground, px=LAMP_PX, ss=4):
    """Round lamps, drawn 4x larger and scaled down so their edges are smooth. The ground is a board with round corners."""
    w, h = size(d); P = px * ss
    im = Image.new('RGBA', (w * P, h * P), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if ground: dr.rounded_rectangle((0, 0, w * P - 1, h * P - 1), radius=P, fill=ground + (255,))
    for (x, y), (c, s, g) in d.items():
        cx, cy, r = (x + .5) * P, (y + .5) * P, P * s / 2
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (255,))
        if g: dr.ellipse((cx - r * .7, cy - r * .7, cx - r * .05, cy - r * .05), fill=g + (255,))
    return im.resize((w * px, h * px), Image.LANCZOS)


def lamps_svg(d, ground, path):
    w, h = size(d); hexc = lambda c: '#%02x%02x%02x' % c; groups = {}
    for (x, y), (c, s, g) in sorted(d.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        groups.setdefault(hexc(c), []).append(f'<circle cx="{x + .5:g}" cy="{y + .5:g}" r="{s / 2:g}"/>')
        if g: groups.setdefault(hexc(g), []).append(f'<circle cx="{x + .5 - s * .1875:g}" cy="{y + .5 - s * .1875:g}" r="{s * .1625:g}"/>')
    bg = f'<rect width="{w}" height="{h}" rx="1" fill="{hexc(ground)}"/>' if ground else ''
    body = ''.join(f'<g fill="{c}">{"".join(cs)}</g>' for c, cs in groups.items())
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{bg}{body}</svg>\n')


def styles():
    out = KIT / 'brand' / 'styles'; out.mkdir(parents=True, exist_ok=True); rows = []
    for name, st in BRAND['styles'].items():
        if not isinstance(st, dict): continue
        d, rnd, ground = styled(st); f = out / f'dot-buddy-{name}'
        if rnd: lamps(d, ground).save(f'{f}.png'); lamps_svg(d, ground, Path(f'{f}.svg'))
        else:
            flat = {p: c for p, (c, _, _) in d.items()}
            picture(flat, LOGO_PX).save(f'{f}.png'); svg(flat, Path(f'{f}.svg'))
        rows.append((name, st, size(d)))
    return rows


def tables(logo_rows, goods_rows, style_rows):
    c = BRAND['colors']; p = BRAND['processes']
    colours = '\n'.join(f'| {n} | `{v["hex"]}`{" (dark: `" + v["dark"] + "`)" if "dark" in v else ""} | {v["use"]} |' for n, v in c.items())
    parts = '\n'.join(f'| {n} | {", ".join(f"`{h}`" for h in v["tones"].values())} | {v.get("parent", "—")} |' for n, v in BRAND['parts'].items())
    w = {name: s[0] for name, v, s in logo_rows if v == 'full'}
    procs = '\n'.join(
        f'| {n} | {", ".join(f"{k} → {v or "none"}" for k, v in q["parts"].items())} | {q["min_dot_mm"]} mm | '
        f'{w["stacked"] * q["min_dot_mm"]:.0f} mm | {q["use"]} |' for n, q in p.items())
    looks = '\n'.join(f'| `brand/styles/dot-buddy-{n}` | {"lamps" if st["kind"] == "board" else "dots"} | {st["use"]} |' for n, st, _ in style_rows)
    files = '\n'.join(f'| `goods/{g["name"]}.png` | {g["art"]} | {g["process"]} | {s[0]} × {s[1]} |' for g, s in goods_rows)
    return f"""### Colours

| Name | Hex | Use |
|---|---|---|
{colours}

### Pip's parts

| Part | Colours | Follows |
|---|---|---|
{parts}

### Processes

| Process | Inks by part | Smallest dot | Smallest stacked logo (wide) | Use |
|---|---|---|---|---|
{procs}

### Styles

| File | Drawn as | Use |
|---|---|---|
{looks}

### Goods files

| File | Art | Process | Dots |
|---|---|---|---|
{files}
"""


if __name__ == '__main__':
    lr, gr, sr = logos(), goods(), styles(); social(); sheet()
    doc = KIT / 'BRAND.md'
    if doc.exists():
        s = doc.read_text(encoding='utf-8'); a, b = '<!-- brand.py: start -->', '<!-- brand.py: end -->'
        if a in s and b in s:
            doc.write_text(s[:s.index(a) + len(a)] + '\n' + tables(lr, gr, sr) + s[s.index(b):], encoding='utf-8')
    print('logos', len(lr), 'styles', len(sr), 'goods', len(gr), 'in', KIT)
