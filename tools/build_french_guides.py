#!/usr/bin/env python3
"""Build three French guides in the work-and-pay cluster.

  fr/salaire-journalier/                     day rate from a monthly salary or hourly rate
  fr/travailler-dimanches-jours-feries/     Sundays and public holidays
  fr/aide-a-domicile-garde-enfants-salaire/  home helps and childminders

Each guide links to /fr/heures-travaillees/, to the other French guides and to
the browser games (/play/). It also updates the guide block on fr/index.html,
the cross-links on fr/heures-travaillees/ and sitemap.xml.

    python3 tools/build_french_guides.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FR = ROOT / "fr"
BASE = "https://mdnexa.online"
TODAY = "2026-12-27"
OG = BASE + "/assets/og-card-v5.jpg"
MDWORK = "https://play.google.com/store/apps/details?id=app.mdwork.notebook"

HEADER = """<body>
  <div class="stars" aria-hidden="true"></div>

  <header class="site-head">
    <div class="wrap head-in">
      <a class="brand" href="/fr/" aria-label="MD Nexa">
        <img src="/assets/logo.svg" alt="MD Nexa logo" width="38" height="38" decoding="async" loading="eager">
        <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
      </a>
      <nav class="nav" aria-label="Sections">
        <a class="nav-link" href="/fr/">Accueil</a>
        <a class="nav-link" href="/fr/heures-travaillees/">Heures travaillées</a>
        <a class="nav-link" href="/md-work/">MD Work</a>
        <a class="nav-link" href="/#contact">Contact</a>
      </nav>
      <div class="head-actions">
        <a class="btn btn-ghost" href="/es/pago-por-dia-trabajado/" hreflang="es" lang="es">ES</a>
      </div>
    </div>
  </header>

"""

FOOTER = """  <footer class="site-foot">
    <div class="wrap foot-in">
      <div class="foot-brand">
        <a class="brand" href="/fr/" aria-label="MD Nexa">
          <img src="/assets/logo.svg" alt="MD Nexa logo" width="34" height="34" decoding="async" loading="eager">
          <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
        </a>
        <p>Studio de logiciels indépendant : applications, jeux et plateformes numériques.</p>
      </div>
      <nav class="foot-nav" aria-label="Liens">
        <a href="/fr/">Accueil</a>
        <a href="/fr/heures-travaillees/">Heures travaillées</a>
        <a href="/fr/salaire-journalier/">Salaire journalier</a>
        <a href="/fr/travailler-dimanches-jours-feries/">Dimanches et fériés</a>
        <a href="/fr/aide-a-domicile-garde-enfants-salaire/">Aide à domicile</a>
        <a href="/play/">Jeux gratuits</a>
        <a href="/md-work/">MD Work</a>
        <a href="/">English</a>
        <a href="/#contact">Contact</a>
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
          <h2 class="section-title">Quand vous faites une pause : jeux gratuits dans le navigateur</h2>
          <p>Pendant une pause, rien à télécharger. L'arcade MD Nexa a 70 jeux gratuits qui marchent dans le navigateur, aussi sur mobile, sans compte et sans publicité dans les jeux.</p>
          <p><a href="/play/">Tous les jeux</a> · <a href="/play/2048/">2048</a> · <a href="/play/chess/">Échecs</a> · <a href="/play/bubble-shooter/">Bubble Shooter</a> · <a href="/play/daily-games/">Le jeu du jour</a></p>
        </div>
      </div>
    </section>
