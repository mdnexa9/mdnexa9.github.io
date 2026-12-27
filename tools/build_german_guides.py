#!/usr/bin/env python3
"""Build three German guides in the work-and-pay cluster.

  de/tagessatz-berechnen/                 day rate from a monthly salary or hourly rate
  de/sonntagsarbeit-feiertage/            Sundays and public holidays
  de/haushaltshilfe-kinderbetreuung/      home helps and childminders

Each guide links to /de/arbeitsstunden-berechnen/, to the other German guides
and to the browser games (/play/). It also updates the guide block on
de/index.html, the cross-links on de/arbeitsstunden-berechnen/ and sitemap.xml.

    python3 tools/build_german_guides.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DE = ROOT / "de"
BASE = "https://mdnexa.online"
TODAY = "2026-12-27"
OG = BASE + "/assets/og-card-v5.jpg"
MDWORK = "https://play.google.com/store/apps/details?id=app.mdwork.notebook"

HEADER = """<body>
  <div class="stars" aria-hidden="true"></div>

  <header class="site-head">
    <div class="wrap head-in">
      <a class="brand" href="/de/" aria-label="MD Nexa">
        <img src="/assets/logo.svg" alt="MD Nexa logo" width="38" height="38" decoding="async" loading="eager">
        <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
      </a>
      <nav class="nav" aria-label="Bereiche">
        <a class="nav-link" href="/de/">Start</a>
        <a class="nav-link" href="/de/arbeitsstunden-berechnen/">Arbeitsstunden</a>
        <a class="nav-link" href="/md-work/">MD Work</a>
        <a class="nav-link" href="/#contact">Kontakt</a>
      </nav>
      <div class="head-actions">
        <a class="btn btn-ghost" href="/fr/salaire-journalier/" hreflang="fr" lang="fr">FR</a>
      </div>
    </div>
  </header>

"""

FOOTER = """  <footer class="site-foot">
    <div class="wrap foot-in">
      <div class="foot-brand">
        <a class="brand" href="/de/" aria-label="MD Nexa">
          <img src="/assets/logo.svg" alt="MD Nexa logo" width="34" height="34" decoding="async" loading="eager">
          <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
        </a>
        <p>Unabhängiges Software-Studio: Apps, Spiele und digitale Plattformen.</p>
      </div>
      <nav class="foot-nav" aria-label="Links">
        <a href="/de/">Start</a>
        <a href="/de/arbeitsstunden-berechnen/">Arbeitsstunden</a>
        <a href="/de/tagessatz-berechnen/">Tagessatz</a>
        <a href="/de/sonntagsarbeit-feiertage/">Sonntag und Feiertage</a>
        <a href="/de/haushaltshilfe-kinderbetreuung/">Haushaltshilfe</a>
        <a href="/play/">Spiele gratis</a>
        <a href="/md-work/">MD Work</a>
        <a href="/">English</a>
        <a href="/#contact">Kontakt</a>
      </nav>
      <p class="foot-social" dir="ltr" style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap;margin-top:14px;font-size:14px">
        <a href="https://www.facebook.com/p/MD-Nexa-61596090351733" target="_blank" rel="me noopener">Facebook</a>
        <a href="https://www.tiktok.com/@mdnexa.studio" target="_blank" rel="me noopener">TikTok</a>
        <a href="https://www.youtube.com/@mdnexa.studio" target="_blank" rel="me noopener">YouTube</a>
        <a href="https://www.instagram.com/mdnexa.studio/" target="_blank" rel="me noopener">Instagram</a>
      </p>
      <p class="copy" dir="ltr">© <span>2026</span> MD Nexa · mdnexa.online</p>
    </div>
  </footer>
<script>
(function () {
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var a = t.closest('a[href*="play.google.com"]');
    if (!a) return;
    var m = a.href.match(/id=([A-Za-z0-9_.]+)/);
    if (typeof gtag === 'function') {
      gtag('event', 'play_click', {
        link_url: a.href,
        app_id: m ? m[1] : '',
        page_path: location.pathname
      });
    }
  }, true);
})();
</script>
</body>
</html>
"""

GAMES_BLOCK = """    <section class="about" id="pause">
      <div class="wrap about-grid">
        <div class="about-copy">
          <h2 class="section-title">In der Pause: kostenlose Spiele im Browser</h2>
          <p>In der Pause muss nichts heruntergeladen werden. Die Arcade von MD Nexa hat 70 kostenlose Spiele, die im Browser laufen, auch auf dem Handy, ohne Konto und ohne Werbung in den Spielen.</p>
          <p><a href="/play/">Alle Spiele</a> · <a href="/play/2048/">2048</a> · <a href="/play/chess/">Schach</a> · <a href="/play/bubble-shooter/">Bubble Shooter</a> · <a href="/play/daily-games/">Das Spiel des Tages</a></p>
        </div>
      </div>
    </section>
