#!/usr/bin/env python3
"""Wire Night Ward into the arcade, and add the two site-wide improvements.

Edits made here, all idempotent:

  * arcade_games/build_all.py     loads batch 17 (Night Ward);
  * arcade_games/build_catalog.py knows the Horror genre, so the arcade index
    gets a Horror section and a Horror filter chip;
  * arcade_games/build.py         gets the small always-visible "Arcade" button
    on the play screen (in the top bar, and floating over the game in
    fullscreen), plus BreadcrumbList / HowTo structured data and the image alt
    on the game page;
  * play/ratings.js               stops clobbering window.MDN, so the in-place
    restart button keeps working on every game.

If an anchor is missing the script exits non-zero, so a build can never
silently ship a half-patched renderer.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
changed = []


def edit(rel, pairs):
    path = ROOT / rel
    text = path.read_text(encoding='utf-8')
    before = text
    for old, new in pairs:
        if new in text or old not in text:
            continue
        text = text.replace(old, new, 1)
    if text != before:
        path.write_text(text, encoding='utf-8')
        changed.append(rel)
    for old, new in pairs:
        if new not in text:
            print('MISSING ANCHOR in %s: %r' % (rel, old[:70]), file=sys.stderr)
            return False
    return True


BRAND_CSS = """.pback:hover{border-color:var(--a);color:#fff}
.pbrand{display:inline-flex;align-items:center;gap:7px;height:32px;padding:0 11px 0 5px;border-radius:10px;border:1px solid var(--line);background:linear-gradient(100deg,rgba(56,232,255,.10),rgba(160,107,255,.13));color:#e6e2ff;font-weight:800;font-size:11px;letter-spacing:.04em;flex:0 0 auto}
.pbrand i{width:22px;height:22px;border-radius:7px;background:linear-gradient(135deg,var(--a),var(--b));box-shadow:0 0 12px color-mix(in srgb,var(--a) 45%,transparent)}
.pbrand:hover{border-color:var(--a);color:#fff}
@media(max-width:460px){.pbrand{padding:0 5px}.pbrand b{display:none}}
.pfloat{display:none}
.pshell:fullscreen .pfloat{display:inline-flex;align-items:center;gap:7px;position:absolute;top:12px;inset-inline-start:12px;z-index:6;height:32px;padding:0 11px 0 5px;border-radius:10px;border:1px solid rgba(255,255,255,.18);background:rgba(8,7,20,.72);backdrop-filter:blur(8px);color:#e6e2ff;font-weight:800;font-size:11px;letter-spacing:.04em;opacity:.82}
.pshell:fullscreen .pfloat:hover{opacity:1;border-color:var(--a)}
.pshell:fullscreen .pfloat i{width:22px;height:22px;border-radius:7px;background:linear-gradient(135deg,var(--a),var(--b))}"""

CRUMB = """    crumb_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'MD Nexa', 'item': ORIGIN + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': g['arcade'], 'item': ORIGIN + '/play/'},
            {'@type': 'ListItem', 'position': 3, 'name': g['title'],
             'item': BASE + g['slug'] + '/'},
        ]
    }, ensure_ascii=False)
    steps = []
    for i, s in enumerate(g['howto']):
        text = re.sub(r'<[^>]+>', '', s)
        steps.append({'@type': 'HowToStep', 'position': i + 1,
                      'name': 'Step %d' % (i + 1), 'text': text.strip()})
    howto_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'HowTo',
        'name': 'How to play ' + g['title'],
        'totalTime': 'PT5M',
        'step': steps,
    }, ensure_ascii=False)
