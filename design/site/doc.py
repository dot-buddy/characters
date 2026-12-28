"""Pages made from a repository's Markdown files, for the scripts/site.py of any Dot Buddy site.

GitHub's own Markdown API renders the text, so a page reads like the file does on GitHub. GITHUB_TOKEN or GH_TOKEN is used when set
(otherwise anonymous, 60 requests an hour for one address). Standard library only.
"""
import html, json, os, posixpath, re, urllib.request

# A column to read, and a list of the sections beside it. Widths and colours come from the shell.
CSS = """
.doc { display: grid; grid-template-columns: minmax(0, 780px) minmax(0, 1fr); gap: 0 56px; }
.doc > article { min-width: 0; }
.doc h2 { margin: 56px 0 12px; }
.doc article > :first-child h2, .doc article > [lang] > :first-child h2, .doc article > h2:first-child { margin-top: 8px; }
.doc h3 { font-size: 19px; margin: 32px 0 8px; }
.doc thead:not(:has(th:not(:empty))) { display: none; }                /* a table whose header row is blank */
.db-hero + .doc { margin-top: 40px; }
.toc { font-size: 14px; } .toc ul { position: sticky; top: 88px; list-style: none; margin: 8px 0 0; padding: 0 0 0 16px; border-left: 1px solid var(--line); }
.toc a { display: block; padding: 4px 0; color: var(--muted); text-decoration: none; } .toc a:hover { color: var(--ink); }
@media (max-width: 900px) { .doc { grid-template-columns: minmax(0, 1fr); } .toc { display: none; } }
pre { background: var(--code); padding: 14px 16px; border-radius: 8px; overflow-x: auto; }
pre code, pre { font: 13.5px/1.55 ui-monospace, SFMono-Regular, Menlo, monospace; }
pre code { padding: 0; background: none; }
.pl-k { color: #cf222e; } .pl-s, .pl-pds { color: #0a3069; } .pl-c { color: var(--muted); } .pl-smi, .pl-v { color: #953800; } .pl-c1, .pl-en { color: #8250df; }
@media (prefers-color-scheme: dark) { .pl-k { color: #ff7b72; } .pl-s, .pl-pds { color: #a5d6ff; } .pl-smi, .pl-v { color: #ffa657; } .pl-c1, .pl-en { color: #d2a8ff; } }
table { display: block; overflow-x: auto; border-collapse: collapse; margin: 16px 0; }
th, td { border: 1px solid var(--line); padding: 6px 12px; vertical-align: top; text-align: left; }
th { background: var(--code); }
blockquote { margin: 16px 0; padding: 0 16px; color: var(--muted); border-left: 3px solid var(--line); }
.markdown-alert { border-left: 3px solid var(--accent); padding: 4px 16px; margin: 16px 0; }
.markdown-alert-title { font-weight: 600; }
details { margin: 12px 0; }
"""


def render(md: str, repo: str) -> str:
    req = urllib.request.Request("https://api.github.com/markdown", method="POST",
                                 data=json.dumps({"text": md, "mode": "gfm", "context": repo}).encode(),
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "dot-buddy-site"})
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode()


def slug(text: str, seen: dict) -> str:
    """GitHub's heading anchor: lower case, drop punctuation, spaces to hyphens, -1, -2 … for repeats."""
    s = re.sub(r"[^\w\- ]", "", html.unescape(re.sub(r"<[^>]+>", "", text)).strip().lower()).replace(" ", "-")
    n = seen.get(s, 0); seen[s] = n + 1
    return s if n == 0 else f"{s}-{n}"


def body(md: str, repo: str, src: str, media: str, pages: dict) -> str:
    """The Markdown as HTML, with its links made to work on the site. src: the file's path in the repo (links are relative to it).
    media: the address docs/media/ has on the site. pages: files that are pages on the site too, with their addresses."""
    seen: dict = {}
    out = re.sub(r"<(h[1-6])([^>]*)>(.*?)</\1>",
                 lambda m: f'<{m[1]}{m[2]} id="{slug(m[3], seen)}">{m[3]}</{m[1]}>', render(md, repo), flags=re.S)
    # Images are wrapped in a link to the image file itself; keep just the image
    out = re.sub(r'<a target="_blank" rel="noopener noreferrer" href="[^"]*"><img ([^>]*)></a>', r"<img \1>", out)
    # GitHub's renderer marks every outside link nofollow; our own pages should count as links
    out = re.sub(r'(<a href="https://dot-buddy\.github\.io/[^"]*") rel="nofollow"', r"\1", out)

    def url(m):
        attr, u = m[1], m[2]
        if re.match(r"^(https?:|mailto:|#)", u):
            return m[0]
        path, _, frag = u.partition("#")
        frag = "#" + frag if frag else ""
        path = posixpath.normpath(posixpath.join(posixpath.dirname(src), path)) + ("/" if path.endswith("/") else "")
        if path in pages:
            return f'{attr}="{pages[path]}{frag}"'
        if path.startswith("docs/media/"):
            return f'{attr}="{media}{path[len("docs/media/"):]}"'
        kind = "tree" if path.endswith("/") or "." not in path.rsplit("/", 1)[-1] else "blob"
        return f'{attr}="https://github.com/{repo}/{kind}/main/{path}{frag}"'
    return re.sub(r'\b(href|src)="([^"]*)"', url, out)


def toc(body: str, lang: str) -> str:
    items = re.findall(r'<h2[^>]* id="([^"]+)"[^>]*>(.*?)</h2>', body, re.S)
    if len(items) < 3:
        return ""
    links = "".join(f'<li><a href="#{i}">{re.sub("<[^>]+>", "", h).strip()}</a></li>' for i, h in items)
    return f'<nav class="toc" aria-label="{"이 페이지에서" if lang == "ko" else "On this page"}"><ul>{links}</ul></nav>'


def article(content: str, lang: str, contents: bool = True) -> str:
    return f'<div class="doc"><article>\n{content}\n</article>{toc(content, lang) if contents else ""}</div>'
