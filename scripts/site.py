#!/usr/bin/env python3
"""Build the gallery site (GitHub Pages) from packs/index.json.

    python3 scripts/site.py [out_dir]      # default _site

One page in English (/) and one in Korean (/ko/). Each pack gets its preview and a zip of its files
(<id>.zip, one folder inside) that people can drop on their pet to install. Below the gallery, a showcase of the
supporter-only characters (supporters/index.json + previews; their packs are not here, they go to sponsors).
The design kit (design/) gets its own page in both languages (scripts/design_page.py). CI runs this after the gallery
is updated on main (.github/workflows/packs.yml). The top bar, the closing band, the footer and the base styles are
design/site/shell.py, shared with the other Dot Buddy sites. Standard library only.
"""
import html, json, os, shutil, sys, zipfile
sys.path[:0] = [os.path.dirname(os.path.realpath(__file__)), os.path.join(os.path.dirname(os.path.realpath(__file__)), "../design/site")]
import shell
from design_page import design_page, write_kit
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "dot-buddy/characters"
SITE = "https://dot-buddy.github.io/characters/"

TEXT = {
    "en": dict(title="Dot Buddy characters", lede="Characters people drew for Dot Buddy, the pixel desktop pet that tells you when your coding agent is done.",
               how="In the app: right-click the pet → Character → <b>More Characters…</b>, or download a zip here and drop it on your pet.",
               search="Search", by="by", fan="Fan art of {}", get="Download zip", add="Add your character",
               draw="Not here yet? Draw it.", draw_note="Color a few squares in your browser and watch it walk.", draw_go="Draw a buddy", count="{} characters", empty="No match", report="Report a character",
               like="Like it on GitHub (❤️ or 👍)", official="Official: drawn by the Dot Buddy team", newest="Newest", popular="Most liked", sort="Sort",
               sup="Supporter characters",
               sup_lede="Made only for sponsors. Sponsor Dot Buddy and you get all of them, and new ones show up for you first.",
               sup_tag="Supporters only", sup_get="Sponsor to get", foot="Each character keeps the license its author chose. The original characters behind fan art belong to their owners."),
    "ko": dict(title="도트 친구 캐릭터", lede="코딩 에이전트가 끝나면 알려 주는 맥 바탕화면 도트 펫, 도트 친구에 쓸 수 있게 사람들이 그린 캐릭터예요.",
               how="앱에서 펫을 오른쪽 클릭 → 캐릭터 → <b>다른 캐릭터 받기…</b> 로 받거나, 여기서 zip 을 받아 펫에 끌어다 놓아도 돼요.",
               search="검색", by="그린 사람", fan="팬아트 · 원작 {}", get="zip 받기", add="내 캐릭터 올리기",
               draw="찾는 친구가 없으면 직접 그려요.", draw_note="브라우저에서 칸을 색칠하면 바로 걸어 다녀요.", draw_go="그리러 가기", count="캐릭터 {}개", empty="맞는 캐릭터가 없어요", report="캐릭터 신고",
               like="GitHub에서 좋아요 누르기 (❤️ 또는 👍)", official="공식: 도트 친구 팀이 그린 캐릭터", newest="최신순", popular="인기순", sort="정렬",
               sup="후원자 캐릭터",
               sup_lede="후원해 주신 분들께만 드리는 캐릭터예요. 후원하시면 전부 받을 수 있고, 새 캐릭터도 가장 먼저 받아요.",
               sup_tag="후원자 전용", sup_get="후원하고 받기", foot="캐릭터마다 그린 사람이 고른 라이선스를 따라요. 팬아트의 원작 캐릭터 권리는 원작자에게 있어요."),
}

