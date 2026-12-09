#!/usr/bin/env python3
"""Build design/platform/: the Dot Buddy look as a theme for other tools (documents and slides that feel like a pixel game UI).
One manifest.json says what is where: colours (light and dark), fonts, character motion strips with their fps, stickers and emoji.

    DOTBUDDY_SRC=<a dot-buddy checkout> <python with Pillow> design/tools/platform.py

Run design/tools/kit.py first (stickers and emoji come from the kit). Characters are the same as the kit's: the app's seven
built-ins (drawn by charas/chars.py in the app) and the official packs here.
"""
import json, os, shutil, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DESIGN = os.path.join(ROOT, 'design')
OUT = os.path.join(DESIGN, 'platform')
APP_SRC = os.environ.get('DOTBUDDY_SRC') or sys.exit('set DOTBUDDY_SRC to a dot-buddy checkout')
BUILTIN = ['pip', 'mandu', 'acorn', 'cloud', 'pebble', 'sprout', 'candle']
MOTIONS = ['idle', 'walk', 'blink', 'wave', 'happy', 'cheer', 'sit', 'sleep', 'talk']

# Colours. Light is the speech bubble's paper and ink (the notice bubble is #fffaf0 on a #5a4334 edge, the ink #2b2222 is the pet's
# outline); dark is the same room at night. Accent is the site's orange, accent-2 Pip's blue, ok/warn/danger the notice greens, the
# question gold and the anger red. Every text colour is at least 4.5:1 on bg, surface, surface-sunk and its own -soft (checked below)
COLORS = {
    'light': {'bg': '#f7f0e1', 'surface': '#fffaf0', 'surface-sunk': '#efe5d0', 'ink': '#2b2222', 'ink-muted': '#6a574a',
              'line': '#d6c8ae', 'line-strong': '#8a7a68', 'accent': '#a64819', 'accent-soft': '#fbe2d2', 'accent-2': '#2c689e',
              'on-accent': '#fffaf0', 'ok': '#38713e', 'ok-soft': '#e3f2dc', 'warn': '#835f0f', 'warn-soft': '#fbf0d2',
              'danger': '#b8323f', 'danger-soft': '#fbe1e3'},
    'dark': {'bg': '#1c1815', 'surface': '#26201b', 'surface-sunk': '#151210', 'ink': '#f4ecdc', 'ink-muted': '#b9aa95',
             'line': '#3d342c', 'line-strong': '#7a6a5a', 'accent': '#f59a5f', 'accent-soft': '#3d2618', 'accent-2': '#8fd0ff',
             'on-accent': '#1c1815', 'ok': '#8fd17a', 'ok-soft': '#1f2e1b', 'warn': '#f2c94c', 'warn-soft': '#33290f',
             'danger': '#ff8a94', 'danger-soft': '#3a1a1e'},
}
FONTS = {
    'display': {'family': 'Dot Buddy Pixel', 'file': 'design/font/DotBuddyPixel.ttf', 'license': 'design/LICENSE.md (CC BY-NC 4.0)',
                'sizes_px': [16, 32, 48, 64], 'use': 'titles, labels, buttons, numbers, scores',
                'note': 'drawn on a 16-dot em: sharp only at 16 px and its multiples. Capitals and lowercase; for titles, labels and short lines rather than body text'},
    'body': {'family': 'Galmuri11', 'source': 'npm package "galmuri" (dist/Galmuri11.ttf, dist/galmuri.css), the same files the app bundles',
             'license': 'SIL OFL 1.1', 'sizes_px': [12, 24], 'use': 'body text, captions, table cells',
             'note': 'a pixel font with lowercase and all of Hangul, so pages stay pixel all the way through; sharp at 12 px and 24 px (the app uses its siblings Galmuri9 at 10 px and Galmuri7 at 8 px the same way)'},
    'mono': {'family': 'GalmuriMono11', 'source': 'npm package "galmuri" (dist/GalmuriMono11.ttf)', 'license': 'SIL OFL 1.1', 'sizes_px': [12, 24], 'use': 'code'},
    'rendering': 'turn smoothing off for pixel fonts: -webkit-font-smoothing: none; font-smooth: never; images use image-rendering: pixelated',
}
TEXT = ['ink', 'ink-muted', 'accent', 'accent-2', 'ok', 'warn', 'danger']


