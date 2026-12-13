#!/usr/bin/env python3
"""Import the four open-source games that sit next to Sunset Drive.

Downloaded at build time from their own repositories, the runnable files are
copied into play/<slug>/game/, the licence and the source link go next to them,
and a small stylesheet makes each game fill the frame it runs in. The catalogue
row comes from arcade_games/hosted_extra.json, so the page text lives in one
place.

    REPO_ROOT=/tmp/wt python3 .github/scripts/add_four.py
"""
import io
import json
import os
import pathlib
import re
import shutil
import tarfile
import urllib.request

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
PLAY = ROOT / "play"
TMP = pathlib.Path("/tmp/four")
EXTRA = {g["slug"]: g for g in json.loads(
    (ROOT / "arcade_games" / "hosted_extra.json").read_text(encoding="utf-8"))}

UPSTREAM = {
    "tower-ascent": ("jakesgordon/javascript-tower-platformer", "master"),
    "particle-lab": ("particle-clicker/particle-clicker", "master"),
    "watchtower": ("oldj/html5-tower-defense", "master"),
    "clumsy-bird": ("ellisonleao/clumsy-bird", "master"),
}

# Vendored so that nothing loads from a CDN while the game runs.
VENDOR = {
    "jquery": "https://ajax.googleapis.com/ajax/libs/jquery/2.1.1/jquery.min.js",
    "angular": "https://ajax.googleapis.com/ajax/libs/angularjs/1.3.0-beta.17/angular.min.js",
    "bootstrap": "https://maxcdn.bootstrapcdn.com/bootstrap/3.3.1/js/bootstrap.min.js",
}

SHELL = """<style>
/* arcade-shell: the game fills the frame, nothing scrolls, no debug chrome */
html,body{margin:0;padding:0;height:100%;width:100%;overflow:hidden;background:#04040c}
body{display:flex;align-items:center;justify-content:center}
canvas{max-width:100%;max-height:100%}
</style>
"""


def fetch(repo, branch):
    dst = TMP / repo.replace("/", "_")
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    url = "https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (repo, branch)
    with urllib.request.urlopen(url, timeout=600) as r:
        blob = r.read()
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as t:
        t.extractall(dst)
    return next(dst.iterdir())


def fresh(slug):
    dst = PLAY / slug / "game"
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    return dst


def licence(dst, slug):
    g = EXTRA[slug]
    (dst / "SOURCE.md").write_text(
        "# %s\n\nUpstream: %s (%s)\n\nLicence: %s. The full text is in LICENSE.txt "
        "next to this file.\n\nNothing loads from another site at run time: the play page "
        "frames this folder.\n" % (g["title"], g["repo"], g["author"], g["license"]),
        encoding="utf-8")


def prepare_tower_ascent(src, dst):
    """javascript-tower-platformer: a rotating tower, one level per file."""
    for name in ("js", "images", "levels"):
        shutil.copytree(src / name, dst / name)
    s = (src / "index.html").read_text(encoding="utf-8", errors="ignore")
    s = re.sub(r"<link[^>]*fonts\.googleapis[^>]*>", "", s)
    s = s.replace("</style>", """
    #tower{position:fixed;inset:0;margin:0;border:0;width:100vw;height:100vh}
    #canvas{width:100%;height:100%;display:block}
    #instructions{position:fixed;left:8px;bottom:6px;margin:0;color:#8a86ae;font-size:11px;z-index:5}
    .fpsmeter{display:none!important}
    </style>""", 1)
    s = s.replace("<head>", "<head>" + SHELL, 1)
    (dst / "index.html").write_text(s, encoding="utf-8")
    shutil.copy(src / "license", dst / "LICENSE.txt")