"""

ok = True
ok &= edit('arcade_games/build_all.py', [
    ('import batch16  # noqa: E402',
     'import batch16  # noqa: E402\nimport batch17  # noqa: E402'),
    ('batch16.apply(build)', 'batch16.apply(build)\nbatch17.apply(build)'),
])

ok &= edit('arcade_games/build.py', [
    ('import json\nimport os\nimport pathlib', 'import json\nimport os\nimport pathlib\nimport re'),
    ('.pback:hover{border-color:var(--a);color:#fff}', BRAND_CSS),
    ("    hit = ('<script>(function(){try{var u=\"https://md-nexa-media-1i6jj1-preview.freebuff.site/api/hit\",'",
     CRUMB + "\n    hit = ('<script>(function(){try{var u=\"https://md-nexa-media-1i6jj1-preview.freebuff.site/api/hit\",'"),
    ('    return game_json, faq_json, hit',
     '    return game_json, faq_json, crumb_json, howto_json, hit'),
    ('    game_json, faq_json, hit = common_head(g)',
     '    game_json, faq_json, crumb_json, howto_json, hit = common_head(g)'),
    ('<script type="application/ld+json">{game_json}</script>\n'
     '<script type="application/ld+json">{faq_json}</script>',
     '<script type="application/ld+json">{game_json}</script>\n'
     '<script type="application/ld+json">{faq_json}</script>\n'
     '<script type="application/ld+json">{crumb_json}</script>\n'
     '<script type="application/ld+json">{howto_json}</script>'),
    ('<meta property="og:image" content="{COVER % slug}">\n'
     '<meta property="og:image:width" content="480">',
     '<meta property="og:image" content="{COVER % slug}">\n'
     '<meta property="og:image:alt" content="{name} gameplay screenshot">\n'
     "<meta name=\"twitter:description\" content=\"{g['og_desc']}\">\n"
     '<meta name="robots" content="max-image-preview:large">\n'
     '<meta property="og:image:width" content="480">'),
    ('<div class="pbar">\n  <a class="pback" href="{url}"',
     '<div class="pbar">\n'
     '  <a class="pbrand" href="/play/" aria-label="All games" title="All games">'
     '<i aria-hidden="true"></i><b>Arcade</b></a>\n'
     '  <a class="pback" href="{url}"'),
    ('  <div class="pstage{g[\'stage_class\']}">\n{g[\'stage\']}',
     '  <div class="pstage{g[\'stage_class\']}">\n'
     '  <a class="pfloat" href="/play/" aria-label="All games" title="All games">'
     '<i aria-hidden="true"></i><b>Arcade</b></a>\n'
     "{g['stage']}"),
])

ok &= edit('tools/build_catalog.py', [
    ('CATS = [("action", "Action & reflex"), ("shooter", "Shooters"), ("platformer", "Platformers"),\n'
     '        ("racing", "Racing"), ("puzzle", "Puzzles"), ("strategy", "Strategy & simulation"),\n'
     '        ("rpg", "RPG & roguelike"), ("cards", "Cards & board"), ("idle", "Idle & clicker"),\n'
     '        ("sports", "Sports"), ("learn", "Learning & quizzes")]',
     'CATS = [("action", "Action & reflex"), ("shooter", "Shooters"), ("platformer", "Platformers"),\n'
     '        ("racing", "Racing"), ("horror", "Horror"), ("puzzle", "Puzzles"),\n'
     '        ("strategy", "Strategy & simulation"),\n'
     '        ("rpg", "RPG & roguelike"), ("cards", "Cards & board"), ("idle", "Idle & clicker"),\n'
     '        ("sports", "Sports"), ("learn", "Learning & quizzes")]'),
    ('COLORS = {"action": "#4ed5ff", "shooter": "#ff5fd2", "platformer": "#ff8a4c", "racing": "#ffb454",',
     'COLORS = {"action": "#4ed5ff", "shooter": "#ff5fd2", "platformer": "#ff8a4c", "racing": "#ffb454",\n'
     '          "horror": "#ff4d6d",'),
])

ok &= edit('play/ratings.js', [
    ('  window.MDN = {\n    shared: true, api: API, voter: voter,',
     '  window.MDN = Object.assign(window.MDN || {}, {\n    shared: true, api: API, voter: voter,'),
    ('    getScores: getScores, postScore: postScore\n  };',
     '    getScores: getScores, postScore: postScore\n  });'),
])

if not ok:
    sys.exit(1)
print('patched:', ', '.join(changed) if changed else 'already up to date')
