"""The design kit page of the gallery site (/design/ and /ko/design/), built by site.py from design/kit.json.

write_kit copies the kit files to <site>/design/ and zips them (dot-buddy-design-kit.zip, with the README and license);
design_page writes one page per language. Standard library only.
"""
import html, json, shutil, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "design"
ZIP = "dot-buddy-design-kit.zip"
PARTS = ("brand", "mascot", "svg", "sticker", "emoji", "hat", "font", "goods", "wallpaper")
FILES = ("README.md", "LICENSE.md", "BRAND.md", "brand.json")

TEXT = {
    "en": dict(title="Dot Buddy design kit", lede="Pictures and a font to make your own Dot Buddy things: emoji for your team chat, stickers, wallpapers.",
               license='Free for your own use with credit to Dot Buddy. Selling anything made with it needs permission first (<a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>, <a href="{license}">details</a>).',
               zip="Download everything (zip)", gallery="Characters", other="한국어", dl="Download Dot Buddy, free for macOS 13 or later",
               mascot="Pip, the mascot", mascot_note="Pip drawn large, 64×64 dots, with eight faces. Click a face to download its SVG.",
               faces={"": "smile", "happy": "happy", "surprised": "surprised", "wink": "wink", "sleepy": "sleepy", "dizzy": "dizzy", "cheer": "cheer", "party": "party"},
               brand="Brand", brand_note="The logo, colours and type, and how Pip goes onto printed things. Use the logo files as they are; the guide has the rules.",
               logos="Logo files (SVG)", styles="Styles", styles_note="Dressed-up wordmarks for titles, banners, video and events.", guide="Brand guide", goods="Print files for goods", sheet="The brand on one page (PNG)",
               lockups={"stacked": "stacked", "horizontal": "horizontal", "symbol": "symbol", "wordmark": "wordmark"},
               versions={"full": "colour", "navy": "one colour", "white": "on dark"},
               chars="Characters", chars_note="SVG with one square per dot, so it stays sharp at any size. Click a pose to download it.",
               emoji="Emoji", emoji_note="128×128 for Slack and Discord. Click one to download it.",
               bubble="Bubble emoji", bubble_note="The little pictures Dot Buddy puts in its speech bubbles, 128×128. The faces come in each buddy's colours.",
               stickers="Stickers", stickers_note="Die-cut stickers with a white margin around the drawing.",
               hats="Hats", hats_note="The party hat and the Santa hat the app puts on for special days.",
               wall="Wallpaper", wall_note="Thirteen buddies as a faint print at dusk, with one awake in colour. Click one to download it.",
               walls={"buddies-4k": "4K", "buddies-4k-portrait": "4K, upright", "buddies-macbook": "MacBook Pro 14"},
               saver="There is a screen saver too, where they wake up and stroll about. You build it on your Mac:", saver_link="how to build it",
               font="Dot Buddy Pixel", font_note="A chunky pixel font (draft): capital and lowercase letters, digits, marks and all 11,172 Korean syllables.",
               try_="Type to try", sample="Hello, buddy! 오늘도 수고했어요", get_font="Download the font (TTF)",
               light="Dot Buddy Pixel Light", light_note="The same letters with 1-dot stems (weight 300), for lines longer than a title. Sharp at 16 px.", light_sample="Dot Buddy shows how your coding agents are doing: working, done, or waiting on you. 도트 친구가 코딩 에이전트의 상태를 알려 줘요. 2026-12-09 12:30", get_light="Download Light (TTF)",
               dots="Dot Buddy Dots", dots_note="The same letters with every dot on its own, as a variable font: choose how round and how big the dots are. Made for titles and banners at 64 px or more.",
               rond="Roundness", wght="Dot size", get_dots="Download Dot Buddy Dots (TTF)", moves="Move",
               poses={"": "standing", "happy": "happy", "cheer": "cheer", "sleep": "sleep", "wave": "wave"},
               move={"wave": "Wave", "cheer": "Cheer", "party": "Party", "shy": "Shy", "dizzy": "Dizzy", "sleep": "Sleep"},
               party="party hat", santa="Santa hat", sticker="sticker",
               foot="The characters are the app's seven built-ins and the official packs. Packs by other artists are not part of the kit."),
    "ko": dict(title="도트 친구 디자인 키트", lede="도트 친구로 내 물건을 만들 때 쓰는 그림과 폰트예요. 팀 채팅 이모지, 스티커, 배경화면에 써 보세요.",
               license='출처(Dot Buddy)를 밝히면 개인 용도로 자유롭게 쓸 수 있어요. 만든 물건을 팔려면 먼저 허락을 받아 주세요 (<a href="https://creativecommons.org/licenses/by-nc/4.0/deed.ko">CC BY-NC 4.0</a>, <a href="{license}">자세히</a>).',
               zip="전체 받기 (zip)", gallery="캐릭터", other="English", dl="도트 친구 다운로드, macOS 13 이상 무료",
               mascot="마스코트 핍", mascot_note="핍을 64×64 도트로 크게 그리고 표정 여덟 가지를 담았어요. 표정 이름을 누르면 SVG가 받아져요.",
               faces={"": "웃음", "happy": "기쁨", "surprised": "놀람", "wink": "윙크", "sleepy": "졸림", "dizzy": "어지러움", "cheer": "응원", "party": "파티"},
               brand="브랜드", brand_note="로고·색·글꼴과 굿즈에 핍을 넣는 방법이에요. 로고는 파일 그대로 쓰고, 규칙은 가이드에 있어요.",
               logos="로고 파일 (SVG)", styles="스타일", styles_note="제목·배너·영상·행사용으로 꾸민 워드마크예요.", guide="브랜드 가이드", goods="굿즈 인쇄용 파일", sheet="브랜드 한 장 요약 (PNG)",
               lockups={"stacked": "세로형", "horizontal": "가로형", "symbol": "심볼", "wordmark": "워드마크"},
               versions={"full": "컬러", "navy": "단색", "white": "어두운 바탕"},
               chars="캐릭터", chars_note="도트 하나가 사각형 하나인 SVG라 크게 뽑아도 선명해요. 자세 이름을 누르면 받아져요.",
               emoji="이모지", emoji_note="Slack·Discord 규격 128×128이에요. 누르면 받아져요.",
               bubble="말풍선 이모지", bubble_note="도트 친구가 말풍선에 띄우는 작은 그림이에요. 128×128이고, 얼굴은 버디마다 제 색이에요.",
               stickers="스티커", stickers_note="그림 둘레에 흰 테두리를 두른 칼선 스티커예요.",
               hats="모자", hats_note="앱이 특별한 날에 씌워 주는 파티 모자와 산타 모자예요.",
               wall="배경화면", wall_note="해 질 녘 바탕에 버디 열셋을 흐리게 깔고, 하나만 색을 입혔어요. 누르면 받아져요.",
               walls={"buddies-4k": "4K", "buddies-4k-portrait": "4K 세로", "buddies-macbook": "MacBook Pro 14"},
               saver="버디들이 깨어나 돌아다니는 화면 보호기도 있어요. 맥에서 직접 빌드해요:", saver_link="빌드 방법",
               font="Dot Buddy Pixel", font_note="굵은 픽셀 폰트 시안이에요. 영문 대소문자·숫자·기호와 한글 11,172자가 모두 들어 있어요.",
               try_="입력해 보기", sample="안녕, 버디! 오늘도 수고했어요 12:30", get_font="폰트 받기 (TTF)",
               light="Dot Buddy Pixel Light", light_note="같은 글자를 세로획 1점으로 줄인 굵기(300)예요. 제목보다 긴 줄에 써요. 16px에서 선명해요.", light_sample="도트 친구가 코딩 에이전트의 상태를 알려 줘요. 작업 중, 끝남, 기다리는 중. Dot Buddy shows how your agents are doing. 2026-12-09 12:30", get_light="Light 받기 (TTF)",
               dots="Dot Buddy Dots", dots_note="같은 글자를 점 하나하나로 찍은 가변 폰트예요. 점이 얼마나 둥글고 큰지 고를 수 있어요. 64px 이상 제목·배너용이에요.",
               rond="둥글기", wght="점 크기", get_dots="Dot Buddy Dots 받기 (TTF)", moves="동작",
               poses={"": "서 있기", "happy": "기뻐함", "cheer": "응원", "sleep": "잠", "wave": "손 흔들기"},
               move={"wave": "손 흔들기", "cheer": "응원", "party": "파티", "shy": "부끄", "dizzy": "어질", "sleep": "잠"},
               party="파티 모자", santa="산타 모자", sticker="스티커",
               foot="앱 기본 캐릭터 7종과 공식 팩으로 만들었어요. 다른 작가의 팩은 키트에 넣지 않았어요."),
}