"""

OTHER_GUIDES = ('<p>Weitere Ratgeber: <a href="/de/arbeitsstunden-berechnen/">Arbeitsstunden</a> · '
                '<a href="/de/tagessatz-berechnen/">Tagessatz</a> · '
                '<a href="/de/sonntagsarbeit-feiertage/">Sonntag und Feiertage</a> · '
                '<a href="/de/haushaltshilfe-kinderbetreuung/">Haushaltshilfe und Kinderbetreuung</a> · '
                '<a href="/play/">Spiele gratis</a></p>')

GUIDES = [
    {
        "slug": "tagessatz-berechnen",
        "title": "Tagessatz berechnen: Formel und Beispiele",
        "desc": "Tagessatz berechnen aus Monatsgehalt oder Stundenlohn: Formel, Arbeitstage, halber Tag, Überstunden und ein Beispielmonat in Euro.",
        "eyebrow": "Ratgeber · Tagessatz",
        "h1a": "Wie viel ist",
        "h1b": "ein Arbeitstag wert?",
        "sub": "Vom Monatsgehalt zum Tagessatz und vom Stundenlohn zum vollen Tag: die Formel, halbe Tage, Überstunden und ein Beispielmonat in Euro.",
        "body1": """
          <h2 class="section-title">1. Die Formel für den Tagessatz</h2>
          <p>Man geht vom Monatsgehalt und den Arbeitstagen aus:</p>
          <p><strong>Tagessatz = Monatsgehalt ÷ Arbeitstage</strong></p>
          <p>Beispiel: 1.800,00 € ÷ 22 Tage = <strong>81,82 €</strong> pro Tag. Steht im Vertrag ein Teiler (zum Beispiel 26 Tage bei sechs Arbeitstagen pro Woche), gilt diese Zahl für alle Tage.</p>
          <p>Achtung bei einem Punkt, der alles ändert: Ein Monat mit 21 oder 23 Arbeitstagen ergibt beim gleichen Gehalt einen anderen Tagessatz. Darum gilt immer dieselbe Regel, und sie wird aufgeschrieben.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Vom Stundenlohn zum Tag</h2>
          <p>Ist der Vertrag pro Stunde, multipliziert man den Stundenlohn mit den Stunden des Tages:</p>
          <p><strong>Tagessatz = Stundenlohn × Stunden pro Tag</strong></p>
          <p>Beispiel: 10,50 € pro Stunde × 8 Stunden = <strong>84,00 €</strong> pro Tag. Dauert der Tag 10 Stunden, ergibt derselbe Satz 105,00 €, und der Stundenlohn bleibt gleich: Es ändern sich die Stunden.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Halbe Tage, Überstunden und Fehltage</h2>
          <p><strong>Voller Tag:</strong> 84,00 € im Beispiel oben.</p>
          <p><strong>Halber Tag:</strong> in der Regel die Hälfte des Tagessatzes, 42,00 €, außer bei einer anderen schriftlichen Vereinbarung.</p>
          <p><strong>Überstunden:</strong> Sie werden getrennt gezählt, mit dem Zuschlag aus dem Vertrag: Stundenlohn × Zuschlag × Stunden. Bei 10,50 € pro Stunde sind 4 Stunden mit 25 Prozent Zuschlag 10,50 × 1,25 × 4 = <strong>52,50 €</strong>.</p>
          <p><strong>Unbezahlter Fehltag:</strong> Er wird vom Tagessatz abgezogen.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Ein Beispielmonat</h2>
          <p>12 volle Tage × 84,00 € = 1.008,00 €<br>2 halbe Tage × 42,00 € = 84,00 €<br>4 Überstunden = 52,50 €<br><strong>Summe: 1.144,50 €</strong></p>
          <p>Wenn jeder Tag einzeln notiert ist, ist die Monatssumme eine Addition und keine Schätzung. Und fehlt ein Tag oder ist einer zu viel, sieht man das in der Zeile, nicht erst am Ende.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Häufige Fragen</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Warum jeder Tag notiert wird</h2>
          <p>Ein Taschenrechner gibt den Tagessatz in fünf Sekunden. Der andere Faktor sind die Tage und Stunden, und die kennst nur du. Notiere sie am selben Tag am Ende der Schicht: voller Tag, halber Tag oder frei, mit den Überstunden in einer eigenen Spalte.</p>
        """,
        "faq": [
            ("Wie berechnet man den Tagessatz?",
             "Monatsgehalt geteilt durch die Arbeitstage, oder Stundenlohn mal Stunden pro Tag. Beispiel: 10,50 € × 8 h = 84,00 € pro Tag."),
            ("Teilt man immer durch 22 Tage?",
             "Das hängt von Vertrag und Monat ab. Man nimmt die tatsächlichen Arbeitstage (zum Beispiel 22) oder einen festen Teiler aus dem Vertrag (zum Beispiel 26)."),
            ("Wie viel ist ein halber Tag?",
             "In der Regel die Hälfte des Tagessatzes, außer bei einer anderen schriftlichen Vereinbarung."),
            ("Gibt es auf Überstunden einen Zuschlag?",
             "Das hängt vom Vertrag ab. Notiere normale Stunden und Überstunden getrennt, mit dem angewandten Zuschlag."),
            ("Wo notiere ich Tage und Stunden?",
             "In MD Work, kostenlos bei Google Play und ohne Konto: volle Tage, halbe Tage, Stunden und Monatsübersicht. Alles bleibt auf deinem Handy."),
        ],
    },
    {
        "slug": "sonntagsarbeit-feiertage",
        "title": "Sonntagsarbeit und Feiertage: wie sie bezahlt werden",
        "desc": "Wie Sonntagsarbeit und Feiertage bezahlt werden: Zuschlag auf den Tagessatz, Ausgleichstag, ein Beispielmonat in Euro und was du notieren musst.",
        "eyebrow": "Ratgeber · Sonntag und Feiertage",
        "h1a": "Arbeiten",
        "h1b": "am Sonntag",
        "sub": "Ein Sonntag oder Feiertag ist nicht wie ein normaler Tag. Hier steht, wie der Zuschlag gilt, mit Beispielen in Euro, und was du wegen des Ausgleichstags tun solltest.",
        "body1": """
          <h2 class="section-title">1. Was am Sonntag oder Feiertag anders ist</h2>
          <p>Man geht vom normalen Tagessatz aus und multipliziert ihn mit einem Zuschlagsfaktor. Die Zahl steht im Tarifvertrag oder in der Vereinbarung:</p>
          <p><strong>Bezahlung des Feiertags = Tagessatz × Faktor</strong></p>
          <p>Beispiel mit einem Tag von 72,00 €:</p>
          <p>• Faktor 1,2 → 72,00 × 1,2 = <strong>86,40 €</strong><br>• Faktor 1,5 → 72,00 × 1,5 = <strong>108,00 €</strong></p>
          <p>Das sind Rechenbeispiele: Lies in deinem Vertrag, welcher Faktor gilt, und wende ihn für alle Sonntage und Feiertage an.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Sonntagsarbeit und Ausgleichstag</h2>
          <p>Wenn du am Sonntag arbeitest, kann der wöchentliche Ruhetag auf einen anderen Tag der Woche wandern. Das sind zwei verschiedene Dinge, und beide werden notiert: der gearbeitete Sonntag mit seinem Zuschlag und der Ruhetag, den du danach nimmst.</p>
          <p>Kommt der Ruhetag nicht, hast du einen Beleg mehr, um ihn zu verlangen: Darum schreibt man das Datum jedes gearbeiteten Sonntags auf, ohne bis Monatsende zu warten.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Feiertage an Werktagen</h2>
          <p>Ein Feiertag, der auf einen Dienstag oder Donnerstag fällt, folgt derselben Regel wie der Sonntag: Tagessatz × Faktor aus dem Vertrag. Im Register schreibt man besser das Datum und den Namen des Feiertags statt einer allgemeinen Zeile „Feiertage gesamt“.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Ein Beispielmonat</h2>
          <p>10 normale Tage × 72,00 € = 720,00 €<br>2 Sonntage × 86,40 € = 172,80 €<br><strong>Summe: 892,80 €</strong></p>
          <p>Hätte derselbe Monat drei Sonntage: 720,00 + 3 × 86,40 = <strong>979,20 €</strong>. Der Unterschied ist nur zu sehen, wenn jeder Sonntag mit Datum notiert ist.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Häufige Fragen</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Warum das Register nötig ist</h2>
          <p>Die Formel aus Monatsgehalt oder Stundenlohn steht im Ratgeber <a href="/de/tagessatz-berechnen/">Tagessatz</a>. Den Rest macht das Register: Datum, Tagesart, Stunden und Betrag, mit der Monatssumme schon fertig.</p>
        """,
        "faq": [
            ("Wie viel wird für einen gearbeiteten Sonntag bezahlt?",
             "Der Tagessatz mal dem Faktor aus dem Vertrag. Beispiel mit 1,2: 72,00 × 1,2 = 86,40 €."),
            ("Wird der Sonntag immer 50 Prozent mehr bezahlt?",
             "Es gibt keine einheitliche Regel: Das hängt von Tarifvertrag und Vereinbarung ab. Lies den aufgeschriebenen Faktor und wende ihn auf alle Sonntage an."),
            ("Wenn ich einen Ausgleichstag nehme, wird der Sonntag bezahlt?",
             "In der Regel wird der gearbeitete Sonntag mit seinem Zuschlag bezahlt; der Tag danach ist der verschobene Ruhetag. Notiere beide."),
            ("Wird ein Feiertag an einem Werktag wie der Sonntag bezahlt?",
             "In der Regel ja, mit demselben Faktor aus dem Vertrag."),
            ("Wie zähle ich Sonntage und Feiertage?",
             "Notiere jeden Tag mit Datum und Art (normal, Sonntag, Feiertag): In MD Work addiert die Monatsübersicht alles ohne doppelte Zählung."),
        ],
    },
    {
        "slug": "haushaltshilfe-kinderbetreuung",
        "title": "Haushaltshilfe und Kinderbetreuung: der Lohn pro Tag",
        "desc": "Wie der Lohn pro Tag für Haushaltshilfen und Kinderbetreuung berechnet wird: Stundenlohn, voller Tag, halber Tag, Nächte und Ruhetag, mit Beispielen in Euro.",
        "eyebrow": "Ratgeber · Haushaltshilfe und Kinderbetreuung",
        "h1a": "Wie viel ist",
        "h1b": "ein Tag?",
        "sub": "In der Haushaltshilfe und Kinderbetreuung wird der Lohn pro Stunde, pro Tag oder pro Monat vereinbart. Hier stehen die drei Formeln, Beispiele in Euro, Nächte und Ruhetag, und wie du alles Tag für Tag notierst.",
        "body1": """
          <h2 class="section-title">1. Vom Monatsgehalt zum Lohn pro Tag</h2>
          <p>Spricht die Vereinbarung von einem Monatsgehalt, wird der Lohn pro Tag geteilt:</p>
          <p><strong>Lohn pro Tag = Monatsgehalt ÷ Arbeitstage</strong></p>
          <p>Beispiel: 1.300,00 € ÷ 22 Tage = <strong>59,09 €</strong> pro Tag. Steht im Vertrag ein Teiler (zum Beispiel 26 Tage bei sechs Arbeitstagen pro Woche), gilt diese Zahl für alle Tage.</p>
          <p>Ist die Vereinbarung pro Stunde, multipliziert man den Stundenlohn mit den Stunden des Tages:</p>
          <p><strong>Lohn pro Tag = Stundenlohn × Stunden pro Tag</strong></p>
          <p>Beispiel: 9,00 € pro Stunde × 8 Stunden = <strong>72,00 €</strong> pro Tag.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Voller Tag, halber Tag und Überstunden</h2>
          <p><strong>Voller Tag:</strong> 72,00 € im Beispiel oben.</p>
          <p><strong>Halber Tag:</strong> in der Regel 36,00 €, die Hälfte des Lohns pro Tag, außer bei einer anderen schriftlichen Vereinbarung.</p>
          <p><strong>Überstunden:</strong> Sie werden getrennt gezählt, mit dem Zuschlag aus dem Vertrag.</p>
          <p>Die Regel, die fast alle Streitfragen vermeidet: Einmal schreiben, im Vertrag oder in einer Nachricht, wie viel ein voller Tag und wie viel ein halber Tag wert ist. Danach gilt immer dieselbe Zahl.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Nächte, wöchentlicher Ruhetag und Zusammenleben</h2>
          <p><strong>Die Nacht:</strong> Wenn du bei der Person schläfst, wird die Anwesenheit in der Nacht nach der Vereinbarung bezahlt, oft mit einer festen Pauschale pro Nacht. Notiere die Nächte getrennt, mit Datum: Eine vergessene Nacht pro Woche sind vier im Monat.</p>
          <p><strong>Der Ruhetag:</strong> In der Regel wird nicht gearbeitet, und er zählt nicht als Arbeitstag. Arbeitest du an deinem Ruhetag, gilt der Zuschlag aus dem Vertrag.</p>
          <p><strong>Essen und Unterkunft:</strong> Wer im Haus wohnt, folgt den Regeln der schriftlichen Vereinbarung, mit dem Abzug, der auf der Abrechnung steht.</p>
          <p>Die Zahlen sind Beispiele: Die offizielle Rechnung hängt von deinem Vertrag ab. Darum notiert man jeden Tag, statt den Monat aus dem Gedächtnis zusammenzusetzen.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Häufige Fragen</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">5. Warum alles jeden Tag aufgeschrieben wird</h2>
          <p>Mit halben Tagen, Nächten und Ruhetagen reicht das Gedächtnis am Monatsende nicht. Eine App auf dem Handy löst das: Du notierst den Tag in zwei Schritten, und die Summe ist fertig, wenn die Abrechnung kommt.</p>
          <p>Die ganze Formel aus Stundenlohn oder Monatsgehalt steht im Ratgeber <a href="/de/tagessatz-berechnen/">Tagessatz</a>.</p>
        """,
        "faq": [
            ("Wie berechnet man den Lohn pro Tag einer Haushaltshilfe?",
             "Monatsgehalt geteilt durch die Arbeitstage, oder Stundenlohn mal Stunden pro Tag. Beispiel: 9,00 € pro Stunde × 8 h = 72,00 € pro Tag."),
            ("Wird der halbe Tag zur Hälfte bezahlt?",
             "In den meisten Fällen ja: die Hälfte des Lohns pro Tag, außer bei einer anderen schriftlichen Vereinbarung."),
            ("Wird die Nacht wie ein Tag bezahlt?",
             "Das hängt von der Vereinbarung ab: Oft kommt eine feste Pauschale pro Nacht dazu. Notiere die Nächte getrennt, mit Datum."),
            ("Wird der Ruhetag bezahlt?",
             "In der Regel wird am Ruhetag nicht gearbeitet, und er zählt nicht als Arbeitstag. Arbeitest du an deinem Ruhetag, gilt der Zuschlag aus dem Vertrag."),
            ("Wo notiere ich Tage, Stunden und Nächte?",
             "In MD Work, kostenlos bei Google Play und ohne Konto: volle Tage, halbe Tage, Stunden, Notizen und Monatsübersicht. Alles bleibt auf deinem Handy."),
        ],
    },
]

DE_INDEX_GUIDES = """<!--de-guides--><section class="blk" id="ratgeber"><div class="wrap">
<p class="eyebrow"><i></i>Ratgeber Arbeit und Lohn</p>
<h2 class="sec">Ratgeber auf Deutsch</h2>
<div class="grid3">
<div class="card"><h3>Tagessatz berechnen</h3><p>Vom Monatsgehalt oder Stundenlohn zum Tag, mit einem Beispielmonat in Euro.</p><a class="link" href="/de/tagessatz-berechnen/">Ratgeber lesen</a></div>
<div class="card"><h3>Sonntag und Feiertage</h3><p>Der Zuschlag, der Ausgleichstag und ein durchgerechneter Beispielmonat.</p><a class="link" href="/de/sonntagsarbeit-feiertage/">Ratgeber lesen</a></div>
<div class="card"><h3>Haushaltshilfe und Kinderbetreuung</h3><p>Voller Tag, halber Tag, Nächte und Ruhetag, mit Beispielen in Euro.</p><a class="link" href="/de/haushaltshilfe-kinderbetreuung/">Ratgeber lesen</a></div>
<div class="card"><h3>Arbeitsstunden</h3><p>Wie du die Stunden einer Schicht berechnest, mit Pause und Überstunden.</p><a class="link" href="/de/arbeitsstunden-berechnen/">Ratgeber lesen</a></div>
</div>
<p>In der Pause: <a href="/play/">kostenlose Spiele im Browser</a>.</p>
</div></section><!--/de-guides-->"""


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def url(slug):
    return BASE + "/de/" + slug + "/"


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
                "inLanguage": "de",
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
                    {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/de/"},
                    {"@type": "ListItem", "position": 2, "name": "Ratgeber", "item": BASE + "/de/arbeitsstunden-berechnen/"},
                    {"@type": "ListItem", "position": 3, "name": g["title"], "item": url(g["slug"])},
                ],
            },
            {
                "@type": "FAQPage",
                "url": url(g["slug"]),
                "inLanguage": "de",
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
<html lang="de" dir="ltr">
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
<link rel="alternate" hreflang="de" href="%(url)s">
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
  <meta property="og:locale" content="de_DE">
  <meta property="og:image" content="%(og)s">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="%(og)s">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
  <script type="application/ld+json">
%(ld)s
  </script>
  <script src="/assets/track.js" defer></script>
</head>
""" % dict(title=g["title"], desc=g["desc"], url=url(g["slug"]), og=OG, ld=ld_json(g, faq))


