#!/usr/bin/env python3
"""Build the Portuguese (Brazil), Turkish and Hindi guides in the work-and-pay cluster.

  pt/                              hub: salary and hours guides in Portuguese
  pt/salario-por-dia/              day rate from a monthly salary or hourly rate
  pt/hora-extra/                   overtime: 50% on workdays, 100% on Sundays and holidays
  pt/trabalhar-domingo-feriado/    working on a Sunday or a public holiday
  tr/                              hub: salary and overtime guides in Turkish
  tr/gunluk-ucret-hesaplama/       daily wage from a monthly salary or hourly rate
  tr/fazla-mesai-hesaplama/        overtime pay
  hi/                              hub: salary and overtime guides in Hindi
  hi/din-ka-vetan-kaise-nikale/    daily wage from a monthly salary or hourly rate
  hi/overtime-ki-ganna/            overtime pay

Each guide links to its hub, to the other guides of the same language, to the
MD Work app on Google Play and to the browser games (/play/). The script also
appends the 10 URLs to sitemap.xml (lastmod 2027-01-01).

    python3 tools/build_l3_guides.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://mdnexa.online"
TODAY = "2027-01-01"
OG = BASE + "/assets/og-card-v5.jpg"
MDWORK = "https://play.google.com/store/apps/details?id=app.mdwork.notebook"

GEN_SCRIPT = """<script>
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

SOCIAL = """      <p class="foot-social" dir="ltr" style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap;margin-top:14px;font-size:14px">
        <a href="https://www.facebook.com/p/MD-Nexa-61596090351733" target="_blank" rel="me noopener">Facebook</a>
        <a href="https://www.tiktok.com/@mdnexa.studio" target="_blank" rel="me noopener">TikTok</a>
        <a href="https://www.youtube.com/@mdnexa.studio" target="_blank" rel="me noopener">YouTube</a>
        <a href="https://www.instagram.com/mdnexa.studio/" target="_blank" rel="me noopener">Instagram</a>
      </p>"""

ARROW = ('<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" '
         'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def head(cfg, title, desc, url, ld):
    return ("""<!doctype html>
<html lang="%(lang)s" dir="ltr">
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
<link rel="alternate" hreflang="%(lang)s" href="%(url)s">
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
  <meta property="og:locale" content="%(locale)s">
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
""" % dict(lang=cfg["lang"], title=title, desc=desc, url=url, locale=cfg["locale"], og=OG, ld=ld))


def header(cfg):
    nav = "".join('        <a class="nav-link" href="%s">%s</a>\n' % (h, t) for h, t in cfg["nav"])
    return ("""<body>
  <div class="stars" aria-hidden="true"></div>

  <header class="site-head">
    <div class="wrap head-in">
      <a class="brand" href="%(home)s" aria-label="MD Nexa">
        <img src="/assets/logo.svg" alt="MD Nexa logo" width="38" height="38" decoding="async" loading="eager">
        <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
      </a>
      <nav class="nav" aria-label="%(nav_label)s">
%(nav)s      </nav>
      <div class="head-actions">
        <a class="btn btn-ghost" href="%(en_link)s" hreflang="en" lang="en">EN</a>
      </div>
    </div>
  </header>

""" % dict(home=cfg["home"], nav_label=cfg["nav_label"], nav=nav, en_link=cfg["en_link"]))


def footer(cfg):
    links = "".join('        <a href="%s">%s</a>\n' % (h, t) for h, t in cfg["foot_nav"])
    return ("""  <footer class="site-foot">
    <div class="wrap foot-in">
      <div class="foot-brand">
        <a class="brand" href="%(home)s" aria-label="MD Nexa">
          <img src="/assets/logo.svg" alt="MD Nexa logo" width="34" height="34" decoding="async" loading="eager">
          <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
        </a>
        <p>%(blurb)s</p>
      </div>
      <nav class="foot-nav" aria-label="%(nav_label)s">
%(links)s      </nav>
%(social)s
      <p class="copy" dir="ltr">© <span>2027</span> MD Nexa · mdnexa.online</p>
    </div>
  </footer>
""" % dict(home=cfg["home"], blurb=cfg["foot_blurb"], nav_label=cfg["foot_nav_label"], links=links,
           social=SOCIAL)) + GEN_SCRIPT


def games_block(cfg):
    g = cfg["games"]
    links = " · ".join('<a href="%s">%s</a>' % (h, t) for h, t in g["links"])
    return ("""    <section class="about" id="pause">
      <div class="wrap about-grid">
        <div class="about-copy">
          <h2 class="section-title">%s</h2>
          <p>%s</p>
          <p>%s</p>
        </div>
      </div>
    </section>
""" % (g["h2"], g["p"], links))


def products_block(cfg, guide_href, guide_label, other):
    p = cfg["products"]
    return ("""    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">%(h2)s</h2>
          <p class="section-sub">%(sub)s</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="%(mdwork)s" target="_blank" rel="noopener">%(btn)s
            %(arrow)s
          </a>
          <a class="btn btn-outline" href="%(ghref)s">%(glabel)s</a>
        </div>
        %(other)s
      </div>
    </section>
""" % dict(h2=p["h2"], sub=p["sub"], mdwork=MDWORK, btn=p["btn"], arrow=ARROW, ghref=guide_href,
           glabel=guide_label, other=other))


def faq_html(faq):
    items = "".join(
        '            <div class="faq-item"><dt>%s</dt><dd>%s</dd></div>\n' % (q, a)
        for q, a in faq)
    return '<dl class="faq">\n' + items + '          </dl>'


def other_guides(cfg):
    head_word = cfg["other_word"]
    parts = ['<a href="%s">%s</a>' % (h, t) for h, t in cfg["other_links"]]
    return '<p>%s %s</p>' % (head_word, " · ".join(parts))


def hero(cfg, eyebrow, h1a, h1b, sub):
    return ("""  <main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>%s</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">%s</span>
          <span class="line-2 grad-text">%s</span>
        </h1>
        <p class="hero-sub">%s</p>
        <p class="hero-updated" style="margin:10px 0 0;font-size:13px;opacity:.72">%s</p>
      </div>
    </section>
""" % (eyebrow, h1a, h1b, sub, cfg["updated"]))


def ld_guide(cfg, g, faq):
    u = BASE + cfg["home"] + g["slug"] + "/"
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": g["title"],
                "description": g["desc"],
                "inLanguage": cfg["lang"],
                "url": u,
                "datePublished": TODAY,
                "dateModified": TODAY,
                "author": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
                "publisher": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
                "mainEntityOfPage": u,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": cfg["home_full"]},
                    {"@type": "ListItem", "position": 2, "name": g["title"], "item": u},
                ],
            },
            {
                "@type": "FAQPage",
                "url": u,
                "inLanguage": cfg["lang"],
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faq
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def ld_hub(cfg):
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": cfg["hub_title_tag"],
                "description": cfg["hub_desc"],
                "inLanguage": cfg["lang"],
                "url": cfg["home_full"],
                "datePublished": TODAY,
                "dateModified": TODAY,
                "author": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
                "publisher": {"@type": "Organization", "name": "MD Nexa", "url": BASE + "/"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
                    {"@type": "ListItem", "position": 2, "name": cfg["hub_title_tag"], "item": cfg["home_full"]},
                ],
            },
            {
                "@type": "ItemList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1,
                     "url": BASE + cfg["home"] + g["slug"] + "/", "name": g["title"]}
                    for i, g in enumerate(cfg["guides"])
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def guide_page(cfg, g):
    faq = g["faq"]
    body1 = g["body1"].replace("{{FAQ}}", faq_html(faq))
    html = head(cfg, g["title"], g["desc"], BASE + cfg["home"] + g["slug"] + "/", ld_guide(cfg, g, faq))
    html += header(cfg)
    html += hero(cfg, g["eyebrow"], g["h1a"], g["h1b"], g["sub"])
    html += ("""    <section class="about">
      <div class="wrap about-grid">
        <div class="about-copy">%s
        </div>
      </div>
    </section>

    <section class="about">
      <div class="wrap about-grid">
        <div class="about-copy">%s
        </div>
      </div>
    </section>

""" % (body1, g["body2"]))
    html += games_block(cfg)
    html += products_block(cfg, cfg["home"] + cfg["guides"][0]["slug"] + "/", cfg["hero_guide_btn"],
                           other_guides(cfg))
    html += "  </main>\n\n"
    html += footer(cfg)
    return html


