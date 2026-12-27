#!/usr/bin/env python3
"""Build the Italian "paga giornaliera" guide and link the Italian cluster together.

  it/paga-giornaliera/index.html   new guide (Article + FAQPage + BreadcrumbList)
  it/index.html                    new "Altre guide" section before the MD Work block
  it/*/index.html                  footer nav gets a link to the new guide
  sitemap.xml                      the new URL is added once

    python3 tools/build_italy_pay.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
IT = ROOT / "it"
BASE = "https://mdnexa.online"
TODAY = "2026-12-27"
URL = BASE + "/it/paga-giornaliera/"

TITLE = "Paga giornaliera: come si calcola dal mensile o dalle ore"
DESC = ("Come si calcola la paga giornaliera da uno stipendio mensile o dalla paga oraria: "
        "formula, giorni lavorativi, mezze giornate, esempi in euro e gli errori da evitare.")

FAQ = [
    ("La paga giornaliera si calcola sempre dividendo per 22?",
     "Dipende dal contratto e dal mese. Si usano i giorni lavorativi effettivi (per esempio 22) "
     "oppure un divisore fisso previsto dal contratto o dal CCNL (per esempio 26). Controlla la regola scritta nel tuo contratto."),
    ("Come si calcola una mezza giornata?",
     "Di regola vale metà della paga giornaliera, salvo un accordo diverso scritto."),
    ("Le ore in più nella giornata hanno una maggiorazione?",
     "Dipende dal contratto collettivo. Annota separatamente le ore normali e le ore in più, con la percentuale prevista."),
    ("La paga giornaliera è tassata come quella mensile?",
     "Sì. La paga giornaliera è un modo di calcolare una parte della retribuzione: tasse e contributi si applicano come sulla busta paga normale. Per un calcolo ufficiale serve il cedolino."),
    ("Posso usarla per un lavoro a chiamata?",
     "Sì: se lavori solo alcuni giorni, moltiplica la paga giornaliera per i giorni lavorati e aggiungi le ore in più."),
    ("Dove posso segnare giornate e ore?",
     "In MD Work, gratuita su Google Play, senza account: giornate intere, mezze giornate, ore e riepilogo mensile. Tutto resta sul telefono."),
]


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def faq_html():
    items = "".join(
        '            <div class="faq-item"><dt>%s</dt><dd>%s</dd></div>\n' % (q, a)
        for q, a in FAQ)
    return '<dl class="faq">\n' + items + '          </dl>'


def ld_json():
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": TITLE,
                "description": DESC,
                "inLanguage": "it",
                "url": URL,
                "datePublished": TODAY,
                "dateModified": TODAY,
                "author": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
                "publisher": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
                "mainEntityOfPage": URL,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/it/"},
                    {"@type": "ListItem", "position": 2, "name": "Paga giornaliera", "item": URL},
                ],
            },
            {
                "@type": "FAQPage",
                "url": URL,
                "inLanguage": "it",
                "mainEntity": [
                    {"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in FAQ
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def page():
    tpl = read(IT / "paga-oraria" / "index.html")
    header = tpl[tpl.find("<body>"):tpl.find("<main>")]
    footer = tpl[tpl.find("<footer"):tpl.find("</footer>") + len("</footer>")]
    if 'href="/it/paga-giornaliera/"' not in footer:
        if '<a href="/it/registro-ore-lavorate/">Registro ore</a>' in footer:
            footer = footer.replace(
                '<a href="/it/registro-ore-lavorate/">Registro ore</a>',
                '<a href="/it/paga-giornaliera/">Paga giornaliera</a>\n        '
                '<a href="/it/registro-ore-lavorate/">Registro ore</a>')
        else:
            footer = footer.replace("</nav>", '<a href="/it/paga-giornaliera/">Paga giornaliera</a>\n      </nav>', 1)
    head = """<!doctype html>
