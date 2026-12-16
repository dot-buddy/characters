#!/usr/bin/env python3
"""pipden's app icon: the whole icon is Pip's face, and his winking eyes are the terminal prompt `>_`.

    <python with Pillow and numpy> -I design/tools/pipden_icon.py  # writes design/apps/pipden/icon-1024.png

-I matters: without it the platform.py next to this file hides Python's own, and numpy can't load.

One idea, big dots: in the Dock the icon is about 50 points, where the old one (a window, a prompt and all of Pip)
turned to specks. The marks stay on a 40 px dot grid with square corners. The ground is brushed pip-blue aluminium
with the marks cut into it; that shading is for app icons only (UNIVERSE.md).
"""
import os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE, EDGE, BODY, RADIUS, DOT = 1024, 100, 824, 185, 40      # the macOS icon grid, and one dot
FACE = [                                                     # k eyes, p cheeks; one letter a dot, centred on the body
    '......................',
    '......................',
    '......................',
    '......................',
    '......................',
    '......................',
    '....kk................',
    '....kkk...............',
    '.....kkk..............',
    '......kkk.............',
    '......kkk.............',
    '.....kkk..............',
    '....kkk.....kkkkkk....',
    '....kk......kkkkkk....',
    '......................',
    '...ppp..........ppp...',
    '...ppp..........ppp...',
    '......................',
    '......................',
    '......................',
    '......................',
    '......................',
]
BLUE = ('#a9d8fb', '#7fc2f2', '#559fd6')                     # pip-blue lit from above: top, middle, bottom
EYES, CHEEKS = ('#16273f', '#243d60'), ('#e27f8c', '#f29aa5')

rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
blur = lambda m, r: m.filter(ImageFilter.GaussianBlur(r))
down = lambda m, n: ImageChops.offset(m, 0, n)
ty = np.clip((np.mgrid[0:SIZE, 0:SIZE][0] - EDGE) / BODY, 0, 1)
tx = ty.T


def body():
    k = 4
    m = Image.new('L', (SIZE * k, SIZE * k), 0)
    ImageDraw.Draw(m).rounded_rectangle([EDGE * k, EDGE * k, (EDGE + BODY) * k - 1, (EDGE + BODY) * k - 1], RADIUS * k, fill=255)
    return m.resize((SIZE, SIZE), Image.LANCZOS)


def marks(letter):
    m = Image.new('L', (SIZE, SIZE), 0)
    d, o = ImageDraw.Draw(m), (SIZE - len(FACE) * DOT) // 2
    for y, row in enumerate(FACE):
        for x, c in enumerate(row):
            if c == letter:
                d.rectangle([o + x * DOT, o + y * DOT, o + (x + 1) * DOT - 1, o + (y + 1) * DOT - 1], fill=255)
    return m


def over(a, colour, mask, strength):
    k = (np.asarray(mask, float) / 255 * strength)[..., None]
    return a * (1 - k) + np.asarray(colour, float) * k


def gradient(stops):
    return np.stack([np.interp(ty, [p for p, _ in stops], [rgb(c)[i] for _, c in stops]) for i in range(3)], -1)


def brushed(amount):
    """Grain along the rows, the same on every run."""
    n = np.random.default_rng(7).normal(0, 1, (SIZE, SIZE))
    n = np.apply_along_axis(lambda r: np.convolve(r, np.ones(181) / 181, 'same'), 1, n)
    return n / n.std() * amount


def engrave(a, mask, colours, depth, light, dark):
    a = over(a, (255, 255, 255), ImageChops.subtract(blur(down(mask, depth), depth * .35), mask), light)   # lit lower lip
    a = np.where((np.asarray(mask) > 0)[..., None], gradient([(.2, colours[0]), (.8, colours[1])]), a)
    return over(a, (5, 12, 28), ImageChops.multiply(mask, ImageChops.invert(blur(down(mask, depth), depth * .6))), dark)


def icon():
    shape = body()
    sheen = np.exp(-((tx * .55 + ty - .42) / .16) ** 2) * 34 + np.exp(-((tx * .55 + ty - 1.12) / .10) ** 2) * 20.4
    a = gradient(list(zip((0, .5, 1), BLUE))) + (sheen + brushed(3.2))[..., None]
    a = over(a, (255, 255, 255), blur(ImageChops.subtract(shape, down(shape, 14)), 3.5), .85)
    a = over(a, rgb('#235a8c'), blur(ImageChops.subtract(shape, down(shape, -14)), 3.5), .7)
    a = engrave(a, marks('p'), CHEEKS, 9, .5, .35)
    a = engrave(a, marks('k'), EYES, 12, .6, .6)
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')
    im.putalpha(shape)
    return im


if __name__ == '__main__':
    out = os.path.join(ROOT, 'apps', 'pipden', 'icon-1024.png')
    icon().save(out, optimize=True)
    print('ok', out)
