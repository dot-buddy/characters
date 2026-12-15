#!/usr/bin/env python3
"""Hand-drawn small pictures on the 15 grid (and app icons on 32), written as SVG and grid JSON, and PNG where asked.

    python3 -I design/tools/grid.py      # writes design/svg/<id>.svg and design/grids/<id>.json

Icons under 26 dots are drawn by hand, not shrunk (UNIVERSE.md). Each picture is rows of letters, one letter a dot,
'.' for clear, and a palette that maps letters to colours. Grid JSON is for products that draw in code:
{"size", "palette", "frames": [[row, ...], ...], "fps"}. A still picture has one frame.
"""
import json, os, struct, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PICTURES = {
    # Nuttle as bigcubby's icon: big tail up behind him, holding an acorn. Outline navy like Pip.
    'nuttle-icon': dict(
        palette=dict(k='#1f3554', l='#e8b583', b='#c98a4b', s='#8f5a2e', c='#ffe9a6', e='#2b2222', p='#f08f9a',
                     a='#5a3a1e', n='#8f5a2e'),
        frames=[[
            '..........kkk..',
            '.........klbbk.',
            '..k..k..kbbbbsk',
            '.kbkkbk.kbkkbsk',
            '.klbbbbk.kbbbsk',
            'kbbbbbbbkbbbbsk',
            'kbebbbebkbbbbsk',
            'kpbbbbbpkbbbbsk',
            'kbbbcbbbkbbbsk.',
            '.kbbccbbkbbbsk.',
            '..kccaacbbbsk..',
            '..kccnncbbsk...',
            '..kcccccbbk....',
            '..kbkkkbbk.....',
            '.kkk..kkkk.....',
        ]],
        fps=0),
    # Pip working, for a terminal's tab and sidebar: two frames, a squash and a step. Keep it at 4 fps or less.
    'pip-running': dict(
        palette={'b': '#8fd0ff', 'e': '#2b2222', 'k': '#1f3554', 'l': '#d4efff', 'm': '#c2475a', 'p': '#f08f9a', 's': '#5fa8e0'},
        frames=[
            [
                '.....kkkkk.....',
                '...kkbbbbbkk...',
                '..klbbbbbbbbk..',
                '.kbbbbbbbbbbbk.',
                'kbbbbbbbbbbbbbk',
                'kbbbebbbbbebbsk',
                'kbbbebbbbbebbsk',
                'kbppbbbbbbbppsk',
                'kbbbbbmmbbbbbsk',
                'kbbbbbbbbbbbbsk',
                '.kbbbbbbbbbbbk.',
                '..kbbbbbbbbbk..',
                '...kkssssskk...',
                '.....kkkkk.....',
                '..kkk....kkk...',
            ],
            [
                '...............',
                '.....kkkkk.....',
                '...kkbbbbbkk...',
                '..klbbbbbbbbk..',
                '.kbbbbbbbbbbbk.',
                'kbbbbbbbbbbbbbk',
                'kbbbebbbbbebbsk',
                'kbbbebbbbbebbsk',
                'kbppbbbbbbbppsk',
                'kbbbbbmmbbbbbsk',
                '.kbbbbbbbbbbbk.',
                '..kbbbbbbbbbk..',
                '...kkssssskk...',
                '.....kkkkk.....',
                '...kkk..kkk....',
            ]],
        fps=3),
    # Pip waiting for an answer: a yellow ! beside him, eyes open. The one meant to be seen first.
    'pip-ask': dict(
        palette={'b': '#8fd0ff', 'e': '#2b2222', 'k': '#1f3554', 'l': '#d4efff', 'p': '#f08f9a', 's': '#5fa8e0', 'y': '#ffd24d'},
        frames=[
            [
                '.....kkkkk..kkk',
                '...kkbbbbbkkkyk',
                '..klbbbbbbbbkyk',
                '.kbbbbbbbbbbkyk',
                'kbbbbbbbbbbbkkk',
                'kbbbebbbbebbkyk',
                'kbbbebbbbebbkkk',
                'kbppbbbbbbbppsk',
                'kbbbbbkkbbbbbsk',
                'kbbbbbbbbbbbbsk',
                '.kbbbbbbbbbbbk.',
                '..kbbbbbbbbbk..',
                '...kkssssskk...',
                '.....kkkkk.....',
                '..kkk....kkk...',
            ]],
        fps=0),
    # Pip resting: eyes shut, sitting two dots lower. Still.
    'pip-idle': dict(
        palette={'b': '#8fd0ff', 'e': '#2b2222', 'k': '#1f3554', 'l': '#d4efff', 'm': '#c2475a', 'p': '#f08f9a', 's': '#5fa8e0'},
        frames=[
            [
                '...............',
                '...............',
                '.....kkkkk.....',
                '...kkbbbbbkk...',
                '..klbbbbbbbbk..',
                '.kbbbbbbbbbbbk.',
                'kbbbbbbbbbbbbsk',
                'kbbeebbbbeebbsk',
                'kbppbbbbbbbppsk',
                'kbbbbbmmbbbbbsk',
                '.kbbbbbbbbbbbk.',
                '..kbbbbbbbbbk..',
                '...kkssssskk...',
                '.....kkkkk.....',
                '..kkk....kkk...',
            ]],
        fps=0),
    # pipden's app icon (32 grid, written as a 1024 PNG too): a night window with a mint prompt and the arcade's three
    # dots, and Pip with the 1-dot paper edge he wears on navy.
    'pipden-icon': dict(
        palette={'b': '#8fd0ff', 'e': '#2b2222', 'k': '#1f3554', 'l': '#d4efff', 'm': '#c2475a', 'n': '#131c29', 'p': '#f08f9a', 'r': '#ff5c8a', 's': '#5fa8e0', 't': '#4de1c1', 'v': '#1b2636', 'w': '#fbfaf7', 'y': '#ffd24d'},
        frames=[[
            '................................',
            '................................',
            '................................',
            '.....vvvvvvvvvvvvvvvvvvvvvv.....',
            '....vvrvyvtvvvvvvvvvvvvvvvvv....',
            '...vvvvvvvvvvvvvvvvvvvvvvvvvv...',
            '...nnnnnnnnnnnnnnnnnnnnnnnnnn...',
            '...nnnnnnnnnnnnnnnnnnnnnnnnnn...',
            '...nnntnnnnnnnnnnnnnnnnnnnnnn...',
            '...nnnntnnnnnnnnnnnnnnnnnnnnn...',
            '...nnnnntnnnnnnnnnnnnnnnnnnnn...',
            '...nnnntnnnnnnnnnnnnnnnnnnnnn...',
            '...nnntnnntttnnnwwwwwwwnnnnnn...',
            '...nnnnnnnnnnnwwwkkkkkwwwnnnn...',
            '...nnnnnnnnnnwwkkbbbbbkkwwnnn...',
            '...nnnnnnnnnwwklbbbbbbbbkwwnn...',
            '...nnnnnnnnwwkbbbbbbbbbbbkwwn...',
            '...nnnnnnnnwkbbbbbbbbbbbbbkwn...',
            '...nnnnnnnnwkbbbebbbbebbbskwn...',
            '...nnnnnnnnwkbbebebbebebbskwn...',
            '...nnnnnnnnwkbppbbbbbbbppskwn...',
            '...nnnnnnnnwkbbbbbmmbbbbbskwn...',
            '...nnnnnnnnwkbbbbbbbbbbbbskwn...',
            '...nnnnnnnnwwkbbbbbbbbbbbkwwn...',
            '...nnnnnnnnnwwkbbbbbbbbbkwwnn...',
            '...nnnnnnnnnnwwkkssssskkwwnnn...',
            '...nnnnnnnnnnwwwwkkkkkwwwnnnn...',
            '....nnnnnnnnnwkkkwwwwkkkwnnn....',
            '.....nnnnnnnnwwwwwnnwwwwwnn.....',
            '................................',
            '................................',
            '................................',
        ]],
        fps=0, png='apps/pipden/icon-1024.png'),
}