def lum(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True); return (x + 0.05) / (y + 0.05)


def check_colors():
    worst = []
    for mode, c in COLORS.items():
        for t in TEXT:
            for b in ['bg', 'surface', 'surface-sunk'] + ([t + '-soft'] if t + '-soft' in c else []):
                worst.append((contrast(c[t], c[b]), mode, t, b))
        worst.append((contrast(c['on-accent'], c['accent']), mode, 'on-accent', 'accent'))
    low = [w for w in worst if w[0] < 4.5]
    if low: sys.exit('contrast below 4.5: ' + ', '.join(f'{m} {t} on {b} {r:.2f}' for r, m, t, b in low))
    return min(worst)


# Pixel UI pieces as CSS (design/platform/pixel.css): every colour is a theme token, so one file serves light and dark.
# Borders are the box drawn four more times, shifted one border-width up, down, left and right (box-shadow): that leaves the
# corners notched by one step, like the app's speech bubbles. Small glyphs (check, arrow) are dot masks painted with a colour.
GLYPHS = {   # rows of dots, "x" = painted. The check is the app's own (Sources/Bubble.swift, the "done" badge)
    'check': [".....x", "....x.", "x..x..", ".xx...", ".x...."],
    'arrow': ["....x..", "....xx.", "xxxxxxx", "....xx.", "....x.."],
    'arrow-down': ["..x..", "..x..", "..x..", "xxxxx", ".xxx.", "..x.."],
    'play': ["x...", "xx..", "xxx.", "xx..", "x..."],
    'tri-down': ["xxxxx", ".xxx.", "..x.."],
    'heart': [".xx.xx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xxx..", "...x..."],
    'star': ["...x...", "..xxx..", "xxxxxxx", ".xxxxx.", ".xx.xx.", "x.....x"],
}


def mask(rows):
    h, w = len(rows), len(rows[0])
    d = ''.join(f'M{x} {y}h1v1h-1z' for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'x')
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' shape-rendering='crispEdges'><path d='{d}'/></svg>"
    return 'url("data:image/svg+xml,' + svg.replace('<', '%3C').replace('>', '%3E').replace('"', "'") + '")', w, h


def pixel_css():
    g = []
    for n, rows in GLYPHS.items():
        u, w, h = mask(rows)
        g.append(f'.px-g-{n} {{ --px-w: {w}; --px-h: {h}; -webkit-mask: {u} center / contain no-repeat; mask: {u} center / contain no-repeat; }}')
    return CSS_HEAD + '\n'.join(g) + '\n'