"""

OTHER_GUIDES = ('<p>Autres guides : <a href="/fr/heures-travaillees/">heures travaillées</a> · '
                '<a href="/fr/salaire-journalier/">salaire journalier</a> · '
                '<a href="/fr/travailler-dimanches-jours-feries/">dimanches et jours fériés</a> · '
                '<a href="/fr/aide-a-domicile-garde-enfants-salaire/">aide à domicile et garde d\'enfants</a> · '
                '<a href="/play/">jeux gratuits</a></p>')

GUIDES = [
    {
        "slug": "salaire-journalier",
        "title": "Salaire journalier : comment le calculer (avec exemples)",
        "desc": "Comment calculer le salaire journalier à partir du salaire mensuel ou du taux horaire : formule, jours travaillés, demi-journée, heures supplémentaires et exemples en euros.",
        "eyebrow": "Guide · Salaire journalier",
        "h1a": "Combien vaut",
        "h1b": "une journée de travail ?",
        "sub": "Du salaire mensuel au tarif par jour, et du taux horaire à la journée complète : la formule, les demi-journées, les heures supplémentaires et un mois d'exemple en euros.",
        "body1": """
          <h2 class="section-title">1. La formule du salaire journalier</h2>
          <p>On part du salaire mensuel et des jours travaillés :</p>
          <p><strong>Salaire journalier = salaire mensuel ÷ jours travaillés</strong></p>
          <p>Exemple : 1 800,00 € ÷ 22 jours = <strong>81,82 €</strong> par jour. Si votre contrat fixe un diviseur (par exemple 26 jours pour un travail six jours par semaine), on utilise ce nombre pour tous les jours.</p>
          <p>Attention à un détail qui change tout : un mois de 21 ou 23 jours travaillés donne un tarif par jour différent avec le même salaire. Mieux vaut donc toujours appliquer la même règle et l'écrire.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Du taux horaire à la journée</h2>
          <p>Si votre accord est à l'heure, on multiplie le taux horaire par les heures de la journée :</p>
          <p><strong>Salaire journalier = taux horaire × heures de la journée</strong></p>
          <p>Exemple : 10,50 € l'heure × 8 heures = <strong>84,00 €</strong> par jour. Si la journée dure 10 heures, le même taux donne 105,00 €, et le taux horaire ne change pas : ce sont les heures qui changent.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Demi-journées, heures supplémentaires et absences</h2>
          <p><strong>Journée complète :</strong> 84,00 € dans l'exemple ci-dessus.</p>
          <p><strong>Demi-journée :</strong> en règle générale la moitié du salaire journalier, 42,00 €, sauf accord écrit différent.</p>
          <p><strong>Heures supplémentaires :</strong> elles se comptent à part, avec la majoration prévue au contrat : taux horaire × majoration × heures. À 10,50 € l'heure, 4 heures avec une majoration de 25 %% font 10,50 × 1,25 × 4 = <strong>52,50 €</strong>.</p>
          <p><strong>Absence non payée :</strong> elle se retire du salaire journalier.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Un mois d'exemple</h2>
          <p>12 journées complètes × 84,00 € = 1 008,00 €<br>2 demi-journées × 42,00 € = 84,00 €<br>4 heures supplémentaires = 52,50 €<br><strong>Total : 1 144,50 €</strong></p>
          <p>Avec chaque jour noté un par un, le total du mois est une somme, pas une estimation. Et si un jour manque ou dépasse, cela se voit sur la ligne, pas à la fin.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Questions fréquentes</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Pourquoi noter chaque jour</h2>
          <p>Une calculatrice donne le salaire journalier en cinq secondes. L'autre facteur, c'est le nombre de jours et d'heures, et ça, vous seul l'avez. Notez-le le jour même, en fin de service : journée complète, demi-journée ou repos, avec les heures supplémentaires dans leur propre colonne.</p>
        """,
        "faq": [
            ("Comment calcule-t-on le salaire journalier ?",
             "Salaire mensuel divisé par les jours travaillés, ou taux horaire multiplié par les heures de la journée. Exemple : 10,50 € × 8 h = 84,00 € par jour."),
            ("Divise-t-on toujours par 22 jours ?",
             "Cela dépend du contrat et du mois. On utilise les jours réellement travaillés (par exemple 22) ou un diviseur fixe prévu au contrat (par exemple 26)."),
            ("Combien vaut une demi-journée ?",
             "En règle générale la moitié du salaire journalier, sauf accord écrit différent."),
            ("Les heures supplémentaires sont-elles majorées ?",
             "Cela dépend du contrat. Notez à part les heures normales et les heures supplémentaires, avec la majoration appliquée."),
            ("Où noter les jours et les heures ?",
             "Dans MD Work, gratuit sur Google Play et sans compte : journées complètes, demi-journées, heures et résumé mensuel. Tout reste sur votre téléphone."),
        ],
    },
    {
        "slug": "travailler-dimanches-jours-feries",
        "title": "Travailler le dimanche et les jours fériés : comment c'est payé",
        "desc": "Comment est payé un dimanche ou un jour férié travaillé : majoration sur le salaire journalier, repos compensateur, un mois d'exemple en euros et ce qu'il faut noter.",
        "eyebrow": "Guide · Dimanches et jours fériés",
        "h1a": "Travailler",
        "h1b": "le dimanche",
        "sub": "Un dimanche ou un jour férié ne vaut pas une journée normale. Voici comment s'applique la majoration, avec des exemples en euros, et ce qu'il faut faire du repos compensateur.",
        "body1": """
          <h2 class="section-title">1. Ce qui change le dimanche ou un jour férié</h2>
          <p>On part du salaire journalier normal et on le multiplie par un coefficient de majoration. Le nombre est fixé par la convention ou l'accord :</p>
          <p><strong>Paiement du jour férié = salaire journalier × coefficient</strong></p>
          <p>Exemple avec une journée à 72,00 € :</p>
          <p>• coefficient 1,2 → 72,00 × 1,2 = <strong>86,40 €</strong><br>• coefficient 1,5 → 72,00 × 1,5 = <strong>108,00 €</strong></p>
          <p>Ce sont des exemples arithmétiques : regardez dans votre contrat quel coefficient s'applique et utilisez-le pour tous les dimanches et jours fériés.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Dimanche travaillé et repos compensateur</h2>
          <p>Si vous travaillez le dimanche, le repos hebdomadaire peut passer à un autre jour de la semaine. Ce sont deux choses différentes et il faut noter les deux : le dimanche travaillé, avec sa majoration, et le jour de repos pris ensuite.</p>
          <p>Si le repos n'arrive pas, vous avez un élément de plus pour le demander : mieux vaut donc écrire la date de chaque dimanche travaillé, sans attendre la fin du mois.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Jours fériés en semaine</h2>
          <p>Un jour férié qui tombe un mardi ou un jeudi suit la même règle que le dimanche : salaire journalier × coefficient du contrat. Dans le registre, il vaut mieux écrire la date et le nom du jour férié, au lieu d'un « total fériés » générique.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Un mois d'exemple</h2>
          <p>10 jours normaux × 72,00 € = 720,00 €<br>2 dimanches × 86,40 € = 172,80 €<br><strong>Total : 892,80 €</strong></p>
          <p>Si le même mois comptait trois dimanches : 720,00 + 3 × 86,40 = <strong>979,20 €</strong>. La différence ne se voit que si chaque dimanche est noté avec sa date.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Questions fréquentes</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Pourquoi le registre est nécessaire</h2>
          <p>La formule à partir du salaire mensuel ou du taux horaire est dans le guide du <a href="/fr/salaire-journalier/">salaire journalier</a>. Le reste, c'est le registre qui le fait : date, type de jour, heures et montant, avec le total du mois déjà prêt.</p>
        """,
        "faq": [
            ("Combien est payé un dimanche travaillé ?",
             "Le salaire journalier multiplié par le coefficient prévu au contrat. Exemple avec 1,2 : 72,00 × 1,2 = 86,40 €."),
            ("Le dimanche est-il toujours payé 50 % de plus ?",
             "Il n'y a pas de règle unique : cela dépend de la convention et de l'accord. Regardez le coefficient écrit et appliquez-le à tous les dimanches."),
            ("Si je prends un repos compensateur, le dimanche est-il payé ?",
             "En règle générale le dimanche travaillé est payé avec sa majoration ; le repos pris ensuite est le jour de repos déplacé. Notez les deux."),
            ("Un jour férié en semaine est-il payé comme le dimanche ?",
             "En règle générale oui, avec le même coefficient du contrat."),
            ("Comment compter les dimanches et jours fériés faits ?",
             "Notez chaque jour avec sa date et son type (normal, dimanche, férié) : dans MD Work le résumé du mois additionne tout sans double compte."),
        ],
    },
    {
        "slug": "aide-a-domicile-garde-enfants-salaire",
        "title": "Aide à domicile et garde d'enfants : le salaire par jour",
        "desc": "Comment calculer le salaire par jour des aides à domicile et des gardes d'enfants : taux horaire, journée complète, demi-journée, nuits et repos, avec exemples en euros.",
        "eyebrow": "Guide · Aide à domicile et garde d'enfants",
        "h1a": "Combien vaut",
        "h1b": "une journée ?",
        "sub": "Dans l'aide à domicile et la garde d'enfants, la paie se fixe à l'heure, à la journée ou au mois. Voici les trois formules, des exemples en euros, les nuits et le jour de repos, et comment tout noter jour après jour.",
        "body1": """
          <h2 class="section-title">1. Du salaire mensuel au salaire par jour</h2>
          <p>Si l'accord parle de salaire mensuel, le salaire par jour se calcule par une division :</p>
          <p><strong>Salaire par jour = salaire mensuel ÷ jours travaillés</strong></p>
          <p>Exemple : 1 300,00 € ÷ 22 jours = <strong>59,09 €</strong> par jour. Si le contrat fixe un diviseur (par exemple 26 jours pour un travail six jours par semaine), on utilise ce nombre pour tous les jours.</p>
          <p>Si l'accord est à l'heure, on multiplie le taux horaire par les heures de la journée :</p>
          <p><strong>Salaire par jour = taux horaire × heures de la journée</strong></p>
          <p>Exemple : 9,00 € l'heure × 8 heures = <strong>72,00 €</strong> par jour.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Journée complète, demi-journée et heures supplémentaires</h2>
          <p><strong>Journée complète :</strong> 72,00 € dans l'exemple ci-dessus.</p>
          <p><strong>Demi-journée :</strong> en règle générale 36,00 €, la moitié du salaire par jour, sauf accord écrit différent.</p>
          <p><strong>Heures supplémentaires :</strong> elles se comptent à part, avec la majoration prévue au contrat.</p>
          <p>La règle qui évite presque toutes les discussions : écrire une fois, dans le contrat ou dans un message, combien vaut une journée complète et combien une demi-journée. Ensuite on applique toujours le même nombre.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Nuits, repos hebdomadaire et vie partagée</h2>
          <p><strong>La nuit :</strong> si vous dormez chez la personne, le temps de présence de nuit est payé selon l'accord, souvent avec une prime fixe par nuit. Notez les nuits à part, avec la date : une nuit oubliée par semaine, ce sont quatre par mois.</p>
          <p><strong>Le jour de repos :</strong> en règle générale on ne travaille pas et il ne compte pas comme jour travaillé. Si vous travaillez votre jour de repos, la majoration prévue au contrat s'applique.</p>
          <p><strong>Repas et logement :</strong> la personne qui vit sur place suit les règles de l'accord écrit, avec la retenue qui figure sur la fiche de paie.</p>
          <p>Les chiffres sont des exemples : le calcul officiel dépend de votre contrat. Mieux vaut donc noter chaque jour, au lieu de reconstituer le mois de mémoire.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Questions fréquentes</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">5. Pourquoi tout écrire chaque jour</h2>
          <p>Avec les demi-journées, les nuits et les jours de repos, la mémoire ne suffit pas en fin de mois. Une app sur le téléphone règle le problème : vous notez la journée en deux gestes et le total est prêt quand arrive la paie.</p>
          <p>La formule complète à partir du taux horaire ou du salaire mensuel est dans le guide du <a href="/fr/salaire-journalier/">salaire journalier</a>.</p>
        """,
        "faq": [
            ("Comment calcule-t-on le salaire par jour d'une aide à domicile ?",
             "Salaire mensuel divisé par les jours travaillés, ou taux horaire multiplié par les heures de la journée. Exemple : 9,00 € l'heure × 8 h = 72,00 € par jour."),
            ("La demi-journée est-elle payée à moitié ?",
             "Dans le cas le plus courant oui : la moitié du salaire par jour, sauf accord écrit différent."),
            ("La nuit est-elle payée comme une journée ?",
             "Cela dépend de l'accord : souvent une prime fixe par nuit s'ajoute. Notez les nuits à part, avec la date."),
            ("Le jour de repos est-il payé ?",
             "En règle générale le repos ne se travaille pas et ne compte pas comme jour travaillé. Si vous travaillez votre jour de repos, la majoration du contrat s'applique."),
            ("Où noter les jours, les heures et les nuits ?",
             "Dans MD Work, gratuit sur Google Play et sans compte : journées complètes, demi-journées, heures, notes et résumé mensuel. Tout reste sur votre téléphone."),
        ],
    },
]

FR_INDEX_GUIDES = """<!--fr-guides--><section class="blk" id="guides"><div class="wrap">
<p class="eyebrow"><i></i>Guides travail et paie</p>
<h2 class="sec">Guides en français</h2>
<div class="grid3">
<div class="card"><h3>Salaire journalier</h3><p>Du salaire mensuel ou du taux horaire à la journée, avec un mois d'exemple en euros.</p><a class="link" href="/fr/salaire-journalier/">Lire le guide</a></div>
<div class="card"><h3>Dimanches et jours fériés</h3><p>La majoration, le repos compensateur et un mois d'exemple calculé.</p><a class="link" href="/fr/travailler-dimanches-jours-feries/">Lire le guide</a></div>
<div class="card"><h3>Aide à domicile et garde d'enfants</h3><p>Journée complète, demi-journée, nuits et repos, avec des exemples en euros.</p><a class="link" href="/fr/aide-a-domicile-garde-enfants-salaire/">Lire le guide</a></div>
<div class="card"><h3>Heures travaillées</h3><p>Comment calculer les heures d'un service, avec pause et heures supplémentaires.</p><a class="link" href="/fr/heures-travaillees/">Lire le guide</a></div>
</div>
<p>Quand vous faites une pause : <a href="/play/">jeux gratuits dans le navigateur</a>.</p>
</div></section><!--/fr-guides-->"""


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def url(slug):
    return BASE + "/fr/" + slug + "/"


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
                "inLanguage": "fr",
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
                    {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/fr/"},
                    {"@type": "ListItem", "position": 2, "name": "Guides", "item": BASE + "/fr/heures-travaillees/"},
                    {"@type": "ListItem", "position": 3, "name": g["title"], "item": url(g["slug"])},
                ],
            },
            {
                "@type": "FAQPage",
                "url": url(g["slug"]),
                "inLanguage": "fr",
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
<html lang="fr" dir="ltr">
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
<link rel="alternate" hreflang="fr" href="%(url)s">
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
  <meta property="og:locale" content="fr_FR">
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
        <p class="hero-updated" style="margin:10px 0 0;font-size:13px;opacity:.72">Mis à jour : 27 décembre 2026</p>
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
          <h2 class="section-title">Notez jours et heures dans MD Work</h2>
          <p class="section-sub">Un registre de travail simple pour Android : journées complètes et demi-journées, heures supplémentaires, revenus et dépenses, avec des totaux par jour ou par mois — gratuit et sans compte.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="%(mdwork)s" target="_blank" rel="noopener">Télécharger MD Work sur Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/fr/heures-travaillees/">Guide : heures travaillées</a>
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
        write(FR / g["slug"] / "index.html", html_text)
        print("written:", "fr/%s/index.html" % g["slug"])


def fix_fr_index():
    f = FR / "index.html"
    s = read(f)
    block = "\n" + FR_INDEX_GUIDES + "\n"
    if "<!--fr-guides-->" in s:
        s2 = re.sub(r"\n?<!--fr-guides-->.*?<!--/fr-guides-->\n?", block, s, flags=re.S)
    else:
        old = '<p><a href="/fr/heures-travaillees/">Guide · Heures travaillées</a></p>'
        if old in s:
            s2 = s.replace(old, block.strip(), 1)
        else:
            s2 = s.replace("</main>", block + "</main>", 1)
    if s2 != s:
        write(f, s2)
        print("fr/index.html: guide block updated")


def fix_heures():
    f = FR / "heures-travaillees" / "index.html"
    s = read(f)
    if 'href="/fr/salaire-journalier/"' in s:
        return
    old = '<p>Pour aller plus loin : <a href="/en/timesheet-template/">le modèle de feuille d’heures</a>'
    new = ('<p>Plus de guides en français : <a href="/fr/salaire-journalier/">salaire journalier</a> · '
           '<a href="/fr/travailler-dimanches-jours-feries/">dimanches et jours fériés</a> · '
           '<a href="/fr/aide-a-domicile-garde-enfants-salaire/">aide à domicile et garde d\'enfants</a>.</p>\n'
           '<p>Pour aller plus loin : <a href="/en/timesheet-template/">le modèle de feuille d’heures</a>')
    if old in s:
        s = s.replace(old, new, 1)
        write(f, s)
        print("fr/heures-travaillees: cross-links updated")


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
                "  <xhtml:link rel=\"alternate\" hreflang=\"fr\" href=\"%s\"/>\n"
                "  <xhtml:link rel=\"alternate\" hreflang=\"x-default\" href=\"%s\"/>\n"
                "</url>\n" % (u, TODAY, u, u))
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        write(f, s)
        print("sitemap.xml: added 3 URLs")


def main():
    build_pages()
    fix_fr_index()
    fix_heures()
    sitemap()


if __name__ == "__main__":
    main()
