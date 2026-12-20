"""Layout and decoration for the play screen.

build.py renders the play page markup; this module sizes the stage and adds
the desktop rails around it, so on a laptop the game fills the height of the
window instead of sitting in a narrow column in the middle of the screen.
"""

CSS = """
.pshell{--sw:min(calc(100vw - 22px),calc((100dvh - 194px) * .6102));gap:10px;padding:8px}
.phud{width:var(--sw)}
.pstage{width:var(--sw);aspect-ratio:720/1180;max-height:none}
.phint{max-width:var(--sw);line-height:1.5}
@media (min-width:1100px){
 .pshell{--sw:min(calc(100vw - 620px),calc((100dvh - 96px) * .6102));gap:8px;padding:6px}
 .prail{position:absolute;top:50%;transform:translateY(-50%);width:250px;display:flex;flex-direction:column;gap:10px;z-index:2}
 .prail.l{inset-inline-start:26px}
 .prail.r{inset-inline-end:26px}
 .prail .rk{font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:#7d78a4;margin:0 0 2px}
 .prail h1{font-size:26px;line-height:1.05;letter-spacing:-.03em;margin:0 0 4px;font-weight:850}
 .prail p{margin:0;font-size:12.5px;line-height:1.55;color:#9d98bd}
 .prail .plink{font-size:12px;color:#a9a4d6;text-decoration:underline;text-decoration-color:#332e58}
 .prail .pmore{display:flex;flex-direction:column;gap:8px;margin-top:4px}
 .prail .pmore a{display:flex;align-items:center;gap:10px;padding:7px;border:1px solid var(--line);border-radius:12px;background:rgba(10,9,24,.55);font-size:12.5px;font-weight:650;color:#cfcbe8}
 .prail .pmore a:hover{border-color:var(--a)}
 .prail .pmore img{width:38px;height:38px;border-radius:9px;object-fit:cover;background:#0d0b22}
}
@media (max-width:1099px){.prail{display:none}}
"""


def apply(build):
    build.CSS += CSS


def rails(g):
    """Side panels for one game: what you are playing, and what to play next."""
    name = g['title']
    live = set()
    try:
        import json as _json
        import build as _build
        _gj = _build.OUT / 'games.json'
        if _gj.exists():
            live = {x['slug'] for x in _json.loads(_gj.read_text(encoding='utf-8'))}
    except Exception:
        live = set()
    pairs = [(href, title) for href, title in g['links']
             if not live or href.strip('/').split('/')[-1] in live]
    links = ''.join(
        '<a href="%s"><img src="/play/covers/%s.webp" alt="" loading="lazy" onerror="if(this.src.endsWith(&apos;.jpg&apos;))this.remove();else this.src=this.src.replace(&apos;.webp&apos;,&apos;.jpg&apos;)">'
        '<span>%s</span></a>' % (href, href.strip('/').split('/')[-1], title)
        for href, title in pairs[:4])
    left = (
        '<aside class="prail l" aria-hidden="true">'
        '<p class="rk">Now playing</p>'
        '<h1>%s</h1>'
        '<p>%s</p>'
        '<a class="plink" href="/play/%s/">Game page</a>'
        '</aside>' % (name, g['hint'], g['slug']))
    right = (
        '<aside class="prail r" aria-hidden="true">'
        '<p class="rk">More from the studio</p>'
        '<div class="pmore">%s</div>'
        '</aside>' % links)
    return left, right


def enhance(build):
    """Inject the rails into the generated play pages (desktop only in CSS)."""
    for g in build.GAMES:
        page = build.OUT / g['slug'] / 'play' / 'index.html'
        if not page.exists():
            continue
        html = page.read_text(encoding='utf-8')
        if 'class="prail l"' in html:
            continue
        left, right = rails(g)
        html = html.replace('<div class="pshell">', '<div class="pshell">\n  ' + left, 1)
        html = html.replace('  <p class="phint">', '  ' + right + '\n  <p class="phint">', 1)
        page.write_text(html, encoding='utf-8')
