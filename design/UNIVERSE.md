# Dot Buddy universe

One look for every product that grows out of Dot Buddy. Each product keeps its own name and character.
They share one set of colours, one pixel font and one way of drawing characters.
The brand guide for Dot Buddy itself is [BRAND.md](BRAND.md). This page sits above it.

## Products

The universe is endorsed: each product has its own name and character, and says "a Dot Buddy project" where it
introduces itself. Dot Buddy's logo never stands in for another product's.

| Product | Character | Product colour |
|---|---|---|
| Dot Buddy (menu-bar pet) | Pip | `#8fd0ff` pip-blue |
| bigcubby (package repository) | Nuttle | `#c98a4b` wood |
| pipden (terminal) | Pip | `#4de1c1` mint |
| dp (decks and documents) | Pip | `#ff5c8a` pink |

- A product's colour is its character's body colour.
- A product that borrows another's character gets a colour of its own, so the two still read apart.
- A product colour never sits close to the accent (`#df5b1a`). Nuttle was redrawn for this: his old body, `#e0833a`, was almost the accent.

## Where things live

Everything lives in this repository. Products take built files from it and never copy a value by hand.

| What | Source | Products get |
|---|---|---|
| Colours, type sizes, spacing | `design/tokens/` (DTCG 2025.10) | `design/tokens/dist/<product>.tokens.{css,swift,json}` |
| Characters, the pixel font, the logo | `design/`, `packs/` | SVG, PNG, `.woff2`, and grid JSON |
| The web pages' top bar, footer and styles | `design/site/` | `shell.py`, imported by each product's `scripts/site.py` |

A change goes: sketch → owner's OK → source → `python3 -I design/tools/tokens.py` → one pull request per product.
The tool checks contrast before it writes anything, and CI runs it again on every change to the tokens. Each release is tagged (`tokens-v1.0.0`).
Products pin a tag and read the change list when they move up.

## Tokens

Tokens come in three tiers. Product code uses the semantic tier only.

| Tier | File | Example |
|---|---|---|
| Primitive | `primitive.tokens.json` | `navy.900`, `wood.500`, `mint.400` |
| Semantic | `light.tokens.json`, `dark.tokens.json` | `bg`, `ink`, `accent`; each points at a primitive |
| Product | `products/<id>.tokens.json` | `product.color`, and any semantic value the product changes |

`base.tokens.json` holds type, space and radius, which are the same by day and night.

### Semantic colours

The main ones. The files have all thirty.

| Token | Day | Night |
|---|---|---|
| `bg` | `#fbfaf7` paper.50 | `#131c29` navy.900 |
| `surface` | `#ffffff` paper.0 | `#1b2636` navy.800 |
| `surface-sunk` | `#f1eee6` paper.100 | `#0f1621` navy.950 |
| `ink` | `#1f3554` navy.700 | `#eef1f6` navy.50 |
| `ink-muted` | `#4d5d72` navy.500 | `#a9b4c4` navy.200 |
| `accent` | `#df5b1a` orange.600 | `#f08a50` orange.400 |
| `ok` | `#0c7862` mint.800 | `#4de1c1` mint.400 |
| `warn` | `#866400` yellow.800 | `#ffd24d` yellow.400 |
| `danger` | `#c0263b` red.700 | `#ff6b6b` red.400 |

- Text needs 4.5:1 against its ground. Marks, borders, chart lines and focus rings need 3:1.
- Every product shares the grounds. Day is paper, night is navy.900.
- Each product may set its own accent. dp's is pink (`#c32e62` by day, `#ff5c8a` by night); the others use orange.
- The accent is for small marks (focus rings, tags, the selected state). It is never on a character.

## Drawing characters

Pip's rules are the universe's rules. A new character is drawn by them.

| Rule | Value |
|---|---|
| Grids | 15×15 for icons, 7×7 for a one-colour mark beside a name, 26×26 for the animated character, 64×64 for the mascot. Nothing in between |
| Scale | Whole numbers only, no smoothing |
| Outline | 1 dot, in the darkest colour of the character's palette. Pip and Nuttle use navy `#1f3554` |
| Light | From the upper left: a light dot there, a 1-dot shade on the right |
| Body | Four tones: light, base, shade, deep |
| Face | Eyes `#2b2222`, cheeks `#f08f9a` |

- Animated characters come from the app's generator, `charas/chars.py` in the Dot Buddy app. A character is a
  `Chara` subclass with `body()`, `back()` and `front()`; the generator draws the 33 motions and the shading.
- A character made outside the app (`tools/nuttle.py`) imports that generator rather than copying it.
- Characters ship as packs (`packs/<id>/`). `scripts/packs.py check` must pass.
- Icons smaller than 26 dots are drawn by hand on the 15 or 7 grid, not shrunk.
- An app icon holds one idea. It is seen at about 50 points in the Dock, so a dot is at least 4 px there.
- An app icon's ground may be shaded (gradient, sheen, edge light) so it sits with the icons around it. The marks on it stay
  square dots. Nothing else in the universe is shaded this way.

### Grid JSON

For products that draw characters in code (pipden), a drawing is one JSON file:

```json
{ "size": 15,
  "palette": { "k": "#1f3554", "b": "#c98a4b", "e": "#2b2222" },
  "frames": [ ["..kkk..", "..."] ],
  "fps": 4 }
```

Each row is a string, one letter a dot, `.` for clear. A still picture has one frame.

## Type

The universe uses Dot Buddy Pixel for titles, labels and numbers, and the system UI font for running text.
In an app's interface, the pixel font is for short English words and numbers. Names people type, and long Korean, use the
system font: at 16 px a line of pixel Hangul is hard to read.
A product that ships the font carries its own copy of the licence (see [FONT.md](FONT.md)).

## Web pages

Every page under https://dot-buddy.github.io/ uses the same shell (`design/site/shell.py`), so the same thing is in the same place on all of them.

| Place | What's there |
|---|---|
| Top bar, left | The apps, each with its own icon, always in the same order. The one you are in is darker |
| Top bar, middle | The pages of the app you are in, and only those. The current page is underlined |
| Top bar, right | The other language, the page's source on GitHub, and a button to get the app |
| Opening of an app's page | Icon and name, headline, install command with a copy button, one picture |
| Above the footer | A card for each app, and sponsoring |
| Footer | Every page of every app, the same on all pages, then the page's own small print |

A new app or page is added once, in `APPS`, `PAGES` and `MENU` in `shell.py`. A menu entry is a page, never a spot inside one, so that exactly
one entry is current. A page's own script writes only what is its own; text that lives in a repository's Markdown goes through `doc.py`.
The pages follow `main`, not a tag, so that the menus never differ from each other.

## Outside the universe

Characters that belong to someone else's brand stay out of this repository, and out of every public one.
