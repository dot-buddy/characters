#!/usr/bin/env python3
"""Nuttle, bigcubby's squirrel, drawn with the app's character generator (charas/chars.py) so every motion follows
the same rules as Pip and the built-ins: 26x26 frames, the same face, arms, feet and timing.

    DOTBUDDY_SRC=<a dot-buddy checkout> python3 -I design/tools/nuttle.py      # writes packs/nuttle/ (PNGs + chara.json)

The colours are bigcubby's wood: body #c98a4b, kept away from the brand accent #df5b1a. The outline is navy like
bigcubby's other icons. Run it again after changing the shape or colours, then `scripts/packs.py check`.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP_SRC = os.environ.get('DOTBUDDY_SRC') or sys.exit('set DOTBUDDY_SRC to a dot-buddy checkout')
sys.path.insert(0, os.path.join(APP_SRC, 'charas'))
from chars import Chara, Cv, W, H, hexc, ellipse, tex


class Nuttle(Chara):
    name = '너틀'; name_en = 'Nuttle'
    C = dict(o=hexc('#1f3554'), b=hexc('#c98a4b'), l=hexc('#e8b583'), s=hexc('#8f5a2e'), belly=hexc('#ffe9a6'))

    def __init__(s): s.line = s.C['o']; s.foot = hexc('#8f5a2e'); s.armc = s.C['b']

    def body(s, cv, y0, sq, ph, P):
        C = s.C; cy = 16.5 + y0 + sq / 2
        m = ellipse(11.5, cy, 7.4 + sq / 2, 7.2 - sq / 2, 2.0)
        top = min(y for _, y in m)
        for ex in (6.5, 16.5):                                                     # pointed ears, drawn under the head
            cv.blob(ellipse(ex, top + 0.5, 1.7, 2.8, 1.6), C['b'], C['o'], C['l'], C['s'])
            cv.set(int(ex), top, C['s'])
        cv.blob(m, C['b'], C['o'], C['l'], C['s'])
        tex(cv, ellipse(11.5, cy + 4, 3.6, 3.0), (C['b'], C['s'], C['l']), C['belly'], lambda x, y: True)
        return (4, 19, top, max(y for _, y in m)), (9, top + 5 + sq // 2)

    def back(s, cv, box, ph, P):                                                   # a bushy tail curling up behind, swaying
        C = s.C; sw = 0 if P.get('sleep') else ph; bot = box[3]
        tail = ellipse(19.5 + sw, bot - 8, 4.3, 8.6, 2.1) | ellipse(21.5 + sw, bot - 16.5, 2.5, 2.3)
        cv.blob(tail, C['b'], C['o'], C['l'], C['s'])


if __name__ == '__main__':
    out = os.path.join(ROOT, 'packs', 'nuttle')
    c = Nuttle(); _, (ex, ey) = c.body(Cv(W, H), 0, 0, 0, {})
    c.save(out, [[ex, ey, 2, 3], [ex + 4, ey, 2, 3]])
    p = os.path.join(out, 'chara.json'); meta = json.load(open(p))
    meta = {'name': 'Nuttle', 'names': {'en': 'Nuttle', 'ko': '너틀'}, **{k: meta[k] for k in ('frame', 'height', 'fps', 'eyes')},
            'author': 'doldoldol21', 'license': 'CC-BY-4.0',
            'description': "bigcubby's squirrel. Curls up his big tail and fetches what your builds need.",
            'descriptions': {'ko': 'bigcubby 의 다람쥐. 큰 꼬리를 말아 올리고 빌드에 필요한 걸 물어 와요'}}
    json.dump(meta, open(p, 'w'), ensure_ascii=False, indent=1); open(p, 'a').write('\n')
    print('packs/nuttle:', len(os.listdir(out)), 'files')
