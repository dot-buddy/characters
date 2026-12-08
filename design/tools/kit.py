#!/usr/bin/env python3
"""Build the design kit (design/) from the app's own sprites: SVG masters, die-cut sticker PNGs, emoji (128px PNG/GIF),
the speech-bubble emoji (dot-<name>, from the app's --emoji-sheet), hat renders and kit.json (names, poses and emoji per
character, and the bubble emoji) for the gallery page.

    DOTBUDDY_SRC=<a dot-buddy checkout with a built bin/DotBuddy> <python with Pillow> design/tools/kit.py [icon]

Characters: the app's six built-ins (drawn by charas/chars.py in the app) and the official packs here
(packs/index.json "official"). Packs by other artists are not part of the kit. The hats come from the app's
--fx-sheet render, so they sit exactly where the app puts them. Run it again after a character changes.
"""
import json, os, shutil, subprocess, sys, tempfile
from collections import Counter
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'design')
APP_SRC = os.environ.get('DOTBUDDY_SRC') or sys.exit('set DOTBUDDY_SRC to a dot-buddy checkout (with bin/DotBuddy built)')
BUILTIN = ['pip', 'mandu', 'acorn', 'cloud', 'pebble', 'sprout', 'candle']
EMOJI = ['wave', 'cheer', 'party', 'shy', 'dizzy', 'sleep']
SVGS = ['happy', 'cheer', 'sleep', 'wave']
WHITE = (255, 255, 255)
F = 26                                                    # every character draws in 26×26 cells


def pixels(im): return list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
def hexof(c): return '#%02x%02x%02x' % tuple(c[:3])


