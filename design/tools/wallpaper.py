#!/usr/bin/env python3
"""Draw design/wallpaper/: thirteen buddies as a faint print on a navy-to-plum dusk, one of them awake in colour.

    <python with Pillow and numpy> -I design/tools/wallpaper.py        # -I, or numpy finds platform.py beside this file

Each picture is the panel's own size and each dot a whole number of its pixels, so nothing is smoothed. The sprites are the
repo's own: the built-ins from platform/chars/, the official packs from packs/. screensaver/ opens on the same grid, so
change both together.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'design' / 'wallpaper'
CAST = ['pip', 'mandu', 'nuttle', 'acorn', 'sprout', 'cloud', 'ghost', 'candle', 'onigiri', 'pebble', 'teacup', 'snowman', 'tangerine']
# file: (width, height, pixels a dot, (row, column, who) of the one awake)
SIZES = {'buddies-4k': (3840, 2160, 5, (6, 10, 'pip')),
         'buddies-4k-portrait': (2160, 3840, 5, (11, 4, 'nuttle')),
         'buddies-macbook': (3024, 1964, 7, (3, 1, 'tangerine'))}
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
DUSK = [(0, rgb('#171b33')), (.45, rgb('#262546')), (.8, rgb('#3a2f55')), (1, rgb('#4a3860'))]
PRINT, SOFT = rgb('#c3b9ea'), rgb('#1c1c30')      # the faint print's colour; the whole picture sits 8% towards SOFT


def sprite(who):
    """The first standing frame, RGBA floats."""
    pack = ROOT / 'packs' / who
    if pack.exists():
        w, h = json.loads((pack / 'chara.json').read_text(encoding='utf-8')).get('frame', [26, 26])
    else:
        pack, (w, h) = ROOT / 'design' / 'platform' / 'chars' / who, (26, 26)
    return np.array(Image.open(pack / 'idle.png').convert('RGBA').crop((0, 0, w, h)), float)


def bayer(n):
    m = np.zeros((1, 1))
    while len(m) < n: m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + .5) / m.size


def draw(W, H, n, awake):
    t = np.linspace(0, 1, H); t = t * t * (3 - 2 * t) * .35 + t * .65
    at, cols = [p for p, _ in DUSK], np.array([c for _, c in DUSK])
    a = np.repeat(np.stack([np.interp(t, at, cols[:, i]) for i in range(3)], -1)[:, None, :], W, 1)
    sx, sy = 54 * n, 46 * n
    rows = (H - 10 * n) // sy; oy = (H - rows * sy) // 2 + 10 * n; ox = (W % sx) // 2
    for r in range(rows):
        for q in range(-1, W // sx + 2):
            lit = (r, q) == awake[:2]
            p = sprite(awake[2] if lit else CAST[(q * 5 + r * 7) % len(CAST)])
            h, w = p.shape[:2]; p = np.kron(p, np.ones((n, n, 1)))
            x = ox + q * sx + (sx // 2 // n * n if r % 2 else 0) + 27 * n - w * n // 2; y = oy + r * sy + (26 - h) * n
            x0, x1, y0, y1 = max(x, 0), min(x + w * n, W), max(y, 0), min(y + h * n, H)
            if x0 >= x1 or y0 >= y1: continue
            p = p[y0 - y:y1 - y, x0 - x:x1 - x]; ground = a[y0:y1, x0:x1]; c = p[..., :3]
            light = (c @ np.array([.3, .59, .11]) / 255)[..., None]
            a[y0:y1, x0:x1] = np.where(p[..., 3:] > 127, ground + (c - ground) * .68 if lit else ground + (PRINT - ground) * (.03 + .13 * light), ground)
    a = SOFT + (a - SOFT) * .92
    a = np.floor(a + np.tile(bayer(8), (H // 8 + 1, W // 8 + 1))[:H, :W, None])      # dither the 8-bit steps, or the dusk shows bands
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for name, spec in SIZES.items():
        draw(*spec).save(OUT / f'{name}.png', optimize=True)
        print(f'{name}.png {spec[0]}x{spec[1]} {(OUT / f"{name}.png").stat().st_size // 1024} KB')