<html lang="it" dir="ltr">
<head>  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
  </script>

  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>%(title)s</title>
  <meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<link rel="alternate" hreflang="it" href="%(url)s">
<link rel="alternate" hreflang="x-default" href="%(url)s">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta name="author" content="MD Nexa">
  <meta name="theme-color" content="#05070f">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700;900&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/styles.css?v=17">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="MD Nexa">
  <meta property="og:url" content="%(url)s">
  <meta property="og:title" content="%(title)s">
  <meta property="og:description" content="%(desc)s">
  <meta property="og:locale" content="it_IT">
  <meta property="og:image" content="https://mdnexa.online/assets/covers/og-md-work.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://mdnexa.online/assets/covers/og-md-work.jpg">
  <script type="application/ld+json">
%(ld)s
  </script>
</head>
""" % dict(title=TITLE, desc=DESC, url=URL, ld=ld_json())
    main = """
  <main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Guida pratica</p>
        <h1 class="hero-title" style="max-width:22ch">
          <span class="line-1">Quanto vale</span>
          <span class="line-2 grad-text">una giornata?</span>
        </h1>
        <p class="hero-sub">Dalla paga mensile alla paga giornaliera: la formula, i giorni da contare, le mezze giornate e tre esempi in euro.</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap about-grid">
        <div class="about-copy">
          <h2 class="section-title">1. La formula della paga giornaliera</h2>
          <p>Si parte dallo stipendio mensile e dai giorni lavorativi:</p>
          <p><strong>Paga giornaliera = stipendio mensile ÷ giorni lavorativi</strong></p>
          <p>Esempio: 1.800,00 € ÷ 22 giorni = <strong>81,82 €</strong> al giorno. Se il tuo contratto prevede un divisore fisso (per esempio 26 giorni per chi lavora sei giorni a settimana), si usa quel numero per tutte le giornate.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Dalla paga oraria alla giornata</h2>
          <p>Se conosci la paga oraria, moltiplica per le ore della giornata intera:</p>
          <p><strong>Paga giornaliera = paga oraria × ore della giornata</strong></p>
          <p>Esempio: 10,50 € l'ora × 8 ore = <strong>84,00 €</strong>. Una mezza giornata vale metà della paga giornaliera, salvo un accordo diverso scritto.</p>
        </div>
      </div>
    </section>

    <section class="about">
      <div class="wrap about-grid">
        <div class="about-copy">
          <h2 class="section-title">3. Mezze giornate, ore in più e assenze</h2>
          <p><strong>Giornata intera:</strong> 84,00 € nell'esempio qui sopra.</p>
          <p><strong>Mezza giornata:</strong> 42,00 €, cioè metà della paga giornaliera.</p>
          <p><strong>Ore in più:</strong> si contano a parte, con la maggiorazione prevista dal contratto collettivo.</p>
          <p><strong>Assenza non retribuita:</strong> si toglie dalla paga giornaliera.</p>
          <p>I numeri sono esempi: il calcolo ufficiale dipende dal contratto e dal CCNL. Per questo conviene annotare ogni giorno, invece di ricostruire tutto a fine mese.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Domande frequenti</h2>
          %(faq)s
        </div>
      </div>
    </section>

    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>L'app</p>
          <h2 class="section-title">Annota giornate e ore in MD Work</h2>
          <p class="section-sub">Un registro di lavoro semplice per Android: giornate intere e mezze giornate, ore in più, entrate e spese, con i totali per giorno o per mese — gratuita e senza account.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="https://play.google.com/store/apps/details?id=app.mdwork.notebook" target="_blank" rel="noopener">Scarica MD Work da Google Play</a>
          <a class="btn btn-outline" href="/it/registro-ore-lavorate/">Il registro delle ore</a>
        </div>
        <p class="section-sub" style="margin-top:18px">Altre guide: <a href="/it/paga-oraria/">Paga oraria</a> · <a href="/it/busta-paga/">Busta paga mensilizzata</a> · <a href="/it/ore-non-pagate/">Ore non pagate</a> · <a href="/it/modello-ore-lavorate/">Modello ore lavorate</a></p>
      </div>
    </section>
  </main>

  """ % dict(faq=faq_html())
    html_text = head + header + main + footer + "\n</body>\n</html>\n"
    write(IT / "paga-giornaliera" / "index.html", html_text)


def link_pages():
    # Every Italian page links to the new guide in its footer nav.
    for f in sorted(IT.glob("**/index.html")):
        if f.parent.name == "paga-giornaliera":
            continue
        s = read(f)
        if 'href="/it/paga-giornaliera/"' in s:
            continue
        m = re.search(r'<nav class="foot-nav"[^>]*>.*?</nav>', s, re.S)
        if not m:
            continue
        nav = m.group(0)
        new = nav.replace("</nav>", '<a href="/it/paga-giornaliera/">Paga giornaliera</a>\n      </nav>', 1)
        s = s[:m.start()] + new + s[m.end():]
        write(f, s)
        print("footer link added:", f.relative_to(ROOT))

    # it/index.html: a visible "Altre guide" block before the MD Work section.
    f = IT / "index.html"
    s = read(f)
    s = re.sub(r"<!--it-guides-->.*?<!--/it-guides-->", "", s, flags=re.S)
    block = """<!--it-guides--><section class="about" id="guide">
      <div class="wrap about-grid">
        <div class="about-copy">
          <h2 class="section-title">Altre guide su paga e ore</h2>
          <p>Guide pratiche con esempi in euro: <a href="/it/paga-giornaliera/">paga giornaliera</a> · <a href="/it/paga-giornaliera-badanti-colf/">paga giornaliera per badanti e colf</a> · <a href="/it/paga-giornaliera-festivi-domeniche/">festivi e domeniche</a> · <a href="/it/lavoro-a-chiamata-paga-giornaliera/">lavoro a chiamata</a> · <a href="/it/paga-oraria/">paga oraria</a> · <a href="/it/busta-paga/">busta paga mensilizzata</a> · <a href="/it/registro-ore-lavorate/">registro ore lavorate</a> · <a href="/it/ore-non-pagate/">ore non pagate</a> · <a href="/it/modello-ore-lavorate/">modello ore lavorate</a> · <a href="/it/articoli/">tutti gli articoli</a>.</p>
        </div>
      </div>
    </section><!--/it-guides-->
    """
    i = s.find('<section class="products">')
    if i > 0:
        s = s[:i] + block + s[i:]
    # footer nav: add the guide links (each once)
    m = re.search(r'<nav class="foot-nav"[^>]*>.*?</nav>', s, re.S)
    if m:
        nav = m.group(0)
        add = ''
        for href, label in [("/it/paga-giornaliera/", "Paga giornaliera"),
                            ("/it/paga-oraria/", "Paga oraria"),
                            ("/it/busta-paga/", "Busta paga"),
                            ("/it/registro-ore-lavorate/", "Registro ore"),
                            ("/it/articoli/", "Articoli")]:
            if 'href="%s"' % href not in nav:
                add += '        <a href="%s">%s</a>\n' % (href, label)
        if add:
            nav = nav.replace("</nav>", add + "      </nav>", 1)
            s = s[:m.start()] + nav + s[m.end():]
    write(f, s)


def sitemap():
    f = ROOT / "sitemap.xml"
    s = read(f)
    if URL not in s:
        block = ("<url>\n  <loc>%s</loc>\n  <lastmod>%s</lastmod>\n  <changefreq>monthly</changefreq>\n"
                 "  <priority>0.7</priority>\n</url>\n" % (URL, TODAY))
        s = s.replace("</urlset>", block + "</urlset>")
        write(f, s)
        print("sitemap: added", URL)


def main():
    page()
    link_pages()
    sitemap()
    print("it/paga-giornaliera/index.html written")


if __name__ == "__main__":
    main()
