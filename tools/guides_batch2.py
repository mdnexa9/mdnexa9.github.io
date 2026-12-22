#!/usr/bin/env python3
"""Second batch of MD Work / pay guides (22 Dec 2026): FR, DE, ES, IT and EN/AR tools.

Run: python3 tools/guides_batch2.py  (idempotent: existing pages are kept)
"""
import json
import pathlib
import re
import sys
import importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATE = "2026-12-22"
SITE = "https://mdnexa.online"
PLAY = "https://play.google.com/store/apps/details?id=app.mdwork.notebook"

# reuse the renderer from tools/work_articles.py
spec = importlib.util.spec_from_file_location("work_articles", str(ROOT / "tools" / "work_articles.py"))
WA = importlib.util.module_from_spec(spec)
spec.loader.exec_module(WA)

TEMPLATES = {
    "en": "en/work-hours-tracker/index.html",
    "ar": "work-hours/index.html",
    "it": "it/paga-oraria/index.html",
    "fr": "en/work-hours-tracker/index.html",
    "de": "en/work-hours-tracker/index.html",
    "es": "en/work-hours-tracker/index.html",
}
LOCALES = {"en": "en_US", "ar": "ar_AR", "it": "it_IT", "fr": "fr_FR", "de": "de_DE", "es": "es_ES"}

CALC_CSS = """<style>
.calc{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin:16px 0}
.calc label{display:flex;flex-direction:column;font-size:.88rem;gap:6px}
.calc input{background:#0b1120;color:#e9ecf7;border:1px solid rgba(255,255,255,.18);border-radius:10px;padding:10px 12px;font:inherit;color-scheme:dark}
.calc-out{margin:14px 0;padding:14px 16px;border:1px solid rgba(56,232,255,.35);border-radius:12px;background:rgba(56,232,255,.07);font-size:1.02rem;line-height:1.8}
.calc-out b{font-size:1.2rem;color:#5ee7ff}
.tsnote{font-size:.86rem;opacity:.75;margin:0 0 10px}
</style>"""

CTA_EN = """<section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">%s</h2>
          <p class="section-sub">Full days and half days, hours and rates, expenses by category, and a monthly summary ready to share — free, no account, offline.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">Get MD Work on Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="%s">%s</a>
        </div>
      </div>
    </section>
  </main>"""

CTA_AR = """<section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">%s</h2>
          <p class="section-sub">أيام كاملة وأنصاف، ساعات وأجور، مصاريف بالفئات، وتقرير شهري جاهز للمشاركة — مجاني، بلا حساب، ويعمل دون إنترنت.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">حمّل MD Work من Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="%s">%s</a>
        </div>
      </div>
    </section>
  </main>"""

# ==========================================================================
# 1. EN — work hours calculator (interactive)
# ==========================================================================
EN_CALC_JS = """<script>
(function(){
  var ids=['c-start','c-end','c-break','c-rate','c-full','c-mult'];
  function el(id){return document.getElementById(id);}
  function calc(){
    var a=(el('c-start').value||'').split(':'), b=(el('c-end').value||'').split(':');
    var out=el('c-out');
    if(a.length<2||b.length<2){out.innerHTML='Enter a start time and an end time.';return;}
    var mins=(b[0]*60+ +b[1])-(a[0]*60+ +a[1]);
    if(isNaN(mins)){out.innerHTML='Enter times like 08:00 and 16:30.';return;}
    if(mins<0)mins+=1440;
    var brk=parseFloat(el('c-break').value)||0, rate=parseFloat(el('c-rate').value)||0;
    var full=parseFloat(el('c-full').value)||8, mult=parseFloat(el('c-mult').value)||1.5;
    var h=mins/60-brk/60; if(h<0)h=0;
    var ot=Math.max(0,h-full), reg=h-ot, pay=reg*rate+ot*rate*mult;
    var s='Hours worked: <b>'+h.toFixed(2)+'</b>';
    if(ot>0) s+='<br>Overtime: <b>'+ot.toFixed(2)+'</b> h (regular '+reg.toFixed(2)+' h + '+ot.toFixed(2)+' h × '+mult+')';
    if(rate>0) s+='<br>Pay for the day: <b>'+pay.toFixed(2)+'</b>';
    out.innerHTML=s;
  }
  for(var i=0;i<ids.length;i++){if(el(ids[i]))el(ids[i]).addEventListener('input',calc);}
  calc();
})();
</script>"""