def prepare_particle_lab(src, dst):
    """particle-clicker: an Angular app; its three CDN scripts are vendored."""
    shutil.copytree(src, dst, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".git", "*.psd", "node_modules"))
    s = (dst / "index.html").read_text(encoding="utf-8", errors="ignore")
    s = re.sub(r"<!-- Google Analytics -->.*?<!-- End Google Analytics -->", "", s, flags=re.S)
    s = re.sub(r"<script>[\s\S]*?googletagmanager[\s\S]*?</script>", "", s)
    s = re.sub(r"<link[^>]*font-awesome[^>]*>", "", s)
    vendor = dst / "vendor"
    vendor.mkdir(exist_ok=True)
    for name, url in VENDOR.items():
        with urllib.request.urlopen(url, timeout=120) as r:
            (vendor / (name + ".min.js")).write_bytes(r.read())
    s = s.replace("//ajax.googleapis.com/ajax/libs/jquery/2.1.1/jquery.min.js",
                  "vendor/jquery.min.js")
    s = s.replace("//ajax.googleapis.com/ajax/libs/angularjs/1.3.0-beta.17/angular.min.js",
                  "vendor/angular.min.js")
    s = s.replace("//maxcdn.bootstrapcdn.com/bootstrap/3.3.1/js/bootstrap.min.js",
                  "vendor/bootstrap.min.js")
    s = s.replace("<head>", "<head>" + SHELL, 1)
    (dst / "index.html").write_text(s, encoding="utf-8")
    shutil.copy(src / "LICENSE", dst / "LICENSE.txt")


def prepare_watchtower(src, dst):
    """html5-tower-defense: the prebuilt English page, one canvas, no images."""
    shutil.copy(src / "build" / "td.html", dst / "index.html")
    shutil.copy(src / "build" / "td-pkg-en-min.js", dst / "td-pkg-en-min.js")
    s = (dst / "index.html").read_text(encoding="utf-8", errors="ignore")
    s = s.replace("td-pkg-zh-min.js", "td-pkg-en-min.js")
    s = re.sub(r"<h1>.*?</h1>", "", s, flags=re.S)
    s = s.replace("\u52a0\u8f7d\u4e2d...", "Loading...")
    s = s.replace("<head>", "<head>" + SHELL, 1)
    s = s.replace("</style>", """
    html,body{background:#0d2a3a}
    #wrapper{width:100vw;height:100vh;display:flex;align-items:center;justify-content:center}
    #td-wrapper{padding:0;background:none;text-align:center}
    #td-loading{color:#cfe8f5;font-style:normal}
    #td-board canvas{max-width:100vw;max-height:100vh;height:auto;border:0}
    #about{display:none}
    </style>""", 1)
    (dst / "index.html").write_text(s, encoding="utf-8")
    shutil.copy(src / "License.md", dst / "LICENSE.txt")


def prepare_clumsy_bird(src, dst):
    """clumsy-bird: a melonJS build, one canvas, all art in data/."""
    for name in ("build", "data", "js", "index.css"):
        p = src / name
        if p.is_dir():
            shutil.copytree(p, dst / name)
        elif p.exists():
            shutil.copy(p, dst / name)
    s = (src / "index.html").read_text(encoding="utf-8", errors="ignore")
    s = s.replace("<head>", "<head>" + SHELL, 1)
    s = s.replace("</style>", """
    #canvas{position:fixed;inset:0;width:100vw;height:100vh;margin:0;background:#4ec0c8}
    </style>""", 1)
    (dst / "index.html").write_text(s, encoding="utf-8")
    shutil.copy(src / "LICENSE.md", dst / "LICENSE.txt")


PREP = {
    "tower-ascent": prepare_tower_ascent,
    "particle-lab": prepare_particle_lab,
    "watchtower": prepare_watchtower,
    "clumsy-bird": prepare_clumsy_bird,
}


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    TMP.mkdir(parents=True, exist_ok=True)
    for slug, (repo, branch) in UPSTREAM.items():
        src = fetch(repo, branch)
        dst = fresh(slug)
        PREP[slug](src, dst)
        licence(dst, slug)
        g = EXTRA[slug]
        row = {"title": g["title"], "slug": slug, "url": "/play/%s/" % slug,
               "license": g["license"], "license_full": g["license"] + " - " + g["author"],
               "repo": g["repo"], "author": g["author"], "category": g["category"],
               "score": g["score"], "blurb": g["blurb"], "own": False}
        rows = [r for r in rows if r["slug"] != slug] + [row]
        print("imported", slug, "->", sum(1 for _ in dst.rglob("*")), "files")
    (PLAY / "games.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n",
                                     encoding="utf-8")
    print("games.json:", len(rows))


if __name__ == "__main__":
    main()