def frames(d, motion):
    p = os.path.join(d, motion + '.png')
    if not os.path.exists(p): return []
    im = Image.open(p).convert('RGBA')
    return [im.crop((i * F, 0, i * F + F, F)) for i in range(im.width // F)]


def svg(im, path):
    """One <path> per color made of horizontal runs, one unit per dot, so it stays sharp at any print size."""
    w, h = im.size; px = im.load(); runs = {}
    for y in range(h):
        x = 0
        while x < w:
            c = px[x, y]
            if c[3] < 128: x += 1; continue
            x0 = x
            while x < w and px[x, y][:3] == c[:3] and px[x, y][3] >= 128: x += 1
            runs.setdefault(hexof(c), []).append((x0, y, x - x0))
    body = ''.join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{n}v1h-{n}z" for x, y, n in rs)}"/>' for c, rs in runs.items())
    open(path, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">{body}</svg>\n')


def icon_pip(td):
    """Pip as the app icon shows him, written to svg/pip-icon.svg for the logo (brand.json lockups): the app's own
    --make-icon picture read back at one pixel a dot. The 1024 px icon puts the 32x40 canvas at cell = S*0.74/22,
    x = S/2 - 16 cells, bottom = S*0.2 - 1 cell (Sources/Main.swift, --make-icon). Every dot's cell must be one colour,
    so if the icon's layout changes this stops instead of writing a wrong Pip."""
    d = os.path.join(td, 'icon')
    subprocess.run([os.path.join(APP_SRC, 'bin', 'DotBuddy'), '--make-icon', d], check=True, stdout=subprocess.DEVNULL)
    im = Image.open(os.path.join(d, 'icon_512x512@2x.png')).convert('RGBA'); S = im.width; c = S * 0.74 / 22
    x0, y0 = S / 2 - 16 * c, S - (S * 0.2 - c) - 40 * c
    ground = im.getpixel((S // 2, int(S * 0.12)))                     # the rounded square, just inside its top edge
    out = Image.new('RGBA', (32, 40), (0, 0, 0, 0))
    for j in range(40):
        for i in range(32):
            pts = {(int(x0 + (i + f) * c), int(y0 + (j + g) * c)) for f in (.2, .5, .8) for g in (.2, .5, .8)}
            pts = {p for p in pts if 0 <= p[0] < S and 0 <= p[1] < S}
            if not pts: continue
            cols = {ground if px[3] < 255 else px for px in map(im.getpixel, pts)}     # outside the square counts as ground
            if len(cols) > 1: sys.exit(f'icon_pip: dot {i},{j} is not one colour; --make-icon changed its layout')
            col = cols.pop()
            if col != ground: out.putpixel((i, j), col)
    svg(out.crop(out.getbbox()), f'{OUT}/svg/pip-icon.svg')


def solid_box(im): return im.getchannel('A').point(lambda a: 255 if a >= 128 else 0).getbbox()


def sticker(im, scale=12, border=2):
    """Die-cut look: a white margin grown `border` dots around the drawing with a thin grey edge."""
    im = im.crop(solid_box(im)); pad = border + 2
    w, h = im.width + pad * 2, im.height + pad * 2
    base = Image.new('RGBA', (w, h)); base.paste(im, (pad, pad))
    on = {(x, y) for y in range(h) for x in range(w) if base.getpixel((x, y))[3] >= 128}
    def grow(r): return {(x + dx, y + dy) for x, y in on for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dx * dx + dy * dy <= r * r + 1}
    out = Image.new('RGBA', (w, h))
    for x, y in grow(border + 1):
        if 0 <= x < w and 0 <= y < h: out.putpixel((x, y), (214, 205, 196, 255))
    for x, y in grow(border):
        if 0 <= x < w and 0 <= y < h: out.putpixel((x, y), WHITE + (255,))
    out.alpha_composite(base)
    return out.resize((w * scale, h * scale), Image.NEAREST)


def emoji(fr, size=128):
    s = (size - 8) // F; c = Image.new('RGBA', (size, size)); f = fr.resize((F * s, F * s), Image.NEAREST)
    c.alpha_composite(f, ((size - f.width) // 2, size - f.height - 2)); return c


def bubble(fr, size=128):
    """A 14-dot bubble emoji, 7 px per dot, centred, with a 1-dot white edge like the stickers: unseen on a light chat,
    and on a dark one it keeps the ink outlines (hourglass, magnifier) from sinking into the background."""
    s = 7; w, h = fr.width + 2, fr.height + 2
    pad = Image.new('RGBA', (w, h)); pad.paste(fr, (1, 1))
    on = {(x, y) for y in range(h) for x in range(w) if pad.getpixel((x, y))[3] >= 128}
    edge = Image.new('RGBA', (w, h))
    for x, y in on:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if 0 <= x + dx < w and 0 <= y + dy < h: edge.putpixel((x + dx, y + dy), WHITE + (255,))
    edge.alpha_composite(pad)
    c = Image.new('RGBA', (size, size)); f = edge.resize((w * s, h * s), Image.NEAREST)
    c.alpha_composite(f, ((size - f.width) // 2, (size - f.height) // 2)); return c


def gif(frs, fps, path, scale=emoji):
    ims = [scale(f) for f in frs]; colors = Counter()
    for im in ims: colors.update(c[:3] for c in pixels(im) if c[3] >= 128)
    cl = [c for c, _ in colors.most_common(255)]; idx = {c: i + 1 for i, c in enumerate(cl)}
    pal = [0, 0, 0] + [v for c in cl for v in c]; pal += [0] * (768 - len(pal))
    out = []
    for im in ims:                                        # index 0 is transparent, the drawing has exact colors
        q = Image.new('P', im.size, 0); q.putpalette(pal); q.putdata([idx[c[:3]] if c[3] >= 128 else 0 for c in pixels(im)]); out.append(q)
    out[0].save(path, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, transparency=0, disposal=2)


def main():
    index = json.load(open(os.path.join(ROOT, 'packs', 'index.json')))['packs']
    official = sorted(p['id'] for p in index if p.get('official'))
    for d in ('svg', 'sticker', 'emoji', 'hat'):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True); os.makedirs(os.path.join(OUT, d))
    with tempfile.TemporaryDirectory() as td:
        packs = os.path.join(td, 'packs')
        subprocess.run([sys.executable, '-I', os.path.join(APP_SRC, 'charas', 'chars.py'), packs], check=True, stdout=subprocess.DEVNULL)
        for pk in official: shutil.copytree(os.path.join(ROOT, 'packs', pk), os.path.join(packs, pk))
        sheet = os.path.join(td, 'fx.png')
        rows = subprocess.run([os.path.join(APP_SRC, 'bin', 'DotBuddy'), '--fx-sheet', sheet], env={**os.environ, 'DOTBUDDY_CHARAS': packs},
                              check=True, capture_output=True, text=True).stdout.split()
        rows = [r.replace('pack:', '') for r in rows]
        chars = []
        for pk in BUILTIN + official:
            d = os.path.join(packs, pk); cj = json.load(open(os.path.join(d, 'chara.json'))); idle = frames(d, 'idle')[0]
            svg(idle, f'{OUT}/svg/{pk}.svg')
            poses = [m for m in SVGS if frames(d, m)]
            for m in poses: svg(frames(d, m)[0], f'{OUT}/svg/{pk}-{m}.svg')
            sticker((frames(d, 'happy') or [idle])[0]).save(f'{OUT}/sticker/{pk}.png')
            emoji(idle).save(f'{OUT}/emoji/{pk}.png'); moves = []
            for m in EMOJI:
                fr = frames(d, m)
                if fr: gif(fr, cj.get('fps', {}).get(m, cj.get('fps', {}).get('default', 3)), f'{OUT}/emoji/{pk}-{m}.gif'); moves.append(m)
            chars.append({'id': pk, 'names': cj['names'], 'official_pack': pk in official, 'poses': poses, 'emoji': moves})
        # hats: --fx-sheet cells are 32×40 dots at 6x on a flat color; column 5 = Santa hat, 8 = party hat
        fx = Image.open(sheet).convert('RGBA'); S, CW, CH = 6, 32, 40; ground = fx.getpixel((1, 1))[:3]
        for c in chars:
            r = rows.index(c['id']); got = {}
            for col, name in ((5, 'santa'), (8, 'party')):
                cell = fx.crop((col * CW * S, r * CH * S, (col + 1) * CW * S, (r + 1) * CH * S)).resize((CW, CH), Image.NEAREST)
                cell.putdata([(0, 0, 0, 0) if p[:3] == ground else p for p in pixels(cell)])
                b = solid_box(cell); got[name] = cell.crop((b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1))
            c['hats'] = pixels(got['santa']) != pixels(got['party'])   # the same picture twice = this character wears no hat
            if c['hats']:
                for name, im in got.items(): im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(f'{OUT}/hat/{c["id"]}-{name}.png')
        # bubble emoji: the pixel icons the app puts in its speech bubbles; "buddy" is the Dot Buddy face in each built-in's colours
        bub = os.path.join(td, 'bubble'); bubbles = []
        subprocess.run([os.path.join(APP_SRC, 'bin', 'DotBuddy'), '--emoji-sheet', bub], check=True, stdout=subprocess.DEVNULL)
        meta = json.load(open(os.path.join(bub, 'emoji.json')))
        for n in sorted(meta, key=lambda n: (n.startswith('buddy-'), n != 'smile', n)):
            sh = Image.open(os.path.join(bub, n + '.png')).convert('RGBA'); k = int(meta[n]['frames']); w = sh.width // k
            frs = [sh.crop((i * w, 0, i * w + w, sh.height)) for i in range(k)]
            out = 'dot-' + ('face' if n == 'smile' else 'face-' + n[6:] if n.startswith('buddy-') else n)
            bubble(frs[0]).save(f'{OUT}/emoji/{out}.png'); gif(frs, meta[n]['fps'], f'{OUT}/emoji/{out}.gif', bubble); bubbles.append(out)
        icon_pip(td)
    json.dump({'characters': chars, 'bubble': bubbles}, open(f'{OUT}/kit.json', 'w'), ensure_ascii=False, indent=1)
    print(f'design kit: {len(chars)} characters → {OUT}')


if __name__ == '__main__':
    if sys.argv[1:] == ['icon']:                          # only svg/pip-icon.svg
        with tempfile.TemporaryDirectory() as td: icon_pip(td)
    else: main()