CSS_HEAD = """/* Dot Buddy pixel UI pieces. Uses the theme tokens (--bg, --surface, --ink, --line-strong, --accent…) for light and dark alike.
   --dot is one UI dot: 2px. Borders are 1 or 2 dots wide and their corners are notched one step (the box drawn again,
   shifted up, down, left and right). Nothing is rounded: border-radius 0 everywhere, bars have square tops. */
:root { --dot: 2px; }
.px-box, .px-pill, .px-btn, .px-bar, .px-check, .px-dialog, .px-bubble, .px-score, .px-slot { border-radius: 0; }

/* Panel, card, callout, slide frame: 2-dot border, notched corners. margin leaves room for the border, which sits outside the box */
.px-box { --b: calc(var(--dot) * 2); --c: var(--line-strong); background: var(--surface); margin: var(--b);
  box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c); }
.px-box.is-thin { --b: var(--dot); }                         /* diagram boxes, table frames, the slide pager */
.px-box.is-sunk { background: var(--surface-sunk); }
.px-box.is-accent { --c: var(--accent); }                    /* the recommended card */
.px-box.is-ok { --c: var(--ok); } .px-box.is-warn { --c: var(--warn); } .px-box.is-danger { --c: var(--danger); }
.px-box.is-callout.is-ok { background: var(--ok-soft); } .px-box.is-callout.is-warn { background: var(--warn-soft); } .px-box.is-callout.is-danger { background: var(--danger-soft); }
.px-box.is-raised { box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c),
  0 calc(var(--b) * 2) 0 0 var(--line); }                    /* a 1-step shadow under the box, flat (no blur) */

/* Dashed group border (diagram groups): 1-dot lines, 2-dot dashes with 2-dot gaps, square corners */
.px-dashed { --c: var(--line-strong); background:
  repeating-linear-gradient(90deg, var(--c) 0 calc(var(--dot) * 2), transparent 0 calc(var(--dot) * 4)) top / 100% var(--dot) no-repeat,
  repeating-linear-gradient(90deg, var(--c) 0 calc(var(--dot) * 2), transparent 0 calc(var(--dot) * 4)) bottom / 100% var(--dot) no-repeat,
  repeating-linear-gradient(180deg, var(--c) 0 calc(var(--dot) * 2), transparent 0 calc(var(--dot) * 4)) left / var(--dot) 100% no-repeat,
  repeating-linear-gradient(180deg, var(--c) 0 calc(var(--dot) * 2), transparent 0 calc(var(--dot) * 4)) right / var(--dot) 100% no-repeat; }

/* Pill-shaped labels become notched tags: the eyebrow line, the "recommended" badge, status tags */
.px-pill { --b: var(--dot); --c: var(--line-strong); display: inline-block; padding: 0 calc(var(--dot) * 3); margin: var(--b);
  background: var(--surface); color: var(--ink);
  box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c); }
.px-pill.is-solid { --c: var(--accent); background: var(--accent); color: var(--on-accent); }
.px-pill.is-ok { --c: var(--ok-soft); background: var(--ok-soft); color: var(--ok); }
.px-pill.is-warn { --c: var(--warn-soft); background: var(--warn-soft); color: var(--warn); }
.px-pill.is-danger { --c: var(--danger-soft); background: var(--danger-soft); color: var(--danger); }

/* Button: solid, notched, with a 1-step ink shade under it that goes away when pressed */
.px-btn { --b: var(--dot); --c: var(--accent); --shade: var(--ink); border: 0; cursor: pointer; margin: var(--b) var(--b) calc(var(--b) * 3);
  padding: calc(var(--dot) * 3) calc(var(--dot) * 6); background: var(--c); color: var(--on-accent);
  box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c), 0 var(--b) 0 0 var(--c), 0 calc(var(--b) * 3) 0 0 var(--shade); }
.px-btn:active { transform: translateY(calc(var(--b) * 2)); box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c), 0 var(--b) 0 0 var(--c); }
.px-btn.is-quiet { --c: var(--surface-sunk); --shade: var(--line-strong); color: var(--ink); }
.px-btn:focus-visible { outline: var(--dot) solid var(--accent-2); outline-offset: calc(var(--dot) * 3); }

/* Progress (HP bar): a sunk track with a 1-dot border; the fill is segments, 4 dots on, 2 off */
.px-bar { --b: var(--dot); --c: var(--line-strong); --v: 50%; --fill: var(--ok); height: calc(var(--dot) * 6); margin: var(--b);
  background: var(--surface-sunk); padding: var(--dot);
  box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c); }
.px-bar > i { display: block; height: 100%; width: var(--v);
  background: repeating-linear-gradient(90deg, var(--fill) 0 calc(var(--dot) * 4), transparent 0 calc(var(--dot) * 6)); }
.px-bar.is-solid > i { background: var(--fill); }
.px-bar.is-warn { --fill: var(--warn); } .px-bar.is-danger { --fill: var(--danger); } .px-bar.is-accent { --fill: var(--accent); }

/* Checkbox: a notched 8-dot box; checked = accent with the app's dot check */
.px-check { appearance: none; -webkit-appearance: none; --b: var(--dot); --c: var(--line-strong); width: calc(var(--dot) * 8); height: calc(var(--dot) * 8);
  margin: var(--b); background: var(--surface); position: relative; vertical-align: middle;
  box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c); }
.px-check:checked { --c: var(--accent); background: var(--accent); }
.px-check:checked::after { content: ""; position: absolute; inset: var(--dot); background: var(--on-accent);
  -webkit-mask: var(--px-check-mask) center / contain no-repeat; mask: var(--px-check-mask) center / contain no-repeat; }

/* Stepper dot and score badges: an octagon (a circle in dots) */
.px-step { --s: calc(var(--dot) * 12); width: var(--s); height: var(--s); display: inline-grid; place-items: center; background: var(--accent); color: var(--on-accent);
  clip-path: polygon(25% 0, 75% 0, 75% 8.33%, 91.67% 8.33%, 91.67% 25%, 100% 25%, 100% 75%, 91.67% 75%, 91.67% 91.67%, 75% 91.67%, 75% 100%, 25% 100%, 25% 91.67%, 8.33% 91.67%, 8.33% 75%, 0 75%, 0 25%, 8.33% 25%, 8.33% 8.33%, 25% 8.33%); }
.px-step.is-todo { background: var(--line-strong); color: var(--surface); }
.px-step.is-done { background: var(--ok); color: var(--surface); }

/* Rules: dotted (2-dot dashes) or solid 1 dot */
.px-rule { border: 0; height: var(--dot); margin: calc(var(--dot) * 8) 0;
  background: repeating-linear-gradient(90deg, var(--line-strong) 0 calc(var(--dot) * 2), transparent 0 calc(var(--dot) * 4)); }
.px-rule.is-solid { background: var(--line-strong); }

/* Dot glyphs: <i class="px-g px-g-arrow"></i>, painted in the text colour; --k sets the dot size (default one --dot per glyph dot) */
.px-g { --k: var(--dot); display: inline-block; vertical-align: middle; width: calc(var(--px-w) * var(--k)); height: calc(var(--px-h) * var(--k)); background: currentColor; }
.px-g.is-x2 { --k: calc(var(--dot) * 2); }
.px-g.is-off { color: var(--line-strong); }                 /* an empty heart in a lives row */

/* ---- Game UI parts ---- */
/* Sprite: one motion strip from chars/<id>/<motion>.png played frame by frame. Set --src: url(…), --frames and --fps from the manifest.
   --scale is CSS px per sprite px: keep it a whole number (2, 3, 4) so the dots stay square */
.px-sprite { --w: 26; --h: 26; --frames: 1; --fps: 3; --scale: 3; --src: none; display: inline-block; flex: none; vertical-align: bottom;
  width: calc(var(--w) * var(--scale) * 1px); height: calc(var(--h) * var(--scale) * 1px);
  background: var(--src) 0 0 / auto 100% no-repeat; image-rendering: pixelated;
  animation: px-frames calc(var(--frames) / var(--fps) * 1s) steps(var(--frames)) infinite; }
@keyframes px-frames { to { background-position-x: calc(var(--frames) * var(--w) * var(--scale) * -1px); } }
.px-sprite.is-flip { transform: scaleX(-1); }                /* strips face right: flip to walk left */

/* Dialogue box: the talk box of a game. 2-dot ink border with a 1-dot inner line, a name tab on the top edge,
   an optional talking sprite on the left (px-sprite with talk.png), and a bobbing next arrow (px-g-tri-down) at the bottom right */
.px-dialog { --b: calc(var(--dot) * 2); --c: var(--ink); position: relative; display: flex; gap: calc(var(--dot) * 8); align-items: center;
  margin: calc(var(--b) + 1.5em) var(--b) var(--b); padding: calc(var(--dot) * 8) calc(var(--dot) * 14) calc(var(--dot) * 8) calc(var(--dot) * 8);
  background: var(--surface); color: var(--ink);
  box-shadow: inset 0 0 0 var(--dot) var(--surface), inset 0 0 0 calc(var(--dot) * 2) var(--line), 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c); }
.px-dialog > p { margin: 0; }
.px-dialog-name { position: absolute; left: calc(var(--dot) * 6); bottom: calc(100% + var(--b)); padding: var(--dot) calc(var(--dot) * 5) 0;
  background: var(--c); color: var(--surface); font-weight: normal; }
.px-dialog-next { position: absolute; right: calc(var(--dot) * 6); bottom: calc(var(--dot) * 5); color: var(--accent); animation: px-bob 0.8s steps(1) infinite; }
@keyframes px-bob { 50% { transform: translateY(var(--dot)); } }

/* Speech bubble, the app's own shape: 1-dot edge with clipped corners and a 6-4-2 staircase tail under it
   (the bottom edge opens 4 dots wide, then edge rows 6, 4, 2). --tail-x moves the tail; is-x2 doubles the dot */
.px-bubble { --u: var(--dot); --c: var(--ink); --fill: var(--surface); --tail-x: 50%; position: relative; display: inline-block;
  background: var(--fill); color: var(--ink); padding: calc(var(--u) * 2) calc(var(--u) * 4); margin: var(--u) var(--u) calc(var(--u) * 4);
  box-shadow: 0 calc(-1 * var(--u)) 0 0 var(--c), 0 var(--u) 0 0 var(--c), calc(-1 * var(--u)) 0 0 0 var(--c), var(--u) 0 0 0 var(--c); }
.px-bubble::before, .px-bubble::after { content: ""; position: absolute; }
.px-bubble::before { left: calc(var(--tail-x) - var(--u) * 3); top: calc(100% + var(--u)); width: calc(var(--u) * 6); height: calc(var(--u) * 3); background: var(--c);
  clip-path: polygon(0 0, 100% 0, 100% 33.34%, 83.34% 33.34%, 83.34% 66.67%, 66.67% 66.67%, 66.67% 100%, 33.33% 100%, 33.33% 66.67%, 16.66% 66.67%, 16.66% 33.34%, 0 33.34%); }
.px-bubble::after { left: calc(var(--tail-x) - var(--u) * 2); top: 100%; width: calc(var(--u) * 4); height: calc(var(--u) * 3); background: var(--fill);
  clip-path: polygon(0 0, 100% 0, 100% 66.67%, 75% 66.67%, 75% 100%, 25% 100%, 25% 66.67%, 0 66.67%); }
.px-bubble.is-x2 { --u: calc(var(--dot) * 2); }

/* Score board: a sunk panel, a small label over display-font digits (Dot Buddy Pixel at 32px). Leading zeros go in <s> and are dimmed */
.px-score { --b: var(--dot); --c: var(--line-strong); display: inline-grid; gap: calc(var(--dot) * 2); padding: calc(var(--dot) * 4) calc(var(--dot) * 6);
  margin: var(--b); background: var(--surface-sunk); color: var(--ink-muted); box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c); }
.px-score > b { font: 32px/1 var(--px-display, "Dot Buddy Pixel"), monospace; font-weight: normal; color: var(--accent); font-variant-numeric: tabular-nums; }
.px-score > b s { text-decoration: none; color: var(--ink-muted); }
.px-lives { display: inline-flex; gap: calc(var(--dot) * 2); color: var(--danger); }   /* <i class="px-g px-g-heart is-x2"> × max, empty ones is-off */

/* Labelled meter row: HP / EXP label, a px-bar, the value */
.px-meter { display: grid; grid-template-columns: 3em 1fr auto; align-items: center; gap: calc(var(--dot) * 4); }

/* Item slot: a square sunk cell for one item (a px-sprite at --scale 2, or an image at a whole-number scale), a count in the
   corner, is-active = the picked one (2-dot accent border), is-empty = nothing there yet */
.px-slots { display: flex; flex-wrap: wrap; gap: calc(var(--dot) * 4); }
.px-slot { --b: var(--dot); --c: var(--line-strong); --s: calc(var(--dot) * 30); position: relative; display: inline-grid; place-items: center;
  width: var(--s); height: var(--s); margin: var(--b); background: var(--surface-sunk); box-shadow: 0 calc(-1 * var(--b)) 0 0 var(--c), 0 var(--b) 0 0 var(--c), calc(-1 * var(--b)) 0 0 0 var(--c), var(--b) 0 0 0 var(--c); }
.px-slot > img { image-rendering: pixelated; }
.px-slot > b { position: absolute; right: var(--dot); bottom: 0; padding: 0 var(--dot); font: 16px/1 var(--px-display, "Dot Buddy Pixel"), monospace; font-weight: normal;
  color: var(--ink); background: var(--surface-sunk); }
.px-slot.is-active { --b: calc(var(--dot) * 2); --c: var(--accent); }
.px-slot.is-empty { --c: var(--line); background: var(--surface); }

/* Game menu: the current item (aria-current) shows its px-g-play cursor and nudges it; the others keep the space */
.px-menu { list-style: none; margin: 0; padding: 0; display: grid; gap: calc(var(--dot) * 3); }
.px-menu > li { display: flex; align-items: center; gap: calc(var(--dot) * 3); }
.px-menu > li > .px-g-play { visibility: hidden; }
.px-menu > li[aria-current] { color: var(--accent); }
.px-menu > li[aria-current] > .px-g-play { visibility: visible; animation: px-nudge 0.8s steps(1) infinite; }
@keyframes px-nudge { 50% { transform: translateX(var(--dot)); } }

@media (prefers-reduced-motion: reduce) { .px-sprite, .px-dialog-next, .px-menu .px-g-play { animation: none; } }
"""