def main_html(g, faq):
    return """  <main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>%(eyebrow)s</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">%(h1a)s</span>
          <span class="line-2 grad-text">%(h1b)s</span>
        </h1>
        <p class="hero-sub">%(sub)s</p>
        <p class="hero-updated" style="margin:10px 0 0;font-size:13px;opacity:.72">Aktualisiert: 27. Dezember 2026</p>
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
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">Tage und Stunden in MD Work notieren</h2>
          <p class="section-sub">Ein einfaches Arbeitsbuch für Android: volle Tage und halbe Tage, Überstunden, Einnahmen und Ausgaben, mit Summen pro Tag oder Monat — kostenlos und ohne Konto.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="%(mdwork)s" target="_blank" rel="noopener">MD Work bei Google Play laden
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/de/arbeitsstunden-berechnen/">Ratgeber: Arbeitsstunden</a>
        </div>
        %(other)s
      </div>
    </section>
  </main>

  """ % dict(eyebrow=g["eyebrow"], h1a=g["h1a"], h1b=g["h1b"], sub=g["sub"],
             body1=g["body1"], body2=g["body2"] % dict(faq=faq_html(faq)),
             games=GAMES_BLOCK, mdwork=MDWORK, other=OTHER_GUIDES)


def build_pages():
    for g in GUIDES:
        html_text = head(g, g["faq"]) + HEADER + main_html(g, g["faq"]) + FOOTER
        write(DE / g["slug"] / "index.html", html_text)
        print("written:", "de/%s/index.html" % g["slug"])


