#!/usr/bin/env python3
"""Build the two Arabic wage articles from the shell of saat-al-amal-fi-al-shahr.

    /ratib-safi-min-ijmali/   الراتب الصافي من الإجمالي
    /ratib-yawmi-wa-saa/      الراتب اليومي وأجر الساعة

The head and footer are copied from the published hours article so the page
keeps the same style, menu and analytics. Run from the site root:

    python3 tools/build_wage_articles.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "saat-al-amal-fi-al-shahr" / "index.html"


def build(slug, title, desc, h1a, h1b, sub, updated, body, faqs, short):
    tmpl = TEMPLATE.read_text(encoding="utf-8")
    head, rest = tmpl.split("<main>", 1)
    body_tail = "</main>" + tmpl.split("</main>", 1)[1]
    t = head
    t = re.sub(r"<title>[^<]+</title>", "<title>%s</title>" % title, t)
    t = re.sub(r'(<meta name="description" content=")[^"]*(">)', lambda m: m.group(1) + desc + m.group(2), t)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*(">)', lambda m: m.group(1) + "https://mdnexa.online/%s/" % slug + m.group(2), t)
    t = re.sub(r'(<link rel="alternate" hreflang="ar" href=")[^"]*(">)', lambda m: m.group(1) + "https://mdnexa.online/%s/" % slug + m.group(2), t)
    t = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*(">)', lambda m: m.group(1) + "https://mdnexa.online/%s/" % slug + m.group(2), t)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + "https://mdnexa.online/%s/" % slug + m.group(2), t)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + h1a + " " + h1b + m.group(2), t)
    t = re.sub(r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + desc + m.group(2), t)
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "headline": h1a + " " + h1b, "description": desc, "inLanguage": "ar",
             "url": "https://mdnexa.online/%s/" % slug, "datePublished": "2026-12-26", "dateModified": updated,
             "author": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
             "publisher": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
             "about": {"@type": "SoftwareApplication", "name": "MD Work", "url": "https://mdnexa.online/md-work/"},
             "isPartOf": {"@type": "CollectionPage", "name": "مقالات عن العمل بالساعة والأجور", "url": "https://mdnexa.online/articles/"}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": "https://mdnexa.online/"},
                {"@type": "ListItem", "position": 2, "name": "المقالات", "item": "https://mdnexa.online/articles/"},
                {"@type": "ListItem", "position": 3, "name": short, "item": "https://mdnexa.online/%s/" % slug}]},
        ]}
    t = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=2) + '\n  </script>',
               t, count=1, flags=re.S)
    faq_html = "\n".join(
        "            <div class=\"faq-item\"><dt>%s</dt><dd>%s</dd></div>" % (q, a) for q, a in faqs)
    main = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>دليل حسابي</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">%s</span>
          <span class="line-2 grad-text">%s</span>
        </h1>
        <p class="hero-sub">%s</p>
        <p class="hero-updated" style="margin:10px 0 0;font-size:13px;opacity:.72">آخر تحديث: %s</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap">
        <div class="about-copy">
%s
        </div>

        <div class="about-copy" style="max-width:74ch;margin-block-start:34px">
          <h3 class="faq-title">أسئلة شائعة</h3>
          <dl class="faq">
%s
          </dl>
          <p style="margin-block-start:18px;font-size:0.86rem">هذا المقال يشرح الحساب فقط، وليس استشارة قانونية أو ضريبية. النسب والاستقطاعات يحددها عقدك وقانون بلدك.</p>
        </div>
      </div>
    </section>

    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">لا تحفظ الأرقام — سجّل أيامك</h2>
          <p class="section-sub">أيام كاملة وأنصاف، ساعات وأجور، مصاريف بالفئات، وتقرير شهري جاهز — مجاني، بلا حساب، والبيانات على جهازك.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="https://play.google.com/store/apps/details?id=app.mdwork.notebook" target="_blank" rel="noopener">حمّل MD Work من Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/articles/">كل المقالات</a>
        </div>
      </div>
    </section>
  """ % (h1a, h1b, sub, updated, body, faq_html)
    d = ROOT / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(t + main + body_tail, encoding="utf-8")
    print("wrote", slug, len(t + main + body_tail))