EN_WC_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Tool · Work hours calculator</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">Work hours</span>
          <span class="line-2 grad-text">calculator.</span>
        </h1>
        <p class="hero-sub">Start time, end time, unpaid break — and the hours in decimal, ready for a timesheet or an invoice. If a shift crosses midnight, the calculator wraps it for you. Nothing is sent anywhere: the sum runs in this page.</p>
      </div>
    </section>
    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          __CSS__
          <div class="calc">
            <label>Start time <input id="c-start" type="time" value="08:00"></label>
            <label>End time <input id="c-end" type="time" value="16:30"></label>
            <label>Unpaid break (minutes) <input id="c-break" type="number" min="0" step="5" value="30"></label>
            <label>Hourly rate (optional) <input id="c-rate" type="number" min="0" step="0.5" placeholder="12"></label>
            <label>Full day (hours) <input id="c-full" type="number" min="1" step="0.5" value="8"></label>
            <label>Overtime multiplier <input id="c-mult" type="number" min="1" step="0.1" value="1.5"></label>
          </div>
          <p class="calc-out" id="c-out" aria-live="polite">Hours worked: <b>8.00</b></p>
          <p class="tsnote">Hours worked = end − start − unpaid break. Overtime = hours worked beyond the full day. Pay = regular hours × rate + overtime hours × rate × multiplier.</p>

          <h2 class="section-title" style="margin-block-start:34px">How the calculator works</h2>
          <p><strong>From clock times to minutes.</strong> 08:00 to 16:30 is 8 hours 30 minutes, which is 8.5 in decimal. <strong>Minus the unpaid break:</strong> 30 minutes is 0.5, so 8.5 − 0.5 = <strong>8.0 hours</strong>.</p>
          <p><strong>When the end time is earlier than the start</strong> (20:00 to 04:00), the calculator adds a full day before subtracting. 20:00 to 04:00 is 8.0 hours, not −16.</p>
          <p><strong>Decimals, not minutes.</strong> 8.5 hours is not 8 hours 50 minutes; it is 8 hours 30 minutes. Spreadsheets and clients read decimals, which is why the result is shown this way. If you put the same sum into a cell, the formulas are in <a href="/en/hours-worked-in-excel/">hours worked in Excel</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">From one day to a week</h2>
          <p>Run the calculator for each day, write the numbers in a row, and add the column at the end of the week. The sheet to copy is the <a href="/en/timesheet-template/">timesheet template</a>; the fields that hold up in a dispute are in <a href="/en/work-time-record/">work time record</a>.</p>
          <p>If you are paid by the day instead of the hour, convert once and keep the same figure: <a href="/en/day-rate-vs-hourly-rate/">day rate or hourly rate</a> shows how. For the overtime side with a different multiplier per day, use <a href="/en/overtime-pay-calculator/">the overtime pay calculator</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">Do this every day, not on Friday</h2>
          <p>A day rebuilt from memory on Friday is a guess. <a href="/md-work/">MD Work</a> records a full day, a half day or a day off in one tap when the shift ends, adds the month for you, and keeps everything on your phone — free, no account, offline.</p>
        </div>
      </div>
    </section>
    __CTA__
    __JS__"""

EN_WC_FAQ = [
    ("How do I calculate hours worked from start and end time?", "End minus start minus the unpaid break. 08:00 to 16:30 is 8.5 hours; with a 30-minute unpaid break it is 8.0 hours."),
    ("Why is the answer 8.5 instead of 8:30?", "8.5 is decimal hours: 8 hours and 30 minutes. 8:30 as a clock time is the same thing in another format."),
    ("What about a night shift that ends after midnight?", "The calculator adds 24 hours when the end time is earlier than the start time. 20:00 to 04:00 gives 8.0 hours."),
    ("Does the calculator send my times anywhere?", "No. The calculation runs in your browser and nothing is uploaded."),
    ("How does it handle overtime?", "Hours beyond the full day are counted as overtime and multiplied by the overtime multiplier you enter. The regular hours use the plain rate."),
]

# ==========================================================================
# 2. EN — freelance invoice
# ==========================================================================
EN_INV_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Guide · Freelance invoice</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">A freelance invoice</span>
          <span class="line-2 grad-text">a client cannot dispute.</span>
        </h1>
        <p class="hero-sub">An invoice is not paperwork; it is the walk from “I worked” to “I got paid”. Ten fields, one clear total and a date — here is what to write, in what order, and what to keep next to it.</p>
      </div>
    </section>
    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          <h2 class="section-title">The ten fields</h2>
          <ol>
            <li><strong>Invoice number.</strong> Your own sequence: 2026-014. It exists so both sides can point to the same document.</li>
            <li><strong>Invoice date.</strong> The date you issue it, not the date you worked.</li>
            <li><strong>Your name and address</strong>, plus the email and phone the client already knows. Add your tax number if you have one.</li>
            <li><strong>The client’s legal name</strong> and the person who approved the work. A trading name is not enough if you ever need to chase it.</li>
            <li><strong>What you did</strong>, one line per item: “Site survey, 3 days” — not “services”.</li>
            <li><strong>Quantity and rate</strong>: days, half days or hours, with the rate for each.</li>
            <li><strong>The total</strong>, in the currency agreed, and the tax line if it applies to you.</li>
            <li><strong>Payment terms:</strong> “Payable within 14 days of the invoice date”. A date, not “soon”.</li>
            <li><strong>How to pay:</strong> bank details or the payment link, written exactly as the bank reads them.</li>
            <li><strong>The due date.</strong> Put it on a line of its own.</li>
          </ol>

          <h2 class="section-title" style="margin-block-start:34px">Where the numbers come from</h2>
          <p>The quantities must match something written down. A row per day with date, hours or day type and a note is that something: the <a href="/en/timesheet-template/">timesheet template</a> holds one week on a line, and <a href="/md-work/">MD Work</a> adds the month and makes a short summary you can paste into the invoice.</p>
          <p>If you are paid a day rate, invoice days, not hours. If you are paid by the hour, invoice decimal hours: <code>MOD</code> formulas for the spreadsheet are in <a href="/en/hours-worked-in-excel/">hours worked in Excel</a>, and the conversion between day and hour rates is in <a href="/en/day-rate-vs-hourly-rate/">day rate or hourly rate</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">Sending it</h2>
          <p>Send the invoice as a PDF and paste the same total into the email body, so the client can see it without opening anything. Keep the sent email in the same folder as the invoice; the date you sent it is the date the payment terms start.</p>

          <h2 class="section-title" style="margin-block-start:34px">When the due date passes</h2>
          <p>Do not rewrite the invoice and do not change the date. Send one short reminder quoting the invoice number, the due date and the amount, and attach the same PDF. The order of steps afterwards, and what to write in each message, is in <a href="/en/unpaid-wages/">unpaid wages</a>. A record that shows the days and the dates is what turns the reminder into a claim.</p>

          <h2 class="section-title" style="margin-block-start:34px">Two mistakes that cost a month</h2>
          <p><strong>Rounding the rate, not the total.</strong> 47.50 an hour written as “about 48” invites a correction on every line. Round once, at the total.</p>
          <p><strong>No date on the work.</strong> “Two weeks in November” is an argument. “3 to 14 November, 10 days” is a line the client can check against the calendar in ten seconds.</p>
        </div>
      </div>
    </section>
    %s</main>"""