# Background tiles (design/platform/bg/<name>-<light|dark>.png): seamless, drawn at 1 dot = 1 px. Show them scaled by a whole number
# (background-size: tile × scale, image-rendering: pixelated); a flowing one moves by exactly one tile width per loop, so it never jumps
import math, random
def hexrgb(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


def tile_sky(c, dark):
    W, H = 96, 48; im = Image.new('RGBA', (W, H), hexrgb('#1d2236' if dark else '#cfe8f7')); px = im.load()
    sh, wh = hexrgb('#2a3150' if dark else '#e3f2fb'), hexrgb('#353d63' if dark else '#ffffff')
    cloud = ["......wwww..........", "....wwwwwwww..www...", "..wwwwwwwwwwwwwwwww.", ".wwwwwwwwwwwwwwwwwww", "wwwwwwwwwwwwwwwwwwww", ".ssssssssssssssssss."]
    small = ["..www...", ".wwwwww.", "wwwwwwww", ".ssssss."]
    for st, (x0, y0) in ((cloud, (8, 10)), (small, (58, 30)), (cloud, (70, 2))):
        for y, r in enumerate(st):
            for x, ch in enumerate(r):
                if ch != '.': px[(x0 + x) % W, (y0 + y) % H] = wh if ch == 'w' else sh
    return im


def tile_hills(c, dark):
    W, H = 64, 24; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); px = im.load()
    back, front, top, dot = (('#22361f', '#2c4727', '#3d5e34', '#8a7a68') if dark else ('#a8d98a', '#7cc46a', '#96d67f', '#f6dc6a'))
    for x in range(W):
        hb = round(12 + 5 * math.sin(2 * math.pi * x / W)); hf = round(6 + 3 * math.sin(2 * math.pi * (x / 32) + 1.3))
        for y in range(H - hb, H): px[x, y] = hexrgb(back)
        for y in range(H - hf, H): px[x, y] = hexrgb(front)
        px[x, H - hf] = hexrgb(top)
    for x in (5, 19, 33, 47, 58): px[x, H - 2] = hexrgb(dot)
    return im


