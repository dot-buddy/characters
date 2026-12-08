"""The design kit page of the gallery site (/design/ and /ko/design/), built by site.py from design/kit.json.

write_kit copies the kit files to <site>/design/ and zips them (dot-buddy-design-kit.zip, with the README and license);
design_page writes one page per language. Standard library only.
"""
import html, json, shutil, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "design"
ZIP = "dot-buddy-design-kit.zip"
PARTS = ("mascot", "svg", "sticker", "emoji", "hat", "font")

TEXT = {
    "en": dict(title="Dot Buddy design kit", lede="Pictures and a font to make your own Dot Buddy things: emoji for your team chat, stickers, wallpapers.",
               license='Free for your own use with credit to Dot Buddy. Selling anything made with it needs permission first (<a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>, <a href="{license}">details</a>).',
               zip="Download everything (zip)", gallery="Characters", other="한국어", dl="Download Dot Buddy, free for macOS 13 or later",
               mascot="Pip, the mascot", mascot_note="Pip drawn large, 64×64 dots, with seven faces. Click a face to download its SVG.",
               faces={"": "smile", "happy": "happy", "surprised": "surprised", "wink": "wink", "sleepy": "sleepy", "dizzy": "dizzy", "cheer": "cheer"},
               chars="Characters", chars_note="SVG with one square per dot, so it stays sharp at any size. Click a pose to download it.",
               emoji="Emoji", emoji_note="128×128 for Slack and Discord. Click one to download it.",
               bubble="Bubble emoji", bubble_note="The little pictures Dot Buddy puts in its speech bubbles, 128×128. The faces come in each buddy's colours.",
               stickers="Stickers", stickers_note="Die-cut stickers with a white margin around the drawing.",
               hats="Hats", hats_note="The party hat and the Santa hat the app puts on for special days.",
               font="Dot Buddy Pixel", font_note="A chunky pixel font (draft): capital letters, digits, a few marks and the 2,350 common Korean syllables (KS X 1001). Lowercase letters type capitals.",
               try_="Type to try", sample="Hello, buddy! 오늘도 수고했어요", get_font="Download the font (TTF)", moves="Move",
               poses={"": "standing", "happy": "happy", "cheer": "cheer", "sleep": "sleep", "wave": "wave"},
               move={"wave": "Wave", "cheer": "Cheer", "party": "Party", "shy": "Shy", "dizzy": "Dizzy", "sleep": "Sleep"},
               party="party hat", santa="Santa hat", sticker="sticker",
               foot="The characters are the app's seven built-ins and the official packs. Packs by other artists are not part of the kit."),
    "ko": dict(title="도트 친구 디자인 키트", lede="도트 친구로 내 물건을 만들 때 쓰는 그림과 폰트예요. 팀 채팅 이모지, 스티커, 배경화면에 써 보세요.",
               license='출처(Dot Buddy)를 밝히면 개인 용도로 자유롭게 쓸 수 있어요. 만든 물건을 팔려면 먼저 허락을 받아 주세요 (<a href="https://creativecommons.org/licenses/by-nc/4.0/deed.ko">CC BY-NC 4.0</a>, <a href="{license}">자세히</a>).',
               zip="전체 받기 (zip)", gallery="캐릭터", other="English", dl="도트 친구 다운로드, macOS 13 이상 무료",
               mascot="마스코트 핍", mascot_note="핍을 64×64 도트로 크게 그리고 표정 일곱 가지를 담았어요. 표정 이름을 누르면 SVG가 받아져요.",
               faces={"": "웃음", "happy": "기쁨", "surprised": "놀람", "wink": "윙크", "sleepy": "졸림", "dizzy": "어지러움", "cheer": "응원"},
               chars="캐릭터", chars_note="도트 하나가 사각형 하나인 SVG라 크게 뽑아도 선명해요. 자세 이름을 누르면 받아져요.",
               emoji="이모지", emoji_note="Slack·Discord 규격 128×128이에요. 누르면 받아져요.",
               bubble="말풍선 이모지", bubble_note="도트 친구가 말풍선에 띄우는 작은 그림이에요. 128×128이고, 얼굴은 버디마다 제 색이에요.",
               stickers="스티커", stickers_note="그림 둘레에 흰 테두리를 두른 칼선 스티커예요.",
               hats="모자", hats_note="앱이 특별한 날에 씌워 주는 파티 모자와 산타 모자예요.",
               font="Dot Buddy Pixel", font_note="굵은 픽셀 폰트 시안이에요. 영문 대문자·숫자·기호와 자주 쓰는 한글 2,350자(KS X 1001)가 들어 있어요. 영문 소문자는 대문자로 나와요.",
               try_="입력해 보기", sample="안녕, 버디! 오늘도 수고했어요 12:30", get_font="폰트 받기 (TTF)", moves="동작",
               poses={"": "서 있기", "happy": "기뻐함", "cheer": "응원", "sleep": "잠", "wave": "손 흔들기"},
               move={"wave": "손 흔들기", "cheer": "응원", "party": "파티", "shy": "부끄", "dizzy": "어질", "sleep": "잠"},
               party="파티 모자", santa="산타 모자", sticker="스티커",
               foot="앱 기본 캐릭터 7종과 공식 팩으로 만들었어요. 다른 작가의 팩은 키트에 넣지 않았어요."),
}

