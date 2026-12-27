#!/usr/bin/env python3
"""Build three Spanish guides in the work-and-pay cluster.

  es/pago-por-dia-trabajado/              day rate from a monthly salary or hourly rate
  es/trabajar-domingos-festivos/          Sundays and public holidays
  es/empleadas-del-hogar-cuidadoras-pago/ domestic workers and carers

Each guide links to /es/horas-trabajadas/, to the other Spanish guides and to
the browser games (/play/). It also updates the guide block on es/index.html,
the cross-links on es/horas-trabajadas/ and sitemap.xml.

    python3 tools/build_spain_guides.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ES = ROOT / "es"
BASE = "https://mdnexa.online"
TODAY = "2026-12-27"
OG = BASE + "/assets/og-card-v5.jpg"
MDWORK = "https://play.google.com/store/apps/details?id=app.mdwork.notebook"

HEADER = """<body>
  <div class="stars" aria-hidden="true"></div>

  <header class="site-head">
    <div class="wrap head-in">
      <a class="brand" href="/es/" aria-label="MD Nexa">
        <img src="/assets/logo.svg" alt="MD Nexa logo" width="38" height="38" decoding="async" loading="eager">
        <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
      </a>
      <nav class="nav" aria-label="Secciones">
        <a class="nav-link" href="/es/">Inicio</a>
        <a class="nav-link" href="/es/horas-trabajadas/">Horas trabajadas</a>
        <a class="nav-link" href="/md-work/">MD Work</a>
        <a class="nav-link" href="/#contact">Contacto</a>
      </nav>
      <div class="head-actions">
        <a class="btn btn-ghost" href="/it/paga-giornaliera/" hreflang="it" lang="it">IT</a>
      </div>
    </div>
  </header>

"""

FOOTER = """  <footer class="site-foot">
    <div class="wrap foot-in">
      <div class="foot-brand">
        <a class="brand" href="/es/" aria-label="MD Nexa">
          <img src="/assets/logo.svg" alt="MD Nexa logo" width="34" height="34" decoding="async" loading="eager">
          <span class="wordmark"><span class="wm-light">MD</span><span class="wm-bold">NEXA</span></span>
        </a>
        <p>Estudio de software independiente: apps, juegos y plataformas digitales.</p>
      </div>
      <nav class="foot-nav" aria-label="Enlaces">
        <a href="/es/">Inicio</a>
        <a href="/es/horas-trabajadas/">Horas trabajadas</a>
        <a href="/es/pago-por-dia-trabajado/">Pago por día</a>
        <a href="/es/trabajar-domingos-festivos/">Domingos y festivos</a>
        <a href="/es/empleadas-del-hogar-cuidadoras-pago/">Empleadas del hogar</a>
        <a href="/play/">Juegos gratis</a>
        <a href="/md-work/">MD Work</a>
        <a href="/">English</a>
        <a href="/#contact">Contacto</a>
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
          <h2 class="section-title">Cuando paras: juegos gratis en el navegador</h2>
          <p>En las pausas no hace falta descargar nada. El arcade de MD Nexa tiene 70 juegos gratuitos que funcionan en el navegador, también en el móvil, sin cuenta y sin anuncios dentro de los juegos.</p>
          <p><a href="/play/">Todos los juegos</a> · <a href="/play/2048/">2048</a> · <a href="/play/chess/">Ajedrez</a> · <a href="/play/bubble-shooter/">Bubble Shooter</a> · <a href="/play/daily-games/">El juego del día</a></p>
        </div>
      </div>
    </section>