def fix_de_index():
    f = DE / "index.html"
    s = read(f)
    block = "\n" + DE_INDEX_GUIDES + "\n"
    if "<!--de-guides-->" in s:
        s2 = re.sub(r"\n?<!--de-guides-->.*?<!--/de-guides-->\n?", block, s, flags=re.S)
    else:
        old = '<p><a href="/de/arbeitsstunden-berechnen/">Ratgeber · Arbeitsstunden</a></p>'
        if old in s:
            s2 = s.replace(old, block.strip(), 1)
        else:
            s2 = s.replace("</main>", block + "</main>", 1)
    if s2 != s:
        write(f, s2)
        print("de/index.html: guide block updated")


def fix_arbeitsstunden():
    f = DE / "arbeitsstunden-berechnen" / "index.html"
    s = read(f)
    if 'href="/de/tagessatz-berechnen/"' in s:
        return
    old = '<p>Weiter lesen: <a href="/en/timesheet-template/">Stundenzettel-Vorlage</a>'
    new = ('<p>Mehr Ratgeber auf Deutsch: <a href="/de/tagessatz-berechnen/">Tagessatz</a> · '
           '<a href="/de/sonntagsarbeit-feiertage/">Sonntag und Feiertage</a> · '
           '<a href="/de/haushaltshilfe-kinderbetreuung/">Haushaltshilfe und Kinderbetreuung</a>.</p>\n'
           '<p>Weiter lesen: <a href="/en/timesheet-template/">Stundenzettel-Vorlage</a>')
    if old in s:
        s = s.replace(old, new, 1)
        write(f, s)
        print("de/arbeitsstunden-berechnen: cross-links updated")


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
                "  <xhtml:link rel=\"alternate\" hreflang=\"de\" href=\"%s\"/>\n"
                "  <xhtml:link rel=\"alternate\" hreflang=\"x-default\" href=\"%s\"/>\n"
                "</url>\n" % (u, TODAY, u, u))
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        write(f, s)
        print("sitemap.xml: added 3 URLs")


def main():
    build_pages()
    fix_de_index()
    fix_arbeitsstunden()
    sitemap()


if __name__ == "__main__":
    main()