KIT_CSS = """
@font-face { font-family: "Dot Buddy Pixel"; src: url("{font}") format("truetype"); font-display: swap; }
.px { image-rendering: pixelated; }
.mascot { display: block; width: 100%; max-width: 592px; height: auto; border-radius: 12px; margin-bottom: 10px; }
html:lang(ko) body { word-break: keep-all; }
.kit-top { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 16px; margin: 0 0 8px; }
.kit-top .get { font-size: 15px; font-weight: 600; text-decoration: none; color: #fff; background: #1f2328; padding: 8px 14px; border-radius: 8px; }
@media (prefers-color-scheme: dark) { .kit-top .get, .font .get { background: #e6e8eb; color: #111316; } }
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
.moves button[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); font-weight: 600; }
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
.font { display: grid; gap: 12px; }
.font label { font-size: 14px; color: var(--muted); }
.font input { font: inherit; padding: 8px 12px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--fg); max-width: 420px; width: 100%; }
.type { font-family: "Dot Buddy Pixel", ui-monospace, monospace; line-height: 1.2; overflow-wrap: anywhere; }
.type.s1 { font-size: 16px; } .type.s2 { font-size: 32px; } .type.s3 { font-size: clamp(36px, 8vw, 64px); color: var(--accent); }
.type.set { font-size: 22px; color: var(--muted); }
.font .get { justify-self: start; font-size: 14px; font-weight: 600; text-decoration: none; color: #fff; background: #1f2328; padding: 6px 12px; border-radius: 8px; }
"""

KIT_JS = """
const grid = document.getElementById('emoji'), moves = document.getElementById('moves');
const show = m => {
  for (const a of grid.querySelectorAll('a')) { const f = `${a.dataset.id}-${m}.gif`, i = a.querySelector('img'); a.href = a.dataset.base + f; a.setAttribute('download', f); i.src = a.dataset.base + f; a.querySelector('span').textContent = `:${a.dataset.id}-${m}:`; }
  for (const b of moves.children) b.setAttribute('aria-pressed', b.dataset.m === m);
};
moves.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(b.dataset.m); });
const t = document.getElementById('try'), outs = document.querySelectorAll('.type:not(.set)');
const sync = () => outs.forEach(o => o.textContent = t.value || 'DOT BUDDY');
t.addEventListener('input', sync); sync();
"""


def write_kit(out):
    """Copy the kit to <out>/design/ and zip it. Returns kit.json, or None when there is no kit."""
    if not (KIT / "kit.json").exists():
        return None
    dst = out / "design"
    for part in PARTS:
        shutil.copytree(KIT / part, dst / part)
    with zipfile.ZipFile(dst / ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in ["README.md", "LICENSE.md"] + sorted(str(p.relative_to(KIT)) for part in PARTS for p in (KIT / part).rglob("*") if p.is_file()):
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
    hats = "".join(f'<div><img class="px" src="{a}hat/{c["id"]}-party.png" alt="{name(c)} {t["party"]}" loading="lazy">'
                   f'<img class="px" src="{a}hat/{c["id"]}-santa.png" alt="{name(c)} {t["santa"]}" loading="lazy"></div>' for c in chars if c.get("hats"))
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
<style>{css}{KIT_CSS.replace("{font}", a + "font/DotBuddyPixel.ttf")}</style>
</head>
<body>
<header>
  <a class="name" href="../"><img src="{icon}" alt="">{t["title"]}</a>
  <nav><a href="../">{t["gallery"]}</a><a href="{other}">{t["other"]}</a><a class="long" href="{app}">Dot Buddy</a><a href="https://github.com/{repo}/tree/main/design">GitHub</a></nav>
</header>
<main>
<h1>{t["title"]}</h1>
<p class="lede">{e(t["lede"])}</p>
<p class="lic">{t["license"].format(license=lic)}</p>
<div class="ctas"><a class="dl" href="{app}"><img src="{root}{"download.ko.gif" if lang == "ko" else "download.gif"}" width="382" height="172" alt="{e(t["dl"])}"></a></div>
<div class="kit-top"><a class="get" href="{a}dot-buddy-design-kit.zip" download>{t["zip"]}</a></div>

<section class="kit" id="mascot"><h2>{t["mascot"]}</h2><p class="note">{e(t["mascot_note"])}</p>
<img class="px mascot" src="{a}mascot/pip-faces.png" alt="{e(t["mascot"])}" width="592" height="304" loading="lazy">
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

<section class="kit font" id="font"><h2>{t["font"]}</h2><p class="note">{e(t["font_note"])}</p>
<label for="try">{t["try_"]}</label><input id="try" value="{e(t["sample"])}" maxlength="60" autocomplete="off">
<div class="type s1" aria-live="polite"></div><div class="type s2"></div><div class="type s3"></div>
<div class="type set">ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789 !?.,:-+&amp;'·()/~ ♥<br>가나다라마바사아자차카타파하 ㅋㅋㅋ ㅠㅠ 도트 친구</div>
<a class="get" href="{a}font/DotBuddyPixel.ttf" download>{t["get_font"]}</a></section>
</main>
<footer>{e(t["foot"])} <a href="{lic}">CC BY-NC 4.0</a></footer>
<script>{KIT_JS}</script>
</body>
</html>
"""