KIT_CSS = """
@font-face { font-family: "Dot Buddy Pixel"; src: url("{font}.woff2") format("woff2"), url("{font}.ttf") format("truetype"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Dot Buddy Pixel"; src: url("{font}-Light.woff2") format("woff2"), url("{font}-Light.ttf") format("truetype"); font-weight: 300; font-display: swap; }
@font-face { font-family: "Dot Buddy Dots"; src: url("{dots}.woff2") format("woff2"), url("{dots}.ttf") format("truetype"); font-weight: 100 900; font-display: swap; }
.px { image-rendering: pixelated; }
.mascot { display: block; width: 100%; max-width: 592px; height: auto; border-radius: 12px; margin-bottom: 10px; }
html:lang(ko) body { word-break: keep-all; }
.kit-top { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 16px; margin: 0 0 8px; }
.kit-top .get { font-size: 15px; font-weight: 600; text-decoration: none; color: var(--bg); background: var(--ink); padding: 8px 14px; border-radius: 8px; }
.lic { max-width: 680px; margin: 0 0 8px; font-size: 14px; color: var(--muted); }
.kit { margin: 48px 0 0; scroll-margin-top: 64px; }
.kit > h2 { font-size: 24px; margin: 0 0 2px; }
.kit > .note { color: var(--muted); margin: 0 0 16px; font-size: 14px; max-width: 680px; }
.chars { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 16px; }
.chars .pic { display: grid; place-items: center; padding: 12px; }
.chars .pic img { width: 104px; height: 104px; }
.chars .poses { display: flex; flex-wrap: wrap; gap: 4px 10px; font-size: 13px; }
.moves { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px; }
.moves button { font: inherit; font-size: 14px; padding: 6px 12px; border-radius: 999px; border: 1px solid var(--line); background: var(--card); color: var(--fg); cursor: pointer; }
.moves button[aria-pressed="true"] { border-color: var(--accent); color: var(--ink); font-weight: 600; }
.moves button:focus-visible, .font input:focus-visible, .kit a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.emoji { display: grid; grid-template-columns: repeat(auto-fill, minmax(124px, 1fr)); gap: 12px; }
.emoji a { display: grid; justify-items: center; gap: 2px; text-decoration: none; color: var(--muted); font: 12px ui-monospace, Menlo, monospace; padding: 8px 4px; border-radius: 8px; }
.emoji a:hover { background: var(--chip); }
.emoji img { width: 64px; height: 64px; }
.stickers { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 0; padding: 20px 8px; background: var(--chip); border-radius: 12px; }
.stickers img { height: 140px; width: auto; }
.stickers a:nth-child(odd) img { transform: rotate(-4deg); } .stickers a:nth-child(3n) img { transform: rotate(5deg); }
.hats { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }
.hats div { display: flex; gap: 6px; justify-content: center; align-items: flex-end; padding: 12px 6px; background: var(--card); border: 1px solid var(--line); border-radius: 12px; }
.hats img { flex: 1 1 0; min-width: 0; height: 96px; object-fit: contain; object-position: bottom; }
.walls { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 16px; margin: 0 0 12px; }
.walls a { font-size: 13px; } .walls img { display: block; height: 220px; width: auto; max-width: 100%; object-fit: contain; border-radius: 8px; margin-bottom: 4px; }
.logos { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin: 0 0 12px; }
.logos figure { margin: 0; display: grid; place-items: center; min-height: 150px; padding: 20px; border-radius: 12px; background: var(--paper); border: 1px solid var(--line); }
.logos figure.dark { background: var(--navy); border-color: var(--navy); }
.logos img { max-width: 100%; height: auto; max-height: 150px; }
.styles { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }
@media (max-width: 900px) { .styles { grid-template-columns: repeat(2, 1fr); } }
.styles a { display: grid; place-items: center; padding: 16px; border-radius: 12px; background: var(--paper); border: 1px solid var(--line); }
.styles img { max-width: 100%; height: auto; max-height: 110px; image-rendering: pixelated; }
.swatches { display: grid; grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); gap: 10px; margin: 0 0 12px; }
.swatches div { border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: var(--card); font-size: 13px; }
.swatches i { display: block; height: 48px; box-shadow: inset 0 -1px 0 var(--line); }
.swatches b, .swatches code { display: block; padding: 0 10px; } .swatches b { padding-top: 6px; } .swatches code { color: var(--muted); padding-bottom: 8px; }
.brand-links { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 14px; }
.brand-links .ver { color: var(--muted); }
.font { display: grid; gap: 12px; }
.font label { font-size: 14px; color: var(--muted); }
.font input { font: inherit; padding: 8px 12px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--fg); max-width: 420px; width: 100%; }
.type { font-family: "Dot Buddy Pixel", ui-monospace, monospace; line-height: 1.2; overflow-wrap: anywhere; }
.type.s1 { font-size: 16px; } .type.s2 { font-size: 32px; } .type.s3 { font-size: clamp(36px, 8vw, 64px); color: var(--ink); }
.type.set { font-size: 22px; color: var(--muted); }
.type.light { font-size: 16px; font-weight: 300; line-height: 2; max-width: 40em; color: var(--ink); }
.type.dots { font-family: "Dot Buddy Dots", ui-monospace, monospace; font-size: clamp(40px, 10vw, 96px); color: var(--ink); font-variation-settings: "ROND" 100, "wght" 900; }
.font h3 { margin: 16px 0 0; }
.axes { display: flex; flex-wrap: wrap; gap: 8px 24px; }
.axes label { display: flex; align-items: center; gap: 8px; }
.axes input { accent-color: var(--ink); width: 160px; }
.axes output { font-variant-numeric: tabular-nums; min-width: 3ch; color: var(--fg); }
.font code { font-size: 13px; color: var(--muted); }
.font .get { justify-self: start; font-size: 14px; font-weight: 600; text-decoration: none; color: var(--bg); background: var(--ink); padding: 6px 12px; border-radius: 8px; }
"""