EN_INV_FAQ = [
    ("What must a freelance invoice include?", "Your name and contact, the client's legal name, an invoice number, the invoice date, a line per item with quantity and rate, the total and tax if it applies, payment terms, how to pay and the due date."),
    ("What payment terms should a freelancer use?", "A number of days from the invoice date, such as 14 days, written as a due date. \"Soon\" is not a term."),
    ("Should I invoice days or hours?", "Whichever you were paid for. A day rate is invoiced in days and half days; an hourly rate in decimal hours that match the timesheet."),
    ("What do I do if the client does not pay on time?", "Send one short written reminder with the invoice number, due date and amount, then keep the record of days worked. The step-by-step order is in the unpaid wages guide."),
]

# ==========================================================================
# 3. AR — overtime pay calculator
# ==========================================================================
AR_CALC_JS = """<script>
(function(){
  function el(id){return document.getElementById(id);}
  function calc(){
    var rate=parseFloat(el('c-rate').value)||0, hrs=parseFloat(el('c-hours').value)||0;
    var mult=parseFloat(el('c-mult').value)||1.5, base=parseFloat(el('c-base').value)||0;
    var normal=hrs*rate, extra=hrs*rate*(mult-1);
    var out=el('c-out');
    out.innerHTML='الأجر الإضافي: <b>'+(extra).toFixed(2)+'</b><br>مجموع الساعات الإضافية مع أجرها العادي: <b>'+(normal+extra).toFixed(2)+'</b>'+(base>0?'<br>مع راتب الشهر: <b>'+(base+extra).toFixed(2)+'</b>':'');
  }
  ['c-rate','c-hours','c-mult','c-base'].forEach(function(id){if(el(id))el(id).addEventListener('input',calc);});
  calc();
})();
</script>"""

AR_OT_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>أداة · حاسبة الأجر الإضافي</p>
        <h1 class="hero-title" style="max-width:22ch">
          <span class="line-1">حاسبة الأجر</span>
          <span class="line-2 grad-text">الإضافي.</span>
        </h1>
        <p class="hero-sub">أدخل أجر الساعة وعدد الساعات الإضافية والمعامل، واقرأ كم تستحق إضافياً فوق أجرك العادي. الحاسبة تعمل داخل هذه الصفحة، ولا تُرسل أرقامك إلى أي مكان.</p>
      </div>
    </section>
    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          __CSS__
          <div class="calc">
            <label>أجر الساعة <input id="c-rate" type="number" min="0" step="0.5" value="12"></label>
            <label>عدد الساعات الإضافية <input id="c-hours" type="number" min="0" step="0.5" value="2"></label>
            <label>معامل الإضافي <input id="c-mult" type="number" min="1" step="0.1" value="1.5"></label>
            <label>راتب الشهر (اختياري) <input id="c-base" type="number" min="0" step="1" placeholder="0"></label>
          </div>
          <p class="calc-out" id="c-out" aria-live="polite">الأجر الإضافي: <b>12.00</b></p>
          <p class="tsnote">الأجر الإضافي = عدد الساعات × أجر الساعة × (المعامل − 1). مثال: ساعتان × 12.00 × 0.5 = 12.00 فوق الأجر العادي.</p>

          <h2 class="section-title" style="margin-block-start:34px">كيف تُحسب؟</h2>
          <p><strong>ساعات إضافية على أجر الساعة.</strong> إذا كان أجر ساعتك 12.00 والمعامل 1.5، فالساعة الإضافية تساوي 18.00: منها 12.00 أجرك العادي و6.00 زيادة. الحاسبة أعلاه تعرض الزيادة وحدها، ثم المجموع مع أجرك العادي.</p>
          <p><strong>المعامل يتغيّر.</strong> بعض أماكن العمل تدفع 1.25 للعمل بعد الدوام و1.5 في يوم الراحة و2 في العطلات. احسب كل نوع بمعامله، ثم اجمع. لا تستخدم معاملاً واحداً لكل الساعات.</p>
          <p><strong>الأجر العادي يأتي من السجل.</strong> لا يمكن معرفة عدد الساعات الإضافية إن لم تكن ساعات الأسبوع مكتوبة. طريقة حساب الساعات العادية والراحة غير المدفوعة في <a href="/hisab-saat-al-amal/">حساب ساعات العمل</a>، والجدول الجاهز في <a href="/namadhaj-saat-al-amal/">نموذج سجل ساعات العمل</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">المعادلة كاملة والفروق</h2>
          <p>أجر الأسبوع = الساعات العادية × أجر الساعة + الساعات الإضافية × أجر الساعة × المعامل. الفرق بين هذه الصيغة والصيغة المختصرة أعلاه أن هذه تحسب الأجر العادي للساعات الإضافية مرة واحدة. التفصيل خطوة بخطوة مع أمثلة في <a href="/saat-idafiya/">حساب الساعات الإضافية</a>.</p>
          <p>وإذا كنت تُدفع باليوم لا بالساعة فحوّل أولاً: <a href="/ajr-al-sa-a/">حساب أجر الساعة من الراتب الشهري</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">سجّلها في اليوم نفسه</h2>
          <p>الساعات الإضافية أول ما يُنسى وآخر ما يُدفع. <a href="/ar/md-work/">MD Work</a> يسجّل نوع اليوم والساعات والأجر في صف واحد عند نهاية الدوام، ويجمع الشهر لك — مجاني، بلا حساب، ويعمل دون إنترنت.</p>
        </div>
      </div>
    </section>
    __CTA__
    __JS__"""

AR_OT_FAQ = [
    ("كيف أحسب الأجر الإضافي؟", "اضرب عدد الساعات الإضافية في أجر الساعة ثم في المعامل. ساعتان بأجر 12.00 ومعامل 1.5 تساوي 36.00، منها 24.00 أجر عادي و12.00 زيادة."),
    ("ما الفرق بين حسابي ومعامل 1.5؟", "المعامل 1.5 يعني أنك تستحق مرة ونصف أجر الساعة المعتاد عن كل ساعة إضافية."),
    ("هل تختلف المعاملات؟", "نعم. بعض أماكن العمل تدفع معاملاً للعمل بعد الدوام وآخر ليوم الراحة وثالثاً للعطلات. احسب كل نوع بمعامله."),
    ("هل ترسل الحاسبة أرقامي إلى الموقع؟", "لا. الحساب يجري داخل المتصفح، ولا يُرسَل شيء."),
    ("كيف أعرف عدد الساعات الإضافية؟", "اطرح ساعات الدوام المتفق عليه من مجموع ساعات اليوم. اجمع ساعات الأسبوع أولاً في سجل مكتوب مثل نموذج سجل ساعات العمل."),
]

# ==========================================================================
# 4. IT — busta paga
# ==========================================================================
IT_BP_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Guida · Busta paga</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">Busta paga:</span>
          <span class="line-2 grad-text">come si legge.</span>
        </h1>
        <p class="hero-sub">Lordo, netto, ore e giornate: la busta paga è un foglio che parla in sigle. Qui trovi cosa guardare per primo, come si controlla la paga di una giornata e quando chiedere chiarimenti — con parole normali.</p>
      </div>
    </section>
    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          <h2 class="section-title">Le tre voci che contano davvero</h2>
          <p><strong>1. La paga lorda (totale lordo).</strong> È la somma prima delle trattenute: paga base, maggiorazioni, eventuali indennità. Se il contratto è a ore o a giornata, da qui si capisce quante ore o giornate sono state pagate.</p>
          <p><strong>2. Le trattenute.</strong> Contributi previdenziali e imposte. Sono la parte che il datore versa per te e quella che trattiene dallo stipendio. Non sono un errore: cambiano in base al contratto e al tuo profilo fiscale.</p>
          <p><strong>3. Il netto.</strong> Quello che arriva in banca. È il numero che di solito si controlla, ma da solo non dice se le ore sono giuste: per quello servono le voci della paga lorda.</p>

          <h2 class="section-title" style="margin-block-start:34px">Ore, giornate e maggiorazioni</h2>
          <p>Nella busta paga trovi le <strong>ore ordinarie</strong>, le <strong>ore di straordinario</strong> e spesso le <strong>giornate</strong> retribuite. Il controllo si fa così: numero di ore o giornate del mese × la tua tariffa = la paga base. Se il numero non torna, il resto è conseguenza.</p>
          <p>Lo straordinario ha una maggiorazione: la tariffa oraria moltiplicata per un coefficiente (per esempio 1,25 o 1,5). Come si arriva dalla paga mensile alla paga oraria è in <a href="/it/paga-oraria/">paga oraria</a>; come tenere il conto delle giornate mese per mese è in <a href="/it/registro-ore-lavorate/">registro ore lavorate</a> e nel <a href="/it/modello-ore-lavorate/">modello ore lavorate</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">Il controllo in cinque minuti</h2>
          <ol>
            <li>Segna le giornate o le ore che hai lavorato davvero, giorno per giorno.</li>
            <li>Confronta il totale con le voci di paga della busta paga.</li>
            <li>Controlla che lo straordinario sia in una riga a parte, con la sua maggiorazione.</li>
            <li>Verifica le assenze: ferie, malattia, permessi. Devono risultare come retribuite o non retribuite, non sparire.</li>
            <li>Se manca qualcosa, scrivi una domanda breve e precisa con il mese e la voce.</li>
          </ol>

          <h2 class="section-title" style="margin-block-start:34px">Quando i numeri non tornano</h2>
          <p>Non contestare a voce. Manda un messaggio scritto: “nel mese di novembre risultano 18 giornate, nel mio registro sono 21; puoi controllare?”. Allega il tuo registro se lo hai. Se il problema non si risolve, la sequenza delle mosse è in <a href="/it/ore-non-pagate/">ore non pagate</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">Il registro, prima della busta paga</h2>
          <p>La busta paga arriva a fine mese, quando ricordare è impossibile. <a href="/md-work/">MD Work</a> registra ogni giorno — intero, mezza giornata o riposo — con ore e tariffa, e fa il totale del mese. Gratis, senza account, offline, sul telefono che hai già in tasca.</p>
        </div>
      </div>
    </section>
    %s</main>"""