BODY1 = """          <h2 class="section-title">1. الجواب القصير</h2>
          <p>الراتب الصافي = الراتب الإجمالي − كل الاستقطاعات. الإجمالي هو ما وعدك به العقد قبل أي خصم، والصافي هو ما يصل إلى حسابك. الفرق بينهما ليس رقمًا واحدًا يصلح للجميع، لأن الخصومات تختلف بحسب البلد ونوع العقد.</p>
          <p>الخطأ الأشهر هو حساب الخصم من الإجمالي كله. معظم الخصومات تُحسب من <strong>الراتب الأساسي فقط</strong>، والبدلات لها معاملة مختلفة.</p>

          <h2 class="section-title" style="margin-block-start:34px">2. ما يدخل في الراتب الإجمالي؟</h2>
          <div class="data-table-wrap">
            <table class="data-table">
              <thead><tr><th>البند</th><th>مثال</th><th>هل يُخصم منه عادة؟</th></tr></thead>
              <tbody>
                <tr><td>الراتب الأساسي</td><td dir="ltr">4,500</td><td>نعم، الأساس في معظم الخصومات</td></tr>
                <tr><td>بدل السكن</td><td dir="ltr">1,000</td><td>يختلف حسب البلد والعقد</td></tr>
                <tr><td>بدل النقل والاتصالات</td><td dir="ltr">300</td><td>غالبًا لا يُخصم منه</td></tr>
                <tr><td>حوافز وعمولات</td><td dir="ltr">200</td><td>حسب نظام الشركة</td></tr>
              </tbody>
            </table>
          </div>
          <p>اجمع كل ما هو مكتوب في قسيمة الراتب قبل سطر «الخصومات». هذا هو إجماليك. لا تعتمد على الرقم الذي قيل لك في المقابلة.</p>

          <h2 class="section-title" style="margin-block-start:34px">3. ما الذي يُخصم غالبًا؟</h2>
          <p><strong>التأمينات الاجتماعية أو التقاعد:</strong> نسبة من الراتب الأساسي، تختلف من بلد إلى آخر. <strong>التأمين الصحي:</strong> حصة الموظف. <strong>ضريبة الدخل:</strong> في البلدان التي تطبقها، وتُحسب على شرائح. <strong>السلف والقروض:</strong> مبلغ متفق عليه شهريًا. <strong>الغياب والتأخير:</strong> يُخصم بقيمة الساعات أو الأيام.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. مثال كامل بالأرقام</h2>
          <div class="data-table-wrap">
            <table class="data-table">
              <thead><tr><th>البند</th><th>المبلغ (افتراضي)</th><th>الملاحظة</th></tr></thead>
              <tbody>
                <tr><td>الراتب الأساسي</td><td dir="ltr">4,500</td><td>أساس الحساب</td></tr>
                <tr><td>بدل السكن</td><td dir="ltr">1,000</td><td>بدل</td></tr>
                <tr><td>بدل النقل</td><td dir="ltr">300</td><td>بدل</td></tr>
                <tr><td>حوافز</td><td dir="ltr">200</td><td>متغيرة</td></tr>
                <tr><td><strong>الإجمالي</strong></td><td dir="ltr"><strong>6,000</strong></td><td>مجموع ما سبق</td></tr>
                <tr><td>تأمينات (9% من الأساسي)</td><td dir="ltr">405</td><td>نسبة افتراضية للتوضيح</td></tr>
                <tr><td>تأمين صحي</td><td dir="ltr">120</td><td>حصة الموظف</td></tr>
                <tr><td><strong>الصافي</strong></td><td dir="ltr"><strong>5,475</strong></td><td>6,000 − 525</td></tr>
              </tbody>
            </table>
          </div>
          <p>لاحظ أن نسبة التأمينات طُبقت على 4,500 لا على 6,000. لو حسبناها على الإجمالي لكان الخصم 540 بدل 405، أي فرق 135 في الشهر. هذه النسبة الافتراضية للشرح فقط — استخدم النسبة المطبقة في بلدك أو استخرجها من قسيمتك.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. جدول سريع للصافي</h2>
          <div class="data-table-wrap">
            <table class="data-table">
              <thead><tr><th>الإجمالي</th><th>افتراض خصم 10% من الأساسي</th><th>الصافي التقريبي</th></tr></thead>
              <tbody>
                <tr><td dir="ltr">4,000</td><td dir="ltr">≈ 360</td><td dir="ltr">≈ 3,640</td></tr>
                <tr><td dir="ltr">6,000</td><td dir="ltr">≈ 500</td><td dir="ltr">≈ 5,500</td></tr>
                <tr><td dir="ltr">8,000</td><td dir="ltr">≈ 650</td><td dir="ltr">≈ 7,350</td></tr>
              </tbody>
            </table>
          </div>
          <p>الأرقام تقديرية لأن نسبة الأساسي من الإجمالي تختلف. استخدمها للمقارنة السريعة فقط، ولا تعتمدها في مطالبة.</p>

          <h2 class="section-title" style="margin-block-start:34px">6. أخطاء شائعة</h2>
          <p><strong>مقارنة عرضين بالإجمالي:</strong> عرضان بإجمالي 6,000 قد يعطيان صافيين مختلفين لأن نسب الخصم تختلف. قارن بالصافي دائمًا.</p>
          <p><strong>نسيان البدلات:</strong> بدل النقل والاتصالات قد لا يُخصم منه، فلا تحسبه ضمن الأساس.</p>
          <p><strong>حساب خصم الغياب من الصافي:</strong> يُحسب من أجر اليوم أو الساعة، وهذا شرحه في <a href="/ratib-yawmi-wa-saa/">الراتب اليومي وأجر الساعة</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">7. أدوات تكمل الحساب</h2>
          <p>لحساب أجر ساعتك من الراتب: <a href="/ajr-al-sa-a/">دليل أجر الساعة</a>. لعدد ساعات الشهر: <a href="/saat-al-amal-fi-al-shahr/">كم ساعة في الشهر؟</a>. لتسجيل ساعاتك وأيامك ومراجعة الراتب الصافي كل شهر: <a href="/ar/md-work/">MD Work</a> — بلا حساب ودون إنترنت.</p>"""