KIT_JS = """
const grid = document.getElementById('emoji'), moves = document.getElementById('moves');
const show = m => {
  for (const a of grid.querySelectorAll('a')) { const f = `${a.dataset.id}-${m}.gif`, i = a.querySelector('img'); a.href = a.dataset.base + f; a.setAttribute('download', f); i.src = a.dataset.base + f; a.querySelector('span').textContent = `:${a.dataset.id}-${m}:`; }
  for (const b of moves.children) b.setAttribute('aria-pressed', b.dataset.m === m);
};
moves.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(b.dataset.m); });
const t = document.getElementById('try'), outs = document.querySelectorAll('.type:not(.set):not(.light)');
const sync = () => outs.forEach(o => o.textContent = t.value || 'Dot Buddy');
t.addEventListener('input', sync); sync();
const rond = document.getElementById('rond'), wght = document.getElementById('wght'), css = document.getElementById('dots-css');
const axes = () => { const v = `"ROND" ${rond.value}, "wght" ${wght.value}`; for (const i of [rond, wght]) i.nextElementSibling.value = i.value;
  document.querySelectorAll('.type.dots').forEach(o => o.style.fontVariationSettings = v); css.textContent = `font-variation-settings: ${v};`; };
rond.addEventListener('input', axes); wght.addEventListener('input', axes);
"""