CSS = """
.how { margin: 0 0 24px; max-width: 680px; }
.bar { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin: 0 0 20px; }
.bar input { flex: 1 1 240px; max-width: 360px; font: inherit; padding: 8px 12px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--fg); }
.bar .count { color: var(--muted); font-size: 14px; }
.bar .add { margin-left: auto; font-size: 14px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px; }
.card { display: flex; flex-direction: column; background: var(--card); border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
.card .pic { background: var(--chip); }
.card .pic img { display: block; width: 100%; height: auto; image-rendering: pixelated; }
.card .body { padding: 12px 14px 14px; display: flex; flex-direction: column; gap: 4px; flex: 1; }
.card h2 { font: 600 17px/1.5 -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Segoe UI", "Noto Sans KR", sans-serif; margin: 0; }
.card h2 .official { display: inline-flex; vertical-align: -2px; margin-left: 4px; }
.card h2 .official svg { width: 16px; height: 16px; }
.card .meta { color: var(--muted); font-size: 13px; }
.card .fan { font-size: 12px; color: var(--muted); border: 1px solid var(--line); border-radius: 999px; padding: 1px 8px; align-self: flex-start; }
.card p { margin: 4px 0 8px; font-size: 14px; }
.card .acts { margin-top: auto; display: flex; align-items: center; gap: 12px; }
.card .like { font-size: 14px; color: var(--muted); text-decoration: none; padding: 6px 4px; }
.card .like:hover { color: var(--accent); }
.card .like:focus-visible, .bar select:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.bar select { font: inherit; font-size: 14px; padding: 6px 8px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--fg); }
.card .get { align-self: flex-start; font-size: 14px; font-weight: 600; text-decoration: none; color: var(--btn-ink); background: var(--btn); padding: 6px 12px; border-radius: 8px; }
.card .get:focus-visible, .bar input:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.empty { color: var(--muted); }
.showcase { margin: 56px 0 0; padding: 24px 0 0; border-top: 1px solid var(--line); scroll-margin-top: 64px; }
.showcase .grid { grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); }
.card .tag { font-size: 12px; color: var(--ink); border: 1px solid var(--accent); border-radius: 999px; padding: 1px 8px; align-self: flex-start; }
.draw { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; margin: 20px 0 0; padding: 16px 18px; background: var(--chip); border-radius: 12px; }
.draw b { color: var(--ink); } .draw span { flex: 1 1 280px; color: var(--muted); font-size: 15px; }
"""

JS = """
const grid = document.getElementById('packs'), q = document.getElementById('q'), cards = [...grid.querySelectorAll('.card')], count = document.getElementById('count'), empty = document.getElementById('empty');
const sort = document.getElementById('sort');
sort.addEventListener('change', () => {
  const by = sort.value === 'popular' ? (a, b) => (b.dataset.likes - a.dataset.likes) || b.dataset.added.localeCompare(a.dataset.added) : (a, b) => b.dataset.added.localeCompare(a.dataset.added);
  for (const c of [...cards].sort(by)) grid.appendChild(c);
});
q.addEventListener('input', () => {
  const t = q.value.trim().toLowerCase(); let n = 0;
  for (const c of cards) { const on = !t || c.dataset.text.includes(t); c.hidden = !on; n += on; }
  count.textContent = count.dataset.fmt.replace('{}', n); empty.hidden = n > 0;
});
// The like counts in the page come from the last site build (once a day). Ask GitHub for the live count, so a like shows
// as soon as the page is opened again. Without a token GitHub only gives the totals per emoji (the list of who reacted
// needs a token), so ❤️ + 👍 here; the daily count counts a person who left both once. Without a token GitHub allows
// 60 requests an hour per visitor, so answers are kept for five minutes.
for (const a of document.querySelectorAll('a.like')) {
  const m = a.href.match(/github\\.com\\/([^/]+\\/[^/]+)\\/discussions\\/(\\d+)/); if (!m) continue;
  const show = n => { a.lastChild.textContent = '♥ ' + n; a.setAttribute('aria-label', a.title + ': ' + n); const c = a.closest('.card'); if (c) c.dataset.likes = n; };
  const key = 'likes:' + m[2];
  try { const s = JSON.parse(sessionStorage.getItem(key) || 'null'); if (s && Date.now() - s.t < 300000) { show(s.n); continue; } } catch (e) {}
  fetch(`https://api.github.com/repos/${m[1]}/discussions/${m[2]}`, { headers: { Accept: 'application/vnd.github+json' } })
    .then(r => r.ok ? r.json() : Promise.reject(r.status))
    .then(d => {
      const n = (d.reactions && (d.reactions.heart || 0) + (d.reactions['+1'] || 0)) || 0;
      show(n); try { sessionStorage.setItem(key, JSON.stringify({ n, t: Date.now() })); } catch (e) {}
    }).catch(() => {});
}
"""


