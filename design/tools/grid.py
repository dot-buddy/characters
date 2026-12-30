#!/usr/bin/env python3
"""Hand-drawn small pictures on the 15 grid, or the 7 grid for marks beside a name, written as SVG and grid JSON.

    python3 -I design/tools/grid.py      # writes design/svg/<id>.svg and design/grids/<id>.json

Icons under 26 dots are drawn by hand, not shrunk (UNIVERSE.md). Each picture is rows of letters, one letter a dot,
'.' for clear, and a palette that maps letters to colours. Grid JSON is for products that draw in code:
{"size", "palette", "frames": [[row, ...], ...], "fps"}. A still picture has one frame.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SIZES = (7, 15)

PICTURES = {
    # The two agents, for telling their tabs apart: 7 dots, one colour, so a product can paint them in the colour of the
    # name beside them. Claude is a speech bubble with eyes, Codex an open book. They are ours, not the companies' logos.
    'agent-claude': dict(
        palette={'k': '#1f3554'},
        frames=[[
            '.kkkkk.',
            'k.....k',
            'k.k.k.k',
            'k.....k',
            '.kkkkk.',
            '.kk....',
            '.k.....',
        ]],
        fps=0),
    'agent-codex': dict(
        palette={'k': '#1f3554'},
        frames=[[
            'kkk.kkk',
            'k..k..k',
            'k..k..k',
            'k..k..k',
            'k..k..k',
            'kkkkkkk',
            '...k...',
        ]],
        fps=0),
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


def main():
    os.makedirs(os.path.join(ROOT, 'grids'), exist_ok=True)
    for pid, p in PICTURES.items():
        for f in p['frames']:
            n = len(f)
            assert n in SIZES and all(len(r) == n for r in f), pid
            assert set(''.join(f)) <= set(p['palette']) | {'.'}, pid
        with open(os.path.join(ROOT, 'svg', f'{pid}.svg'), 'w') as fh:
            fh.write(svg(p['frames'][0], p['palette']))
        with open(os.path.join(ROOT, 'grids', f'{pid}.json'), 'w') as fh:
            json.dump(dict(size=len(p['frames'][0]), palette=p['palette'], frames=p['frames'], fps=p['fps']), fh, indent=1)
            fh.write('\n')
        print('ok', pid)


if __name__ == '__main__':
    main()