IT_BP_FAQ = [
    ("Come si legge una busta paga in parole semplici?", "Guarda tre voci: la paga lorda (quanto spetta prima delle trattenute), le trattenute (contributi e imposte) e il netto (quanto arriva in banca). Per capire se le ore sono giuste serve la paga lorda."),
    ("Come si controlla se le ore o le giornate sono pagate bene?", "Conta le giornate o le ore del mese nel tuo registro, moltiplica per la tua tariffa e confronta il risultato con la paga base della busta paga."),
    ("Lo straordinario come compare in busta paga?", "In una riga a parte, con la maggiorazione: tariffa oraria per il coefficiente concordato. Va tenuto in colonna separata nel registro."),
    ("Cosa faccio se mancano delle giornate in busta paga?", "Scrivi un messaggio breve con il mese, il numero di giornate del tuo registro e la voce della busta paga da controllare. Se non basta, segui i passi della guida ore non pagate."),
]

# ==========================================================================
# 5-7. FR / DE / ES short guides
# ==========================================================================
def loc_main(lang, lead_eyebrow, l1, l2, sub, body_html, cta_title, cta_href, cta_label):
    return ("""<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>%s</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">%s</span>
          <span class="line-2 grad-text">%s</span>
        </h1>
        <p class="hero-sub">%s</p>
      </div>
    </section>
    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          %s
        </div>
      </div>
    </section>
    %s</main>""" % (lead_eyebrow, l1, l2, sub, body_html, CTA_EN % (cta_title, PLAY, cta_href, cta_label)))