FAQ1 = [
    ("كيف أحسب الراتب الصافي من الإجمالي؟",
     "اطرح كل الاستقطاعات من الإجمالي: الصافي = الإجمالي − التأمينات − التأمين الصحي − الضريبة − السلف − الغياب. تذكّر أن معظم الخصومات تُحسب من الراتب الأساسي لا من الإجمالي."),
    ("هل الخصم يُحسب من الإجمالي أم من الأساسي؟",
     "غالبًا من الراتب الأساسي فقط، خاصة التأمينات والتقاعد. راجع قسيمة الراتب أو نظام الشركة لتعرف الأساس المعتمد عندك."),
    ("هل البدلات تُخصم منها التأمينات؟",
     "يختلف حسب البلد والعقد. بعض الأنظمة تُخضع بدل السكن للخصم وبعضها يعفيه، وبدل النقل غالبًا معفى. اعتمد على قسيمتك."),
    ("لماذا يختلف صافي عرضين بنفس الإجمالي؟",
     "لأن نسبة الأساسي من الإجمالي تختلف، ولأن نسب الخصم قد تختلف بحسب نوع العقد. قارن العروض بالصافي لا بالإجمالي."),
]

BODY2 = """          <h2 class="section-title">1. ثلاث صيغ فقط</h2>
          <p>من راتبك الشهري تستطيع استخراج أجر اليوم وأجر الساعة. الصيغة واحدة دائمًا: <strong>اقسم على عدد الأيام أو الساعات المتفق عليها في عقدك</strong>.</p>
          <div class="data-table-wrap">
            <table class="data-table">
              <thead><tr><th>ما تريده</th><th>المعادلة</th><th>مثال براتب 6,000</th></tr></thead>
              <tbody>
                <tr><td>أجر اليوم</td><td>الشهري ÷ أيام العمل</td><td dir="ltr">6,000 ÷ 26 = 230.77</td></tr>
                <tr><td>أجر الساعة</td><td>أجر اليوم ÷ ساعات اليوم</td><td dir="ltr">230.77 ÷ 8 = 28.85</td></tr>
                <tr><td>أجر الساعة (طريقة مباشرة)</td><td>الشهري ÷ ساعات الشهر</td><td dir="ltr">6,000 ÷ 208 = 28.85</td></tr>
              </tbody>
            </table>
          </div>

          <h2 class="section-title" style="margin-block-start:34px">2. أي عدد أيام تستخدم؟</h2>
          <p>هنا مصدر الاختلاف كله. عقد يفترض 26 يوم عمل شهريًا يعطي أجر ساعة أقل من عقد يفترض 22 يومًا <strong>بنفس الراتب</strong>:</p>
          <div class="data-table-wrap">
            <table class="data-table">
              <thead><tr><th>أيام الشهر</th><th>أجر اليوم</th><th>أجر الساعة (8 ساعات)</th></tr></thead>
              <tbody>
                <tr><td dir="ltr">22</td><td dir="ltr">272.73</td><td dir="ltr">34.09</td></tr>
                <tr><td dir="ltr">26</td><td dir="ltr">230.77</td><td dir="ltr">28.85</td></tr>
                <tr><td dir="ltr">30</td><td dir="ltr">200.00</td><td dir="ltr">25.00</td></tr>
              </tbody>
            </table>
          </div>
          <p>الفرق بين 34.09 و25.00 ليس خطأً في الحساب، بل اختلاف في القاسم. القاسم الصحيح هو <strong>المكتوب في عقدك</strong> إن وُجد، وإلا فالمعتاد في بلدك. شرح الأرقام الأربعة الشائعة (174، 176، 208، 240) في <a href="/saat-al-amal-fi-al-shahr/">كم ساعة في الشهر؟</a></p>

          <h2 class="section-title" style="margin-block-start:34px">3. متى تحتاج أجر اليوم أو الساعة؟</h2>
          <p><strong>خصم الغياب والتأخير:</strong> يُحسب بأجر اليوم أو الساعة، لا بالصافي. <strong>الساعات الإضافية:</strong> تُحسب على أجر الساعة، غالبًا بزيادة يحددها القانون. <strong>مقارنة عرضين:</strong> الأهم. <strong>مكافأة نهاية الخدمة:</strong> في كثير من الأنظمة تُحسب على أجر الساعة أو اليوم.</p>

          <h2 class="section-title" style="margin-block-start:34px">4. مثال: أيهما أفضل؟</h2>
          <p>عرض أول: 6,000 على 208 ساعة = <span dir="ltr">28.85</span> للساعة. عرض ثانٍ: 5,500 على 176 ساعة = <span dir="ltr">31.25</span> للساعة. الثاني أقل شهريًا بـ500، لكن ساعته أغلى بـ2.40. لو ستشتغل ساعات إضافية فالثاني أفضل لك.</p>

          <h2 class="section-title" style="margin-block-start:34px">5. احذر الراحة غير المدفوعة</h2>
          <p>إذا كان دوامك 8 ساعات وفيه ساعة راحة غير مدفوعة، فأنت تعمل 7 ساعات مدفوعة. أجر ساعتك الفعلي = الشهري ÷ (أيام العمل × 7) لا × 8. الفرق يظهر أكبر في الساعات الإضافية: كل ساعة إضافية تُحسب على أجر الساعة المدفوعة.</p>

          <h2 class="section-title" style="margin-block-start:34px">6. اكتب القاسم مرة والتزم به</h2>
          <p>اختر القاسم (أيام الشهر وساعاته) وثبّته في حساباتك. تغييره من شهر لآخر يجعل أي مقارنة أو مطالبة قابلة للطعن. وإن أردت تحويل أوقات الدخول والخروج إلى ساعات، <a href="/hisab-saat-al-amal/">احسبها من سجل الحضور</a>.</p>
          <p>وللمزيد: <a href="/ajr-al-sa-a/">دليل أجر الساعة</a> · <a href="/hasab-al-ajr-al-idafi/">أجر العمل الإضافي</a> · <a href="/ratib-safi-min-ijmali/">الراتب الصافي من الإجمالي</a>.</p>"""

