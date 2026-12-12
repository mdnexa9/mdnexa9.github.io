#!/usr/bin/env python3
"""Adam's five arcade notes, applied in place, then the catalogue is rebuilt.

Run from anywhere:  python3 .github/scripts/adam_fixes.py
"""
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])


def load(path):
    with open(ROOT / path, encoding="utf-8", newline="") as f:
        return f.read()


def save(path, text):
    with open(ROOT / path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def eol(text):
    return "\r\n" if "\r\n" in text else "\n"


def swap(path, pairs):
    """Replace exact substrings; every anchor must be present exactly once."""
    s = load(path)
    before = s
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:60], s.count(old))
        s = s.replace(old, new)
    assert s != before, path
    save(path, s)
    print("patched", path)


# 1) A finished run can always be posted: the hidden form shows itself when the
#    page has a score to read, and the two games that had no form get one.
swap("play/ratings.js", [
    ("    '.post{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:12px 0 0}',",
     "    '.postwrap{margin:12px 0 0}',\r\n"
     "    '.post{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:12px 0 0}',"),
    ("    box._mdnScore = 0;",
     "    /* The form ships hidden on some pages. Show it as soon as the page has a\r\n"
     "       score to read, or the board invites a run nobody can post. */\r\n"
     "    if (src) box.style.display = '';\r\n"
     "    box._mdnScore = 0;"),
    ("          box._mdnScore = parseInt(src.textContent.replace(/[^0-9]/g, ''), 10) || 0;",
     "          box._mdnScore = parseInt(src.textContent.replace(/[^0-9]/g, ''), 10) || 0;\r\n"
     "          box.style.display = '';"),
])
swap("play/2048/play/index.html", [
    ("      <p>score</p>",
     "      <p>score</p>\r\n"
     '      <div class="postwrap" data-submit-score="2048" data-over="#ov" data-score-src="#ovScore"></div>'),
])
swap("play/dodge/play/index.html", [
    ("      <p>blocks dodged</p>",
     "      <p>blocks dodged</p>\r\n"
     '      <div class="postwrap" data-submit-score="dodge" data-over="#ov" data-score-src="#ovScore"></div>'),
])
swap("play/2048/index.html", [
    ('<div data-submit-score="2048" data-over="#ov" data-score-src="#ovScore" style="display:none"></div>',
     '<div class="postwrap" data-submit-score="2048" data-over="#ov" data-score-src="#ovScore"></div>'),
])
swap("play/dodge/index.html", [
    ('<div data-submit-score="dodge" data-over="#ov" data-score-src="#ovScore" style="display:none"></div>',
     '<div class="postwrap" data-submit-score="dodge" data-over="#ov" data-score-src="#ovScore"></div>'),
])

# 3) Search finds the classic by the name people type, misspelt or not.
ALIASES = '''# Words people type when they mean this game: the classic it copies, the usual
# misspelling, or another name for the same thing. "tetris" or "solitare" must
# land on a game, not on an empty page.
ALIASES = {
    "block-out": "tetris tetromino tetrises falling blocks block drop stacker",
    "blockrain": "tetris tetromino falling blocks block drop line clear",
    "solitaire": "solitare solitair patience klondike cards deck",
    "mahjong-solitaire": "mahjong solitare solitair tiles mah-jong",
    "snakes": "snake neon worm nibbles",
    "voxelcraft": "minecraft voxel block world sandbox crafting",
    "classic-pool": "pool billiards 8 ball eight ball snooker",
    "chess": "chessboard chess board checkers",
    "draughts": "checkers draughts dama",
    "2048": "2048 tiles merge numbers threes double",
    "wordpluck": "wordle words spelling letters anagram",
    "kalima": "arabic word game kalima letters",
    "bubble-shooter": "bubble shooter bubbles puzzle bobble",
    "brick-breaker": "breakout arkanoid brick breaker paddle ball",
    "asteroid-field": "asteroids space shooter vector",
    "invaders": "space invaders arcade shooter",
    "doom": "doom fps shooter",
    "doom-clone": "doom fps shooter raycast",
    "sokoban": "sokoban box push crates puzzle",
    "hextris": "hexagon tetris hextris blocks",
    "shapez": "factory conveyor automation shapez",
    "bitburner": "hacking coding idle hacker",
    "openttd": "transport tycoon trains transport openttd",
    "unciv": "civilization civ strategy turn based",
}


def card(g):'''
swap("tools/build_catalog.py", [
    ("def card(g):", ALIASES),
    ('    name = html.escape((g["title"] + " " + cat_label + " " + g["blurb"]).lower(), quote=True)',
     '    name = html.escape((g["title"] + " " + cat_label + " " + g["blurb"] + " "\n'
     '                        + ALIASES.get(g["slug"], "")).lower(), quote=True)\n'
     '    plain = html.escape(g["title"], quote=True)'),
    ('data-name="{name}" data-cat=',
     'data-name="{name}" data-title="{plain}" data-cat='),
    ('    page = TEMPLATE.format(total=total, cat_count=len(cats), chips=chips,',
     '    # The counters sit after the first row of games, not in the hero: on a phone\n'
     '    # the first Play button then lands in the first screen, not a screen and a\n'
     '    # half down.\n'
     '    stats = (f\'<div class="stats">\\n\'\n'
     '             f\'<div class="stat"><b>{total}</b><span>games</span></div>\\n\'\n'
     '             f\'<div class="stat"><b>{len(cats)}</b><span>genres</span></div>\\n\'\n'
     '             f\'<div class="stat"><b>0</b><span>installs</span></div>\\n\'\n'
     '             f\'<div class="stat"><b>1</b><span>tap to play</span></div>\\n\'\n'
     '             f\'</div>\')\n'
     '    body_sections = sections[0] + "\\n\\n" + stats + "\\n\\n" + "\\n\\n".join(sections[1:])\n'
     '    page = TEMPLATE.format(total=total, cat_count=len(cats), chips=chips,'),
    ("                           sections=\"\\n\\n\".join(sections), spot=spot,",
     "                           sections=body_sections, spot=spot,"),
])