def hub_page(cfg):
    cards = ""
    for g in cfg["guides"]:
        cards += ('<div class="card"><h3>%s</h3><p>%s</p><a class="link" href="%s">%s</a></div>\n'
                  % (g["card_title"], g["card_p"], cfg["home"] + g["slug"] + "/", cfg["card_link"]))
    html = head(cfg, cfg["hub_title_tag"], cfg["hub_desc"], cfg["home_full"], ld_hub(cfg))
    html += header(cfg)
    html += hero(cfg, cfg["hub_eyebrow"], cfg["hub_h1a"], cfg["hub_h1b"], cfg["hub_sub"])
    html += ("""    <section class="products" id="guias">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>%(kicker)s</p>
          <h2 class="section-title">%(title)s</h2>
          <p class="section-sub">%(sub)s</p>
        </div>
        <div class="grid3">
%(cards)s        </div>
      </div>
    </section>

""" % dict(kicker=cfg["hub_kicker"], title=cfg["hub_list_title"], sub=cfg["hub_list_sub"], cards=cards))
    html += games_block(cfg)
    html += products_block(cfg, cfg["home"] + cfg["guides"][0]["slug"] + "/", cfg["hero_guide_btn"],
                           other_guides(cfg))
    html += "  </main>\n\n"
    html += footer(cfg)
    return html


