#!/usr/bin/env python3
"""Build three new Italian guides in the work-and-pay cluster.

  it/paga-giornaliera-badanti-colf/      paga giornaliera for carers and cleaners
  it/paga-giornaliera-festivi-domeniche/ Sundays and public holidays
  it/lavoro-a-chiamata-paga-giornaliera/ on-call work, paid by the day

Each guide links to /it/paga-giornaliera/ and to the browser games (/play/).
It also refreshes the "Altre guide" block on it/index.html, the list on
it/articoli/index.html, the cross-links on paga-giornaliera and sitemap.xml.

    python3 tools/build_italy_guides.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
IT = ROOT / "it"
BASE = "https://mdnexa.online"
TODAY = "2026-12-27"
OG = BASE + "/assets/covers/og-md-work.jpg"
MDWORK = "https://play.google.com/store/apps/details?id=app.mdwork.notebook"

GAMES_BLOCK = """    <section class="about" id="pause">
      <div class="wrap about-grid">
        <div class="about-copy">
          <h2 class="section-title">Quando stacchi: giochi gratis nel browser</h2>
          <p>Nelle pause non serve scaricare niente. L'arcade di MD Nexa ha 70 giochi gratuiti che funzionano nel browser, anche sul telefono, senza account e senza pubblicità dentro i giochi.</p>
          <p><a href="/play/">Tutti i giochi</a> · <a href="/play/2048/">2048</a> · <a href="/play/chess/">Scacchi</a> · <a href="/play/bubble-shooter/">Bubble Shooter</a> · <a href="/play/daily-games/">Il gioco del giorno</a></p>
        </div>
      </div>
    </section>
