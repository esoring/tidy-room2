"""Build the browser version of Tidy Room into build/site/.

    pip install pygbag
    python tools/build_web.py          (add --docs to also refresh docs/ for GitHub Pages)

The result is a plain folder of static files: open build/site/index.html
through any web server (for a quick local test:
`python -m http.server -d build/site 8000`, then visit http://127.0.0.1:8000/
-- use 127.0.0.1, not "localhost", which puts the runtime in developer mode).

Unlike a default pygbag build, everything the page needs ships inside the
folder (Python runtime, pygame, the package index), so it also works on hosts
that only allow a page to load its own files.
The runtime comes from the public pygame-web/archives repository on GitHub
and is downloaded once into build/runtime/.
"""
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
STAGE = BUILD / "stage" / "tidyroom"
RUNTIME = BUILD / "runtime"
SITE = BUILD / "site"

RAW = "https://raw.githubusercontent.com/pygame-web/archives/main/"
PYVER = "312"
CDN_FILES = [
    "0.9/default.tmpl", "0.9/pythons.js", "0.9/cpythonrc.py", "0.9/browserfs.min.js",
    "0.9/empty.html", "0.9/empty.ogg", "0.9/favicon.png", "0.9/vt.js", "0.9/vtx.js",
    "0.9/vt/xterm.js", "0.9/vt/xterm.css", "0.9/vt/xterm-addon-image.js",
    f"0.9/cpython{PYVER}/main.js", f"0.9/cpython{PYVER}/main.data", f"0.9/cpython{PYVER}/main.wasm",
    f"repo/index-090-cp{PYVER}.json", "repo/repodata.json",
    f"repo/cp{PYVER}/pygame_static-1.0-cp{PYVER}-cp{PYVER}-wasm32_bi_emscripten.whl",
]

# In Safari the start screen only unlocks on a mouse "click", which a hardware
# keyboard (or some trackpads) never sends. Any key press, tap or pointer press
# now counts too; listening in the capture phase means the canvas cannot swallow it.
START_UNLOCK = """    <script>
    (function () {
        function unlock() { if (window.MM && !window.MM.UME) window.MM.UME = 1; }
        ["keydown", "pointerdown", "mousedown", "touchend", "click"].forEach(function (ev) {
            window.addEventListener(ev, unlock, true);
        });
    })();
    </script>
"""

PYGPI_PATCH = '''
# Tidy Room: read the package index shipped next to the game instead of
# pygame-web.github.io, so the page works where other hosts are blocked.
try:
    import platform as _pf
    _here = str(_pf.window.location.href).split("#")[0].split("?")[0]
    os.environ["PYGPI"] = _here[: _here.rfind("/") + 1] + "cdn/repo/"
    del _here
except Exception as _e:
    print("PYGPI setup failed", _e)
'''


def fetch_runtime():
    for rel in CDN_FILES:
        dest = RUNTIME / rel
        if dest.exists() and dest.stat().st_size > 0:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        print("downloading", rel)
        with urllib.request.urlopen(RAW + rel) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f)


def replace_once(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f"build_web: could not patch {what} (pattern found {text.count(old)} times)")
    return text.replace(old, new)


def main():
    fetch_runtime()

    # 1. stage only the game sources and let pygbag pack them into an .apk
    shutil.rmtree(STAGE.parent, ignore_errors=True)
    STAGE.mkdir(parents=True)
    shutil.copy(ROOT / "main.py", STAGE / "main.py")
    shutil.copytree(ROOT / "tidyroom", STAGE / "tidyroom",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    subprocess.run([sys.executable, "-m", "pygbag", "--build",
                    "--template", str(RUNTIME / "0.9/default.tmpl"),
                    "--cdn", "cdn/", "--title", "Tidy Room",
                    "--width", "1200", "--height", "800", str(STAGE)], check=False)
    web = STAGE / "build" / "web"
    if not (web / "tidyroom.apk").exists():
        sys.exit("build_web: pygbag did not produce tidyroom.apk")

    # 2. assemble the site
    shutil.rmtree(SITE, ignore_errors=True)
    (SITE / "cdn").mkdir(parents=True)
    shutil.copy(web / "tidyroom.apk", SITE / "tidyroom.apk")
    for rel in CDN_FILES:
        if rel.endswith(".tmpl"):
            continue
        sub = rel.split("/", 1)[1] if rel.startswith("0.9/") else rel
        dest = SITE / "cdn" / sub
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(RUNTIME / rel, dest)

    # 3. patches: absolute runtime address, local package index
    html = (web / "index.html").read_text()
    html = replace_once(html, '    cdn : "cdn/",', '    cdn : new URL("cdn/", document.baseURI).href,', "index.html cdn")
    html = html.replace('    <link rel="prefetch" href="cdn/pythonrc.py">\n', "")
    # a doctype and a short description, which some page hosts require
    if not html.lstrip().lower().startswith("<!doctype"):
        html = "<!DOCTYPE html>\n" + html
    html = replace_once(html, "    <title>Tidy Room</title>\n",
                        "    <title>Tidy Room</title>\n" + START_UNLOCK, "title")
    html = replace_once(html, """        prompt = fnt.render("Ready to start !", True, "blue")
        pg_bar(track.len)
        screen.blit(prompt, ( marginx+ ux(80), marginy - uy(10) ) )""",
                        """        prompt = fnt.render("Tap to start", True, (74,43,62))
        pg_bar(track.len)
        screen.blit(prompt, ( marginx + (ux(.060) - prompt.get_width())//2, marginy - uy(5) ) )""", "start prompt")
    html = replace_once(html, "draw.rect(screen,(10,10,10),", "draw.rect(screen,(74,43,62),", "loading bar frame")
    html = replace_once(html, "draw.rect(screen,(0,255,0),", "draw.rect(screen,(255,200,61),", "loading bar")
    # one viewport rule (no zoom, use the whole screen) and the game's own background color
    html = replace_once(html, '    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
                              '    <meta name="viewport" content="height=device-height, initial-scale=1.0">\n',
                        '    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, '
                        'user-scalable=no">\n', "viewport")
    html = replace_once(html, 'platform.document.body.style.background = "#7f7f7f"',
                        'platform.document.body.style.background = "#ffc4ac"', "page background")
    html = replace_once(html, "background-color:powderblue;", "background-color:#ffc4ac;", "first background")
    (SITE / "index.html").write_text(html)

    rc = SITE / "cdn" / "cpythonrc.py"
    anchor = '    os.environ["APPDATA"] = home\n    del home\n'
    rc.write_text(replace_once(rc.read_text(), anchor, anchor + PYGPI_PATCH, "cpythonrc.py"))

    idx = SITE / "cdn" / "repo" / f"index-090-cp{PYVER}.json"
    data = json.loads(idx.read_text())
    data["-CDN-"] = "cdn/repo/"
    idx.write_text(json.dumps(data))

    if "--docs" in sys.argv:
        # GitHub Pages serves the docs/ folder of the main branch
        docs = ROOT / "docs"
        shutil.rmtree(docs, ignore_errors=True)
        shutil.copytree(SITE, docs)
        (docs / ".nojekyll").touch()
        print("copied to", docs)

    size = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    print(f"\nsite ready: {SITE}  ({size / 1e6:.1f} MB, {sum(1 for f in SITE.rglob('*') if f.is_file())} files)")


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