FR_BODY = """
<h2 class="section-title">Deux temps à retenir</h2>
<p><strong>Heures travaillées = heure de fin − heure de début − pause non payée.</strong> 08:00 à 16:30, c’est 8,5 heures ; avec 30 minutes de pause non payée, cela fait 8,0 heures.</p>
<p><strong>Heures en décimal.</strong> 8,5 heures, ce sont 8 heures et 30 minutes — pas 8 h 50. Les feuilles de calcul et les clients lisent les décimales.</p>

<h2 class="section-title" style="margin-block-start:34px">Le calcul, étape par étape</h2>
<ol>
<li>Notez l’heure de début et l’heure de fin de la journée, comme sur le planning.</li>
<li>Convertissez en minutes : de 08:00 à 16:30, il y a 510 minutes.</li>
<li>Retirez la pause non payée : 510 − 30 = 480 minutes.</li>
<li>Divisez par 60 : 480 ÷ 60 = 8,0 heures.</li>
<li>Pour une journée d’équipe qui finit après minuit, ajoutez 24 heures avant de soustraire : 20:00 à 04:00 = 8,0 heures.</li>
</ol>

<h2 class="section-title" style="margin-block-start:34px">Heures supplémentaires</h2>
<p>Au-delà de la durée convenue (souvent 8 heures par jour), les heures passent en colonne « supplémentaires ». Elles se calculent avec un taux majoré : heures × taux horaire × majoration. Gardez-les dans une colonne à part même quand la majoration ne change pas : le jour où elle change, le registre le montre déjà.</p>
<p>Pour aller plus loin : <a href="/en/timesheet-template/">le modèle de feuille d’heures</a> (en anglais), <a href="/en/hours-worked-in-excel/">les formules Excel</a> et <a href="/en/day-rate-vs-hourly-rate/">taux journalier ou taux horaire</a>.</p>

<h2 class="section-title" style="margin-block-start:34px">Le noter le jour même</h2>
<p>Une ligne écrite le vendredi soir de mémoire est une estimation. <a href="/md-work/">MD Work</a> enregistre une journée complète, une demi-journée ou un jour de repos en un geste, quand le service se termine, et additionne le mois pour vous. Gratuit, sans compte, hors ligne.</p>
"""

DE_BODY = """
<h2 class="section-title">Die Formel in einem Satz</h2>
<p><strong>Arbeitsstunden = Endzeit − Startzeit − unbezahlte Pause.</strong> 08:00 bis 16:30 sind 8,5 Stunden; mit 30 Minuten unbezahlter Pause 8,0 Stunden.</p>
<p>Das Ergebnis steht in <strong>Dezimalstunden</strong>: 8,5 sind 8 Stunden und 30 Minuten, nicht 8 Stunden 50.</p>

<h2 class="section-title" style="margin-block-start:34px">Schritt für Schritt</h2>
<ol>
<li>Start- und Endzeit so notieren, wie sie im Dienstplan stehen.</li>
<li>In Minuten umrechnen: 08:00 bis 16:30 sind 510 Minuten.</li>
<li>Unbezahlte Pause abziehen: 510 − 30 = 480 Minuten.</li>
<li>Durch 60 teilen: 480 ÷ 60 = 8,0 Stunden.</li>
<li>Nachtschicht über Mitternacht: 24 Stunden addieren, bevor du abziehst. 20:00 bis 04:00 ergibt 8,0 Stunden.</li>
</ol>

<h2 class="section-title" style="margin-block-start:34px">Überstunden getrennt führen</h2>
<p>Alles über der vereinbarten vollen Tageszeit (oft 8 Stunden) kommt in eine eigene Spalte. So siehst du sofort, wo die Grenze überschritten wurde, auch wenn der Zuschlag heute gleich bleibt. Die Rechnung: Stunden × Stundenlohn × Zuschlag.</p>
<p>Weiter lesen: <a href="/en/timesheet-template/">Stundenzettel-Vorlage</a>, <a href="/en/hours-worked-in-excel/">Formeln für Excel</a> und <a href="/en/day-rate-vs-hourly-rate/">Tagessatz oder Stundensatz</a> (auf Englisch).</p>

<h2 class="section-title" style="margin-block-start:34px">Am selben Tag notieren</h2>
<p>Eine Zeile, die du am Freitagabend aus dem Gedächtnis schreibst, ist eine Schätzung. <a href="/md-work/">MD Work</a> erfasst einen vollen Tag, einen halben Tag oder einen freien Tag mit einem Tipp, wenn die Schicht endet, und summiert den Monat. Kostenlos, ohne Konto, offline.</p>
"""

ES_BODY = """
<h2 class="section-title">La fórmula, en una línea</h2>
<p><strong>Horas trabajadas = hora de fin − hora de inicio − descanso no pagado.</strong> De 08:00 a 16:30 son 8,5 horas; con 30 minutos de descanso no pagado, 8,0 horas.</p>
<p>El resultado va en <strong>horas decimales</strong>: 8,5 son 8 horas y 30 minutos, no 8 horas y 50 minutos.</p>

<h2 class="section-title" style="margin-block-start:34px">Paso a paso</h2>
<ol>
<li>Anota la hora de inicio y de fin tal como están en el turno.</li>
<li>Pasa todo a minutos: de 08:00 a 16:30 hay 510 minutos.</li>
<li>Resta el descanso no pagado: 510 − 30 = 480 minutos.</li>
<li>Divide entre 60: 480 ÷ 60 = 8,0 horas.</li>
<li>Turno que cruza la medianoche: suma 24 horas antes de restar. De 20:00 a 04:00 son 8,0 horas.</li>
</ol>

<h2 class="section-title" style="margin-block-start:34px">Horas extra, en su propia columna</h2>
<p>Las horas por encima de la jornada acordada (normalmente 8) se anotan aparte, aunque el recargo sea hoy el mismo. El cálculo es horas × precio por hora × recargo. Así, el día que el recargo cambie, el registro ya muestra dónde se pasó el límite.</p>
<p>Más guías: <a href="/en/timesheet-template/">plantilla de hoja de horas</a>, <a href="/en/hours-worked-in-excel/">fórmulas para Excel</a> y <a href="/en/day-rate-vs-hourly-rate/">tarifa por día o por hora</a> (en inglés).</p>

<h2 class="section-title" style="margin-block-start:34px">Anótalo el mismo día</h2>
<p>Una fila escrita el viernes por la tarde de memoria es una suposición. <a href="/md-work/">MD Work</a> registra un día completo, medio día o día libre con un toque al terminar el turno, y suma el mes por ti. Gratis, sin cuenta, sin conexión.</p>
"""