def tile_stars(c, dark):
    W = H = 48; im = Image.new('RGBA', (W, H), hexrgb('#151a2e' if dark else '#ece8f6')); px = im.load()
    rnd = random.Random(7); star, dim = hexrgb('#fff6c2' if dark else '#ffd84a'), hexrgb('#5b6390' if dark else '#c9c1e3')
    for _ in range(18): px[rnd.randrange(W), rnd.randrange(H)] = dim
    for _ in range(6):
        x, y = rnd.randrange(W), rnd.randrange(H)
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): px[(x + dx) % W, (y + dy) % H] = star
    return im


def tile_wallpaper(c, dark):
    W = H = 16; im = Image.new('RGBA', (W, H), hexrgb(c['bg'])); px = im.load()
    stripe, flower = hexrgb(c['surface-sunk']), hexrgb(c['accent-soft'] if not dark else c['line'])
    for y in range(H):
        for x in (0, 1): px[x, y] = stripe
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): px[9 + dx, 8 + dy] = flower
    return im


def tile_grid(c, dark):
    W = H = 16; im = Image.new('RGBA', (W, H), hexrgb(c['bg'])); im.putpixel((0, 0), hexrgb(c['line'])); return im


def tile_checker(c, dark):
    W = H = 16; im = Image.new('RGBA', (W, H), hexrgb(c['bg'])); px = im.load()
    for y in range(H):
        for x in range(W):
            if (x < 8) != (y < 8): px[x, y] = hexrgb(c['surface-sunk'])
    return im