def svg(rows, palette):
    size = len(rows)
    paths = []
    for letter, colour in palette.items():
        d = ''
        for y, row in enumerate(rows):
            x = 0
            while x < size:
                if row[x] == letter:
                    w = 1
                    while x + w < size and row[x + w] == letter:
                        w += 1
                    d += f'M{x} {y}h{w}v1h-{w}z'
                    x += w
                else:
                    x += 1
        if d:
            paths.append(f'<path fill="{colour}" d="{d}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges">'
            + ''.join(paths) + '</svg>\n')


def png(rows, palette, scale, path):
    """An RGBA PNG, each dot a scale x scale square, with no smoothing. Standard library only."""
    rgb = {k: bytes(int(v[i:i + 2], 16) for i in (1, 3, 5)) + b'\xff' for k, v in palette.items()}
    clear = b'\0\0\0\0'
    raw = b''.join(b'\0' + b''.join(rgb.get(c, clear) * scale for c in row) for row in rows for _ in range(scale))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    size = len(rows[0]) * scale
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, len(rows) * scale, 8, 6, 0, 0, 0))
                 + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def main():
    os.makedirs(os.path.join(ROOT, 'grids'), exist_ok=True)
    for pid, p in PICTURES.items():
        for f in p['frames']:
            n = len(f)
            assert n in (15, 32) and all(len(r) == n for r in f), pid
            assert set(''.join(f)) <= set(p['palette']) | {'.'}, pid
        with open(os.path.join(ROOT, 'svg', f'{pid}.svg'), 'w') as fh:
            fh.write(svg(p['frames'][0], p['palette']))
        with open(os.path.join(ROOT, 'grids', f'{pid}.json'), 'w') as fh:
            json.dump(dict(size=len(p['frames'][0]), palette=p['palette'], frames=p['frames'], fps=p['fps']), fh, indent=1)
            fh.write('\n')
        if p.get('png'):
            png(p['frames'][0], p['palette'], 1024 // len(p['frames'][0]), os.path.join(ROOT, p['png']))
        print('ok', pid)


if __name__ == '__main__':
    main()