def showcase(lang, sups, prefix):
    """Supporter-only characters: preview, name and line, and the way to get them (sponsoring), no download."""
    if not sups:
        return ""
    t, e = TEXT[lang], html.escape
    cards = []
    for c in sups:
        name = c["names"].get(lang) or c["names"]["en"]
        about = c.get("descriptions", {}).get(lang) or c.get("description", "")
        cards.append(f'<article class="card"><div class="pic"><img src="{prefix}supporters/{e(c["id"])}.gif" alt="{e(name)}" loading="lazy"></div>'
                     f'<div class="body"><h2>{e(name)}</h2><span class="tag">{t["sup_tag"]}</span><p>{e(about)}</p>'
                     f'<div class="acts"><a class="get" href="{shell.SPONSOR}">{t["sup_get"]}</a></div></div></article>')
    return (f'<section class="showcase" id="supporters"><h2>{t["sup"]}</h2><p class="lede">{e(t["sup_lede"])}</p>'
            f'<div class="grid">\n{chr(10).join(cards)}\n</div></section>')


def page(lang, packs, prefix, sups=()):
    t, e = TEXT[lang], html.escape
    mark = (ROOT / "site" / "official.svg").read_text(encoding="utf-8").replace("<title>Official</title>", "")   # the pixel check (title comes from the span)
    cards = []
    for p in packs:
        name = p.get("names", {}).get(lang) or p.get("names", {}).get("en") or p["name"]
        about = p.get("descriptions", {}).get(lang) or p.get("description", "")
        text = " ".join([name, p["name"], p["author"], p.get("description", ""), p.get("based_on", "")] + list(p.get("names", {}).values()) + list(p.get("descriptions", {}).values())).lower()
        pic = f'<img src="{prefix}packs/{e(p["id"])}/preview.gif" alt="{e(name)}" loading="lazy">' if p.get("preview") else ""
        fan = f'<span class="fan">{e(t["fan"].format(p["based_on"]))}</span>' if p.get("based_on") else ""
        desc = f'<p>{e(about)}</p>' if about else ""
        badge = f'<span class="official" role="img" title="{e(t["official"])}" aria-label="{e(t["official"])}">{mark}</span>' if p.get("official") else ""
        disc = p.get("discussion", "")
        like = (f'<a class="like" href="{e(disc)}" title="{e(t["like"])}" aria-label="{e(t["like"])}: {int(p.get("likes", 0))}">♥ {int(p.get("likes", 0))}</a>'
                if disc.startswith(f"https://github.com/{REPO}/discussions/") else "")
        cards.append(f'<article class="card" data-text="{e(text)}" data-added="{e(p.get("added", ""))}" data-likes="{int(p.get("likes", 0))}"><div class="pic">{pic}</div><div class="body"><h2>{e(name)}{badge}</h2>'
                     f'<div class="meta">{t["by"]} <a href="https://github.com/{e(p["author"])}">@{e(p["author"])}</a> · {e(p["license"])}</div>{fan}{desc}'
                     f'<div class="acts"><a class="get" href="{prefix}{e(p["id"])}.zip" download>{t["get"]}</a>{like}</div></div></article>')
    paths = shell.PAGES["characters"][:2]
    note = f'{t["foot"]} <a href="https://github.com/{REPO}/issues/new?template=report_character.yml">{t["report"]}</a>'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
{shell.head(lang, t["title"], t["lede"], paths, SITE + "social-preview.png", CSS)}
</head>
<body>
{shell.header(lang, "characters", paths, f"https://github.com/{REPO}")}
<main>
<h1>{t["title"]}</h1>
<p class="lede">{e(t["lede"])}</p>
<p class="how">{t["how"]}</p>
<div class="bar">
  <input id="q" type="search" placeholder="{t["search"]}" aria-label="{t["search"]}">
  <span class="count" id="count" data-fmt="{t["count"]}">{t["count"].format(len(packs))}</span>
  <select id="sort" aria-label="{t["sort"]}"><option value="newest">{t["newest"]}</option><option value="popular">{t["popular"]}</option></select>
  <a class="add" href="https://github.com/{REPO}/blob/main/{"README.ko.md" if lang == "ko" else "README.md"}#{"내-캐릭터-올리기" if lang == "ko" else "share-your-character"}">{t["add"]}</a>