"""

OTHER_GUIDES = ('<p>Más guías: <a href="/es/horas-trabajadas/">horas trabajadas</a> · '
                '<a href="/es/pago-por-dia-trabajado/">pago por día trabajado</a> · '
                '<a href="/es/trabajar-domingos-festivos/">domingos y festivos</a> · '
                '<a href="/es/empleadas-del-hogar-cuidadoras-pago/">empleadas del hogar y cuidadoras</a> · '
                '<a href="/play/">juegos gratis</a></p>')

GUIDES = [
    {
        "slug": "pago-por-dia-trabajado",
        "title": "Pago por día trabajado: cómo se calcula (con ejemplos)",
        "desc": "Cómo se calcula el pago por día trabajado desde el sueldo mensual o el precio por hora: fórmula, días laborables, medio día, horas extra y ejemplos en euros.",
        "eyebrow": "Guía · Pago por día",
        "h1a": "¿Cuánto vale",
        "h1b": "un día de trabajo?",
        "sub": "Del sueldo mensual al pago por día y del precio por hora a la jornada completa: la fórmula, los medios días, las horas extra y un mes de ejemplo en euros.",
        "body1": """
          <h2 class="section-title">1. La fórmula del pago por día</h2>
          <p>Se parte del sueldo mensual y de los días laborables:</p>
          <p><strong>Pago por día = sueldo mensual ÷ días laborables</strong></p>
          <p>Ejemplo: 1.800,00 € ÷ 22 días = <strong>81,82 €</strong> al día. Si tu contrato fija un divisor (por ejemplo 26 días para quien trabaja seis días a la semana), se usa ese número para todos los días.</p>
          <p>Ojo con un detalle que lo cambia todo: un mes con 21 o 23 días laborables da un pago por día distinto con el mismo sueldo. Por eso conviene usar siempre la misma regla y escribirla.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Del precio por hora al día</h2>
          <p>Si tu acuerdo es por horas, se multiplica el precio por hora por las horas de la jornada:</p>
          <p><strong>Pago por día = precio por hora × horas de la jornada</strong></p>
          <p>Ejemplo: 10,50 € la hora × 8 horas = <strong>84,00 €</strong> al día. Si la jornada dura 10 horas, la misma tarifa da 105,00 €, y el precio por hora no cambia: cambian las horas.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Medios días, horas extra y ausencias</h2>
          <p><strong>Día completo:</strong> 84,00 € en el ejemplo de arriba.</p>
          <p><strong>Medio día:</strong> de norma la mitad del pago por día, 42,00 €, salvo un acuerdo escrito distinto.</p>
          <p><strong>Horas extra:</strong> se cuentan aparte, con el recargo que fije el contrato: precio por hora × recargo × horas. A 10,50 € la hora, 4 horas con un recargo del 25 %% son 10,50 × 1,25 × 4 = <strong>52,50 €</strong>.</p>
          <p><strong>Ausencia no pagada:</strong> se descuenta del pago por día.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Un mes de ejemplo</h2>
          <p>12 días completos × 84,00 € = 1.008,00 €<br>2 medios días × 42,00 € = 84,00 €<br>4 horas extra = 52,50 €<br><strong>Total: 1.144,50 €</strong></p>
          <p>Con los días anotados uno a uno, el total del mes es una suma, no una estimación. Y si un día falta o sobra, se ve en la fila, no al final.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Preguntas frecuentes</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Por qué anotar cada día</h2>
          <p>Una calculadora da el pago por día en cinco segundos. El otro factor es el número de días y horas, y eso solo lo tienes tú. Anótalo el mismo día, al terminar: día completo, medio día o descanso, con las horas extra en su propia columna.</p>
        """,
        "faq": [
            ("¿Cómo se calcula el pago por día trabajado?",
             "Sueldo mensual dividido entre los días laborables, o precio por hora por las horas de la jornada. Ejemplo: 10,50 € × 8 h = 84,00 € al día."),
            ("¿Se divide siempre entre 22 días?",
             "Depende del contrato y del mes. Se usan los días laborables reales (por ejemplo 22) o un divisor fijo previsto en el contrato (por ejemplo 26)."),
            ("¿Cuánto es medio día?",
             "De norma la mitad del pago por día, salvo un acuerdo escrito distinto."),
            ("¿Las horas extra llevan recargo?",
             "Depende del contrato. Anota por separado las horas normales y las extra, con el recargo aplicado."),
            ("¿Dónde puedo anotar días y horas?",
             "En MD Work, gratis en Google Play y sin cuenta: días completos, medios días, horas y resumen mensual. Todo queda en tu teléfono."),
        ],
    },
    {
        "slug": "trabajar-domingos-festivos",
        "title": "Trabajar domingos y festivos: cómo se paga",
        "desc": "Cómo se paga trabajar un domingo o un festivo: recargo sobre el pago por día, descanso compensatorio, un mes de ejemplo en euros y qué anotar en el registro.",
        "eyebrow": "Guía · Domingos y festivos",
        "h1a": "Trabajar",
        "h1b": "en domingo",
        "sub": "Un domingo o un festivo no vale como un día normal. Aquí tienes cómo se aplica el recargo, con ejemplos en euros, y qué hacer con el descanso compensatorio.",
        "body1": """
          <h2 class="section-title">1. Qué cambia en domingo o en festivo</h2>
          <p>Se parte del pago por día normal y se multiplica por un coeficiente de recargo. El número lo fija el convenio o el acuerdo:</p>
          <p><strong>Pago del festivo = pago por día × coeficiente</strong></p>
          <p>Ejemplo con un día de 72,00 €:</p>
          <p>• coeficiente 1,2 → 72,00 × 1,2 = <strong>86,40 €</strong><br>• coeficiente 1,5 → 72,00 × 1,5 = <strong>108,00 €</strong></p>
          <p>Son ejemplos aritméticos: mira en tu contrato qué coeficiente se aplica y úsalo para todos los domingos y festivos.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Domingo trabajado y descanso compensatorio</h2>
          <p>Si trabajas el domingo, el descanso semanal puede pasar a otro día de la semana. Son dos cosas distintas y hay que anotar las dos: el domingo trabajado, con su recargo, y el día de descanso que tomas después.</p>
          <p>Si el descanso no llega, tienes un dato más para reclamar: por eso conviene escribir la fecha de cada domingo trabajado, sin esperar a fin de mes.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Festivos entre semana</h2>
          <p>Un festivo que cae en martes o en jueves sigue la misma regla que el domingo: pago por día × coeficiente del contrato. En el registro conviene escribir la fecha y el nombre del festivo, en lugar de un genérico «total festivos».</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Un mes de ejemplo</h2>
          <p>10 días normales × 72,00 € = 720,00 €<br>2 domingos × 86,40 € = 172,80 €<br><strong>Total: 892,80 €</strong></p>
          <p>Si el mismo mes tuviera tres domingos: 720,00 + 3 × 86,40 = <strong>979,20 €</strong>. La diferencia solo se ve si cada domingo está anotado con su fecha.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. Preguntas frecuentes</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">6. Por qué hace falta el registro</h2>
          <p>La fórmula desde el sueldo mensual o el precio por hora está en la guía del <a href="/es/pago-por-dia-trabajado/">pago por día trabajado</a>. El resto lo hace el registro: fecha, tipo de día, horas e importe, con el total del mes ya listo.</p>
        """,
        "faq": [
            ("¿Cuánto se paga un domingo trabajado?",
             "El pago por día por el coeficiente previsto en tu contrato. Ejemplo con 1,2: 72,00 × 1,2 = 86,40 €."),
            ("¿El domingo se paga siempre un 50 % más?",
             "No hay una regla única: depende del convenio y del acuerdo. Mira el coeficiente escrito y aplícalo a todos los domingos."),
            ("Si tomo descanso compensatorio, ¿se paga el domingo?",
             "De norma el domingo trabajado se paga con su recargo; el descanso que tomas después es el día de descanso trasladado. Anota los dos."),
            ("¿Un festivo entre semana se paga como el domingo?",
             "De norma sí, con el mismo coeficiente del contrato."),
            ("¿Cómo cuento cuántos domingos y festivos hice?",
             "Anota cada día con su fecha y su tipo (normal, domingo, festivo): en MD Work el resumen del mes suma todo sin repetir cuentas."),
        ],
    },
    {
        "slug": "empleadas-del-hogar-cuidadoras-pago",
        "title": "Empleadas del hogar y cuidadoras: pago por día",
        "desc": "Cómo se calcula el pago por día de empleadas del hogar y cuidadoras: precio por hora, jornada completa, medio día, noches y descanso, con ejemplos en euros.",
        "eyebrow": "Guía · Empleadas del hogar y cuidadoras",
        "h1a": "¿Cuánto vale",
        "h1b": "una jornada?",
        "sub": "En el trabajo del hogar y de cuidados el pago se fija por horas, por día o al mes. Aquí tienes las tres fórmulas, ejemplos en euros, las noches y el día de descanso, y cómo anotarlo todo día a día.",
        "body1": """
          <h2 class="section-title">1. Del sueldo mensual al pago por día</h2>
          <p>Si el acuerdo habla de sueldo mensual, el pago por día se calcula con una división:</p>
          <p><strong>Pago por día = sueldo mensual ÷ días laborables</strong></p>
          <p>Ejemplo: 1.300,00 € ÷ 22 días = <strong>59,09 €</strong> al día. Si el contrato fija un divisor (por ejemplo 26 días para quien trabaja seis días a la semana), se usa ese número para todos los días.</p>
          <p>Si el acuerdo es por horas, se multiplica el precio por hora por las horas de la jornada:</p>
          <p><strong>Pago por día = precio por hora × horas de la jornada</strong></p>
          <p>Ejemplo: 9,00 € la hora × 8 horas = <strong>72,00 €</strong> al día.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. Día completo, medio día y horas extra</h2>
          <p><strong>Día completo:</strong> 72,00 € en el ejemplo de arriba.</p>
          <p><strong>Medio día:</strong> de norma 36,00 €, la mitad del pago por día, salvo un acuerdo escrito distinto.</p>
          <p><strong>Horas extra:</strong> se cuentan aparte, con el recargo previsto en el contrato.</p>
          <p>La regla que evita casi todas las discusiones: escribir una vez, en el contrato o en un mensaje, cuánto vale un día completo y cuánto un medio día. Después se aplica siempre el mismo número.</p>
        """,
        "body2": """
          <h2 class="section-title">3. Noches, descanso semanal y convivencia</h2>
          <p><strong>La noche:</strong> si duermes en la casa, el tiempo de presencia nocturna se paga según el acuerdo, a menudo con un plus fijo por noche. Anota las noches aparte, con la fecha: una noche olvidada a la semana son cuatro al mes.</p>
          <p><strong>El día de descanso:</strong> de norma no se trabaja y no cuenta como día trabajado. Si trabajas en tu día de descanso, se aplica el recargo previsto en el contrato.</p>
          <p><strong>Comida y alojamiento:</strong> quien vive en la casa sigue las reglas del acuerdo escrito, con el descuento que figure en la nómina.</p>
          <p>Los números son ejemplos: el cálculo oficial depende de tu contrato. Por eso conviene anotar cada día, en lugar de reconstruir el mes de memoria.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. Preguntas frecuentes</h2>
          %(faq)s

          <h2 class="section-title" style="margin-block-start:34px">5. Por qué escribirlo todo cada día</h2>
          <p>Con medios días, noches y días de descanso, la memoria no basta a fin de mes. Una app en el móvil resuelve el problema: apuntas el día en dos toques y el total está listo cuando llega la cuenta.</p>
          <p>La fórmula completa desde el precio por hora o el sueldo mensual está en la guía del <a href="/es/pago-por-dia-trabajado/">pago por día trabajado</a>.</p>
        """,
        "faq": [
            ("¿Cómo se calcula el pago por día de una cuidadora?",
             "Sueldo mensual dividido entre los días laborables, o precio por hora por las horas de la jornada. Ejemplo: 9,00 € la hora × 8 h = 72,00 € al día."),
            ("¿El medio día se paga a la mitad?",
             "En el caso más común sí: la mitad del pago por día, salvo un acuerdo escrito distinto."),
            ("¿La noche se paga como un día?",
             "Depende del acuerdo: a menudo se añade un plus fijo por noche. Anota las noches aparte, con la fecha."),
            ("¿El día de descanso se paga?",
             "De norma el descanso no se trabaja y no cuenta como día trabajado. Si trabajas en tu día de descanso, se aplica el recargo del contrato."),
            ("¿Dónde puedo anotar días, horas y noches?",
             "En MD Work, gratis en Google Play y sin cuenta: días completos, medios días, horas, notas y resumen mensual. Todo queda en tu teléfono."),
        ],
    },
]

ES_INDEX_GUIDES = """<!--es-guides--><section class="blk" id="guias"><div class="wrap">
<p class="eyebrow"><i></i>Guías de trabajo y pago</p>
<h2 class="sec">Guías en español</h2>
<div class="grid3">
<div class="card"><h3>Pago por día trabajado</h3><p>Del sueldo mensual o del precio por hora al día, con un mes de ejemplo en euros.</p><a class="link" href="/es/pago-por-dia-trabajado/">Leer la guía</a></div>
<div class="card"><h3>Domingos y festivos</h3><p>El recargo, el descanso compensatorio y un mes de ejemplo calculado.</p><a class="link" href="/es/trabajar-domingos-festivos/">Leer la guía</a></div>
<div class="card"><h3>Empleadas del hogar y cuidadoras</h3><p>Jornada completa, medio día, noches y descanso, con ejemplos en euros.</p><a class="link" href="/es/empleadas-del-hogar-cuidadoras-pago/">Leer la guía</a></div>
<div class="card"><h3>Horas trabajadas</h3><p>Cómo calcular las horas de un turno, con descanso y horas extra.</p><a class="link" href="/es/horas-trabajadas/">Leer la guía</a></div>
</div>
<p>Cuando paras: <a href="/play/">juegos gratis en el navegador</a>.</p>
</div></section><!--/es-guides-->"""


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def url(slug):
    return BASE + "/es/" + slug + "/"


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
                "inLanguage": "es",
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
                    {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/es/"},
                    {"@type": "ListItem", "position": 2, "name": "Guías", "item": BASE + "/es/horas-trabajadas/"},
                    {"@type": "ListItem", "position": 3, "name": g["title"], "item": url(g["slug"])},
                ],
            },
            {
                "@type": "FAQPage",
                "url": url(g["slug"]),
                "inLanguage": "es",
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
<html lang="es" dir="ltr">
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
<link rel="alternate" hreflang="es" href="%(url)s">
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
  <meta property="og:locale" content="es_ES">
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
        <p class="hero-updated" style="margin:10px 0 0;font-size:13px;opacity:.72">Actualizado: 27 diciembre 2026</p>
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
          <h2 class="section-title">Anota días y horas en MD Work</h2>
          <p class="section-sub">Un registro de trabajo sencillo para Android: días completos y medios días, horas extra, ingresos y gastos, con totales por día o por mes — gratis y sin cuenta.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="%(mdwork)s" target="_blank" rel="noopener">Descargar MD Work en Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/es/horas-trabajadas/">Guía: horas trabajadas</a>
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
        write(ES / g["slug"] / "index.html", html_text)
        print("written:", "es/%s/index.html" % g["slug"])


def fix_es_index():
    f = ES / "index.html"
    s = read(f)
    block = "\n" + ES_INDEX_GUIDES + "\n"
    if "<!--es-guides-->" in s:
        s2 = re.sub(r"\n?<!--es-guides-->.*?<!--/es-guides-->\n?", block, s, flags=re.S)
    else:
        old = '<p><a href="/es/horas-trabajadas/">Guía · Horas trabajadas</a></p>'
        if old in s:
            s2 = s.replace(old, block.strip(), 1)
        else:
            s2 = s.replace("</main>", block + "</main>", 1)
    if s2 != s:
        write(f, s2)
        print("es/index.html: guide block updated")


def fix_horas():
    f = ES / "horas-trabajadas" / "index.html"
    s = read(f)
    if 'href="/es/pago-por-dia-trabajado/"' in s:
        return
    old = ('<p>Más guías: <a href="/en/timesheet-template/">plantilla de hoja de horas</a>')
    new = ('<p>Más guías en español: <a href="/es/pago-por-dia-trabajado/">pago por día trabajado</a> · '
           '<a href="/es/trabajar-domingos-festivos/">domingos y festivos</a> · '
           '<a href="/es/empleadas-del-hogar-cuidadoras-pago/">empleadas del hogar y cuidadoras</a>.</p>\n'
           '<p>Más guías: <a href="/en/timesheet-template/">plantilla de hoja de horas</a>')
    if old in s:
        s = s.replace(old, new, 1)
        write(f, s)
        print("es/horas-trabajadas: cross-links updated")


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
                "  <xhtml:link rel=\"alternate\" hreflang=\"es\" href=\"%s\"/>\n"
                "  <xhtml:link rel=\"alternate\" hreflang=\"x-default\" href=\"%s\"/>\n"
                "</url>\n" % (u, TODAY, u, u))
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        write(f, s)
        print("sitemap.xml: added 3 URLs")


def main():
    build_pages()
    fix_es_index()
    fix_horas()
    sitemap()


if __name__ == "__main__":
    main()