"""

GUIDES = [
    {
        "slug": "paga-giornaliera-badanti-colf",
        "title": "Paga giornaliera per badanti e colf: come si calcola",
        "desc": "Come si calcola la paga giornaliera di badanti e colf: paga oraria, giornata intera, mezza giornata, notti e riposo, con esempi in euro.",
        "eyebrow": "Guida · Badanti e colf",
        "h1a": "Quanto vale",
        "h1b": "una giornata",
        "sub": "Per colf e badanti la paga si fissa a ore, a giornata o al mese. Qui trovi le tre formule, gli esempi in euro, le notti e il giorno di riposo, e come annotare tutto giorno per giorno.",
        "body1": """
          <h2 class="section-title">1. Dalla paga mensile alla paga giornaliera</h2>
          <p>Se l'accordo parla di stipendio mensile, la paga giornaliera si calcola con una divisione:</p>
          <p><strong>Paga giornaliera = stipendio mensile ÷ giorni lavorativi</strong></p>
          <p>Esempio: 1.300,00 € ÷ 22 giorni = <strong>59,09 €</strong> al giorno. Se il contratto prevede un divisore fisso (per esempio 26 giorni per chi lavora sei giorni a settimana), si usa quel numero per tutte le giornate.</p>
          <p>Se invece l'accordo è a ore, si moltiplica la paga oraria per le ore della giornata:</p>
          <p><strong>Paga giornaliera = paga oraria × ore della giornata</strong></p>
          <p>Esempio: 9,00 € l'ora × 8 ore = <strong>72,00 €</strong> al giorno.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Giornata intera, mezza giornata, ore in più</h2>
          <p><strong>Giornata intera:</strong> 72,00 € nell'esempio qui sopra.</p>
          <p><strong>Mezza giornata:</strong> di regola 36,00 €, cioè metà della paga giornaliera, salvo un accordo diverso scritto.</p>
          <p><strong>Ore in più:</strong> si contano a parte, con la maggiorazione prevista dal contratto collettivo.</p>
          <p>La regola che evita quasi tutte le discussioni: scrivere una volta, sul contratto o in un messaggio, quanto vale una giornata intera e quanto una mezza giornata. Poi si applica sempre lo stesso numero.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Notti, riposo settimanale e convivenza</h2>
          <p><strong>La notte:</strong> se dormi in casa, il tempo di presenza notturna si paga secondo l'accordo, spesso con un'indennità fissa per notte. Annota le notti a parte, con la data: una notte dimenticata a settimana diventa quattro al mese.</p>
          <p><strong>Il giorno di riposo:</strong> di norma non si lavora e non si conta come giornata lavorata. Se lavori nel giorno di riposo, vale la maggiorazione prevista dal contratto.</p>
          <p><strong>Vitto e alloggio:</strong> chi vive in casa segue le regole dell'accordo scritto, con l'eventuale trattenuta indicata in busta.</p>
          <p>I numeri sono esempi: il calcolo ufficiale dipende dal contratto e dal CCNL. Per questo conviene annotare ogni giorno, invece di ricostruire tutto a fine mese.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Domande frequenti</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">5. Perché scrivere tutto ogni giorno</h2>
          <p>Con mezze giornate, notti e giorni di riposo, a fine mese la memoria non basta. Un'app sul telefono risolve il problema: registri la giornata in due tocchi e il totale è già pronto quando arriva il conteggio.</p>
          <p>Per la formula completa dalla paga oraria o mensile vedi la guida sulla <a href="/it/paga-giornaliera/">paga giornaliera</a>.</p>
        """,
        "faq": [
            ("Come si calcola la paga giornaliera di una badante?",
             "Stipendio mensile diviso i giorni lavorativi, oppure paga oraria per le ore della giornata. Esempio: 9,00 € l'ora per 8 ore fanno 72,00 € al giorno."),
            ("La mezza giornata si paga metà?",
             "Nel caso più comune sì: metà della paga giornaliera, salvo un accordo scritto diverso."),
            ("La notte si paga come una giornata?",
             "Dipende dall'accordo: spesso si aggiunge un'indennità fissa per notte. Annota le notti a parte, con la data."),
            ("Il giorno di riposo è pagato?",
             "Di regola il riposo non si lavora e non si conta come giornata lavorata. Se lavori nel giorno di riposo, si applica la maggiorazione del contratto."),
            ("Dove posso segnare giornate, ore e notti?",
             "In MD Work, gratuita su Google Play, senza account: giornate intere, mezze giornate, ore, note e riepilogo mensile. Tutto resta sul telefono."),
        ],
    },
    {
        "slug": "paga-giornaliera-festivi-domeniche",
        "title": "Paga giornaliera nei festivi e di domenica: come si calcola",
        "desc": "Paga giornaliera nei giorni festivi e alla domenica: come si applica la maggiorazione, esempi in euro, riposo compensativo e cosa segnare nel registro.",
        "eyebrow": "Guida · Festivi e domeniche",
        "h1a": "Lavorare",
        "h1b": "di domenica",
        "sub": "La domenica e i giorni festivi non valgono come una giornata normale. Ecco come si applica la maggiorazione, con esempi in euro, e cosa fare con il riposo compensativo.",
        "body1": """
          <h2 class="section-title">1. Cosa cambia in un festivo o di domenica</h2>
          <p>Si parte dalla paga giornaliera normale e si moltiplica per un coefficiente di maggiorazione. Il numero lo decide il contratto collettivo o l'accordo:</p>
          <p><strong>Paga del festivo = paga giornaliera × coefficiente</strong></p>
          <p>Esempio con una giornata da 72,00 €:</p>
          <p>• coefficiente 1,2 → 72,00 × 1,2 = <strong>86,40 €</strong><br>• coefficiente 1,5 → 72,00 × 1,5 = <strong>108,00 €</strong></p>
          <p>Sono esempi aritmetici: controlla nel tuo contratto quale coefficiente si applica, e usalo per tutte le domeniche e i festivi.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Domenica lavorata e riposo compensativo</h2>
          <p>Se lavori la domenica, il riposo settimanale può spostarsi in un altro giorno della settimana. Sono due cose diverse e vanno segnate entrambe: la domenica lavorata, con la sua maggiorazione, e il giorno di riposo preso dopo.</p>
          <p>Se il riposo non arriva, hai un dato in più da mostrare: per questo conviene scrivere la data di ogni domenica lavorata, senza aspettare fine mese.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Festivi in mezzo alla settimana</h2>
          <p>Un festivo che cade di martedì o di giovedì segue la stessa regola della domenica: paga giornaliera × coefficiente del contratto. Nel registro conviene scrivere la data e il nome del festivo, invece di un generico «tot festivi».</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Un mese di esempio</h2>
          <p>10 giornate normali × 72,00 € = 720,00 €<br>2 domeniche × 86,40 € = 172,80 €<br><strong>Totale: 892,80 €</strong></p>
          <p>Se lo stesso mese avesse tre domeniche: 720,00 + 3 × 86,40 = <strong>979,20 €</strong>. La differenza si vede solo se ogni domenica è segnata con la sua data.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Domande frequenti</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Perché serve il registro</h2>
          <p>La formula completa dalla paga mensile o oraria è nella guida sulla <a href="/it/paga-giornaliera/">paga giornaliera</a>. Il resto lo fa il registro: data, tipo di giornata, ore e importo, con il totale del mese già pronto.</p>
        """,
        "faq": [
            ("Quanto si paga una domenica lavorata?",
             "Paga giornaliera per il coefficiente previsto dal contratto. Esempio con 1,2: 72,00 × 1,2 = 86,40 €."),
            ("La domenica si paga sempre il 50% in più?",
             "Non esiste una regola unica: dipende dal CCNL e dall'accordo. Controlla il coefficiente scritto e applicalo a tutte le domeniche."),
            ("Se prendo il riposo compensativo, la domenica è pagata?",
             "Di regola la domenica lavorata si paga con la maggiorazione; il riposo preso dopo è il giorno di riposo spostato. Annota entrambi."),
            ("Un festivo a metà settimana si paga come la domenica?",
             "Di norma sì, con lo stesso coefficiente previsto dal contratto."),
            ("Come conto quante domeniche e festivi ho fatto?",
             "Annota ogni giorno con la data e il tipo (normale, domenica, festivo): in MD Work il riepilogo del mese somma tutto senza rifare i conti."),
        ],
    },
    {
        "slug": "lavoro-a-chiamata-paga-giornaliera",
        "title": "Lavoro a chiamata: come si calcola la paga per giornata",
        "desc": "Lavoro a chiamata e paga a giornata: come contare giorni, mezze giornate e ore in più, esempio di mese in euro e come preparare il conto senza errori.",
        "eyebrow": "Guida · Lavoro a chiamata",
        "h1a": "Paga a giornata,",
        "h1b": "senza sorprese",
        "sub": "Nel lavoro a chiamata i giorni cambiano ogni mese. Ecco come si calcola la paga per giornata, come si contano mezze giornate e ore in più, e un mese di esempio in euro.",
        "body1": """
          <h2 class="section-title">1. Paga a giornata o a ore: due modi di contare</h2>
          <p>Se l'accordo è a giornata, ogni chiamata vale una cifra fissa. Esempio: <strong>75,00 € al giorno</strong>.</p>
          <p>Se l'accordo è a ore, si moltiplica la paga oraria per le ore lavorate. Esempio: 9,50 € × 8 ore = <strong>76,00 €</strong> al giorno.</p>
          <p>La differenza conta nelle giornate corte: con la paga a giornata una chiamata di tre ore vale la giornata intera, con la paga a ore vale solo per le ore fatte. Per questo il tipo di accordo va scritto.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Mezze giornate e chiamate brevi</h2>
          <p><strong>Mezza giornata:</strong> di regola metà della paga giornaliera, salvo un accordo diverso scritto.</p>
          <p><strong>Chiamata breve a ore:</strong> ore lavorate × paga oraria.</p>
          <p><strong>Ore in più:</strong> paga oraria × coefficiente di maggiorazione × ore in più. Esempio: 9,50 × 1,25 × 4 ore = <strong>47,50 €</strong>.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Un mese di esempio</h2>
          <p>12 giornate intere × 75,00 € = 900,00 €<br>3 mezze giornate × 37,50 € = 112,50 €<br>4 ore in più = 47,50 €<br><strong>Totale: 1.060,00 €</strong></p>
          <p>Lo stesso mese con 14 giornate intere arriva a 1.210,00 € (900,00 + 2 × 75,00 + 112,50 + 47,50 = 1.210,00 €). Con il registro pronto, il conto si prepara in un minuto.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Senza chiamata non c'è giornata</h2>
          <p>Nel lavoro a chiamata i giorni senza chiamata non si contano come giornate lavorate: si contano solo le date in cui hai lavorato davvero. Per questo il registro deve riportare le date, non solo il numero dei giorni.</p>
          <p>Segna la giornata lo stesso giorno, quando torni a casa: tipo di giornata, ore e importo. A fine mese il totale è la somma di dati veri, non una stima.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Domande frequenti</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Il registro al posto dei foglietti</h2>
          <p>La formula completa dalla paga mensile o oraria è nella guida sulla <a href="/it/paga-giornaliera/">paga giornaliera</a>. Per tenere il conto di giorni e mezze giornate, MD Work fa le somme al posto tuo.</p>
        """,
        "faq": [
            ("Come si calcola la paga di una giornata a chiamata?",
             "Cifra giornaliera fissata nell'accordo, oppure paga oraria per le ore lavorate. Esempio: 9,50 × 8 = 76,00 €."),
            ("La mezza giornata si paga metà?",
             "Di regola sì: metà della paga giornaliera, salvo un patto scritto diverso."),
            ("I giorni in cui non vengo chiamato sono pagati?",
             "Di norma no: si contano solo i giorni lavorati. Per questo il registro deve riportare le date delle chiamate."),
            ("Le ore in più hanno la maggiorazione?",
             "Dipende dal contratto: annota ore normali e ore in più separate, con la percentuale applicata."),
            ("Dove posso segnare giornate e ore?",
             "In MD Work, gratuita su Google Play, senza account: giornate intere, mezze giornate, ore, importi e riepilogo mensile. Tutto resta sul telefono."),
        ],
    },
]

IT_INDEX_GUIDES = """<!--it-guides--><section class="about" id="guide">
      <div class="wrap about-grid">
        <div class="about-copy">
          <h2 class="section-title">Altre guide su paga e ore</h2>
          <p>Guide pratiche con esempi in euro: <a href="/it/paga-giornaliera/">paga giornaliera</a> · <a href="/it/paga-giornaliera-badanti-colf/">paga giornaliera per badanti e colf</a> · <a href="/it/paga-giornaliera-festivi-domeniche/">festivi e domeniche</a> · <a href="/it/lavoro-a-chiamata-paga-giornaliera/">lavoro a chiamata</a> · <a href="/it/paga-oraria/">paga oraria</a> · <a href="/it/busta-paga/">busta paga mensilizzata</a> · <a href="/it/registro-ore-lavorate/">registro ore lavorate</a> · <a href="/it/ore-non-pagate/">ore non pagate</a> · <a href="/it/modello-ore-lavorate/">modello ore lavorate</a> · <a href="/it/articoli/">tutti gli articoli</a>.</p>
          <p>Quando stacchi: <a href="/play/">giochi gratis nel browser</a>.</p>
        </div>
      </div>
    </section><!--/it-guides-->"""


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def url(slug):
    return BASE + "/it/" + slug + "/"


def faq_html(faq):
    items = "".join(
        '            <div class="faq-item"><dt>%s</dt><dd>%s</dd></div>\n' % (q, a)
        for q, a in faq)
    return '<dl class="faq">\n' + items + '          </dl>'


def ld_json(g, faq):
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": g["title"],
                "description": g["desc"],
                "inLanguage": "it",
                "url": url(g["slug"]),
                "datePublished": TODAY,
                "dateModified": TODAY,
                "author": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
                "publisher": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
                "mainEntityOfPage": url(g["slug"]),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/it/"},
                    {"@type": "ListItem", "position": 2, "name": "Articoli", "item": BASE + "/it/articoli/"},
                    {"@type": "ListItem", "position": 3, "name": g["title"], "item": url(g["slug"])},
                ],
            },
            {
                "@type": "FAQPage",
                "url": url(g["slug"]),
                "inLanguage": "it",
                "mainEntity": [
                    {"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faq
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def head(g, faq):
    return """<!doctype html>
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
  <meta property="og:image" content="%(og)s">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="%(og)s">
  <script type="application/ld+json">