FR_FAQ = [
    ("Comment calculer les heures travaillées ?", "Heure de fin moins heure de début, moins la pause non payée. De 08:00 à 16:30 : 8,5 heures ; moins 30 minutes de pause : 8,0 heures."),
    ("Pourquoi 8,5 heures et pas 8 h 50 ?", "8,5 est le format décimal : 8 heures et 30 minutes."),
    ("Comment gérer une nuit qui finit après minuit ?", "Ajoutez 24 heures quand l'heure de fin est plus tôt que l'heure de début : de 20:00 à 04:00 donne 8,0 heures."),
]
DE_FAQ = [
    ("Wie berechnet man Arbeitsstunden?", "Endzeit minus Startzeit minus unbezahlte Pause. 08:00 bis 16:30 sind 8,5 Stunden; mit 30 Minuten Pause 8,0 Stunden."),
    ("Warum 8,5 und nicht 8:50?", "8,5 sind Dezimalstunden: 8 Stunden und 30 Minuten."),
    ("Was ist bei einer Nachtschicht über Mitternacht zu beachten?", "24 Stunden addieren, wenn die Endzeit früher liegt als die Startzeit: 20:00 bis 04:00 ergibt 8,0 Stunden."),
]
ES_FAQ = [
    ("¿Cómo se calculan las horas trabajadas?", "Hora de fin menos hora de inicio, menos el descanso no pagado. De 08:00 a 16:30 son 8,5 horas; con 30 minutos de descanso, 8,0 horas."),
    ("¿Por qué 8,5 y no 8:50?", "8,5 son horas decimales: 8 horas y 30 minutos."),
    ("¿Y un turno que termina después de medianoche?", "Suma 24 horas cuando la hora de fin es anterior a la de inicio: de 20:00 a 04:00 da 8,0 horas."),
]

PAGES = [
    dict(lang="en", path="en/work-hours-calculator", name="Work hours calculator",
         title="Work hours calculator: start, end, break | MD Nexa",
         desc="Enter start, end and unpaid break to get hours worked in decimal, overtime and pay. Runs in your browser and sends nothing anywhere.",
         og_desc="Start, end and break to decimal hours, overtime and pay — in your browser.",
         main=EN_WC_MAIN.replace("__CSS__", CALC_CSS).replace("__JS__", EN_CALC_JS)
              .replace("__CTA__", CTA_EN % ("The hours, logged when the shift ends", PLAY, "/en/timesheet-template/", "Timesheet template")),
         faq=EN_WC_FAQ),
    dict(lang="en", path="en/freelance-invoice", name="Freelance invoice",
         title="Freelance invoice: what to put on it | MD Nexa",
         desc="The ten fields of a freelance invoice, where the numbers come from, how to send it and what to do when the due date passes.",
         og_desc="Ten fields, one clear total and a due date — the invoice a client cannot dispute.",
         main=EN_INV_MAIN % (CTA_EN % ("Days logged, a summary ready to invoice", PLAY, "/en/timesheet-template/", "Timesheet template")),
         faq=EN_INV_FAQ),
    dict(lang="ar", path="hasab-al-ajr-al-idafi", name="حاسبة الأجر الإضافي",
         title="حاسبة الأجر الإضافي: احسبه بدقيقة | MD Nexa",
         desc="حاسبة الأجر الإضافي: أدخل أجر الساعة وعدد الساعات والمعامل لتعرف الزيادة فوق أجرك العادي، مع شرح المعادلة والمعاملات المختلفة.",
         og_desc="أدخل أجر الساعة والساعات والمعامل واعرف الأجر الإضافي، بدون إرسال أي رقم.",
         main=AR_OT_MAIN.replace("__CSS__", CALC_CSS).replace("__JS__", AR_CALC_JS)
              .replace("__CTA__", CTA_AR % ("سجّل الساعات يومًا بيوم", PLAY, "/saat-idafiya/", "حساب الساعات الإضافية")),
         faq=AR_OT_FAQ),
    dict(lang="it", path="it/busta-paga", name="Busta paga",
         title="Busta paga: come leggerla voce per voce | MD Nexa",
         desc="Busta paga in parole semplici: lordo, trattenute e netto, come controllare ore, giornate e straordinario, e cosa fare quando i numeri non tornano.",
         og_desc="Lordo, trattenute, netto: cosa guardare per primo e come controllare le ore.",
         main=IT_BP_MAIN % (CTA_EN % ("Il registro ore, prima della busta paga", PLAY, "/it/modello-ore-lavorate/", "Modello ore lavorate")),
         faq=IT_BP_FAQ),
    dict(lang="fr", path="fr/heures-travaillees", name="Heures travaillées",
         title="Heures travaillées : calculer ses heures | MD Nexa",
         desc="Calculer les heures travaillées : heure de début, heure de fin, pause non payée, nuit après minuit, heures supplémentaires et total en décimal.",
         og_desc="Début, fin, pause : les heures en décimal, étape par étape.",
         main=loc_main("fr", "Guide · Heures travaillées", "Heures travaillées :", "le calcul simple.", "Calculer les heures d’une journée, d’une semaine, et les heures supplémentaires : trois formules, un exemple et de quoi noter le tout.", FR_BODY, "Le registre dans votre poche", "/en/timesheet-template/", "Modèle de feuille d’heures"),
         faq=FR_FAQ),
    dict(lang="de", path="de/arbeitsstunden-berechnen", name="Arbeitsstunden berechnen",
         title="Arbeitsstunden berechnen: Formel und Beispiel | MD Nexa",
         desc="Arbeitsstunden berechnen: Start- und Endzeit, unbezahlte Pause, Nachtschicht über Mitternacht, Dezimalstunden und Überstunden — mit Beispiel.",
         og_desc="Von und bis, Pause, Dezimalstunden: die Rechnung mit Beispiel.",
         main=loc_main("de", "Ratgeber · Arbeitsstunden", "Arbeitsstunden", "richtig berechnen.", "Startzeit, Endzeit, unbezahlte Pause: so werden aus Zeiten saubere Dezimalstunden — und Überstunden bleiben sichtbar.", DE_BODY, "Stunden sammeln, Monat fertig", "/en/timesheet-template/", "Stundenzettel-Vorlage"),
         faq=DE_FAQ),
    dict(lang="es", path="es/horas-trabajadas", name="Horas trabajadas",
         title="Horas trabajadas: cómo calcularlas bien | MD Nexa",
         desc="Cómo calcular las horas trabajadas: hora de inicio, hora de fin, descanso no pagado, turno de noche y horas extra, con un ejemplo paso a paso.",
         og_desc="Inicio, fin y descanso: las horas en decimal, paso a paso.",
         main=loc_main("es", "Guía · Horas trabajadas", "Horas trabajadas:", "cálculo paso a paso.", "Calcular las horas de un día, de una semana y las horas extra: tres fórmulas, un ejemplo y una forma de anotarlo todo.", ES_BODY, "El registro, en tu bolsillo", "/en/timesheet-template/", "Plantilla de hoja de horas"),
         faq=ES_FAQ),
]


