"""The parts every page on https://dot-buddy.github.io/ shares, so they look the same and sit in the same place everywhere.

Three repositories build pages: dot-buddy/dot-buddy (home, events, guides, drawing), dot-buddy/characters (gallery, design kit)
and dot-buddy/pipden. Each one's scripts/site.py imports this file and writes only what is its own:

    shell.head(...)      title, description, language links, preview picture, styles
    shell.header(...)    the top bar: the apps, this app's own pages, language, GitHub, get the app
    shell.hero(...)      the opening of an app's page: name, headline, install command, picture
    shell.closing(...)   the band above the footer: the apps, and sponsoring
    shell.footer(...)    every page of every app, the same everywhere, then the page's own note

Pages made from Markdown files (a README, a change log) go through doc.py next to this file.
A page or an app is added in APPS, PAGES and MENU below, once. Links start with / because all three sites share one address;
design/site/preview.py puts them together locally. Standard library only.
"""
import html
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://dot-buddy.github.io"
SPONSOR = "https://github.com/sponsors/doldoldol21"

# id: (address in English, address in Korean, name in English, name in Korean)
APPS = {
    "dot-buddy": ("/", "/ko/", "Dot Buddy", "도트 친구"),
    "pipden": ("/pipden/", "/pipden/ko/", "pipden", "pipden"),
}
PAGES = {
    "characters": ("/characters/", "/characters/ko/", "Characters", "캐릭터"),
    "draw": ("/draw/", "/ko/draw/", "Draw", "그리기"),
    "events": ("/events/", "/ko/events/", "Events", "이벤트"),
    "design": ("/characters/design/", "/characters/ko/design/", "Design kit", "디자인 키트"),
    "notifications": ("/claude-code-notifications/", "/ko/claude-code-notifications/", "Claude Code notifications", "Claude Code 알림 받는 법"),
    "guide": ("/pipden/guide/", "/pipden/ko/guide/", "Guide", "사용법"),
    "changes": ("/pipden/changes/", "/pipden/ko/changes/", "What's new", "바뀐 점"),
}
# What the top bar shows beside the apps while you are in one of them. The footer has all of PAGES.
MENU = {"dot-buddy": ("characters", "draw", "events", "design"), "pipden": ("guide", "changes")}
FOOT = {"dot-buddy": (*MENU["dot-buddy"], "notifications"), "pipden": MENU["pipden"]}
ICONS = {"dot-buddy": "/docs/media/icon.png", "pipden": "/pipden/media/icon.png"}
ABOUT = {
    "dot-buddy": ("The pet that tells you when your agent is done.", "에이전트가 끝나면 알려 주는 펫이에요."),
    "pipden": ("Twenty tabs open, one of them waiting for you. See which.", "탭은 스무 개, 나를 기다리는 탭은 하나. 한눈에 찾아요."),
}
TEXT = {
    "en": dict(apps="Apps", pages="Pages", other="한국어", get="Get {}", copy="Copy", copied="Copied", command="Install command",
               more="From the same pixel world", both="Use both, and now and then your pet drops into pipden to say hello.",
               sponsor="Sponsor", sponsor_alt="Sponsor Dot Buddy and get supporter-only characters", about="About", help="Take part", report="Report a problem"),
    "ko": dict(apps="앱", pages="페이지", other="English", get="{} 받기", copy="복사", copied="복사했어요", command="설치 명령",
               more="같은 도트 세상에서 왔어요", both="둘 다 쓰면 펫이 가끔 pipden에 들러 인사해요.",
               sponsor="후원하기", sponsor_alt="도트 친구를 후원하면 후원자 전용 캐릭터를 드려요", about="소개", help="함께하기", report="문제 알리기"),
}


def _i(lang):
    return 1 if lang == "ko" else 0


def css():
    return (HERE.parent / "tokens/dist/dot-buddy.tokens.css").read_text(encoding="utf-8") + (HERE / "shell.css").read_text(encoding="utf-8")


