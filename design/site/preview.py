#!/usr/bin/env python3
"""Build all three sites from local checkouts and serve them together, the way https://dot-buddy.github.io/ has them.

    python3 design/site/preview.py [--app ../dot-buddy] [--pipden ../pipden] [--port 8000]

Standard library only. The home page's text goes through GitHub's Markdown API, so this needs a network connection.
"""
import argparse, functools, http.server, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--app", type=Path, default=ROOT.parent / "dot-buddy")
ap.add_argument("--pipden", type=Path, default=ROOT.parent / "pipden")
ap.add_argument("--port", type=int, default=8000)
ap.add_argument("--out", type=Path, help="build here and don't serve")
a = ap.parse_args()
out = (a.out or Path(tempfile.mkdtemp())).resolve()
# The home site first: each build empties its own folder, and the others sit inside it
for repo, sub in ((a.app, ""), (ROOT, "characters"), (a.pipden, "pipden")):
    subprocess.run([sys.executable, str(repo.resolve() / "scripts/site.py"), str(out / sub)], check=True, env={**os.environ, "CHARACTERS_SRC": str(ROOT)})
if not a.out:
    print(f"http://localhost:{a.port}/")
    http.server.ThreadingHTTPServer(("127.0.0.1", a.port), functools.partial(http.server.SimpleHTTPRequestHandler, directory=out)).serve_forever()