def render(art):
    tpl = (ROOT / TEMPLATES[art["lang"]]).read_text(encoding="utf-8")
    url = SITE + "/" + art["path"] + "/"
    out = tpl

    def sub1(pattern, repl):
        nonlocal out
        new, n = re.subn(pattern, lambda m: repl, out, count=1, flags=re.S)
        if n != 1:
            raise SystemExit("anchor missing: " + pattern[:40] + " in " + art["path"])
        out = new

    sub1(r"<title>.*?</title>", "<title>%s</title>" % art["title"])
    sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % art["desc"])
    alts = '<link rel="canonical" href="%s">\n<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">\n' % (url, art["lang"], url, url)
    sub1(r'<link rel="canonical"[\s\S]*?(?=<meta name="robots")', alts)
    sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url)
    sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % art["title"].split(" | ")[0].replace('"', "&quot;"))
    sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % art["og_desc"].replace('"', "&quot;"))
    sub1(r'<meta property="og:locale" content="[^"]*">', '<meta property="og:locale" content="%s">' % LOCALES[art["lang"]])
    sub1(r'<script type="application/ld\+json">[\s\S]*?</script>', WA.build_jsonld(art, url))
    sub1(r"<main>[\s\S]*?</main>", art["main"])
    if art["lang"] in ("fr", "de", "es"):
        out = out.replace('<html lang="en"', '<html lang="%s"' % art["lang"], 1)
    # template header language links: keep as is (English pages are valid targets)
    return out