</div>
<div class="grid" id="packs">
{chr(10).join(cards)}
</div>
<p class="empty" id="empty" hidden>{t["empty"]}</p>
<div class="draw"><span><b>{t["draw"]}</b> {t["draw_note"]}</span><a class="db-btn" href="{shell.PAGES["draw"][1 if lang == "ko" else 0]}">{t["draw_go"]}</a></div>
{showcase(lang, sups, prefix)}
</main>
{shell.closing(lang)}
{shell.footer(lang, REPO, note)}
<script>{JS}</script>
</body>
</html>
"""


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "_site").resolve()
    if out.exists():
        shutil.rmtree(out)
    (out / "ko").mkdir(parents=True)
    packs = json.load(open(ROOT / "packs" / "index.json", encoding="utf-8"))["packs"]
    packs = sorted(packs, key=lambda p: p.get("added", ""), reverse=True)            # newest first (ties keep the index's order)
    for p in packs:
        src = ROOT / "packs" / p["id"]
        if p.get("preview"):
            (out / "packs" / p["id"]).mkdir(parents=True, exist_ok=True)
            shutil.copy(src / "preview.gif", out / "packs" / p["id"] / "preview.gif")
        with zipfile.ZipFile(out / f'{p["id"]}.zip', "w", zipfile.ZIP_DEFLATED) as z:   # only the files the index lists (what the app would install)
            for f in p["files"]:
                z.write(src / f["name"], f'{p["id"]}/{f["name"]}')
    sf = ROOT / "supporters" / "index.json"
    sups = json.load(open(sf, encoding="utf-8"))["characters"] if sf.exists() else []
    if sups:
        (out / "supporters").mkdir()
        for c in sups:
            shutil.copy(ROOT / "supporters" / f'{c["id"]}.gif', out / "supporters" / f'{c["id"]}.gif')
    (out / "index.html").write_text(page("en", packs, "", sups))
    (out / "ko" / "index.html").write_text(page("ko", packs, "../", sups))
    for f in sorted((ROOT / "site").glob("*")):                                       # files served as they are (the Search Console check, the social preview image)
        if f.is_file():
            shutil.copy(f, out / f.name)
    kit = write_kit(out)                                                                # the design kit page (design/), if the kit is there
    if kit:
        (out / "design" / "index.html").write_text(design_page("en", kit, CSS, REPO, SITE))
        (out / "ko" / "design").mkdir(parents=True)
        (out / "ko" / "design" / "index.html").write_text(design_page("ko", kit, CSS, REPO, SITE))
    today = date.today().isoformat()
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in ["", "ko/"] + (["design/", "ko/design/"] if kit else []))
                                     + "</urlset>\n")
    print(f"site: {out} ({len(packs)} packs)")


if __name__ == "__main__":
    main()