# ---------------------------------------------------------------------------
# PORTUGUÊS (BRASIL)
# ---------------------------------------------------------------------------
PT = {
    "lang": "pt-BR",
    "locale": "pt_BR",
    "home": "/pt/",
    "home_full": BASE + "/pt/",
    "en_link": "/en/work-hours-calculator/",
    "nav_label": "Seções",
    "nav": [("/pt/", "Início"), ("/pt/salario-por-dia/", "Salário por dia"), ("/md-work/", "MD Work"),
            ("/#contact", "Contato")],
    "foot_nav_label": "Links",
    "foot_blurb": "Estúdio de software independente: apps, jogos e plataformas digitais.",
    "foot_nav": [("/pt/", "Início"), ("/pt/salario-por-dia/", "Salário por dia"),
                 ("/pt/hora-extra/", "Hora extra"), ("/pt/trabalhar-domingo-feriado/", "Domingo e feriado"),
                 ("/play/", "Jogos grátis"), ("/md-work/", "MD Work"), ("/", "English"), ("/#contact", "Contato")],
    "updated": "Atualizado: 1 de janeiro de 2027",
    "other_word": "Outros guias:",
    "other_links": [("/pt/salario-por-dia/", "salário por dia"), ("/pt/hora-extra/", "hora extra"),
                    ("/pt/trabalhar-domingo-feriado/", "domingo e feriado"), ("/play/", "jogos grátis")],
    "games": {
        "h2": "Na pausa: jogos grátis no navegador",
        "p": "Na pausa não precisa baixar nada. O arcade da MD Nexa tem jogos grátis que rodam no navegador, também no celular, sem conta e sem anúncios dentro dos jogos.",
        "links": [("/play/", "Todos os jogos"), ("/play/2048/", "2048"), ("/play/chess/", "Xadrez"),
                  ("/play/bubble-shooter/", "Bubble Shooter"), ("/play/daily-games/", "Jogo do dia")],
    },
    "products": {
        "h2": "Anote dias e horas no MD Work",
        "sub": "Um caderno de trabalho simples para Android: dias inteiros e meios dias, horas extras, ganhos e gastos, com totais por dia ou por mês — grátis e sem conta.",
        "btn": "Baixar MD Work no Google Play",
    },
    "hero_guide_btn": "Guia: salário por dia",
    "card_link": "Ler o guia",
    "hub_title_tag": "Salário, horas e pagamento: guias em português | MD Nexa",
    "hub_desc": "Guias práticos para quem trabalha por dia ou por hora: salário por dia, hora extra de 50% e 100%, domingo e feriado, com exemplos em reais.",
    "hub_eyebrow": "Guias · Trabalho e salário",
    "hub_h1a": "Salário e horas:",
    "hub_h1b": "guias em português",
    "hub_sub": "Três guias curtos para quem trabalha por dia ou por hora: quanto vale o dia, como se calcula a hora extra e o que muda no domingo e no feriado.",
    "hub_kicker": "Guias",
    "hub_list_title": "Comece por aqui",
    "hub_list_sub": "Escolha o assunto. Cada guia traz a fórmula, um exemplo em reais e as perguntas mais comuns.",
    "guides": [
        {
            "slug": "salario-por-dia",
            "title": "Salário por dia: como calcular do mensal ou da hora",
            "desc": "Como calcular o salário por dia a partir do salário mensal ou do valor da hora: fórmula, dias trabalhados, meio dia, hora extra e um mês de exemplo em reais.",
            "eyebrow": "Guia · Salário por dia",
            "h1a": "Quanto vale",
            "h1b": "um dia de trabalho?",
            "sub": "Do salário mensal ao valor do dia e do valor da hora ao dia inteiro: a fórmula, o meio dia, as horas extras e um mês de exemplo em reais.",
            "card_title": "Salário por dia",
            "card_p": "Do salário mensal ou do valor da hora ao dia inteiro, com exemplo em reais e perguntas frequentes.",
            "body1": """
          <h2 class="section-title">1. A fórmula do salário por dia</h2>
          <p>No Brasil, a conta mais comum usa 30 dias:</p>
          <p><strong>Salário por dia = salário mensal ÷ 30</strong></p>
          <p>Exemplo: R$ 2.400,00 ÷ 30 = <strong>R$ 80,00 por dia</strong>. O mês tem 28, 30 ou 31 dias, e a maioria das empresas mantém o divisor 30. Para quem trabalha por dia (diarista), vale o valor combinado por dia trabalhado.</p>
          <p>Atenção a um ponto que muda tudo: quando a empresa usa outro divisor (por exemplo, os dias úteis do mês, 22 ou 23), o mesmo salário dá um valor de dia diferente. Escreva a regra combinada para não haver dúvida no fechamento.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Do valor da hora ao dia</h2>
          <p>Se o combinado é por hora, multiplica-se o valor da hora pelas horas do dia:</p>
          <p><strong>Salário por dia = valor da hora × horas do dia</strong></p>
          <p>Exemplo: R$ 12,00 por hora × 8 horas = <strong>R$ 96,00 por dia</strong>. Numa jornada de 6 horas, o mesmo valor por hora dá R$ 72,00, e a hora continua igual: mudam as horas.</p>
          <p>Para achar o valor da hora a partir do salário mensal, a conta usual é dividir por 220 (jornada de 44 horas por semana). Exemplo: R$ 2.400,00 ÷ 220 = R$ 10,91 por hora.</p>
        """,
            "body2": """
          <h2 class="section-title">3. Meio dia, faltas e horas extras</h2>
          <p><strong>Dia inteiro:</strong> R$ 80,00 no exemplo acima.</p>
          <p><strong>Meio dia:</strong> em geral a metade do valor do dia, R$ 40,00, salvo acordo diferente por escrito.</p>
          <p><strong>Hora extra:</strong> é paga à parte, com adicional de no mínimo 50% em dias úteis: valor da hora × 1,5 × horas. Com R$ 10,91 por hora, 4 horas extras = 10,91 × 1,5 × 4 = <strong>R$ 65,46</strong>.</p>
          <p><strong>Falta não justificada:</strong> costuma ser descontada do valor do dia.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Um mês de exemplo</h2>
          <p>18 dias inteiros × R$ 80,00 = R$ 1.440,00<br>2 meios dias × R$ 40,00 = R$ 80,00<br>4 horas extras = R$ 65,46<br><strong>Total: R$ 1.585,46</strong></p>
          <p>Quando cada dia é anotado na hora, o total do mês é uma soma e não uma estimativa. Se faltar um dia ou sobrar outro, aparece na linha, não só no fim.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Perguntas frequentes</h2>
          {{FAQ}}

          <h2 class="section-title" style="margin-block-start:34px">6. Por que anotar cada dia</h2>
          <p>A calculadora resolve o valor do dia em cinco segundos. O outro fator são os dias e as horas, e só você sabe quais foram. Anote no mesmo dia, no fim do turno: dia inteiro, meio dia ou folga, com as horas extras numa coluna separada.</p>
          <p>Para a hora extra, veja o guia <a href="/pt/hora-extra/">hora extra</a>. Para domingos e feriados, <a href="/pt/trabalhar-domingo-feriado/">trabalhar no domingo e feriado</a>.</p>
        """,
            "faq": [
                ("Como calcular o salário por dia?",
                 "Divide-se o salário mensal pelos dias do mês (no Brasil, quase sempre 30): R$ 2.400,00 ÷ 30 = R$ 80,00 por dia. Ou multiplica-se o valor da hora pelas horas do dia."),
                ("O divisor é sempre 30?",
                 "Na maioria das folhas de pagamento, sim, mesmo em meses de 28 ou 31 dias. Mas algumas empresas usam os dias úteis (22 ou 23) ou um divisor fixo em contrato. Veja qual regra vale no seu caso."),
                ("Quanto vale o meio dia?",
                 "Em geral a metade do salário por dia (R$ 40,00 no exemplo), salvo acordo diferente por escrito."),
                ("Como calcular a hora extra?",
                 "Valor da hora × 1,5 (adicional de 50%) em dias úteis. Em domingos e feriados sem folga compensatória, o adicional é de 100% (valor da hora × 2)."),
                ("Onde anotar os dias e as horas?",
                 "No MD Work, grátis no Google Play e sem conta: dias inteiros, meios dias, horas extras e o resumo do mês. Tudo fica no seu celular."),
            ],
        },
        {
            "slug": "hora-extra",
            "title": "Hora extra: como calcular 50% e 100% (com exemplos)",
            "desc": "Como calcular hora extra: adicional de 50% em dias úteis e 100% em domingos e feriados, com fórmula, exemplos em reais e o que anotar no mês.",
            "eyebrow": "Guia · Hora extra",
            "h1a": "Hora extra:",
            "h1b": "como calcular",
            "sub": "O adicional de 50% nos dias úteis, os 100% em domingos e feriados sem folga, a fórmula e um mês de exemplo em reais.",
            "card_title": "Hora extra",
            "card_p": "O adicional de 50% nos dias úteis, os 100% em domingos e feriados e um mês de exemplo.",
            "body1": """
          <h2 class="section-title">1. A regra no Brasil</h2>
          <p>A jornada normal é de 8 horas por dia e 44 horas por semana. O que passar disso, com acordo escrito (individual ou convenção coletiva), é hora extra. A Constituição garante adicional de <strong>no mínimo 50%</strong> sobre o valor da hora normal.</p>
          <p>Em domingos e feriados, o trabalho sem folga compensatória é pago com adicional de <strong>100%</strong>, ou seja, o dobro da hora normal.</p>
          <p>Cada categoria pode ter regra melhor na convenção coletiva. Use sempre o maior valor entre a lei e o acordo do seu sindicato.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Da fórmula ao valor</h2>
          <p>1. Valor da hora = salário mensal ÷ 220 (jornada de 44 horas). Exemplo: R$ 2.200,00 ÷ 220 = <strong>R$ 10,00</strong>.<br>2. Hora extra de 50% = R$ 10,00 × 1,5 = <strong>R$ 15,00</strong>.<br>3. Hora extra de 100% = R$ 10,00 × 2 = <strong>R$ 20,00</strong>.</p>
          <p>Para quem trabalha 36 horas por semana, o divisor costuma ser 180. Confirme o seu divisor no contrato.</p>
        """,
            "body2": """
          <h2 class="section-title">3. O limite por dia</h2>
          <p>A lei permite, em regra, até 2 horas extras por dia, por acordo escrito. Além disso, horas extras habituais costumam refletir no descanso semanal remunerado e em outras verbas do mês.</p>
          <p>Por isso anote as horas extras por dia, com o adicional de cada dia (50% ou 100%). No fechamento, a soma sai certa.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Um exemplo de mês</h2>
          <p>Salário: R$ 2.200,00<br>Horas extras em dias úteis: 10 h × R$ 15,00 = R$ 150,00<br>Hora extra em um feriado: 4 h × R$ 20,00 = R$ 80,00<br><strong>Total de horas extras: R$ 230,00</strong></p>
          <p>Sem a folga compensatória, o feriado vale 100%. Com a folga, anote o dia de descanso ao lado do dia trabalhado.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Perguntas frequentes</h2>
          {{FAQ}}

          <h2 class="section-title" style="margin-block-start:34px">6. Como se organizar</h2>
          <p>Anote a hora extra no mesmo dia da jornada, sem esperar a sexta-feira. Vale também guardar o espelho de ponto e os recibos.</p>
          <p>Para o valor da hora normal, use o guia <a href="/pt/salario-por-dia/">salário por dia</a>. Para domingo e feriado, veja <a href="/pt/trabalhar-domingo-feriado/">trabalhar no domingo e feriado</a>.</p>
        """,
            "faq": [
                ("Qual é o percentual mínimo da hora extra?",
                 "50% sobre a hora normal em dias úteis. Em domingos e feriados, sem folga compensatória, 100%."),
                ("Como calcular a hora extra de 50%?",
                 "Valor da hora normal × 1,5. Exemplo: R$ 10,00 por hora vira R$ 15,00 por hora extra."),
                ("Quantas horas extras por dia são permitidas?",
                 "Em regra, até 2 horas extras por dia, por acordo escrito (individual ou convenção coletiva)."),
                ("Hora extra em feriado é sempre 100%?",
                 "Se não houver folga compensatória, sim: 100% de adicional. Se houver folga, a regra é a do acordo coletivo da categoria."),
                ("Onde anotar as horas extras?",
                 "No MD Work, grátis no Google Play e sem conta: dias, horas extras e resumo do mês, com tudo salvo no celular."),
            ],
        },
        {
            "slug": "trabalhar-domingo-feriado",
            "title": "Trabalhar no domingo e feriado: como é pago?",
            "desc": "Trabalhar no domingo ou feriado: adicional de 100%, folga compensatória, escala 12x36 e um exemplo de mês em reais. O que anotar para não perder dinheiro.",
            "eyebrow": "Guia · Domingo e feriado",
            "h1a": "Trabalhar",
            "h1b": "no domingo e feriado",
            "sub": "O adicional de 100% ou a folga compensatória, a regra da escala 12x36 e um mês de exemplo em reais.",
            "card_title": "Domingo e feriado",
            "card_p": "O adicional de 100%, a folga compensatória e a escala 12x36, com exemplo em reais.",
            "body1": """
          <h2 class="section-title">1. A regra em uma linha</h2>
          <p>No Brasil, o domingo é o dia de descanso semanal remunerado. Trabalhar nesse dia, ou num feriado, sem folga compensatória dá direito a adicional de <strong>100%</strong> sobre a hora normal.</p>
          <p>Se a empresa oferece a folga compensatória em outro dia, o adicional pode não valer. Isso depende do acordo coletivo da categoria. Na dúvida, peça a regra por escrito.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. O que é a folga compensatória</h2>
          <p>É o dia de descanso dado como compensação pelo domingo ou feriado trabalhado. Ela precisa estar registrada: data trabalhada e data da folga.</p>
          <p>Sem registro, é comum a empresa pagar o adicional e considerar que a folga não existiu. Anote as duas datas, lado a lado.</p>
        """,
            "body2": """
          <h2 class="section-title">3. Escala 12x36 e comércio</h2>
          <p>Na escala <strong>12x36</strong>, a jornada longa já está compensada pelo dia de descanso seguinte, quando a escala é fixa e válida. Já no comércio e em muitas convenções, o domingo trabalhado segue a convenção coletiva, muitas vezes com 100% ou com folga.</p>
          <p>Para quem trabalha por dia ou por hora, o valor do feriado segue o mesmo princípio: ou a folga, ou o dobro da hora.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Um exemplo em reais</h2>
          <p>Salário: R$ 2.200,00; valor da hora = R$ 10,00.<br>Domingo trabalhado sem folga: 8 h × R$ 20,00 (100%) = <strong>R$ 160,00</strong>.<br>Feriado trabalhado sem folga: 8 h × R$ 20,00 = <strong>R$ 160,00</strong>.<br><strong>Total das duas datas: R$ 320,00.</strong></p>
          <p>Os valores são um exemplo: a convenção coletiva e o seu contrato decidem a regra exata.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Perguntas frequentes</h2>
          {{FAQ}}

          <h2 class="section-title" style="margin-block-start:34px">6. Anote o dia e a folga</h2>
          <p>A dúvida no fechamento é sempre a mesma: qual domingo foi trabalhado e quando veio a folga. Anote na hora; em dois minutos o mês está fechado.</p>
          <p>Para a fórmula da hora, veja <a href="/pt/hora-extra/">hora extra</a> e <a href="/pt/salario-por-dia/">salário por dia</a>.</p>
        """,
            "faq": [
                ("Trabalhar no domingo é pago em dobro?",
                 "Sem folga compensatória, o adicional é de 100% sobre a hora normal. Com folga compensatória prevista em acordo coletivo, a regra é a do acordo."),
                ("E o feriado?", "Vale o mesmo princípio do domingo: sem folga compensatória, adicional de 100%."),
                ("A escala 12x36 tem adicional no domingo?",
                 "Quando a escala é fixa e válida, a jornada de 12 horas já está compensada pelo descanso de 36 horas. Em feriados, confira a convenção coletiva."),
                ("Preciso anotar a folga?",
                 "Sim. Anote a data trabalhada e a data da folga. Sem esse registro, a folga pode ser questionada."),
                ("Onde guardar tudo?",
                 "No MD Work, grátis no Google Play e sem conta: dias, horas, feriados e o resumo do mês ficam no seu celular."),
            ],
        },
    ],
}

