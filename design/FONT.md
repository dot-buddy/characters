# Dot Buddy fonts

How Dot Buddy Pixel, its Light weight and Dot Buddy Dots are made, and the rules to keep when you change them.
The drawings are plain data in [`tools/glyphs.py`](tools/glyphs.py), the Hangul is put together by rule in
[`tools/hangul.py`](tools/hangul.py), and [`tools/font.py`](tools/font.py) builds the files in `font/`.

## Build and check

```sh
pip install fonttools brotli          # brotli for the .woff2
python3 design/tools/font.py          # about 70 s: all three fonts, each as .ttf and .woff2
```

Then look before you commit:

1. Draw the letters you changed from the built `.ttf` (not from the rows), at 16 px and a multiple, Regular and Light.
2. Run `tools/brand.py` and check whether any logo or print file changed. The logos are set in this font.
3. Run the checks in [Checks](#checks).

## The grid

| Rule | Value | Why |
|---|---|---|
| Em | 16 dots, 1 dot = 80 units | At 16 px and its multiples every dot lands on whole pixels |
| Caps | 12 dots tall | |
| Lowercase | x-height 8, descenders 3 below the baseline | |
| Hangul | 14 rows, 13 above the baseline | Centred on the same row as the caps |
| Strokes | Vertical 2 dots, horizontal 1 dot | The Latin letters follow the Hangul rule, so the two scripts match |
| Spacing | 2 dots after every letter, a space is 5 | The wordmark is spaced the same way |
| Digits | 6 dots wide, letters 8 | Numbers read apart from letters (5/S, 8/B, 0/O) |
| Hangul width | Each syllable as wide as its ink, then the same 2 dots | A fixed 14-dot cell left 3 to 4 empty dots between syllables |

The font has no hinting, only dropout control (so a 1-dot stroke isn't lost between pixels on Windows). At a size that isn't a multiple of 16 px (16.64, 25.6, 44) the dots come out uneven,
and no font table fixes that in a browser: set the size on the page.

## Hangul

Every one of the 11,172 syllables is drawn by rule, not by hand. A syllable takes one of six shapes, and each shape
has a box for each letter (`LAYOUT` in `hangul.py`):

| Shape | Vowel | Example |
|---|---|---|
| V0, V1 | Beside the first consonant | 가, 각 |
| H0, H1 | Under it | 고, 곡 |
| M0, M1 | Both | 과, 곽 |

`1` means a final consonant. A letter is drawn into its box by rule, so a box that changes size changes every
syllable that uses it.

Exceptions, each one a fix for a letter that read as something else:

| Where | Rule | It read as |
|---|---|---|
| ㅇ beside a vowel (이 아 에) | A box 9 dots wide, the ring 10 tall | The digit 0 when tall, a Latin o when small |
| ㅇ anywhere | An octagon, never taller than its width + 2 | ㅁ (a square ring), 0 |
| ㅆ ㅉ beside a vowel (써 짜 쌀) | A box 10 dots wide, each ㅅ on its own feet | Ш (in 7 dots the two shared a foot) |
| ㄹ ㅋ ㅌ ㅎ over ㅗ ㅜ with a final | Keep 5 rows; the others get 4 | Three bars need the rows |

## Light

Light (weight 300) is made from the Regular by `thin()` in `font.py`: a run of exactly 2 dots in a row is a slice of a
stem, and one of the two is kept.

| Above the run | Keep |
|---|---|
| A stem going on straight down | The dot under it |
| The end of a bar (ㄱ's corner) | The dot under the end |
| A bar stopping a dot short (a round corner, O) | The outside dot |
| The middle of a bar (ㅈ, T) | The dot nearer the middle |
| Nothing | Follow the diagonal (a foot), otherwise the outer dot |

Marks and digits keep a block of 4 dots or fewer as it is, so a full stop stays a dot.
Where thinning breaks a letter (a diagonal 3 dots wide, a flag that clumps), `LIGHT` in `glyphs.py` has the letter
drawn by hand: 1, 4, N, V, W, v and &.

In CSS, Light is the same family at `font-weight: 300`. In apps it shows as its own family, Dot Buddy Pixel Light.

## Dots

Dot Buddy Dots has the same letters with every dot as a reference to one glyph, `dot`. Its two axes, `ROND`
(square to round) and `wght` (small dots to dots that fill their cell), only move that one glyph, so the 11,172
syllables stay small. It is for 64 px and more.

## What's in the font

- Latin capitals and lowercase, digits, and the marks in `G` (`glyphs.py`).
- Every Hangul syllable (U+AC00–D7A3) and the compatibility letters (U+3131–3163).
- `.notdef`, an empty box, for a character the font doesn't have.
- U+00A0 as a space. U+200B, 200C, 200D, 2060 and FEFF draw nothing and take no width, so pages that use them for
  line breaks don't pull those characters from another font.

To add a mark, add its rows to `G` before `'♥'`, check the Light it gets, and add it to `LIGHT` if it breaks.

## Checks

| When | Run | Time |
|---|---|---|
| Every build | OTS, the check browsers run before they use a web font | Seconds |
| When `font.py` changes how the file is put together (names, version, tables) | fontbakery, as below | 3 to 4 min |

A changed letter can't break what fontbakery looks at, so it isn't needed for a letter alone.

```sh
pip install opentype-sanitizer fontbakery
cd design/font
for f in *.ttf *.woff2; do python3 -m ots "$f" >/dev/null && echo "$f ok"; done
fontbakery check-universal DotBuddyPixel.ttf DotBuddyPixel-Light.ttf -l WARN --succinct   # one family
fontbakery check-universal DotBuddyDots.ttf -l WARN --succinct                            # checked on its own
```

Check Pixel and Dots apart: together fontbakery reads them as one family and fails them on names.
Expected results (2026-12-10): Pixel and Light have no FAIL, and these WARNs are by design:

| WARN | Why it stays |
|---|---|
| `unitsperem` | 1,280 units (16 dots of 80) is not a power of 2, but every dot is a whole number of units |
| `contour_count` | Pixel letters are made of squares, not the outlines fontbakery expects |
| `file_size` | 11,172 syllables make a 2.3 MB `.ttf`; the `.woff2` is about 100 KB |
| `gpos_kerning_info` | No kerning: every letter has the same 2-dot gap |
| `cjk_chws_feature` | No contextual spacing for CJK marks |

Dots also fails 4 checks on its `wght` axis (`regular_coords_correct`, `weight_class_fvar`, `bold_wght_coord`,
`instances_in_order`). Its `wght` is the size of the dots, not a stroke weight, and its default is 900 (dots that
fill their cell). In CSS set it with `font-variation-settings: "wght" 900`, as the design kit page does. A plain
`font-weight: normal` gives the 400 dots.

## Changing a letter

1. Change its rows in `glyphs.py`, or the rule in `hangul.py`.
2. Draw the old and the new side by side, in words where it sits (이 next to 0, W next to V and M), Regular and Light.
3. Build, check, commit the tools and all six font files together.

To release, raise the version in `font.py` (Pixel and Light share one) and set `DATE` to the day: the files carry
that date rather than the build time, so a build that changes nothing makes the same files.