TILES = [  # name, draw, repeat, flows (x px per second at 1 dot = 1 px, 0 = still), use
    ('sky', tile_sky, 'repeat', 4, 'covers and section slides: clouds drift slowly'),
    ('hills', tile_hills, 'repeat-x', 2, 'the ground strip at the bottom of a cover, the buddies walk on its top edge (transparent above)'),
    ('stars', tile_stars, 'repeat', 0, 'covers and closing slides, the night look'),
    ('wallpaper', tile_wallpaper, 'repeat', 0, 'behind pages and slides: the room\'s wallpaper, quiet enough for text on top of cards'),
    ('grid', tile_grid, 'repeat', 0, 'behind pages: graph paper dots (token colours, so it matches the theme exactly)'),
    ('checker', tile_checker, 'repeat', 0, 'behind diagrams and the sticker block: a game-map floor'),
]


def write_tiles():
    os.makedirs(os.path.join(OUT, 'bg'), exist_ok=True); out = []
    for name, fn, rep, flow, use in TILES:
        files = {}
        for mode in ('light', 'dark'):
            im = fn(COLORS[mode], mode == 'dark'); f = f'bg/{name}-{mode}.png'; im.save(os.path.join(OUT, f)); files[mode] = f
        out.append({'name': name, 'files': files, 'tile': list(im.size), 'repeat': rep, 'scale': 3, 'flow_x_dots_per_s': flow, 'use': use})
    return out