def write_pages():
    for art in PAGES:
        p = ROOT / art["path"] / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():
            print("keep", art["path"]); continue
        p.write_text(render(art), encoding="utf-8")
        print("wrote", art["path"], len(p.read_bytes()) // 1024, "KB")


def add_sitemap():
    p = ROOT / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    changed = False
    for art in PAGES:
        loc = SITE + "/" + art["path"] + "/"
        if "<loc>%s</loc>" % loc in s:
            continue
        entry = ('<url>\n'
                 '      <loc>%s</loc>\n'
                 '      <lastmod>%s</lastmod>\n'
                 '      <changefreq>monthly</changefreq>\n'
                 '      <priority>0.7</priority>\n'
                 '      <xhtml:link rel="alternate" hreflang="%s" href="%s"/>\n'
                 '      <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n'
                 '    </url>\n') % (loc, DATE, art["lang"], loc, loc)
        locs = [(m.start(), m.group(1)) for m in re.finditer(r"<loc>([^<]+)</loc>", s)]
        at = None
        for pos, other in locs:
            if other > loc:
                at = s.rfind("<url>", 0, pos)
                break
        if at is None:
            at = s.rfind("</urlset>")
        s = s[:at] + entry + s[at:]
        changed = True
        print("sitemap +", loc)
    if changed:
        p.write_text(s, encoding="utf-8")


def llms():
    p = ROOT / "llms.txt"
    s = p.read_text(encoding="utf-8")
    add = ("\n## New guides (December 2026)\n\n"
           "- [Work hours calculator](https://mdnexa.online/en/work-hours-calculator/): start, end and unpaid break to decimal hours, overtime and pay, in the browser.\n"
           "- [Freelance invoice](https://mdnexa.online/en/freelance-invoice/): the ten fields a client cannot dispute and how to send it.\n"
           "- [حاسبة الأجر الإضافي](https://mdnexa.online/hasab-al-ajr-al-idafi/): overtime pay calculator in Arabic.\n"
           "- [Busta paga](https://mdnexa.online/it/busta-paga/): how to read an Italian payslip, in plain words.\n"
           "- [Timesheet template](https://mdnexa.online/en/timesheet-template/) · [Hours worked in Excel](https://mdnexa.online/en/hours-worked-in-excel/) · [نموذج سجل ساعات العمل](https://mdnexa.online/namadhaj-saat-al-amal/) · [ساعات العمل في Excel](https://mdnexa.online/hasab-saat-al-amal-excel/) · [Modello ore lavorate](https://mdnexa.online/it/modello-ore-lavorate/)\n"
           "- French: [Heures travaillées](https://mdnexa.online/fr/heures-travaillees/) · German: [Arbeitsstunden berechnen](https://mdnexa.online/de/arbeitsstunden-berechnen/) · Spanish: [Horas trabajadas](https://mdnexa.online/es/horas-trabajadas/)\n")
    if "work-hours-calculator" not in s:
        anchor = "\n## Reference\n"
        s = s.replace(anchor, add + anchor, 1)
        p.write_text(s, encoding="utf-8"); print("llms.txt updated")
    p = ROOT / "llms-full.txt"
    s = p.read_text(encoding="utf-8")
    urls = ["/en/work-hours-calculator/", "/en/freelance-invoice/", "/hasab-al-ajr-al-idafi/", "/it/busta-paga/",
            "/fr/heures-travaillees/", "/de/arbeitsstunden-berechnen/", "/es/horas-trabajadas/",
            "/en/timesheet-template/", "/en/hours-worked-in-excel/", "/namadhaj-saat-al-amal/",
            "/hasab-saat-al-amal-excel/", "/it/modello-ore-lavorate/"]
    lines = [ln for ln in urls if ("https://mdnexa.online" + ln) not in s]
    if lines:
        add = "\n## Work hours guides added December 2026\n\n" + "".join("- https://mdnexa.online%s\n" % ln for ln in lines)
        s = s.replace("\n## All URLs\n", add + "\n## All URLs\n", 1) if "\n## All URLs\n" in s else s + add
        for ln in lines:
            if ("- https://mdnexa.online%s\n" % ln) not in s.split("## All URLs")[-1]:
                s = s.replace("\n## All URLs\n", "\n## All URLs\n- https://mdnexa.online%s\n" % ln, 1) if "\n## All URLs" in s else s
        p.write_text(s, encoding="utf-8"); print("llms-full.txt updated", len(lines))


def crosslinks():
    links = [
        ("en/work-hours-tracker/index.html", "          <p><strong>Quick tools:</strong> <a href=\"/en/work-hours-calculator/\">work hours calculator</a> — start, end and break to decimal hours, and <a href=\"/en/freelance-invoice/\">freelance invoice</a> — the ten fields to put on it.</p>\n\n"),
        ("en/overtime-pay-calculator/index.html", "          <p><strong>Related:</strong> <a href=\"/en/work-hours-calculator/\">the work hours calculator</a> and <a href=\"/en/freelance-invoice/\">the freelance invoice fields</a>.</p>\n\n"),
        ("en/hourly-wage-calculator/index.html", "          <p><strong>Quick tools:</strong> <a href=\"/en/work-hours-calculator/\">work hours calculator</a> and <a href=\"/en/freelance-invoice/\">freelance invoice</a>.</p>\n\n"),
        ("work-hours/index.html", "          <p><strong>أدوات سريعة:</strong> <a href=\"/hasab-al-ajr-al-idafi/\">حاسبة الأجر الإضافي</a> و<a href=\"/saat-idafiya/\">دليل الساعات الإضافية</a>.</p>\n\n"),
        ("saat-idafiya/index.html", "          <p><strong>أدوات سريعة:</strong> <a href=\"/hasab-al-ajr-al-idafi/\">حاسبة الأجر الإضافي</a> — أدخل أجر الساعة وعدد الساعات والمعامل.</p>\n\n"),
        ("hisab-saat-al-amal/index.html", "          <p><strong>أدوات سريعة:</strong> <a href=\"/hasab-al-ajr-al-idafi/\">حاسبة الأجر الإضافي</a>.</p>\n\n"),
        ("it/paga-oraria/index.html", "          <p><strong>Da leggere:</strong> <a href=\"/it/busta-paga/\">busta paga: come si legge</a>.</p>\n\n"),
        ("it/ore-non-pagate/index.html", "          <p><strong>Da leggere:</strong> <a href=\"/it/busta-paga/\">busta paga: come si legge</a>.</p>\n\n"),
        ("it/registro-ore-lavorate/index.html", "          <p><strong>Da leggere:</strong> <a href=\"/it/busta-paga/\">busta paga: come si legge</a>.</p>\n\n"),
    ]
    anchor = '        </div>\n      </div>\n    </section>\n\n    <section class="products">'
    for path, snip in links:
        p = ROOT / path
        s = p.read_text(encoding="utf-8")
        if anchor not in s:
            print("crosslink anchor missing", path); continue
        key = re.search(r'href="([^"]+)"', snip).group(1)
        if key in s:
            continue
        s = s.replace(anchor, snip + anchor, 1)
        p.write_text(s, encoding="utf-8"); print("crosslinked", path)


def frdees_index():
    for lang, path, label, title in [
        ("fr", "fr/heures-travaillees", "Heures travaillées : calculer ses heures", "Guide · Heures travaillées"),
        ("de", "de/arbeitsstunden-berechnen", "Arbeitsstunden berechnen", "Ratgeber · Arbeitsstunden"),
        ("es", "es/horas-trabajadas", "Horas trabajadas: cómo calcularlas", "Guía · Horas trabajadas"),
    ]:
        p = ROOT / lang / "index.html"
        s = p.read_text(encoding="utf-8")
        if ("/" + path + "/") in s:
            continue
        blk = '<p><a href="/%s/">%s</a></p>\n' % (path, title)
        if "</main>" in s:
            s = s.replace("</main>", blk + "</main>", 1)
            p.write_text(s, encoding="utf-8"); print("lang index link", lang)


def main():
    write_pages()
    add_sitemap()
    llms()
    crosslinks()
    frdees_index()
    # home links: add the two new EN tools to the home block and the AR calculator
    p = ROOT / "index.html"; s = p.read_text(encoding="utf-8")
    if "/en/work-hours-calculator/" not in s:
        s = s.replace('<a class="link" href="/en/unpaid-wages/">unpaid wages</a>.',
                      '<a class="link" href="/en/unpaid-wages/">unpaid wages</a>, the <a class="link" href="/en/work-hours-calculator/">work hours calculator</a> and <a class="link" href="/en/freelance-invoice/">freelance invoice</a>.', 1)
        p.write_text(s, encoding="utf-8"); print("home EN links")
    p = ROOT / "ar/index.html"; s = p.read_text(encoding="utf-8")
    if "/hasab-al-ajr-al-idafi/" not in s:
        s = s.replace('<a class="link" href="/work-hours/">سجل ساعات العمل</a>.',
                      '<a class="link" href="/work-hours/">سجل ساعات العمل</a> و<a class="link" href="/hasab-al-ajr-al-idafi/">حاسبة الأجر الإضافي</a>.', 1)
        p.write_text(s, encoding="utf-8"); print("home AR links")


if __name__ == "__main__":
    sys.exit(main())
