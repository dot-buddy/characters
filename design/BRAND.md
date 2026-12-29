# Dot Buddy brand

How to show Dot Buddy: its name, colours, type, logo, and how Pip goes onto printed things.
Everything here comes from one file, [`brand.json`](brand.json). `tools/mascot.py` draws Pip in its colours.
`tools/brand.py` draws the logos (`brand/`) and print files (`goods/`), and writes the tables at the end of this page.
[`brand/dot-buddy-brand-sheet.png`](brand/dot-buddy-brand-sheet.png) shows it all on one page, for slides or to hand to
a designer or a print shop.
To change the brand, change `brand.json` and run both tools.

## Name

- In English text it is **Dot Buddy**: two words, capital D and B.
- In Korean it is **도트 친구**. The first mention on a page or in a title reads 도트 친구 (Dot Buddy).
- The wordmark is **Dot Buddy** set in Dot Buddy Pixel, with the capitals as in text. Don't set it in all capitals.
- `DotBuddy` and `dot-buddy` are only for code, file names and addresses.

## Logo

The logo is Pip with the wordmark. Use the files in `brand/` rather than putting it together again.

| Lockup | Use |
|---|---|
| stacked | Pip over the word. The default: stickers, goods, title slides |
| horizontal | The app-size Pip beside the word. Headers, banners, narrow spaces |
| symbol | Pip alone, where the name is already there (app icon, avatars) |
| wordmark | The word alone, where Pip can't fit |

Pip comes in two drawings. The symbol and the horizontal logo use the app icon's Pip (`svg/pip-icon.svg`, read from the
app's own icon), because they stand where the app already is. The stacked logo and goods use the mascot, which has room
for his shading.

Each comes in three versions: `full` (colour, on light grounds), `navy` (one colour, Pip's lines and face) and `white`
(on navy or dark photos: Pip in colour with a 1-dot paper edge, the word in paper white). Each is a PNG (8 px a dot) and an SVG.

### How it is built

| Rule | Value | Why |
|---|---|---|
| One grid | Every part sits on one dot grid. Scale by whole numbers only, without smoothing | Pixel art gets uneven or blurred dots at fractional scales |
| One weight | Pip is scaled so his outline is as thick as the wordmark's stems (2 dots ÷ 1 dot: Pip is drawn twice as large as the word's grid) | At the same scale the 2-dot stems out-weigh Pip's 1-dot line, and the word reads before Pip |
| Gap | Half the cap height between Pip and the word (stacked); one cap height (horizontal) | |
| Clear space | One cap height on every side. Nothing else goes inside it | Measured from the mark itself, so it scales with it |
| Spacing | The font's own: 2 dots between letters, 5 for a space | The wordmark matches anything typed in Dot Buddy Pixel |
| Smallest size | The width at which one dot is the process's thinnest printable line (table below) | Pip's eyes and the letters' bars are one dot |

### Styles

`brand/styles/` has the wordmark dressed up for titles, banners, video and events: a blue drop shadow, letters drawn the
way Pip is, Pip saying the name in the app's speech bubble, and dot boards (lamps on a board, in several lights).
Each is one fixed picture, with no navy or white version; use the logo where a style isn't called for. They are listed
in the table at the end and defined in `styles` in `brand.json`. Styles use brand colours and Pip's tones only, never the accent.

### Don't

- Don't redraw, stretch, rotate or re-space the logo, or set the word in another font.
- Don't recolour Pip outside his parts, or put the accent colour on him.
- Don't put the full-colour logo on navy without the paper edge, or on busy photos.
- Don't print cheeks in a one-colour version. They come out as dark blobs, so they follow the body and drop out.
- Don't crowd the clear space.

## Colours

Pip's navy, blue and the icon's yellow are the brand. The accent is only for small marks on the web pages: focus
rings, tags, the selected state. It is too light to be text on paper (3.6:1, where text needs 4.5:1), so links stay
blue and buttons are navy. Text on light grounds is navy or near-black. The table below lists them with their hex values.
The web pages take their colours from the design tokens, through the shell they share (`site/`). At night their buttons are pip-blue with navy text.

## Type

| Role | Font | Use |
|---|---|---|
| Display | Dot Buddy Pixel (`font/`) | The wordmark, titles, labels, numbers. Sharp at 16 px and its multiples |
| Display, dotted | Dot Buddy Dots (`font/`) | The same letters as separate dots, for titles and banners at 64 px or more. A variable font: `ROND` sets how round the dots are, `wght` how big |
| Body | Galmuri11 | Body text in pixel documents and decks (`platform/`). Sharp at 12 px and 24 px |
| Web | System UI font | Running text on the web pages and in READMEs |

## Pip on goods

Pip's colours belong to parts (line, face, mouth, body, cheek, gloss, and for extras like the party hat: prop-line,
prop, mark, confetti). A print process says which ink each part gets. A part it doesn't name follows its parent, and a
part that ends with no ink is left blank.

