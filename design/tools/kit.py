#!/usr/bin/env python3
"""Build the design kit (design/) from the app's own sprites: SVG masters, die-cut sticker PNGs, emoji (128px PNG/GIF),
hat renders and kit.json (names, poses and emoji per character) for the gallery page.

    DOTBUDDY_SRC=<a dot-buddy checkout with a built bin/DotBuddy> <python with Pillow> design/tools/kit.py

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


def gif(frs, fps, path):
    ims = [emoji(f) for f in frs]; colors = Counter()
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
    json.dump({'characters': chars}, open(f'{OUT}/kit.json', 'w'), ensure_ascii=False, indent=1)
    print(f'design kit: {len(chars)} characters → {OUT}')


if __name__ == '__main__':
    main()
