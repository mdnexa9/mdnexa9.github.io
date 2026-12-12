#!/usr/bin/env python3
"""One-time edits for the arcade look and the game page.

Safe to run twice: every edit is skipped when its marker is already there.

    python3 tools/apply_arcade_edits.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOSTED = ROOT / "arcade_games" / "build_hosted.py"
TEMPLATE = ROOT / "tools" / "index_template.py"
CATALOG = ROOT / "tools" / "build_catalog.py"
PLAYER = ROOT / "play" / "player.js"
I18N = ROOT / "arcade_games" / "i18n_ar.py"

PLAY_EXTRA_NEW = '''PLAY_EXTRA = """
/* arcade-full: the game owns the whole window */
.playbody{height:100dvh;overflow:hidden;background:#04040c}
.pshell{position:relative;flex:1 1 auto;min-height:0;padding:0;gap:0;display:block;background:#04040c}
.pstage.bx{position:absolute;inset:0;width:100%;height:100%;aspect-ratio:auto;max-width:none;max-height:none;border-radius:0;box-shadow:none;overflow:hidden}
.pstage.bx .bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#04040c}
.pfloat{display:inline-flex;align-items:center;gap:7px;position:absolute;top:10px;inset-inline-start:10px;z-index:6;height:32px;padding:0 11px 0 5px;border-radius:10px;border:1px solid rgba(255,255,255,.16);background:rgba(8,7,20,.6);backdrop-filter:blur(8px);color:#e6e2ff;font-weight:800;font-size:11px;letter-spacing:.04em;opacity:.5;transition:opacity .2s}
.pfloat:hover{opacity:1;border-color:var(--a)}
.pfloat i{width:22px;height:22px;border-radius:7px;background:linear-gradient(135deg,var(--a),var(--b))}
.rot{position:fixed;inset:0;z-index:60;display:none;align-items:center;justify-content:center;padding:24px;background:rgba(4,4,12,.94);backdrop-filter:blur(6px);text-align:center}
.rot.on{display:flex}
.rot b{display:block;font-size:19px;margin:0 0 8px}
.rot p{margin:0 auto 16px;max-width:300px;color:#b9b4da;font-size:14px;line-height:1.55}
.rot .ic{font-size:38px;line-height:1;transform:rotate(90deg);color:var(--a);margin:0 0 12px}
.rot .row{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
.rot button{font:inherit;font-weight:750;border-radius:999px;padding:12px 20px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:#eef1f9;cursor:pointer}
.rot button.go{border:0;background:linear-gradient(96deg,var(--a),var(--b));color:#050311}
"""'''

TILE_CSS = """
/* Clean tiles: the cover is the whole card, the name sits under it. */
.card{background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;transform:none!important;gap:0}
.card:hover{box-shadow:none!important;transform:none!important}
.card .cover{border-radius:15px;border:1px solid rgba(255,255,255,.07);box-shadow:0 10px 26px -18px #000;transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease;background:#0d1220}
.card:hover .cover,.card:focus-within .cover{transform:translateY(-3px);border-color:color-mix(in srgb,var(--c) 55%,transparent);box-shadow:0 18px 34px -20px var(--c)}
.card:hover .cover img{transform:scale(1.04)}
.cover:after{display:none}
.card .go{position:absolute;z-index:3;inset-inline-end:9px;bottom:9px;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font-size:12px;color:#05060c;background:rgba(238,241,249,.94);opacity:0;transform:translateY(5px);transition:opacity .16s,transform .16s}
.card:hover .go,.card:focus-within .go{opacity:1;transform:none}
.card h3{padding:9px 2px 0;margin:0;font-size:14px;line-height:1.3;font-weight:650;letter-spacing:-.01em;color:#e9eefb;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.card h3 a:hover{color:var(--c)}
.card .body,.card .badge,.card .pill,.card .playbtn,.card .meta,.card .d{display:none!important}
.card .ph{font-size:42px}
.grid{gap:12px}
.group-head h2{font-size:13px;letter-spacing:.13em}
.group-head h2 a:hover{color:#fff}
@media(hover:none){.card .go{display:none}}
</style>"""

CARD_NEW = '''def card(g):
    c = COLORS[g["category"]]
    cat_label = dict(CATS)[g["category"]]
    title = html.escape(g["title"])
    name = html.escape((g["title"] + " " + cat_label + " " + g["blurb"] + " "
                        + ALIASES.get(g["slug"], "")).lower(), quote=True)
    plain = html.escape(g["title"], quote=True)
    return f\'\'\'<article class="card" style="--c:{c}" data-name="{name}" data-title="{plain}" data-cat="{g["category"]}" data-score="{g["score"]}">
<a class="cover" href="{g["url"]}" aria-label="Play {title}">
<img src="/play/covers/{g["slug"]}.jpg" alt="Screenshot of {title}" loading="lazy" decoding="async" width="420" height="420" onerror="this.closest(\'.cover\').classList.add(\'noimg\')">
<span class="ph" aria-hidden="true">{html.escape(g["title"][:1].upper())}</span>
<span class="go" aria-hidden="true">\u25b6</span>
</a>
<h3><a href="{g["url"]}">{title}</a></h3>
</article>\'\'\'
'''

AR_GAMES = """    'tower-ascent': (
        '\u0635\u0639\u0648\u062f \u0627\u0644\u0628\u0631\u062c',
        '\u0644\u0639\u0628\u0629 \u0645\u0646\u0635\u0627\u062a \u0639\u0644\u0649 \u0628\u0631\u062c \u0645\u0633\u062a\u062f\u064a\u0631: \u0627\u0642\u0641\u0632 \u0628\u064a\u0646 \u0627\u0644\u062d\u0648\u0627\u0641\u060c \u0627\u062c\u0645\u0639 \u0627\u0644\u0639\u0645\u0644\u0627\u062a \u0648\u062a\u0633\u0644\u0651\u0642 \u0625\u0644\u0649 \u0627\u0644\u0639\u0644\u0645. \u0627\u0644\u0628\u0631\u062c \u064a\u062f\u0648\u0631 \u062a\u062d\u062a \u0642\u062f\u0645\u064a\u0643\u060c \u0641\u0627\u0644\u0623\u0631\u0636 \u0627\u0644\u062a\u064a \u0648\u0642\u0641\u062a \u0639\u0644\u064a\u0647\u0627 \u0642\u0628\u0644 \u0644\u062d\u0638\u0629 \u0644\u064a\u0633\u062a \u0641\u064a \u0645\u0643\u0627\u0646\u0647\u0627 \u0627\u0644\u0622\u0646. \u0645\u0641\u062a\u0648\u062d\u0629 \u0627\u0644\u0645\u0635\u062f\u0631 \u0628\u0631\u062e\u0635\u0629 MIT \u0648\u0645\u0633\u062a\u0636\u0627\u0641\u0629 \u0647\u0646\u0627.',
        '\u0627\u0644\u0623\u0633\u0647\u0645 \u064a\u0645\u064a\u0646\u064b\u0627 \u0648\u064a\u0633\u0627\u0631\u064b\u0627 \u0644\u0644\u062c\u0631\u064a\u060c \u0648Space \u0623\u0648 Up \u0644\u0644\u0642\u0641\u0632\u061b \u0639\u0644\u0649 \u0627\u0644\u0647\u0627\u062a\u0641 \u062a\u0638\u0647\u0631 \u0623\u0633\u0647\u0645 \u0639\u0644\u0649 \u0627\u0644\u0634\u0627\u0634\u0629.'),
    'particle-lab': (
        '\u0645\u062e\u062a\u0628\u0631 \u0627\u0644\u062c\u0633\u064a\u0645\u0627\u062a',
        '\u0644\u0639\u0628\u0629 \u0646\u0642\u0631 \u0639\u0646 \u0641\u064a\u0632\u064a\u0627\u0621 \u0627\u0644\u062c\u0633\u064a\u0645\u0627\u062a: \u0627\u0646\u0642\u0631 \u0627\u0644\u0643\u0627\u0634\u0641 \u0644\u062a\u062c\u0645\u0639 \u0627\u0644\u0628\u064a\u0627\u0646\u0627\u062a\u060c \u0648\u0638\u0651\u0641 \u0641\u064a\u0632\u064a\u0627\u0626\u064a\u064a\u0646\u060c \u0627\u0634\u062a\u0631\u0650 \u062a\u0631\u0642\u064a\u0627\u062a \u0648\u0627\u0641\u062a\u062d \u0623\u0628\u062d\u0627\u062b\u064b\u0627 \u0623\u0643\u0628\u0631. \u062a\u0628\u062f\u0623 \u0628\u0646\u0642\u0631\u0629 \u0648\u0627\u062d\u062f\u0629 \u0648\u062a\u0646\u062a\u0647\u064a \u0628\u0645\u062e\u062a\u0628\u0631 \u064a\u0643\u062a\u0634\u0641 \u0627\u0644\u062c\u0633\u064a\u0645\u0627\u062a \u0648\u062d\u062f\u0647. \u0645\u0641\u062a\u0648\u062d\u0629 \u0627\u0644\u0645\u0635\u062f\u0631 \u0628\u0631\u062e\u0635\u0629 MIT \u0648\u0645\u0633\u062a\u0636\u0627\u0641\u0629 \u0647\u0646\u0627.',
        '\u0627\u0646\u0642\u0631 \u0627\u0644\u0643\u0627\u0634\u0641 \u0623\u0648 \u0627\u0644\u0645\u0633 \u0627\u0644\u0634\u0627\u0634\u0629 \u0644\u062c\u0645\u0639 \u0627\u0644\u0628\u064a\u0627\u0646\u0627\u062a\u060c \u062b\u0645 \u0623\u0646\u0641\u0642\u0647\u0627 \u0639\u0644\u0649 \u0627\u0644\u0639\u0627\u0645\u0644\u064a\u0646 \u0641\u064a \u0644\u0648\u062d\u0629 \u0627\u0644\u0641\u0631\u064a\u0642 \u0648\u0627\u0644\u062a\u0631\u0642\u064a\u0627\u062a.'),
    'watchtower': (
        '\u0628\u0631\u062c \u0627\u0644\u062d\u0631\u0627\u0633\u0629',
        '\u0644\u0639\u0628\u0629 \u062f\u0641\u0627\u0639 \u0623\u0628\u0631\u0627\u062c: \u0627\u0644\u0648\u062d\u0648\u0634 \u062a\u0633\u064a\u0631 \u0641\u064a \u0637\u0631\u064a\u0642 \u0648\u0627\u062d\u062f \u062b\u0627\u0628\u062a\u060c \u0648\u0623\u0646\u062a \u062a\u0628\u0646\u064a \u0627\u0644\u0623\u0628\u0631\u0627\u062c \u0639\u0644\u0649 \u0627\u0644\u0639\u0634\u0628 \u0628\u062c\u0627\u0646\u0628\u0647. \u0643\u0644 \u0645\u0648\u062c\u0629 \u0623\u0643\u0628\u0631 \u0645\u0646 \u0627\u0644\u062a\u064a \u0642\u0628\u0644\u0647\u0627\u060c \u0648\u0643\u0644 \u0628\u0631\u062c \u0644\u0647 \u0645\u062f\u0649 \u0648\u0633\u0639\u0631. \u0645\u0641\u062a\u0648\u062d\u0629 \u0627\u0644\u0645\u0635\u062f\u0631 \u0628\u0631\u062e\u0635\u0629 MIT \u0648\u0645\u0633\u062a\u0636\u0627\u0641\u0629 \u0647\u0646\u0627.',
        '\u0627\u062e\u062a\u0631 \u0628\u0631\u062c\u064b\u0627 \u0645\u0646 \u0627\u0644\u0634\u0631\u064a\u0637 \u062b\u0645 \u0627\u0646\u0642\u0631 \u0627\u0644\u0623\u0631\u0636 \u0628\u062c\u0627\u0646\u0628 \u0627\u0644\u0637\u0631\u064a\u0642 \u0644\u0628\u0646\u0627\u0626\u0647\u060c \u0648\u0627\u0636\u063a\u0637 \u0632\u0631 \u0627\u0644\u0628\u062f\u0621 \u0644\u0644\u0645\u0648\u062c\u0629 \u0627\u0644\u062a\u0627\u0644\u064a\u0629.'),
    'clumsy-bird': (
        '\u0627\u0644\u0639\u0635\u0641\u0648\u0631 \u0627\u0644\u0645\u062a\u0639\u062b\u0631',
        '\u0639\u062f\u0651\u0627\u0621 \u0628\u0646\u0642\u0631\u0629 \u0648\u0627\u062d\u062f\u0629: \u0646\u0642\u0631\u0629 \u062a\u0631\u0641\u0639 \u0627\u0644\u0639\u0635\u0641\u0648\u0631\u060c \u0648\u0627\u0644\u062c\u0630\u0628 \u064a\u0639\u064a\u062f\u0647 \u0625\u0644\u0649 \u0627\u0644\u0623\u0633\u0641\u0644\u060c \u0648\u0627\u0644\u0623\u0646\u0627\u0628\u064a\u0628 \u0644\u0627 \u062a\u062a\u0648\u0642\u0641. \u0627\u0644\u0646\u062a\u064a\u062c\u0629 \u0639\u062f\u062f \u0627\u0644\u0623\u0646\u0627\u0628\u064a\u0628 \u0627\u0644\u062a\u064a \u062a\u0645\u0631\u0651 \u0628\u0647\u0627. \u0645\u0641\u062a\u0648\u062d\u0629 \u0627\u0644\u0645\u0635\u062f\u0631 \u0628\u0631\u062e\u0635\u0629 GPL-3.0 \u0648\u0645\u0633\u062a\u0636\u0627\u0641\u0629 \u0647\u0646\u0627.',
        '\u0627\u0646\u0642\u0631 \u0623\u0648 \u0627\u0644\u0645\u0633 \u0627\u0644\u0634\u0627\u0634\u0629 \u0623\u0648 \u0627\u0636\u063a\u0637 Space \u0644\u0631\u0641\u0639 \u0627\u0644\u0639\u0635\u0641\u0648\u0631\u061b \u0644\u0627 \u064a\u0648\u062c\u062f \u062a\u062d\u0643\u0645 \u0622\u062e\u0631.'),
"""


def sub(text, old, new, name):
    if new in text:
        return text
    assert old in text, "anchor missing: " + name
    return text.replace(old, new, 1)


def hosted_edits():
    s = HOSTED.read_text(encoding="utf-8")
    if "arcade-full" not in s:
        i = s.index('PLAY_EXTRA = """')
        j = s.index('"""', s.index('"""', i) + 3) + 3
        s = s[:i] + PLAY_EXTRA_NEW + s[j:]
    s = s.replace("    'platform': ('platform-games', 'Platform games'),\n"
                  "    'runner': ('runner-games', 'Runner games'),",
                  "    'platformer': ('platform-games', 'Platform games'),\n"
                  "    'runner': ('runner-games', 'Runner games'),\n"
                  "    'tower': ('tower-defence-games', 'Tower defence games'),", 1)
    s = s.replace("'<p><b>%s</b>%s</p>' % qa for qa in g['faq']",
                  "'<p><b>%s</b>%s</p>' % tuple(qa) for qa in g['faq']", 1)
    s = sub(s, '<div class="pshell">\n  <div class="pstage bx">',
            '<div class="pshell" id="shell">\n  <div class="pstage bx">', "shell id")
    s = sub(s, '<iframe class="bx-frame" src=', '<iframe class="bx-frame" id="frame" src=', "frame id")
    if 'id="rot"' not in s:
        rot = '''</div>

<div class="rot" id="rot" role="dialog" aria-modal="true" aria-labelledby="rot-t">
  <div>
    <div class="ic" aria-hidden="true">\u25ad</div>
    <b id="rot-t">Turn the phone sideways</b>
    <p>{g['title']} is a wide game. Turn the phone for the full screen, or press Fullscreen.</p>
    <div class="row"><button class="go" id="rot-fs" type="button">Fullscreen</button><button id="rot-x" type="button">Play anyway</button></div>
  </div>
</div>

<script src="/play/points.js" defer></script>'''
        s = s.replace('</div>\n\n<script src="/play/points.js" defer></script>', rot, 1)
    old_js = ("  var fs=document.getElementById('fs'),shell=document.querySelector('.pshell');\n"
              "  if(fs&&shell&&shell.requestFullscreen){{fs.addEventListener('click',function()"
              "{{document.fullscreenElement?document.exitFullscreen():shell.requestFullscreen()"
              ".catch(function(){{}})}})}}")
    new_js = ("  var fs=document.getElementById('fs'),shell=document.getElementById('shell');\n"
              "  function togglefs(){{if(!shell)return;if(document.fullscreenElement)"
              "{{document.exitFullscreen();return}}if(shell.requestFullscreen)"
              "{{shell.requestFullscreen().catch(function(){{}})}}}}\n"
              "  if(fs){{fs.addEventListener('click',togglefs)}}\n"
              "  var rot=document.getElementById('rot'),skip=false;\n"
              "  try{{skip=sessionStorage.getItem('nowide')==='1'}}catch(e){{}}\n"
              "  function widecheck(){{if(!rot)return;var narrow=innerWidth<=900&&"
              "innerHeight>innerWidth*1.05;rot.classList.toggle('on',narrow&&!skip&&"
              "!document.fullscreenElement)}}\n"
              "  var rfs=document.getElementById('rot-fs'),rx=document.getElementById('rot-x');\n"
              "  function hide(){{skip=true;try{{sessionStorage.setItem('nowide','1')}}catch(e){{}}"
              "rot.classList.remove('on')}}\n"
              "  if(rfs){{rfs.addEventListener('click',function(){{hide();togglefs()}})}}\n"
              "  if(rx){{rx.addEventListener('click',hide)}}\n"
              "  widecheck();\n"
              "  addEventListener('resize',widecheck);\n"
              "  addEventListener('orientationchange',function(){{setTimeout(widecheck,200)}});\n"
              "  document.addEventListener('fullscreenchange',widecheck);")
    s = sub(s, old_js, new_js, "fullscreen js")
    if "EXTRA = [" in s:
        i = s.index("\nEXTRA = [")
        j = s.index("\nif __name__ == '__main__':")
        s = s[:i] + '''
# The hosted open-source games live in hosted_extra.json, so one entry feeds
# the English page, the catalogue row and the Arabic page.
EXTRA = json.loads((HERE / 'hosted_extra.json').read_text(encoding='utf-8'))
for _g in EXTRA:
    RELATED[_g['slug']] = [tuple(x) for x in _g['related']]
GAMES.extend(EXTRA)

''' + s[j:]
    HOSTED.write_text(s, encoding="utf-8")


def template_edits():
    s = TEMPLATE.read_text(encoding="utf-8")
    if ".card .go{" in s:
        return
    anchor = ".stats{{margin:26px 0 0;justify-content:center}}\r\n</style>"
    if anchor not in s:
        anchor = ".stats{{margin:26px 0 0;justify-content:center}}\n</style>"
    crlf = "\r\n" in anchor
    block = TILE_CSS.replace("{", "{{").replace("}", "}}")
    if crlf:
        block = block.replace("\n", "\r\n")
    assert anchor in s, "template anchor missing"
    s = s.replace(anchor, ".stats{{margin:26px 0 0;justify-content:center}}" +
                  ("\r\n" if crlf else "\n") + block, 1)
    old_lines = [
        ".card{{flex:0 0 190px;scroll-snap-align:start;border-radius:15px}}",
        ".card .d{{display:none!important}}",
        ".card h3{{font-size:14px;line-height:1.35}}",
        ".card .meta{{font-size:9px}}",
        ".card .body{{padding:9px 11px 10px;gap:3px}}",
    ]
    new_lines = [
        ".card{{flex:0 0 176px;scroll-snap-align:start;border-radius:15px}}",
        ".card h3{{font-size:13px;padding-top:7px}}",
        "@media(max-width:620px){{.card{{flex:0 0 138px}}.card h3{{font-size:12px}}}}",
    ]
    for eol in ("\r\n", "\n"):
        old = eol.join(old_lines)
        if old in s:
            s = s.replace(old, eol.join(new_lines), 1)
            break
    TEMPLATE.write_text(s, encoding="utf-8")


def catalog_edits():
    s = CATALOG.read_text(encoding="utf-8")
    if '<span class="go" aria-hidden="true">' in s:
        return
    i = s.index("def card(g):")
    j = s.index("def main():")
    s = s[:i] + CARD_NEW + "\n\n" + s[j:]
    CATALOG.write_text(s, encoding="utf-8")


def player_edits():
    s = PLAYER.read_text(encoding="utf-8")
    if "Name for the board " in s:
        return
    s = s.replace("'Playing as ' : 'No name yet '", "'Playing as ' : 'Name for the board '", 1)
    PLAYER.write_text(s, encoding="utf-8")


def i18n_edits():
    s = I18N.read_text(encoding="utf-8")
    if "'tower-ascent'" in s:
        return
    anchor = "    'sunset-drive': ("
    assert anchor in s, "i18n anchor missing"
    s = s.replace(anchor, AR_GAMES + anchor, 1)
    I18N.write_text(s, encoding="utf-8")


def main():
    hosted_edits()
    template_edits()
    catalog_edits()
    player_edits()
    i18n_edits()
    json.loads((ROOT / "arcade_games" / "hosted_extra.json").read_text(encoding="utf-8"))
    print("edits applied")


if __name__ == "__main__":
    main()
