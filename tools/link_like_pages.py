#!/usr/bin/env python3
"""Link the "games like ..." pages and the game pages to each other.

* Every game page gets a small panel with links to the "games like ..."
  pages that include that game (English and Arabic pages).
* Both home pages get one block with links to every like page.

The blocks sit between <!--like-links--> and <!--/like-links-->, so a second
run replaces them instead of adding more. Run it after build_like_pages.py:

    python3 tools/link_like_pages.py
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_like_pages as B  # noqa: E402

PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
START, END = "<!--like-links-->", "<!--/like-links-->"

HEAD = {
    "en": ("Games like these", "Games like the classics"),
    "ar": ("صفحات مشابهة", "ألعاب مثل الألعاب المشهورة"),
}
ANCHOR = {
    "en": ["<h2>Read more</h2>", "<h2>More from the studio</h2>", '<section class="panel" id="reviews">'],
    "ar": ["<h2>مقالات ذات صلة</h2>", '<section class="panel" id="reviews">'],
}
HOME = {"en": ROOT / "index.html", "ar": ROOT / "ar" / "index.html"}


def strip(text):
    return re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S)


def label(word, lang):
    return word[0].upper() + word[1:] if lang == "en" else word


def insert_before(text, anchors, block):
    for anchor in anchors:
        i = text.find(anchor)
        if i < 0:
            continue
        j = i if anchor.startswith("<section") else text.rfind("<section", 0, i)
        if j < 0:
            continue
        return text[:j] + block + text[j:]
    return None


def game_pages():
    by_game = {}
    for slug, topic in B.TOPICS.items():
        for g in topic["games"]:
            by_game.setdefault(g, []).append(slug)
    changed = 0
    for g, slugs in sorted(by_game.items()):
        slugs = [s for s in slugs if s.startswith("games-like-")]
        if not slugs:
            continue
        for lang, folder in (("en", PLAY), ("ar", AR)):
            path = folder / g / "index.html"
            if not path.exists():
                print("skip (no page):", g, lang)
                continue
            old = path.read_text(encoding="utf-8")
            text = strip(old)
            base = "/play/" if lang == "en" else "/ar/play/"
            links = "".join(
                '<li><a href="%s%s/">%s</a></li>'
                % (base, s, html.escape(label(B.TOPICS[s][lang]["word"], lang)))
                for s in slugs)
            block = ('%s<section class="panel"><h2>%s</h2><ul>%s</ul></section>%s'
                     % (START, html.escape(HEAD[lang][0]), links, END))
            if START in old:
                # Replace the panel where it already sits, so no page moves.
                new = re.sub(re.escape(START) + r".*?" + re.escape(END),
                             lambda m: block, old, count=1, flags=re.S)
            else:
                new = insert_before(text, ANCHOR[lang], block + "\n")
            if new is None:
                print("skip (no anchor):", g, lang)
                continue
            if new != old:
                path.write_text(new, encoding="utf-8")
                changed += 1
    print("game pages updated:", changed, "of", len(by_game) * 2)


def home_pages():
    for lang, path in HOME.items():
        text = strip(path.read_text(encoding="utf-8"))
        base = "/play/" if lang == "en" else "/ar/play/"
        links = " · ".join(
            '<a class="link" href="%s%s/">%s</a>'
            % (base, s, html.escape(label(t[lang]["word"], lang)))
            for s, t in B.TOPICS.items())
        if lang == "en":
            intro = "Free browser versions of the games people search for: "
        else:
            intro = "نسخ مجانية في المتصفح للألعاب التي يبحث عنها الناس: "
        block = ('%s<section class="blk" id="like-games"><div class="wrap">\n'
                 '<h2 class="sec">%s</h2>\n'
                 '<p class="sec">%s%s</p>\n'
                 '</div></section>%s\n'
                 % (START, html.escape(HEAD[lang][1]), intro, links, END))
        anchor = '<section class="blk" id="guides">'
        i = text.find(anchor)
        if i < 0:
            print("home: no guides anchor", lang)
            continue
        new = text[:i] + block + text[i:]
        if new != path.read_text(encoding="utf-8"):
            path.write_text(new, encoding="utf-8")
            print("home updated:", path.relative_to(ROOT))


if __name__ == "__main__":
    game_pages()
    home_pages()