# ---------------------------------------------------------------------------
# TÜRKÇE
# ---------------------------------------------------------------------------
TR = {
    "lang": "tr",
    "locale": "tr_TR",
    "home": "/tr/",
    "home_full": BASE + "/tr/",
    "en_link": "/en/overtime-pay-calculator/",
    "nav_label": "Bölümler",
    "nav": [("/tr/", "Ana sayfa"), ("/tr/gunluk-ucret-hesaplama/", "Günlük ücret"), ("/md-work/", "MD Work"),
            ("/#contact", "İletişim")],
    "foot_nav_label": "Bağlantılar",
    "foot_blurb": "Bağımsız yazılım stüdyosu: uygulamalar, oyunlar ve dijital platformlar.",
    "foot_nav": [("/tr/", "Ana sayfa"), ("/tr/gunluk-ucret-hesaplama/", "Günlük ücret"),
                 ("/tr/fazla-mesai-hesaplama/", "Fazla mesai"), ("/play/", "Ücretsiz oyunlar"),
                 ("/md-work/", "MD Work"), ("/", "English"), ("/#contact", "İletişim")],
    "updated": "Güncellendi: 1 Ocak 2027",
    "other_word": "Diğer rehberler:",
    "other_links": [("/tr/gunluk-ucret-hesaplama/", "günlük ücret"), ("/tr/fazla-mesai-hesaplama/", "fazla mesai"),
                    ("/play/", "ücretsiz oyunlar")],
    "games": {
        "h2": "Molada: tarayıcıda ücretsiz oyunlar",
        "p": "Molada indirmek gerekmez. MD Nexa arcade'inde tarayıcıda çalışan ücretsiz oyunlar var; telefonda da açılır, hesap yok, oyun içinde reklam yok.",
        "links": [("/play/", "Tüm oyunlar"), ("/play/2048/", "2048"), ("/play/chess/", "Satranç"),
                  ("/play/bubble-shooter/", "Bubble Shooter"), ("/play/daily-games/", "Günün oyunu")],
    },
    "products": {
        "h2": "Günleri ve saatleri MD Work'te not edin",
        "sub": "Android için sade bir çalışma defteri: tam gün ve yarım gün, fazla mesai, gelir ve gider, günlük ya da aylık toplamlarla — ücretsiz ve hesapsız.",
        "btn": "MD Work'ü Google Play'den indir",
    },
    "hero_guide_btn": "Rehber: günlük ücret",
    "card_link": "Rehberi oku",
    "hub_title_tag": "Maaş ve mesai rehberleri: günlük ücret, fazla mesai | MD Nexa",
    "hub_desc": "Günlük ücret ve fazla mesai nasıl hesaplanır? Örneklerle kısa rehberler: formül, saatlik ücret, %50 ve %100 zam, aylık örnek.",
    "hub_eyebrow": "Rehberler · Maaş ve mesai",
    "hub_h1a": "Maaş ve mesai:",
    "hub_h1b": "kısa rehberler",
    "hub_sub": "Günlük ya da saatlik çalışanlar için iki kısa rehber: bir günün ücreti nasıl bulunur ve fazla mesai nasıl hesaplanır.",
    "hub_kicker": "Rehberler",
    "hub_list_title": "Buradan başlayın",
    "hub_list_sub": "Konuyu seçin. Her rehberde formül, TL ile bir örnek ve sık sorulan sorular var.",
    "guides": [
        {
            "slug": "gunluk-ucret-hesaplama",
            "title": "Günlük ücret hesaplama: formül ve örnekler",
            "desc": "Günlük ücret aylık maaştan veya saatlik ücretten nasıl hesaplanır? Formül, 30 gün ve 225 saat böleni, yarım gün, fazla mesai ve aylık örnek.",
            "eyebrow": "Rehber · Günlük ücret",
            "h1a": "Bir günün",
            "h1b": "ücreti ne kadar?",
            "sub": "Aylık maaştan günlük ücrete, saatlik ücretten tam güne: formül, yarım gün, fazla mesai ve TL ile bir aylık örnek.",
            "card_title": "Günlük ücret hesaplama",
            "card_p": "Aylık maaştan veya saatlik ücretten günlük ücrete, TL ile örnek ve sık sorulan sorular.",
            "body1": """
          <h2 class="section-title">1. Günlük ücret formülü</h2>
          <p>Türkiye'de en yaygın hesap 30 gün üzerinden yapılır:</p>
          <p><strong>Günlük ücret = aylık ücret ÷ 30</strong></p>
          <p>Örnek: 30.000 TL ÷ 30 = <strong>1.000 TL günlük</strong>. Ay 31 gün de olsa 28 gün de olsa pratikte bölen çoğunlukla 30 kalır. Günlük çalışan için o gün için anlaşılan ücret geçerlidir.</p>
          <p>Dikkat: iş yerinde iş günü sayısı (örneğin 22) bölen olarak kullanılıyorsa aynı maaş daha yüksek bir günlük ücret verir. Hangi kuralın uygulandığını yazılı hale getirin.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Saatlik ücretten günlük ücrete</h2>
          <p><strong>Günlük ücret = saatlik ücret × günlük çalışma saati</strong></p>
          <p>Örnek: 150 TL/saat × 8 saat = <strong>1.200 TL günlük</strong>. 7,5 saatlik bir günde aynı saatlik ücret 1.125 TL eder.</p>
          <p>Aylık maaştan saatlik ücret için yaygın bölen 225'tir (haftada 45 saat × 5 hafta). Örnek: 30.000 TL ÷ 225 = 133,33 TL/saat.</p>
        """,
            "body2": """
          <h2 class="section-title">3. Yarım gün, devamsızlık ve fazla mesai</h2>
          <p><strong>Tam gün:</strong> yukarıdaki örnekte 1.000 TL.</p>
          <p><strong>Yarım gün:</strong> kural olarak günlük ücretin yarısı, 500 TL; yazılı farklı anlaşma yoksa.</p>
          <p><strong>Fazla mesai:</strong> ayrı hesaplanır ve %50 zamlıdır: saatlik ücret × 1,5 × saat. 133,33 TL/saat ile 4 saat fazla mesai = 133,33 × 1,5 × 4 = <strong>800 TL</strong>.</p>
          <p><strong>Devamsızlık:</strong> günlük ücretten düşülür.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Bir aylık örnek</h2>
          <p>18 tam gün × 1.000 TL = 18.000 TL<br>2 yarım gün × 500 TL = 1.000 TL<br>4 saat fazla mesai = 800 TL<br><strong>Toplam: 19.800 TL</strong></p>
          <p>Her gün ayrı not edilince ay sonu toplamı bir tahmin değil, toplama olur. Eksik ya da fazla bir gün varsa satırda görünür.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Sık sorulan sorular</h2>
          {{FAQ}}

          <h2 class="section-title" style="margin-block-start:34px">6. Her günü neden not etmeli</h2>
          <p>Hesap makinesi günlük ücreti beş saniyede verir. Diğer değişken günler ve saatlerdir; onları en iyi siz bilirsiniz. Vardiya sonunda aynı gün not edin: tam gün, yarım gün ya da izin, fazla mesai ayrı sütunda.</p>
          <p>Fazla mesainin hesabı için <a href="/tr/fazla-mesai-hesaplama/">fazla mesai rehberine</a> bakın.</p>
        """,
            "faq": [
                ("Günlük ücret nasıl hesaplanır?",
                 "Aylık ücreti 30'a bölerek (30.000 TL ÷ 30 = 1.000 TL) veya saatlik ücreti günlük çalışma saatiyle çarparak (150 TL × 8 = 1.200 TL)."),
                ("Bölen her zaman 30 mu?",
                 "Uygulamada çoğunlukla evet, ay 28 ya da 31 gün olsa bile. Bazı iş yerleri iş günü sayısını (22 gibi) kullanır. Sözleşmenizdeki kurala bakın."),
                ("Yarım gün ne kadar?",
                 "Kural olarak günlük ücretin yarısı (örnekte 500 TL); yazılı farklı anlaşma yoksa."),
                ("Fazla mesai nasıl hesaplanır?",
                 "Saatlik ücret × 1,5 (%50 zamlı). Örnek: 133,33 TL/saat ise fazla mesai saati 200 TL olur."),
                ("Günleri ve saatleri nerede not edebilirim?",
                 "MD Work'te: Google Play'de ücretsiz, hesap gerekmez. Tam gün, yarım gün, fazla mesai ve aylık özet telefonunuzda kalır."),
            ],
        },
        {
            "slug": "fazla-mesai-hesaplama",
            "title": "Fazla mesai ücreti nasıl hesaplanır? (örnekli)",
            "desc": "Fazla mesai ücreti nasıl hesaplanır: haftalık 45 saat, %50 zamlı saat ücreti, resmî tatilde %100, yıllık 270 saat sınırı ve TL ile aylık örnek.",
            "eyebrow": "Rehber · Fazla mesai",
            "h1a": "Fazla mesai",
            "h1b": "ücreti nasıl hesaplanır?",
            "sub": "Haftalık 45 saat kuralı, %50 zamlı saat ücreti, resmî tatilde çalışma ve bir aylık örnek.",
            "card_title": "Fazla mesai hesaplama",
            "card_p": "%50 zamlı saat ücreti, resmî tatilde çalışma, 270 saat sınırı ve TL ile aylık örnek.",
            "body1": """
          <h2 class="section-title">1. Kural</h2>
          <p>İş Kanunu'na göre haftalık normal çalışma süresi <strong>45 saattir</strong>. Bu süreyi aşan çalışma fazla mesai sayılır ve saatlik ücret <strong>%50 zamlı</strong> ödenir (İş Kanunu md. 41). Yılda toplam fazla mesai 270 saati geçemez.</p>
          <p>Resmî tatillerde çalışılırsa, o gün için <strong>%100 zamlı</strong> (iki katı) ödeme yapılır (md. 47). Hafta tatilinde çalışma ise 1,5 kat üzerinden hesaplanır; ayrıntı için iş yerinizin uygulamasına ve sözleşmenize bakın.</p>
          <p>Fazla mesai ücreti, prim ve ek ödemeler hariç <strong>çıplak (temel) ücret</strong> üzerinden hesaplanır.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Adım adım hesap</h2>
          <p>1. Saatlik ücret = aylık brüt ücret ÷ 225. Örnek: 30.000 TL ÷ 225 = <strong>133,33 TL</strong>.<br>2. Fazla mesai saati = 133,33 × 1,5 = <strong>200 TL</strong>.<br>3. 10 saat fazla mesai = 10 × 200 = <strong>2.000 TL</strong>.</p>
          <p>Hesabı haftalık toplam üzerinden yapın: haftada 45 saati aşan süre fazla mesaidir.</p>
        """,
            "body2": """
          <h2 class="section-title">3. Resmî tatil ve hafta tatili</h2>
          <p>Resmî tatilde çalışan işçiye o günün ücreti %100 zamlı ödenir. Hafta tatilinde çalışma ise 1,5 kat üzerinden hesaplanır ve bazı durumlarda yerine izin verilebilir.</p>
          <p>Bu yüzden her çalışma gününü türüyle not edin: normal gün, hafta tatili, resmî tatil.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Bir aylık örnek</h2>
          <p>Brüt aylık ücret: 30.000 TL (saatlik 133,33 TL)<br>Hafta içi fazla mesai: 10 saat × 200 TL = 2.000 TL<br>Resmî tatil çalışması: 8 saat × 266,66 TL = 2.133,28 TL<br><strong>Toplam: 4.133,28 TL</strong> (örnek)</p>
          <p>Bu tutarlar brüt değerlerdir; vergi ve kesintiler bordroda hesaplanır.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Sık sorulan sorular</h2>
          {{FAQ}}

          <h2 class="section-title" style="margin-block-start:34px">6. Kaydı tutmak</h2>
          <p>Fazla mesaiyi hafta sonunda hatırlamak zordur. Her gün vardiya bitiminde not edin; ay sonunda tartışma kalmaz.</p>
          <p>Günlük ücretin formülü için <a href="/tr/gunluk-ucret-hesaplama/">günlük ücret rehberine</a> bakın.</p>
        """,
            "faq": [
                ("Fazla mesai zammı ne kadar?",
                 "Normal çalışmada saatlik ücretin %50 fazlası; resmî tatilde %100."),
                ("Fazla mesai nasıl hesaplanır?",
                 "Aylık brüt ücret ÷ 225 = saatlik ücret. Sonra saatlik ücret × 1,5 × fazla mesai saati."),
                ("Yıllık fazla mesai sınırı var mı?",
                 "Evet, yılda 270 saat. Bu sınırı aşan çalışma için işçinin onayı ve hakları ayrıca değerlendirilir."),
                ("Resmî tatilde çalışma nasıl ödenir?",
                 "O günün ücreti %100 zamlı ödenir. Hafta tatilinde çalışma ise 1,5 kat üzerinden hesaplanır."),
                ("Fazla mesaiyi nerede not edebilirim?",
                 "MD Work'te: Google Play'de ücretsiz, hesap gerekmez. Günler, fazla mesai ve aylık özet telefonunuzda kalır."),
            ],
        },
    ],
}