def write_kit(out):
    """Copy the kit to <out>/design/ and zip it. Returns kit.json, or None when there is no kit."""
    if not (KIT / "kit.json").exists():
        return None
    dst = out / "design"
    for part in PARTS:
        shutil.copytree(KIT / part, dst / part)
    shutil.copy(KIT / "brand.json", dst / "brand.json")                   # the page reads the colours from it
    with zipfile.ZipFile(dst / ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in list(FILES) + sorted(str(p.relative_to(KIT)) for part in PARTS for p in (KIT / part).rglob("*") if p.is_file()):
            z.write(KIT / f, f"dot-buddy-design-kit/{f}")
    return json.load(open(KIT / "kit.json", encoding="utf-8"))


def design_page(lang, kit, css, icon, app, repo, site):
    t, e = TEXT[lang], html.escape
    a = "" if lang == "en" else "../../design/"                  # where the kit files are, from this page
    url = site + ("design/" if lang == "en" else "ko/design/")
    other = "../ko/design/" if lang == "en" else "../../design/"
    root = "../" if lang == "en" else "../../"                    # the gallery's root (the download button lives there)
    app = app if lang == "en" else app + "ko/"
    lic = f"https://github.com/{repo}/blob/main/design/LICENSE.md"
    chars = kit["characters"]
    name = lambda c: e(c["names"].get(lang) or c["names"]["en"])
    cards = []
    for c in chars:
        poses = " ".join(f'<a href="{a}svg/{c["id"]}{"-" + p if p else ""}.svg" download>{e(t["poses"][p])}</a>' for p in [""] + c["poses"])
        cards.append(f'<article class="card"><div class="pic"><img class="px" src="{a}svg/{c["id"]}.svg" alt="{name(c)}" width="104" height="104" loading="lazy"></div>'
                     f'<div class="body"><h2>{name(c)}</h2><div class="poses">{poses}</div></div></article>')
    first = "wave"
    emo = "".join(f'<a data-id="{c["id"]}" data-base="{a}emoji/" href="{a}emoji/{c["id"]}-{first}.gif" download="{c["id"]}-{first}.gif">'
                  f'<img class="px" src="{a}emoji/{c["id"]}-{first}.gif" alt="{name(c)}" width="64" height="64" loading="lazy"><span>:{c["id"]}-{first}:</span></a>'
                  for c in chars if first in c["emoji"])
    moves = "".join(f'<button type="button" data-m="{m}" aria-pressed="{str(m == first).lower()}">{e(t["move"][m])}</button>'
                    for m in ["wave", "cheer", "party", "shy", "dizzy", "sleep"])
    bub = "".join(f'<a href="{a}emoji/{b}.gif" download="{b}.gif"><img class="px" src="{a}emoji/{b}.gif" alt=":{b}:" width="64" height="64" loading="lazy"><span>:{b}:</span></a>'
                  for b in kit.get("bubble", []))
    faces = " ".join(f'<a href="{a}mascot/pip{"-" + f if f else ""}.svg" download>{e(n)}</a>' for f, n in t["faces"].items())
    stickers = "".join(f'<a href="{a}sticker/{c["id"]}.png" download><img class="px" src="{a}sticker/{c["id"]}.png" alt="{name(c)} {t["sticker"]}" loading="lazy"></a>' for c in chars)
    brand = json.load(open(KIT / "brand.json", encoding="utf-8"))
    col = brand["colors"]
    shown = [("stacked", "full", ""), ("horizontal", "full", ""), ("stacked", "white", " dark")]
    logos = "".join(f'<figure class="{c.strip()}"><img class="px" src="{a}brand/dot-buddy-{k}-{v}.svg" alt="{e(t["lockups"][k])} · {e(t["versions"][v])}" loading="lazy"></figure>'
                    for k, v, c in shown)
    swatches = "".join(f'<div><i style="background:{c["hex"]}"></i><b>{e(n)}</b><code>{c["hex"]}</code></div>' for n, c in col.items())
    files = " ".join(f'<a href="{a}brand/dot-buddy-{k}-{v}.svg" download>{e(t["lockups"][k])} <span class="ver">{e(t["versions"][v])}</span></a>'
                     for k in brand["logo"]["lockups"] for v in brand["logo"]["variants"])
    styles = "".join(f'<a href="{a}brand/styles/dot-buddy-{k}.svg" download><img src="{a}brand/styles/dot-buddy-{k}.svg" alt="{e(k)}" loading="lazy"></a>'
                     for k, v in brand["styles"].items() if isinstance(v, dict))
    hats = "".join(f'<div><img class="px" src="{a}hat/{c["id"]}-party.png" alt="{name(c)} {t["party"]}" loading="lazy">'
                   f'<img class="px" src="{a}hat/{c["id"]}-santa.png" alt="{name(c)} {t["santa"]}" loading="lazy"></div>' for c in chars if c.get("hats"))
    walls = "".join(f'<a href="{a}wallpaper/{w}.png" download><img src="{a}wallpaper/{w}.png" alt="{t["wall"]} {e(n)}" loading="lazy">{e(n)}</a>' for w, n in t["walls"].items())
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t["title"]}</title>
<meta name="description" content="{e(t["lede"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{site}design/">
<link rel="alternate" hreflang="ko" href="{site}ko/design/">
<link rel="icon" href="{icon}">
<meta property="og:title" content="{t["title"]}">
<meta property="og:description" content="{e(t["lede"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}social-preview.png">
<meta name="twitter:card" content="summary_large_image">
<style>{css}{KIT_CSS.replace("{font}", a + "font/DotBuddyPixel").replace("{dots}", a + "font/DotBuddyDots")}:root {{ --paper: {col["paper"]["hex"]}; --navy: {col["navy"]["hex"]}; }}</style>
</head>
<body>
<header>
  <a class="name" href="../"><img src="{icon}" alt="">{t["title"]}</a>
  <nav><a href="../">{t["gallery"]}</a><a href="{other}">{t["other"]}</a><a class="long" href="{app}">Dot Buddy</a><a class="long" href="https://github.com/{repo}/tree/main/design">GitHub</a></nav>
