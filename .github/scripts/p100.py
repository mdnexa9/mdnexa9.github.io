#!/usr/bin/env python3
"""Say +100 games instead of an exact count that changes every week."""
import os, pathlib, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])

def edit(rel, pairs):
    p = ROOT / rel
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (rel, old[:60], s.count(old))
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("patched", rel)

edit("tools/index_template.py", [
    ("<title>{total} Free Browser Games", "<title>+100 Free Browser Games"),
    ('content="{total} free browser games you can play right now', 'content="+100 free browser games you can play right now'),
    ('content="The MD Nexa arcade — {total} free browser games"', 'content="The MD Nexa arcade — +100 free browser games"'),
    ('content="{total} games in one tab.', 'content="+100 games in one tab.'),
    ("<h1>{total} games.<br>", "<h1>+100 games.<br>"),
    ('placeholder="Search {total} games —', 'placeholder="Search 100+ games —'),
    ('<span class="count" id="count">{total} games</span>', '<span class="count" id="count">100+ games</span>'),
    ('aria-pressed="true">All<b>{total}</b></button>', 'aria-pressed="true">All<b>100+</b></button>'),
])

edit("tools/build_catalog.py", [
    ('<span>{len(group)} game{"s" if len(group) != 1 else ""}</span></div>', '</div>'),
    ('f\'<div class="stat"><b>{total}</b><span>games</span></div>\\n\'', 'f\'<div class="stat"><b>100+</b><span>games</span></div>\\n\''),
])

edit("tools/build_arabic.py", [
    ('title = ("ألعاب مجانية في المتصفح — %d لعبة بدون تحميل | MD Nexa" % total)',
     'title = "ألعاب مجانية في المتصفح — +100 لعبة بدون تحميل | MD Nexa"'),
    ('"%d لعبة مجانية تعمل في المتصفح مباشرة', '"+100 لعبة مجانية تعمل في المتصفح مباشرة'),
    ('\'<div class="stat"><b>%d</b><span>لعبة</span></div>\'',
     '\'<div class="stat"><b>+100</b><span>لعبة</span></div>\''),
    ('</div>\') % (total, len(cats))', '</div>\') % (len(cats),)'),
    ('<span>%s</span></div><div class="grid">', '</div><div class="grid">'),
    ('% (k, GENRE_CATS[k][0], GENRES[k], ar_count(len(group)), "".join(card(g) for g in group)))',
     '% (k, GENRE_CATS[k][0], GENRES[k], "".join(card(g) for g in group)))'),
    ('<a href="/ar/play/%s/">%s <b>%d</b></a>', '<a href="/ar/play/%s/">%s</a>'),
    ('% (GENRE_CATS[k][0], GENRES[k], sum(1 for g in rows if g["category"] == k))',
     '% (GENRE_CATS[k][0], GENRES[k])'),
    ('<b>%d</b></button>', '<b>+100</b></button>'),
    ('% (k, GENRES[k], sum(1 for g in rows if g["category"] == k)) for k in cats)',
     '% (k, GENRES[k]) for k in cats)'),
    ('<h1>{total} لعبة.<br>', '<h1>+100 لعبة.<br>'),
    ('placeholder="ابحث في {total} لعبة —', 'placeholder="ابحث في +100 لعبة —'),
    ('aria-pressed="true">الكل<b>{total}</b></button>', 'aria-pressed="true">الكل<b>+100</b></button>'),
    ('"والكمبيوتر، وكل لعبة صفحة عربية خاصة بها." % total)', '"والكمبيوتر، وكل لعبة صفحة عربية خاصة بها.")'),
    ('كل الألعاب العربية ({len(rows)})', 'كل الألعاب العربية (+100)'),
])

subprocess.run([sys.executable, "build_catalog.py"], cwd=str(ROOT / "tools"), check=True)
subprocess.run([sys.executable, "build_arabic.py"], cwd=str(ROOT / "tools"), check=True)
print("rebuilt both")