FAQ2 = [
    ("كيف أحسب أجر الساعة من الراتب الشهري؟",
     "اقسم الراتب الشهري على ساعات الشهر المتفق عليها: 208 ساعة (26 يوم × 8) أو 176 (22 × 8) أو 174 (21.75 × 8). راتب 6,000 على 208 يعطي 28.85 للساعة."),
    ("كيف أحسب أجر اليوم؟",
     "اقسم الراتب الشهري على أيام العمل في الشهر: 22 أو 26 أو 30 يومًا حسب عقدك."),
    ("لماذا يختلف أجر الساعة لنفس الراتب؟",
     "لأن القاسم (عدد أيام الشهر أو ساعاته) يختلف بين العقود. 6,000 على 176 ساعة أغلى للساعة من 6,000 على 208 ساعات."),
    ("أي قاسم أستخدم إذا لم يذكره العقد؟",
     "المعتاد في بلدك أو في قطاعك. وإن كانت لديك ساعات شهرية فعلية مسجلة فهي الأدق، مع تثبيت الطريقة نفسها كل شهر."),
]


def main():
    build("ratib-safi-min-ijmali",
          "الراتب الصافي من الإجمالي: كيف تحسبه خطوة بخطوة | MD Nexa",
          "الراتب الصافي من الإجمالي: اعرف ما يدخل الإجمالي وما يُخصم منه، مع مثال كامل بالأرقام وجدول وأخطاء شائعة في الحساب.",
          "الراتب الصافي", "من الإجمالي؟",
          "الإجمالي هو الرقم الذي تسمعه، والصافي هو الذي يصل. إليك ما يقع بينهما، وكيف تحسبه بنفسك من قسيمة راتبك في دقيقة.",
          "26 ديسمبر 2026", BODY1, FAQ1, "الراتب الصافي")
    build("ratib-yawmi-wa-saa",
          "الراتب اليومي وأجر الساعة: كيف تحوّل راتبك الشهري | MD Nexa",
          "الراتب اليومي وأجر الساعة: معادلات واضحة مع جدول بالأرقام، وأي عدد أيام تستخدم، ومثال مقارنة بين عرضين، وأخطاء شائعة.",
          "راتبك اليومي", "وأجر ساعتك",
          "من الراتب الشهري إلى أجر اليوم وأجر الساعة في خطوة واحدة. الفرق بين 25 و34 في الساعة ليس ربحًا ولا خسارة — بل قاسم مختلف.",
          "26 ديسمبر 2026", BODY2, FAQ2, "الراتب اليومي وأجر الساعة")


if __name__ == "__main__":
    main()