</header>
<main>
<h1>{t["title"]}</h1>
<p class="lede">{e(t["lede"])}</p>
<p class="lic">{t["license"].format(license=lic)}</p>
<div class="ctas"><a class="dl" href="{app}"><img src="{root}{"download.ko.gif" if lang == "ko" else "download.gif"}" width="382" height="172" alt="{e(t["dl"])}"></a></div>
<div class="kit-top"><a class="get" href="{a}dot-buddy-design-kit.zip" download>{t["zip"]}</a></div>

<section class="kit" id="brand"><h2>{t["brand"]}</h2><p class="note">{e(t["brand_note"])}</p>
<div class="logos">{logos}</div>
<div class="swatches">{swatches}</div>
<p class="brand-links"><a href="https://github.com/{repo}/blob/main/design/BRAND.md">{t["guide"]}</a><a href="https://github.com/{repo}/tree/main/design/goods">{t["goods"]}</a><a href="{a}brand/dot-buddy-brand-sheet.png">{t["sheet"]}</a></p>
<p class="brand-links"><b>{t["logos"]}</b> {files}</p>
<h3>{t["styles"]}</h3><p class="note">{e(t["styles_note"])}</p>
<div class="styles">{styles}</div></section>

<section class="kit" id="mascot"><h2>{t["mascot"]}</h2><p class="note">{e(t["mascot_note"])}</p>
<img class="px mascot" src="{a}mascot/pip-faces.png" alt="{e(t["mascot"])}" width="592" height="368" loading="lazy">
<div class="poses">{faces}</div></section>

