# Dot Buddy design kit

Pictures, a font and the brand guide to make your own Dot Buddy things: emoji for your team chat, stickers, wallpapers, a sign for your desk.
Browse it on the [design kit page](https://dot-buddy.github.io/characters/design/) or download everything there as one zip.

Free for your own use; selling things made with it needs permission ([LICENSE.md](LICENSE.md), CC BY-NC 4.0). The color tokens in `tokens/` are MIT.

| Folder | What's in it |
|---|---|
| `mascot/` | Pip, the mascot, drawn large (64×64 dots) with eight faces (`party` wears the party hat with a popper): `pip[-<face>].svg`, `.png`, `@8x.png`, and `pip-faces.png` with all of them. Drawn by `tools/mascot.py` |
| `svg/` | Each character as an SVG, one square per dot, so it stays sharp at any size: `<id>.svg` standing, `<id>-<pose>.svg` for happy, cheer, sleep and wave |
| `sticker/` | Die-cut stickers (PNG) with a white margin around the drawing |
| `emoji/` | 128×128 emoji for Slack and Discord: `<id>.png`, and animated `<id>-<move>.gif` for wave, cheer, party, shy, dizzy and sleep; `dot-<name>.gif` are the pictures the app shows in its speech bubbles (zzz, heart, spark, bulb…), and `dot-face-<id>.gif` the Dot Buddy face in each buddy's colours |
| `hat/` | Each character in the party hat and the Santa hat the app puts on for special days |
| `font/` | Dot Buddy Pixel, a chunky pixel font (draft, sharp at 16 px and its multiples): capital and lowercase letters, digits, common marks and all 11,172 Korean syllables. The Hangul is put together from its letters by rule (`tools/hangul.py`). Hangul is as wide as each syllable's ink and digits are 6 dots wide (letters 8), so numbers read apart from letters. Dot Buddy Pixel Light (`DotBuddyPixel-Light.ttf`, weight 300) is made from it with 1-dot stems, for lines longer than a title. Dot Buddy Dots (draft) is the same letters with every dot on its own, as a variable font with two axes: `ROND` (0 square to 100 round) and `wght` (100 small dots to 900 dots that fill their cell). It is for titles and banners at 64 px or more. Each font comes as `.ttf`, and `.woff2` for the web (about a twentieth of the size). How they are made and checked: [FONT.md](FONT.md) |
| `platform/` | A theme for pixel game UI documents and decks: `manifest.json` (light and dark colours, fonts, each character's motion strips with frame counts and speeds, background tiles), `pixel.css` (notched boxes, buttons, HP bars, dialogue box, speech bubble, score board, item slots, game menu), `chars/<id>/<motion>.png`, and seamless tiles in `bg/` |
| `brand/` | The logo: `dot-buddy-<lockup>-<version>.png` (8 px a dot) and `.svg` — stacked, horizontal, symbol (Pip) and wordmark, each in full colour, navy (one colour) and white (for dark grounds); `brand/styles/` has dressed-up wordmarks for titles and events, and `dot-buddy-brand-sheet.png` shows the brand on one page. How to use them: [BRAND.md](BRAND.md) |
| `goods/` | Pip ready for print shops (16 px a dot, `-preview.png` beside each): laser engraving, two-colour screen print, a solid silhouette, a colour cut-out for acrylic charms, and the party pose for engraving |
| `wallpaper/` | Thirteen buddies as a faint print on a dusk gradient, with one awake in colour: `buddies-4k.png` (3840×2160), `buddies-4k-portrait.png` (2160×3840) and `buddies-macbook.png` (3024×1964, the 14-inch MacBook Pro). Each is drawn at the screen's own pixels. Drawn by `tools/wallpaper.py` |
| `screensaver/` | The same picture as a macOS screen saver: buddies wake up one by one, and now and then one strolls past and the others wave. You build it on your Mac ([below](#screen-saver)) |
| `grids/` | Small hand-drawn pictures on the 15-dot or 7-dot grid as JSON (rows of letters and a palette), for apps that draw them in code. The same pictures are in `svg/`. Drawn by `tools/grid.py` |
| `apps/` | App icons for other Dot Buddy products: `apps/pipden/icon-1024.png` for pipden, the terminal, whose prompt `>_` is Pip's winking eyes. Drawn by `tools/pipden_icon.py` |
| `tokens/` | Design tokens for every Dot Buddy product (DTCG format): raw colours, day and night meanings, and each product's own values. `tokens/dist/` has them built as CSS, Swift and JSON. How they fit: [UNIVERSE.md](UNIVERSE.md) |
| `site/` | What the web pages share: `shell.py` (top bar, opening, closing band, footer), `shell.css`, `doc.py` (pages made from Markdown files), and `preview.py`, which builds all three sites and serves them together |
| `brand.json` | The brand in one file: name, colours, type, Pip's colour parts, the logo's rules and print processes. [BRAND.md](BRAND.md) explains it |
| `kit.json` | The characters' names, poses and emoji, read by the gallery page |

The characters are the app's seven built-ins and the official packs in this repository. Packs by other artists are not
part of the kit.

## Screen saver

For macOS 13 or later. It needs the Xcode command line tools (`xcode-select --install`).

```sh
design/screensaver/build.sh preview    # play it in a window first
design/screensaver/build.sh install    # build it and put it in ~/Library/Screen Savers
```

Then choose **Dot Buddy** in System Settings → Wallpaper → Screen Saver, under Other. If the display turns off before the
screen saver starts, set a longer time for it in System Settings → Lock Screen.

To remove it, delete `~/Library/Screen Savers/DotBuddy.saver`.

## Making it again

The files are drawn from the app's own sprites, so the kit matches the app exactly. After a character changes:

```sh
python3 -m venv /tmp/kit && /tmp/kit/bin/pip install pillow numpy fonttools brotli
DOTBUDDY_SRC=~/dot-buddy /tmp/kit/bin/python design/tools/kit.py    # needs a built bin/DotBuddy in that checkout
/tmp/kit/bin/python design/tools/font.py
/tmp/kit/bin/python design/tools/mascot.py                          # Pip at 64 dots (no app checkout needed)
DOTBUDDY_SRC=~/dot-buddy /tmp/kit/bin/python design/tools/platform.py  # design/platform/, after kit.py
/tmp/kit/bin/python design/tools/brand.py                          # design/brand/ and design/goods/ from brand.json, and BRAND.md's tables
/tmp/kit/bin/python -I design/tools/pipden_icon.py                # design/apps/pipden/ (no app checkout needed)
/tmp/kit/bin/python -I design/tools/wallpaper.py                    # design/wallpaper/ (no app checkout needed)
python3 -I design/tools/tokens.py                                   # design/tokens/dist/, after checking contrast (no packages needed)
```