# ---------------------------------------------------------------------------
# हिन्दी
# ---------------------------------------------------------------------------
HI = {
    "lang": "hi",
    "locale": "hi_IN",
    "home": "/hi/",
    "home_full": BASE + "/hi/",
    "en_link": "/en/day-rate-vs-hourly-rate/",
    "nav_label": "सेक्शन",
    "nav": [("/hi/", "होम"), ("/hi/din-ka-vetan-kaise-nikale/", "दिन का वेतन"), ("/md-work/", "MD Work"),
            ("/#contact", "संपर्क")],
    "foot_nav_label": "लिंक",
    "foot_blurb": "स्वतंत्र सॉफ़्टवेयर स्टूडियो: ऐप्स, खेल और डिजिटल प्लेटफ़ॉर्म।",
    "foot_nav": [("/hi/", "होम"), ("/hi/din-ka-vetan-kaise-nikale/", "दिन का वेतन"),
                 ("/hi/overtime-ki-ganna/", "ओवरटाइम"), ("/play/", "मुफ़्त खेल"),
                 ("/md-work/", "MD Work"), ("/", "English"), ("/#contact", "संपर्क")],
    "updated": "अपडेट: 1 जनवरी 2027",
    "other_word": "दूसरी गाइड:",
    "other_links": [("/hi/din-ka-vetan-kaise-nikale/", "दिन का वेतन"), ("/hi/overtime-ki-ganna/", "ओवरटाइम"),
                    ("/play/", "मुफ़्त खेल")],
    "games": {
        "h2": "ब्रेक में: ब्राउज़र पर मुफ़्त खेल",
        "p": "ब्रेक में कुछ डाउनलोड करने की ज़रूरत नहीं। MD Nexa आर्केड में मुफ़्त खेल हैं जो ब्राउज़र में चलते हैं, फ़ोन पर भी, बिना खाते और खेल के अंदर बिना विज्ञापन।",
        "links": [("/play/", "सभी खेल"), ("/play/2048/", "2048"), ("/play/chess/", "शतरंज"),
                  ("/play/bubble-shooter/", "Bubble Shooter"), ("/play/daily-games/", "आज का खेल")],
    },
    "products": {
        "h2": "दिन और घंटे MD Work में लिखें",
        "sub": "Android के लिए आसान काम-बही: पूरे दिन और आधे दिन, ओवरटाइम, कमाई और ख़र्च, रोज़ या महीने के जोड़ के साथ — मुफ़्त और बिना खाता।",
        "btn": "MD Work Google Play से डाउनलोड करें",
    },
    "hero_guide_btn": "गाइड: दिन का वेतन",
    "card_link": "गाइड पढ़ें",
    "hub_title_tag": "वेतन और ओवरटाइम गाइड: दिन का वेतन कैसे निकालें | MD Nexa",
    "hub_desc": "दिन का वेतन और ओवरटाइम की गणना के आसान गाइड: फॉर्मूला, रुपये में उदाहरण और आम सवाल। रोज़ काम करने वाले मज़दूरों और कर्मचारियों के लिए।",
    "hub_eyebrow": "गाइड · वेतन और घंटे",
    "hub_h1a": "वेतन और घंटे:",
    "hub_h1b": "आसान गाइड",
    "hub_sub": "रोज़ या घंटे के हिसाब से काम करने वालों के लिए दो छोटी गाइड: एक दिन का वेतन कैसे निकलता है और ओवरटाइम का हिसाब कैसे होता है।",
    "hub_kicker": "गाइड",
    "hub_list_title": "यहाँ से शुरू करें",
    "hub_list_sub": "विषय चुनें। हर गाइड में फॉर्मूला, रुपये में उदाहरण और आम सवाल हैं।",
    "guides": [
        {
            "slug": "din-ka-vetan-kaise-nikale",
            "title": "दिन का वेतन कैसे निकालें? मासिक वेतन से (उदाहरण सहित)",
            "desc": "मासिक वेतन से दिन का वेतन कैसे निकालें: 30 और 26 दिन का नियम, घंटे की दर, आधा दिन, ओवरटाइम और रुपये में पूरे महीने का उदाहरण।",
            "eyebrow": "गाइड · दिन का वेतन",
            "h1a": "एक दिन का वेतन",
            "h1b": "कितना बनता है?",
            "sub": "मासिक वेतन से दिन का वेतन और घंटे की दर से पूरे दिन का वेतन: फॉर्मूला, आधा दिन, ओवरटाइम और रुपये में एक महीने का उदाहरण।",
            "card_title": "दिन का वेतन",
            "card_p": "मासिक वेतन या घंटे की दर से दिन का वेतन, रुपये में उदाहरण और आम सवाल।",
            "body1": """
          <h2 class="section-title">1. दिन के वेतन का फॉर्मूला</h2>
          <p>तनख़्वाह के कागज़ों में सबसे आम तरीका 30 दिन का है:</p>
          <p><strong>दिन का वेतन = मासिक वेतन ÷ 30</strong></p>
          <p>उदाहरण: ₹18,000 ÷ 30 = <strong>₹600 प्रति दिन</strong>। जिन कंपनियों में काम के दिन गिने जाते हैं (जैसे 26 दिन), वहाँ ₹18,000 ÷ 26 = ₹692.31 प्रति दिन बनता है।</p>
          <p>ध्यान दें: महीने में 28 या 31 दिन होने से तनख़्वाह नहीं बदलती, लेकिन आधे दिन और छुट्टी की कटौती इसी दिन के वेतन से होती है। इसलिए पहले तय करें कि कंपनी कौन सा नियम अपनाती है।</p>

          <h2 class="section-title" style="margin-block-start:34px">2. घंटे की दर से दिन का वेतन</h2>
          <p><strong>दिन का वेतन = घंटे की दर × रोज़ के घंटे</strong></p>
          <p>उदाहरण: ₹80 प्रति घंटा × 8 घंटे = <strong>₹640 प्रति दिन</strong>। 26 काम के दिनों वाले महीने में घंटे की दर निकालने का आम तरीका है: मासिक वेतन ÷ 208 (26 दिन × 8 घंटे)। ₹18,000 ÷ 208 = ₹86.54 प्रति घंटा।</p>
        """,
            "body2": """
          <h2 class="section-title">3. आधा दिन, छुट्टी और ओवरटाइम</h2>
          <p><strong>पूरा दिन:</strong> ऊपर के उदाहरण में ₹600।</p>
          <p><strong>आधा दिन:</strong> आम तौर पर दिन के वेतन का आधा, यानी ₹300, जब तक लिखित में कुछ और तय न हो।</p>
          <p><strong>ओवरटाइम:</strong> अलग से गिना जाता है। कानून के हिसाब से ओवरटाइम पर कम से कम <strong>दोगुनी</strong> दर मिलती है (कोड ऑन वेजेज़ और फैक्ट्रीज़ एक्ट का नियम)। ₹86.54 × 2 = <strong>₹173.08 प्रति घंटा</strong>।</p>
          <p><strong>बिना सूचना छुट्टी:</strong> दिन के वेतन से काटी जाती है।</p>

          <h2 class="section-title" style="margin-block-start:34px">4. एक महीने का उदाहरण</h2>
          <p>18 पूरे दिन × ₹600 = ₹10,800<br>2 आधे दिन × ₹300 = ₹600<br>10 घंटे ओवरटाइम × ₹173.08 = ₹1,730.80<br><strong>कुल: ₹13,130.80</strong></p>
          <p>जब हर दिन की नोंद उसी दिन हो जाती है, तो महीने का जोड़ अनुमान नहीं, सही हिसाब होता है। एक दिन कम या ज़्यादा दिख गया तो वह पंक्ति में दिखता है।</p>

          <h2 class="section-title" style="margin-block-start:34px">5. आम सवाल</h2>
          {{FAQ}}

          <h2 class="section-title" style="margin-block-start:34px">6. हर दिन की नोंद क्यों ज़रूरी है</h2>
          <p>कैलकुलेटर से दिन का वेतन पाँच सेकंड में आ जाता है। असली काम है दिन और घंटे याद रखना, और वह आप ही जानते हैं। शिफ्ट के बाद उसी दिन लिखें: पूरा दिन, आधा दिन या छुट्टी, और ओवरटाइम अलग कॉलम में।</p>
          <p>ओवरटाइम का पूरा तरीका <a href="/hi/overtime-ki-ganna/">ओवरटाइम गाइड</a> में है।</p>
        """,
            "faq": [
                ("दिन का वेतन कैसे निकालते हैं?",
                 "मासिक वेतन को 30 से भाग दें (₹18,000 ÷ 30 = ₹600), या घंटे की दर को रोज़ के घंटों से गुणा करें (₹80 × 8 = ₹640)।"),
                ("क्या भाग हमेशा 30 से करते हैं?",
                 "तनख़्वाह की पर्ची में अक्सर 30 दिन ही होते हैं, चाहे महीना 28 या 31 दिन का हो। कुछ कंपनियाँ 26 काम के दिन मानती हैं। अपनी कंपनी का नियम देखें।"),
                ("आधे दिन का वेतन कितना?",
                 "आम तौर पर दिन के वेतन का आधा, जब तक लिखित में कुछ और तय न हो।"),
                ("ओवरटाइम कैसे निकालें?",
                 "घंटे की दर × 2 (दोगुनी दर) × ओवरटाइम के घंटे। कुछ राज्यों और कंपनियों के नियम अलग हो सकते हैं।"),
                ("दिन और घंटे कहाँ लिखें?",
                 "MD Work में: Google Play पर मुफ़्त, कोई खाता नहीं चाहिए। पूरे दिन, आधे दिन, ओवरटाइम और महीने का जोड़ फ़ोन में ही रहता है।"),
            ],
        },
        {
            "slug": "overtime-ki-ganna",
            "title": "ओवरटाइम की गणना: दोगुनी दर और उदाहरण",
            "desc": "ओवरटाइम का पैसा कैसे निकालें: घंटे की दर, दोगुनी दर, 9 घंटे और 48 घंटे का नियम, छुट्टी का दिन और रुपये में महीने का उदाहरण।",
            "eyebrow": "गाइड · ओवरटाइम",
            "h1a": "ओवरटाइम",
            "h1b": "की गणना कैसे करें?",
            "sub": "घंटे की दर, दोगुनी दर (2x), रोज़ और हफ़्ते की सीमा, और रुपये में एक महीने का उदाहरण।",
            "card_title": "ओवरटाइम की गणना",
            "card_p": "दोगुनी दर, घंटों का नियम, छुट्टी का दिन और रुपये में महीने का उदाहरण।",
            "body1": """
          <h2 class="section-title">1. नियम क्या कहता है</h2>
          <p>फैक्ट्रीज़ एक्ट के मुताबिक एक वयस्क मज़दूर से रोज़ <strong>9 घंटे</strong> और हफ़्ते में <strong>48 घंटे</strong> से ज़्यादा काम नहीं कराया जा सकता। इससे ज़्यादा काम ओवरटाइम है और उसका भुगतान सामान्य दर से <strong>दोगुना</strong> होता है।</p>
          <p>कोड ऑन वेजेज़ 2019 में भी ओवरटाइम पर कम से कम दोगुनी दर का प्रावधान है। राज्यों के नियम और कंपनी की नीति अलग हो सकती है, इसलिए अपनी नियुक्ति पत्र देखें।</p>
          <p>ओवरटाइम आम तौर पर <strong>बेसिक वेतन</strong> पर गिना जाता है, पूरी तनख़्वाह पर नहीं। अपनी सैलरी स्लिप में बेसिक देखें।</p>

          <h2 class="section-title" style="margin-block-start:34px">2. स्टेप बाय स्टेप हिसाब</h2>
          <p>1. घंटे की दर = मासिक वेतन ÷ 208 (26 दिन × 8 घंटे)। उदाहरण: ₹18,000 ÷ 208 = <strong>₹86.54</strong>।<br>2. ओवरटाइम दर = ₹86.54 × 2 = <strong>₹173.08 प्रति घंटा</strong>।<br>3. 10 घंटे ओवरटाइम = 10 × ₹173.08 = <strong>₹1,730.80</strong>।</p>
          <p>अगर 30 दिन का तरीका अपनाया जाता है: ₹18,000 ÷ 30 ÷ 8 = ₹75 प्रति घंटा, और दोगुनी दर ₹150 प्रति घंटा। दोनों तरीके देखें और जो आपकी सैलरी स्लिप में है, वही इस्तेमाल करें।</p>
        """,
            "body2": """
          <h2 class="section-title">3. रात की शिफ्ट और छुट्टी का दिन</h2>
          <p>रात की शिफ्ट में कुछ राज्यों में अतिरिक्त भत्ता मिलता है। छुट्टी वाले दिन या राष्ट्रीय छुट्टी पर काम का नियम राज्य और कंपनी पर निर्भर करता है; आम तौर पर दर ज़्यादा होती है या बदले में छुट्टी मिलती है।</p>
          <p>इसलिए हर दिन के साथ लिखें कि वह सामान्य दिन था, रात की शिफ्ट थी या छुट्टी का दिन।</p>

          <h2 class="section-title" style="margin-block-start:34px">4. महीने का उदाहरण</h2>
          <p>बेसिक वेतन: ₹18,000 (घंटे की दर ₹86.54)<br>सामान्य दिनों में ओवरटाइम: 10 घंटे × ₹173.08 = ₹1,730.80<br>छुट्टी के दिन 8 घंटे: 8 × ₹173.08 = ₹1,384.64<br><strong>ओवरटाइम का कुल: ₹3,115.44</strong></p>
          <p>ये आँकड़े उदाहरण हैं। असली रकम आपकी सैलरी स्लिप और कंपनी के नियम से तय होती है।</p>

          <h2 class="section-title" style="margin-block-start:34px">5. आम सवाल</h2>
          {{FAQ}}

          <h2 class="section-title" style="margin-block-start:34px">6. हिसाब का रिकॉर्ड कैसे रखें</h2>
          <p>ओवरटाइम हफ़्ते के अंत में याद नहीं रहता। हर दिन शिफ्ट के बाद घंटे लिखें और महीने के अंत में जोड़ मिलाएँ।</p>
          <p>दिन का वेतन निकालने का तरीका <a href="/hi/din-ka-vetan-kaise-nikale/">दिन का वेतन गाइड</a> में है।</p>
        """,
            "faq": [
                ("ओवरटाइम की दर कितनी होती है?",
                 "कानून के मुताबिक सामान्य दर से कम से कम दोगुनी (2x)। कुछ राज्यों और कंपनियों में इससे ज़्यादा भी हो सकती है।"),
                ("ओवरटाइम कैसे निकालें?",
                 "मासिक वेतन ÷ 208 = घंटे की दर। फिर घंटे की दर × 2 × ओवरटाइम के घंटे।"),
                ("रोज़ कितने घंटे काम हो सकता है?",
                 "फैक्ट्रीज़ एक्ट के तहत आम तौर पर 9 घंटे रोज़ और 48 घंटे हफ़्ते में। इससे ज़्यादा काम ओवरटाइम है।"),
                ("छुट्टी के दिन काम का क्या नियम है?",
                 "यह राज्य और कंपनी पर निर्भर करता है: दर ज़्यादा होती है या बदले में छुट्टी मिलती है। नियुक्ति पत्र देखें।"),
                ("ओवरटाइम कहाँ नोट करें?",
                 "MD Work में: Google Play पर मुफ़्त, बिना खाता। दिन, ओवरटाइम और महीने का जोड़ फ़ोन में ही रहता है।"),
            ],
        },
    ],
}