%(ld)s
  </script>
</head>
""" % dict(title=g["title"], desc=g["desc"], url=url(g["slug"]), og=OG, ld=ld_json(g, faq))


def main_html(g, faq):
    return """
  <main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>%(eyebrow)s</p>
        <h1 class="hero-title" style="max-width:22ch">
          <span class="line-1">%(h1a)s</span>
          <span class="line-2 grad-text">%(h1b)s</span>
        </h1>
        <p class="hero-sub">%(sub)s</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap about-grid">
        <div class="about-copy">%(body1)s
        </div>
      </div>
    </section>

    <section class="about">
      <div class="wrap about-grid">
        <div class="about-copy">%(body2)s
        </div>
      </div>
    </section>

%(games)s
    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>L'app</p>
          <h2 class="section-title">Annota giornate e ore in MD Work</h2>
          <p class="section-sub">Un registro di lavoro semplice per Android: giornate intere e mezze giornate, ore in più, entrate e spese, con i totali per giorno o per mese — gratuita e senza account.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="%(mdwork)s" target="_blank" rel="noopener">Scarica MD Work da Google Play</a>
          <a class="btn btn-outline" href="/it/registro-ore-lavorate/">Il registro delle ore</a>
        </div>
        <p class="section-sub" style="margin-top:18px">Altre guide: <a href="/it/paga-giornaliera/">Paga giornaliera</a> · <a href="/it/paga-giornaliera-badanti-colf/">Badanti e colf</a> · <a href="/it/paga-giornaliera-festivi-domeniche/">Festivi e domeniche</a> · <a href="/it/lavoro-a-chiamata-paga-giornaliera/">Lavoro a chiamata</a> · <a href="/it/paga-oraria/">Paga oraria</a> · <a href="/it/busta-paga/">Busta paga</a> · <a href="/it/articoli/">Tutti gli articoli</a></p>
      </div>
    </section>
  </main>

  """ % dict(eyebrow=g["eyebrow"], h1a=g["h1a"], h1b=g["h1b"], sub=g["sub"],
             body1=g["body1"], body2=g["body2"] % dict(faq=faq_html(faq)),
             games=GAMES_BLOCK, mdwork=MDWORK)


def build_pages():
    tpl = read(IT / "paga-giornaliera" / "index.html")
    header = tpl[tpl.find("<body>"):tpl.find("<main>")]
    footer = tpl[tpl.find("<footer"):tpl.find("</footer>") + len("</footer>")]
    for g in GUIDES:
        html_text = head(g, g["faq"]) + header + main_html(g, g["faq"]) + footer + "\n</body>\n</html>\n"
        write(IT / g["slug"] / "index.html", html_text)
        print("written:", "it/%s/index.html" % g["slug"])


def fix_it_index():
    f = IT / "index.html"
    s = read(f)
    s2 = re.sub(r"<!--it-guides-->.*?<!--/it-guides-->", IT_INDEX_GUIDES, s, flags=re.S)
    if s2 != s:
        write(f, s2)
        print("it/index.html: guide block updated")


def fix_articoli():
    f = IT / "articoli" / "index.html"
    s = read(f)
    marker = '<h2 class="section-title" style="margin-block-start:34px">E poi c\'è la parte pratica</h2>'
    new_entries = [
        ("paga-giornaliera-badanti-colf",
         "Paga giornaliera per badanti e colf: come si calcola",
         "Paga oraria o mensile, giornata intera, mezza giornata, notti e giorno di riposo: le formule con esempi in euro."),
        ("paga-giornaliera-festivi-domeniche",
         "Paga giornaliera nei festivi e di domenica: come si calcola",
         "La maggiorazione per domeniche e festivi, il riposo compensativo e un mese di esempio calcolato voce per voce."),
        ("lavoro-a-chiamata-paga-giornaliera",
         "Lavoro a chiamata: come si calcola la paga per giornata",
         "Giornate intere, mezze giornate e ore in più quando le chiamate cambiano ogni mese, con un esempio in euro."),
    ]
    add = ""
    for slug, title, desc in new_entries:
        if 'href="/it/%s/"' % slug in s:
            continue
        add += ('          <h2 class="section-title" style="margin-block-start:34px"><a href="/it/%s/">%s</a></h2>\n'
                '          <p>%s</p>\n\n' % (slug, title, desc))
    if add and marker in s:
        s = s.replace(marker, add + marker, 1)
        write(f, s)
        print("it/articoli: entries added")


def fix_paga_giornaliera():
    f = IT / "paga-giornaliera" / "index.html"
    s = read(f)
    if 'href="/it/paga-giornaliera-badanti-colf/"' in s:
        return
    old = 'Altre guide: <a href="/it/paga-oraria/">Paga oraria</a>'
    new = ('Altre guide: <a href="/it/paga-giornaliera-badanti-colf/">Paga giornaliera per badanti e colf</a> · '
           '<a href="/it/paga-giornaliera-festivi-domeniche/">Festivi e domeniche</a> · '
           '<a href="/it/lavoro-a-chiamata-paga-giornaliera/">Lavoro a chiamata</a> · '
           '<a href="/it/paga-oraria/">Paga oraria</a>')
    if old in s:
        s = s.replace(old, new, 1)
        write(f, s)
        print("paga-giornaliera: cross-links updated")


def sitemap():
    f = ROOT / "sitemap.xml"
    s = read(f)
    add = ""
    for g in GUIDES:
        u = url(g["slug"])
        if "<loc>%s</loc>" % u in s:
            continue
        add += ("<url>\n  <loc>%s</loc>\n  <lastmod>%s</lastmod>\n  <changefreq>monthly</changefreq>\n"
                "  <priority>0.7</priority>\n"
                "  <xhtml:link rel=\"alternate\" hreflang=\"it\" href=\"%s\"/>\n"
                "  <xhtml:link rel=\"alternate\" hreflang=\"x-default\" href=\"%s\"/>\n"
                "</url>\n" % (u, TODAY, u, u))
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        write(f, s)
        print("sitemap.xml: added 3 URLs")


def main():
    build_pages()
    fix_it_index()
    fix_articoli()
    fix_paga_giornaliera()
    sitemap()


if __name__ == "__main__":
    main()