def head(lang, title, desc, paths, image, css_extra="", app="dot-buddy"):
    """paths: this page's (English, Korean) addresses. image: the link preview, as a path or a full address."""
    e = html.escape
    image = image if image.startswith("http") else SITE + image
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{paths[_i(lang)]}">
<link rel="alternate" hreflang="en" href="{SITE}{paths[0]}">
<link rel="alternate" hreflang="ko" href="{SITE}{paths[1]}">
<link rel="alternate" hreflang="x-default" href="{SITE}{paths[0]}">
<link rel="icon" href="{ICONS[app]}">
<link rel="preload" href="/characters/design/font/DotBuddyPixel.woff2" as="font" type="font/woff2" crossorigin>
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{paths[_i(lang)]}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<style>
{css()}{css_extra}</style>"""


def header(lang, here, paths, github, app="dot-buddy"):
    """here: the id of this page in APPS or PAGES. app: the app it belongs to. github: where this page's source is."""
    t, i = TEXT[lang], _i(lang)
    now = lambda k: ' aria-current="page"' if k == here else ' aria-current="true"' if k == app else ""
    apps = "".join(f'<a href="{a[i]}"{now(k)}><img src="{ICONS[k]}" width="26" height="26" alt="">{a[2 + i]}</a>' for k, a in APPS.items())
    pages = "".join(f'<a href="{PAGES[k][i]}"{now(k)}>{PAGES[k][2 + i]}</a>' for k in MENU[app])
    other = "en" if lang == "ko" else "ko"
    return (f'<header class="db-top"><div><nav class="db-apps" aria-label="{t["apps"]}">{apps}</nav><nav aria-label="{APPS[app][2 + i]} {t["pages"]}">{pages}</nav>'
            f'<div class="db-side"><a href="{paths[1 - i]}" lang="{other}" hreflang="{other}">{t["other"]}</a><a href="{github}">GitHub</a>'
            f'<a class="db-btn" href="{APPS[app][i]}#get">{t["get"].format(APPS[app][2 + i])}</a></div></div></header>')


def hero(lang, app, headline, command, need, picture, lede=""):
    """headline, need and lede are HTML. picture is the <img> tag's attributes."""
    t, e = TEXT[lang], html.escape
    return f"""<section class="db-hero" id="get">
<p class="db-word"><img src="{ICONS[app]}" width="48" height="48" alt="">{APPS[app][2 + _i(lang)]}</p>
<h1>{headline}</h1>
{f'<p class="lede">{lede}</p>' if lede else ""}
<div class="db-cmd"><code tabindex="0" aria-label="{t["command"]}">{e(command)}</code><button class="db-btn" type="button" data-done="{t["copied"]}" aria-live="polite">{t["copy"]}</button></div>
<p class="db-need">{need}</p>
<img class="db-shot" {picture}>
</section>"""


def closing(lang):
    t, i, e = TEXT[lang], _i(lang), html.escape
    cards = "".join(f'<a href="{a[i]}"><img src="{ICONS[k]}" width="56" height="56" alt=""><span><b>{a[2 + i]}</b><span>{ABOUT[k][i]}</span></span></a>' for k, a in APPS.items())
    return (f'<aside class="db-more"><h2>{t["more"]}</h2><p>{t["both"]}</p><div class="db-cards">{cards}</div>'
            f'<a class="db-sponsor" href="{SPONSOR}"><img src="/docs/media/sponsor{".ko" if lang == "ko" else ""}.gif" width="560" height="128" alt="{e(t["sponsor_alt"])}" loading="lazy"></a></aside>')


def footer(lang, repo, note="", walker=True):
    """repo: owner/name, where problems with this page's subject are reported. note: the page's own small print, as HTML."""
    t, i = TEXT[lang], _i(lang)
    col = lambda name, links: f'<div><b>{name}</b><ul>{"".join(f"<li><a href={chr(34)}{u}{chr(34)}>{n}</a></li>" for u, n in links)}</ul></div>'
    of = lambda p: (p[i], p[2 + i])
    cols = ("".join(col(a[2 + i], [(a[i], t["about"])] + [of(PAGES[k]) for k in FOOT[app]]) for app, a in APPS.items())
            + col(t["help"], [("https://github.com/dot-buddy", "GitHub"), (f"https://github.com/{repo}/issues", t["report"]), (SPONSOR, t["sponsor"])]))
    copy = ("<script>for(const b of document.querySelectorAll('.db-cmd button')){const t=b.textContent,c=b.previousElementSibling;b.onclick=async()=>{"
            "try{await navigator.clipboard.writeText(c.textContent)}catch{const r=document.createRange();r.selectNodeContents(c);const s=getSelection();s.removeAllRanges();s.addRange(r);return}"
            "b.textContent=b.dataset.done;setTimeout(()=>b.textContent=t,1600)}}</script>")
    walk = '<script src="/docs/media/walker/walker.js" defer></script>' if walker else ""
    return f'<footer class="db-foot{" db-walk" if walker else ""}"><div><div class="db-cols">{cols}</div>{f"<p>{note}</p>" if note else ""}</div></footer>\n{copy}{walk}'