<section class="kit" id="characters"><h2>{t["chars"]}</h2><p class="note">{e(t["chars_note"])}</p>
<div class="chars">{"".join(cards)}</div></section>

<section class="kit" id="emoji-set"><h2>{t["emoji"]}</h2><p class="note">{e(t["emoji_note"])}</p>
<div class="moves" id="moves" role="group" aria-label="{t["moves"]}">{moves}</div>
<div class="emoji" id="emoji">{emo}</div></section>
{f'<section class="kit" id="bubble-emoji"><h2>{t["bubble"]}</h2><p class="note">{e(t["bubble_note"])}</p><div class="emoji">{bub}</div></section>' if bub else ""}

<section class="kit" id="stickers"><h2>{t["stickers"]}</h2><p class="note">{e(t["stickers_note"])}</p>
<div class="stickers">{stickers}</div></section>

<section class="kit" id="hats"><h2>{t["hats"]}</h2><p class="note">{e(t["hats_note"])}</p>
<div class="hats">{hats}</div></section>

<section class="kit" id="wallpaper"><h2>{t["wall"]}</h2><p class="note">{e(t["wall_note"])}</p>
<div class="walls">{walls}</div>
<p class="note">{e(t["saver"])} <a href="https://github.com/{repo}/tree/main/design#screen-saver">{t["saver_link"]}</a></p></section>

