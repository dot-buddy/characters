#!/usr/bin/env python3
"""Pip, the mascot, drawn large: 64×64 dots in the app's palette (2-dot outline, 3-tone shading, the same face parts as the
26-dot sprite), with seven faces. Writes design/mascot/: pip[-<face>].png (64 px), .svg (one square per dot),
@8x.png (512 px) and pip-faces.png, all faces on the icon's yellow.

    <python with Pillow> design/tools/mascot.py
"""
import sys, os, json
from PIL import Image

N = 64
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
BRAND = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'brand.json'), encoding='utf-8'))
T = {tone: hx(c) for part in BRAND['parts'].values() for tone, c in part['tones'].items()}   # every colour, by tone name
O, B, L, S, D = T['line'], T['fill'], T['light'], T['shade'], T['deep']
WH, INK, CK, MO = T['gloss'], T['ink'], T['cheek'], T['mouth']


def ell(cx, cy, rx, ry, p=2.0, shave=0):
    m = {(x, y) for y in range(-N // 2, N) for x in range(N) if abs((x + .5 - cx) / rx) ** p + abs((y + .5 - cy) / ry) ** p <= 1}
    for _ in range(shave):   # shave lone dots that stick out of the curve (they read as notches in a 2-dot outline)
        m = {(x, y) for x, y in m if sum((x + dx, y + dy) in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 3}
    return m


class Cv:
    def __init__(s, top=0):   # top: extra rows above Pip's 64 for things on his head; Pip's own y stays the same
        s.top = top; s.im = Image.new('RGBA', (N, N + top), (0, 0, 0, 0)); s.px = s.im.load()
    def set(s, x, y, c):
        if 0 <= x < N and -s.top <= y < N: s.px[x, y + s.top] = c
    def sprite(s, rows, x0, y0, pal):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in pal: s.set(x0 + i, y0 + j, pal[ch])
    def shaded(s, m, fill, line, light=None, shade=None, deep=None, w=2):
        out = lambda x, y: (x, y) not in m
        for x, y in m:
            if any(out(x + dx, y + dy) for dx in range(-w + 1, w) for dy in range(-w + 1, w) if abs(dx) + abs(dy) <= w - 1 + (w > 1)):
                c = line
            elif deep and out(x + 2, y + 3): c = deep
            elif shade and (out(x + 4, y + 5) or out(x + 2, y + 7)): c = shade
            elif light and (out(x - 4, y - 4) or out(x - 6, y - 2)): c = light
            else: c = fill
            s.set(x, y, c)


EYES = {   # 5 wide, drawn at the eye's top-left; 'w' is the white glint
    'open':   ['.ooo.', 'owwoo', 'owwoo', 'ooooo', 'ooooo', 'ooooo', '.ooo.'],
    'happy':  ['.....', '.....', '.ooo.', 'o...o', 'o...o'],
    'wide':   ['.ooo.', 'owwoo', 'owwoo', 'ooooo', 'ooooo', 'ooooo', 'ooooo', '.ooo.'],
    'closed': ['.....', '.....', '.....', 'o...o', '.ooo.'],
    'dizzy':  ['.....', 'o...o', '.o.o.', '..o..', '.o.o.', 'o...o'],
    'dot':    ['.....', '.....', '..oo.', '.oooo', '.oooo', '..oo.'],
}
MOUTHS = {  # 8 wide, centered under the eyes
    'smile': ['o......o', '.o....o.', '..oooo..'],
    'open':  ['oooooooo', 'orrrrrro', '.orrrro.', '..oooo..'],
    'o':     ['...oo...', '..o..o..', '..o..o..', '...oo...'],
    'flat':  ['........', '..oooo..'],
    'wavy':  ['.o..o..o', 'o.oo.oo.'],
    'grin':  ['oooooooo', 'owwwwwwo', '.oooooo.'],
}


def pip(eyes=('open', 'open'), mouth='smile', blush=1, arms='down', extra=None, top=0):
    cv = Cv(top)
    for fx in (23, 41):                                             # feet
        cv.shaded(ell(fx, 57, 7.2, 4.2), D, O, w=2)
    body = ell(32, 33.5, 23.5, 22.5, shave=1)
    arm_pos = {'down': ((9.5, 42), (54.5, 42)), 'up': ((12, 20), (52, 20)), 'wave': ((9.5, 42), (52, 20))}[arms]
    for ax, ay in arm_pos:                                          # little round arms, behind the body edge
        cv.shaded(ell(ax, ay, 4.6, 4.2), B, O, S, w=2)
    cv.shaded(body, B, O, L, S, D, w=2)
    for x, y in ((17, 18), (18, 17), (19, 17), (17, 19), (16, 20), (18, 18)):   # glossy spot, top left
        cv.set(x, y, WH)
    ex, ey = 22, 28                                                 # left eye top-left; right eye at +15
    for i, kind in enumerate(eyes):
        cv.sprite(EYES[kind], ex + 15 * i, ey, {'o': INK, 'w': WH})
    if blush:
        for cx in (17, 45):
            cv.sprite(['.cccc.', 'cccccc', '.cccc.'] if blush > 1 else ['cccc', 'cccc'], cx - (1 if blush > 1 else 0), 37, {'c': CK})
    cv.sprite(MOUTHS[mouth], 28, 38, {'o': INK, 'r': MO, 'w': WH})
    if extra: extra(cv)
    return cv.im


def zzz(cv):
    cv.sprite(['oooo', '..o.', '.o..', 'oooo'], 50, 6, {'o': O}); cv.sprite(['ooo', '.o.', 'ooo'], 57, 1, {'o': O})


def sweat(cv):
    cv.sprite(['..o.', '.oo.', 'oLLo', 'oLLo', '.oo.'], 52, 14, {'o': O, 'L': L})


def tri(a, b, c):   # the dots inside a triangle
    def side(p, q, x, y): return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
    xs, ys = (a[0], b[0], c[0]), (a[1], b[1], c[1])
    m = set()
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            d = (side(a, b, x + .5, y + .5), side(b, c, x + .5, y + .5), side(c, a, x + .5, y + .5))
            if all(v >= 0 for v in d) or all(v <= 0 for v in d): m.add((x, y))
    return m


def party(cv):
    """A party hat tilted on his head and a popper going off, in the app's party colours (brand.json parts prop, mark, confetti)."""
    hat = tri((22, 14), (44, 14), (37, -9))
    cv.shaded(hat, T['hat'], T['hat-line'], T['hat-light'], w=2)
    for (x, y), c in zip(((30, 8), (37, 9), (34, 2), (39, 3), (36, -3)), ('yellow-dot', 'pink-dot', 'yellow-dot', 'pink-dot', 'yellow-dot')):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): cv.set(x + dx, y + dy, T[c])
    cv.shaded(ell(37.5, -11.5, 3.3, 3.3), T['pompom'], T['hat-line'], w=2)
    popper = tri((2, 20), (6, 5), (16, 13))
    cv.shaded(popper, T['popper'], T['popper-line'], w=2)
    for x, y in ((6, 13), (7, 12), (8, 11), (9, 10), (5, 17), (6, 16), (7, 15)):
        cv.set(x, y, T['popper-stripe'])
    for (x, y, w, h), c in zip(((13, -6, 1, 3), (18, -3, 3, 1), (9, -2, 3, 1), (17, -11, 1, 3), (22, -9, 3, 1)),
                               ('violet', 'lilac', 'green', 'lilac', 'violet')):
        for dy in range(h):
            for dx in range(w): cv.set(x + dx, y + dy, T[c])


POSES = [
    ('pip', dict()),
    ('happy', dict(eyes=('happy', 'happy'), mouth='open', blush=2)),
    ('surprised', dict(eyes=('wide', 'wide'), mouth='o')),
    ('wink', dict(eyes=('open', 'happy'), mouth='open', arms='wave')),
    ('sleepy', dict(eyes=('closed', 'closed'), mouth='flat', extra=zzz)),
    ('dizzy', dict(eyes=('dizzy', 'dizzy'), mouth='wavy', extra=sweat)),
    ('cheer', dict(eyes=('happy', 'happy'), mouth='open', blush=2, arms='up')),
    ('party', dict(eyes=('happy', 'happy'), mouth='open', blush=2, extra=party, top=16)),
]

def svg(im, path):
    """One <path> per color made of horizontal runs, one unit per dot (the same writer as kit.py)."""
    px = im.load(); runs = {}; w, h = im.size
    for y in range(h):
        x = 0
        while x < w:
            c = px[x, y]
            if c[3] < 128: x += 1; continue
            x0 = x
            while x < w and px[x, y][:3] == c[:3] and px[x, y][3] >= 128: x += 1
            runs.setdefault('#%02x%02x%02x' % c[:3], []).append((x0, y, x - x0))
    body = ''.join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{n}v1h-{n}z" for x, y, n in rs)}"/>' for c, rs in runs.items())
    open(path, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">{body}</svg>\n')


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mascot')
    os.makedirs(out, exist_ok=True)
    ims = []
    for name, kw in POSES:
        base = 'pip' if name == 'pip' else f'pip-{name}'
        im = pip(**kw); ims.append(im)
        im.save(os.path.join(out, base + '.png')); svg(im, os.path.join(out, base + '.svg'))
        im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(os.path.join(out, base + '@8x.png'))
    pad, cols, ch = 8, 4, max(im.height for im in ims)      # cells as tall as the tallest face; Pips stand on the same line
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * (N + pad) + pad, rows * (ch + pad) + pad), hx(BRAND['colors']['yellow']['hex']))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, (pad + (i % cols) * (N + pad), pad + (i // cols) * (ch + pad) + ch - im.height))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(os.path.join(out, 'pip-faces.png'))
    print('ok', len(ims), 'faces in', out)