def main():
    lowest = check_colors()
    index = json.load(open(os.path.join(ROOT, 'packs', 'index.json')))['packs']
    official = sorted(p['id'] for p in index if p.get('official'))
    kit = json.load(open(os.path.join(DESIGN, 'kit.json')))
    names = {c['id']: c['names'] for c in kit['characters']}
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(os.path.join(OUT, 'chars'))
    chars = []
    with tempfile.TemporaryDirectory() as td:
        packs = os.path.join(td, 'packs')
        subprocess.run([sys.executable, '-I', os.path.join(APP_SRC, 'charas', 'chars.py'), packs], check=True, stdout=subprocess.DEVNULL)
        for pk in official: shutil.copytree(os.path.join(ROOT, 'packs', pk), os.path.join(packs, pk))
        for pk in BUILTIN + official:
            d = os.path.join(packs, pk); cj = json.load(open(os.path.join(d, 'chara.json'))); fw, fh = cj.get('frame', [26, 26])
            fps = cj.get('fps', {}); motions = {}
            os.makedirs(os.path.join(OUT, 'chars', pk))
            for m in MOTIONS:
                src = os.path.join(d, m + '.png')
                if not os.path.exists(src): continue
                im = Image.open(src).convert('RGBA'); dst = f'chars/{pk}/{m}.png'; im.save(os.path.join(OUT, dst))
                motions[m] = {'file': dst, 'frames': im.width // fw, 'fps': fps.get(m, fps.get('default', 3))}
            chars.append({'id': pk, 'names': names.get(pk, cj.get('names', {})), 'official_pack': pk in official, 'frame': [fw, fh],
                          'sticker': f'design/sticker/{pk}.png', 'emoji': f'design/emoji/{pk}.png', 'motions': motions})
    manifest = {
        'name': 'dot-buddy', 'version': 1,
        'paths': 'relative to design/platform/ unless they start with design/ (then relative to the repository root)',
        'colors': COLORS, 'contrast_min': round(lowest[0], 2), 'fonts': FONTS,
        'characters': chars,
        'characters_note': 'Frames sit side by side in each strip, every frame the same size (frame), drawn facing right: mirror for walking left. '
                           'Scale by whole numbers only (3x, 4x…) with image-rendering: pixelated. The feet stand on the bottom row of the frame',
        'bubble_emoji': [f'design/emoji/{b}.gif' for b in kit.get('bubble', [])],
    }
    manifest['backgrounds'] = write_tiles()
    manifest['backgrounds_note'] = ('tile is in dots (1 dot = 1 px in the file). Show at background-size = tile × scale with image-rendering: pixelated. '
        'A flowing tile moves flow_x_dots_per_s × scale px per second and loops after tile[0] × scale px, so the seam never shows. Text never sits directly on '
        'sky, stars or hills: put it on a px-box card')
    css = pixel_css() + ':root { --px-check-mask: ' + mask(GLYPHS['check'])[0] + '; }\n'
    open(os.path.join(OUT, 'pixel.css'), 'w').write(css)
    manifest['pixel_css'] = {'file': 'pixel.css', 'dot_px': 2, 'classes': ['px-box (is-thin, is-sunk, is-accent, is-ok, is-warn, is-danger, is-callout, is-raised)', 'px-dashed',
        'px-pill (is-solid, is-ok, is-warn, is-danger)', 'px-btn (is-quiet)', 'px-bar > i, --v: 0-100% (is-solid, is-warn, is-danger, is-accent)',
        'input.px-check', 'px-step (is-todo, is-done)', 'hr.px-rule (is-solid)', 'px-g px-g-<' + '|'.join(GLYPHS) + '> (is-x2, is-off)',
        'px-sprite (--src, --frames, --fps, --scale; is-flip)', 'px-dialog > b.px-dialog-name + px-sprite + p + i.px-g.px-g-tri-down.px-dialog-next',
        'px-bubble (--tail-x, is-x2)', 'px-score > span + b (<s> for leading zeros)', 'px-lives > i.px-g.px-g-heart (is-off)', 'px-meter > span + px-bar + span',
        'px-slots > px-slot (is-active, is-empty) > px-sprite|img + b', 'ul.px-menu > li[aria-current] > i.px-g.px-g-play'],
        'rules': ['no border-radius anywhere; chart bars have square tops', 'borders sit outside the box (margin = border width), so set margin when placing boxes edge to edge',
                  'arrows between diagram boxes: px-g-arrow, not the → character', 'diagram lines: 1 dot (2px) wide, straight or stepped, never antialiased diagonals',
                  'sprites and item images scale by whole numbers only; motion uses steps(), never eased tweens', 'all game UI motion stops under prefers-reduced-motion',
                  'set --px-display to the loaded family name of Dot Buddy Pixel if it differs']}
    json.dump(manifest, open(os.path.join(OUT, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'platform: {len(chars)} characters, {len(MOTIONS)} motions, lowest contrast {lowest[0]:.2f} ({lowest[1]} {lowest[2]} on {lowest[3]}) → {OUT}')


if __name__ == '__main__':
    main()