That way one drawing gives every version. Laser keeps lines and face, and the cheeks drop with the body. Silhouette
fills the body and cuts the face out. Two-colour screen print flattens the body, with the cheeks inside it.
A new hat or prop drawn in these parts works in every process at once.

The print files in `goods/` are black on transparent for one-ink processes (shops set the ink) and in their inks
otherwise, 16 px a dot, with the clear space inside the picture, so a shop's editor can set it to the print area's
width at x 0. Each has a `-preview.png` on the process's paper.
The smallest dots are starting points from print shops' guides. The shop's own spec page wins.
Acrylic charms and die-cut stickers also need the shop's cut margin around the drawing.

To add a process, add it to `processes` in `brand.json`. To add a print file, add it to `goods`.

## Tables

<!-- brand.py: start -->
### Colours

| Name | Hex | Use |
|---|---|---|
| navy | `#1f3554` | Pip's outline, the wordmark, text on light colours |
| pip-blue | `#8fd0ff` | Pip's body; the brand's main colour |
| yellow | `#ffe9a6` | The app icon's background, Pip's opposite |
| paper | `#fbfaf7` | Page and print background |
| accent | `#df5b1a` (dark: `#f08a50`) | Small marks on the web pages (focus rings, tags, the selected state); never text, never on Pip |

### Pip's parts

| Part | Colours | Follows |
|---|---|---|
| line | `#1f3554` | — |
| face | `#1d1411`, `#2b2222` | line |
| mouth | `#7a2f2a`, `#c2475a` | face |
| body | `#8fd0ff`, `#d4efff`, `#5fa8e0`, `#4a86c0` | — |
| cheek | `#f1958a`, `#f08f9a` | body |
| gloss | `#ffffff` | body |
| prop-line | `#2f3a78`, `#4b3830` | line |
| prop | `#4f8fe6`, `#7fb0f0`, `#ffdd5b`, `#fffaf0` | body |
| mark | `#ffd84a`, `#ff6fa8`, `#f5839c` | line |
| confetti | `#b3b8e0`, `#8d82e0`, `#6ab47d` | mark |

### Processes

| Process | Inks by part | Smallest dot | Smallest stacked logo (wide) | Use |
|---|---|---|---|---|
| full | * → source | 0.18 mm | 19 mm | Screens, UV print, stickers, acrylic |
| navy | line → navy, body → none | 0.2 mm | 22 mm | One colour on light things: Pip's lines and face |
| white | * → source | 0.18 mm | 19 mm | On navy or dark photos: Pip in colour with a 1-dot paper edge, the word in paper white |
| laser | line → mark, body → none | 0.2 mm | 22 mm | Laser engraving: one tone, set by the material |
| silhouette | line → navy, body → navy, face → none | 0.4 mm | 43 mm | Stamps and very small sizes: a solid Pip with the face cut out |
| two-spot | line → navy, body → blue | 0.4 mm | 43 mm | Screen print in two colours: flat Pip, cheeks in the body |

### Styles

| File | Drawn as | Use |
|---|---|---|
| `brand/styles/dot-buddy-shadow` | dots | Banners and titles: a 1-dot blue drop shadow, like an old game's title |
| `brand/styles/dot-buddy-pip-letters` | dots | Stickers and big goods: letters drawn the way Pip is, with his line, body, light and shade |
| `brand/styles/dot-buddy-bubble` | dots | Introductions: Pip says his name in the speech bubble the app talks in |
| `brand/styles/dot-buddy-board-light` | lamps | A dot board on light grounds |
| `brand/styles/dot-buddy-board-night` | lamps | The night sign: yellow lamps on a navy board |
| `brand/styles/dot-buddy-board-blue` | lamps | Blue LEDs, each with Pip's light tone as a glint |
| `brand/styles/dot-buddy-board-glow` | lamps | White lamps whose light spills one dot into the board |
| `brand/styles/dot-buddy-board-pegs` | lamps | A pegboard: navy pins in small holes |
| `brand/styles/dot-buddy-board-halftone` | lamps | Halftone: the dots grow toward the baseline |
| `brand/styles/dot-buddy-board-marquee` | lamps | A theatre sign: a frame of bulbs, lit every other one |

### Goods files

| File | Art | Process | Dots |
|---|---|---|---|
| `goods/pip-laser.png` | stacked | laser | 108 × 121 |
| `goods/pip-two-spot.png` | stacked | two-spot | 108 × 121 |
| `goods/pip-silhouette.png` | stacked | silhouette | 108 × 121 |
| `goods/pip-cut.png` | mascot/pip-happy.png | full | 54 × 50 |
| `goods/pip-party-laser.png` | mascot/pip-party.png | laser | 57 × 76 |
<!-- brand.py: end -->