LANGS = [PT, TR, HI]


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def sitemap():
    f = ROOT / "sitemap.xml"
    s = f.read_text(encoding="utf-8")
    add = ""
    for cfg in LANGS:
        urls = [(cfg["home"], cfg["lang"])]
        for g in cfg["guides"]:
            urls.append(((cfg["home"] + g["slug"] + "/", cfg["lang"])))
        for path, lang in urls:
            u = BASE + path
            if "<loc>%s</loc>" % u in s:
                continue
            add += ("<url>\n  <loc>%s</loc>\n  <lastmod>%s</lastmod>\n  <changefreq>monthly</changefreq>\n"
                    "  <priority>0.7</priority>\n"
                    "  <xhtml:link rel=\"alternate\" hreflang=\"%s\" href=\"%s\"/>\n"
                    "  <xhtml:link rel=\"alternate\" hreflang=\"x-default\" href=\"%s\"/>\n"
                    "</url>\n" % (u, TODAY, lang, u, u))
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        f.write_text(s, encoding="utf-8")
    print("sitemap.xml: added", add.count("<loc>"), "URLs")


def main():
    for cfg in LANGS:
        code = cfg["home"].strip("/")
        write(ROOT / code / "index.html", hub_page(cfg))
        print("written:", code + "/index.html")
        for g in cfg["guides"]:
            write(ROOT / code / g["slug"] / "index.html", guide_page(cfg, g))
            print("written:", code + "/" + g["slug"] + "/index.html", "| title", len(g["title"]),
                  "| desc", len(g["desc"]))
        print("hub title", len(cfg["hub_title_tag"]), "| hub desc", len(cfg["hub_desc"]))
    sitemap()


if __name__ == "__main__":
    main()