# 4) Whole card is one tap target and the counters leave the hero; 5) a way to
#    suggest a game when a search finds nothing.
tpl = load("tools/index_template.py")
E = eol(tpl)
pat = re.compile(r'<div class="stats">[\s\S]*?</div>\s*</div>\s*<div class="cta">')
assert len(pat.findall(tpl)) == 1, "stats block"
tpl = pat.sub('<div class="cta">', tpl, count=1)

old = ".card h3 a:hover{{color:var(--c)}}"
assert tpl.count(old) == 1
tpl = tpl.replace(old, old + E + ".card{{position:relative}}" + E
                  + '.card h3 a::after{{content:"";position:absolute;inset:0;z-index:4}}' + E
                  + ".card .cover,.card .body{{position:relative}}" + E
                  + ".card .rate{{position:relative;z-index:6}}")

old = '<p class="empty" id="empty" hidden>Nothing matches that — try a shorter word, or “All”.</p>'
assert tpl.count(old) == 1
tpl = tpl.replace(old, '<p class="empty" id="empty" hidden>Nothing matches that — try a shorter word, or “All”. '
                       '<a href="mailto:mdnexa9@gmail.com?subject=Missing%20game%20in%20the%20arcade">'
                       'Missing a game? Suggest it →</a></p>')
tpl = tpl.replace(".note b{{color:#dfe6f8;font-weight:650}}",
                  ".note b{{color:#dfe6f8;font-weight:650}}" + E
                  + ".empty a{{color:#9fb0ff;text-decoration:underline;text-decoration-color:#33405e}}", 1)

NEW_JS = """var q=document.getElementById('q'),cards=[].slice.call(document.querySelectorAll('.card')),groups=[].slice.call(document.querySelectorAll('.group')),empty=document.getElementById('empty'),count=document.getElementById('count'),chips=[].slice.call(document.querySelectorAll('.chip')),cat='all';
function grams(s){{var o={{}},i;for(i=0;i+2<s.length;i++)o[s.substr(i,3)]=1;return o;}}
function close(t,hay){{
  if(hay.indexOf(t)>-1)return 1;
  if(t.length>=3&&hay.indexOf(t.substr(0,3))>-1)return .7;
  var g=grams(t),h=grams(hay),hit=0,k,n=0;
  for(k in g){{n++;if(h[k])hit++;}}
  return n?hit/n:0;
}}
function render(){{
  var t=q.value.trim().toLowerCase(),n=0,near=[];
  cards.forEach(function(el){{
    var ok=(cat==='all'||el.getAttribute('data-cat')===cat)&&(!t||el.getAttribute('data-name').indexOf(t)>-1);
    el.hidden=!ok; if(ok)n++;
  }});
  if(!n&&t){{
    cards.forEach(function(el){{
      if(cat!=='all'&&el.getAttribute('data-cat')!==cat)return;
      if(close(t,el.getAttribute('data-name')||'')>=.45)near.push([close(t,el.getAttribute('data-name')||''),el]);
    }});
    near.sort(function(a,b){{return b[0]-a[0];}});
    near.slice(0,6).forEach(function(p){{p[1].hidden=false;n++;}});
  }}
  groups.forEach(function(g){{ g.hidden=g.querySelectorAll('.card:not([hidden])').length===0; }});
  if(near.length){{
    empty.hidden=false;
    empty.firstChild.nodeValue='No exact match for “'+t+'” — the closest games:';
  }}else{{
    empty.hidden=n>0;
    empty.firstChild.nodeValue='Nothing matches that — try a shorter word, or “All”.';
  }}
  count.textContent=n+(n===1?' game':' games');
}}
"""
start = tpl.index("var q=document.getElementById('q')")
end = tpl.index("q.addEventListener('input',render);")
tpl = tpl[:start] + NEW_JS + tpl[end:]
save("tools/index_template.py", tpl)
print("patched tools/index_template.py")

# Rebuild the index from the patched generator.
subprocess.run([sys.executable, "build_catalog.py"], cwd=str(ROOT / "tools"), check=True)
print("rebuilt play/index.html")