<section class="kit font" id="font"><h2>{t["font"]}</h2><p class="note">{e(t["font_note"])}</p>
<label for="try">{t["try_"]}</label><input id="try" value="{e(t["sample"])}" maxlength="60" autocomplete="off">
<div class="type s1" aria-live="polite"></div><div class="type s2"></div><div class="type s3"></div>
<div class="type set">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz 0123456789 !?.,:;-–—+×=&amp;@#$%*'"“”‘’·•…°()[]&#123;&#125;&lt;&gt;/&#92;|^_~ ←↑→↓✓ ₩€ ©™ ♥<br>가나다라마바사아자차카타파하 ㅋㅋㅋ ㅠㅠ 도트 친구</div>
<a class="get" href="{a}font/DotBuddyPixel.ttf" download>{t["get_font"]}</a>
<h3>{t["light"]}</h3><p class="note">{e(t["light_note"])}</p>
<p class="type light">{e(t["light_sample"])}</p>
<a class="get" href="{a}font/DotBuddyPixel-Light.ttf" download>{t["get_light"]}</a>
<h3>{t["dots"]}</h3><p class="note">{e(t["dots_note"])}</p>
<div class="axes"><label>{t["rond"]} <input type="range" id="rond" min="0" max="100" value="100"> <output for="rond">100</output></label><label>{t["wght"]} <input type="range" id="wght" min="100" max="900" step="50" value="900"> <output for="wght">900</output></label></div>
<div class="type dots"></div>
<code id="dots-css">font-variation-settings: "ROND" 100, "wght" 900;</code>
<a class="get" href="{a}font/DotBuddyDots.ttf" download>{t["get_dots"]}</a></section>
</main>
<footer>{e(t["foot"])} <a href="{lic}">CC BY-NC 4.0</a></footer>
<script>{KIT_JS}</script>
</body>
</html>
"""
