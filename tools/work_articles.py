#!/usr/bin/env python3
"""Add two new guides to the MD Work pay cluster (EN, AR, IT).

Pages: a timesheet/weekly register template, and a spreadsheet formulas guide.
Each page reuses the head, header and footer of a sibling page in the same
language, so fonts, navigation and analytics stay identical.

Run: python3 tools/work_articles.py   (idempotent: existing pages are kept)
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATE = "2026-12-22"
SITE = "https://mdnexa.online"
PLAY = "https://play.google.com/store/apps/details?id=app.mdwork.notebook"

TEMPLATES = {
    "en": "en/work-hours-tracker/index.html",
    "ar": "work-hours/index.html",
    "it": "it/paga-oraria/index.html",
}
LOCALES = {"en": "en_US", "ar": "ar_AR", "it": "it_IT"}

TABLE_CSS = """<style>
.tblwrap{overflow-x:auto;margin:18px 0 6px}
table.ts{border-collapse:collapse;width:100%;min-width:660px;font-size:.92rem}
table.ts th,table.ts td{border:1px solid rgba(255,255,255,.16);padding:8px 10px;text-align:start;vertical-align:top}
table.ts th{background:rgba(56,232,255,.10);font-weight:700}
table.ts tr:nth-child(even) td{background:rgba(255,255,255,.03)}
table.ts td.num,table.ts th.num{text-align:center;white-space:nowrap}
table.ts tr.total td{font-weight:700;background:rgba(56,232,255,.08)}
.tsnote{font-size:.86rem;opacity:.75;margin:0 0 10px}
.tscode{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:8px;padding:10px 12px;margin:10px 0;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;direction:ltr;text-align:left;overflow-x:auto;font-size:.92rem;white-space:pre}
</style>"""


def code(txt):
    return '<pre class="tscode">%s</pre>' % txt


# --------------------------------------------------------------------------
#  English
# --------------------------------------------------------------------------
EN_TABLE = """<div class="tblwrap"><table class="ts">
<thead><tr><th>Day</th><th>Date</th><th class="num">Start</th><th class="num">Unpaid break (min)</th><th class="num">End</th><th class="num">Hours worked</th><th class="num">Overtime</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>Mon</td><td>14 Dec</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8.0</td><td class="num">—</td><td></td></tr>
<tr><td>Tue</td><td>15 Dec</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8.0</td><td class="num">—</td><td></td></tr>
<tr><td>Wed</td><td>16 Dec</td><td class="num">08:00</td><td class="num">—</td><td class="num">12:00</td><td class="num">4.0</td><td class="num">—</td><td>Half day</td></tr>
<tr><td>Thu</td><td>17 Dec</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8.0</td><td class="num">—</td><td></td></tr>
<tr><td>Fri</td><td>18 Dec</td><td class="num">08:00</td><td class="num">30</td><td class="num">17:30</td><td class="num">9.0</td><td class="num">1.0</td><td>Late delivery</td></tr>
<tr><td>Sat</td><td>19 Dec</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td>Day off</td></tr>
<tr><td>Sun</td><td>20 Dec</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td>Day off</td></tr>
<tr class="total"><td colspan="5">Week total</td><td class="num">37.0</td><td class="num">1.0</td><td></td></tr>
</tbody></table></div>"""

EN_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Guide · Timesheet template</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">A timesheet template</span>
          <span class="line-2 grad-text">that fits one week.</span>
        </h1>
        <p class="hero-sub">Seven rows, eight columns and one total. That is all a timesheet needs to turn “I think I worked four days” into a number a client cannot argue with. Copy the table below into a spreadsheet, or print it and keep it in your bag.</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          __CSS__
          <h2 class="section-title">The weekly timesheet template</h2>
          <p>Copy this table into Excel, Google Sheets or a blank sheet of paper. One row per day, one table per week. The two right-hand columns are the ones people forget — and the ones that decide the pay.</p>
          __TABLE__
          <p class="tsnote">Hours worked = end − start − unpaid break. Overtime = hours worked beyond the agreed full day (here, 8 hours).</p>

          <h2 class="section-title" style="margin-block-start:34px">The eight columns, and why each exists</h2>
          <p><strong>Day and date.</strong> Write both. “Mon” alone gets copied from one week to the next; “Mon 14 Dec” cannot.</p>
          <p><strong>Start and end.</strong> The clock times as written on the shift rota, not rounded to the nearest half hour in your favour.</p>
          <p><strong>Unpaid break (minutes).</strong> Minutes, not words. “Lunch” means nothing in a formula; 30 is a number.</p>
          <p><strong>Hours worked.</strong> End minus start, minus the unpaid break. The calculation is shown below.</p>
          <p><strong>Overtime.</strong> Hours beyond the agreed full day, kept in their own column even when the rate is the same today. When it changes, the record already shows where the threshold was crossed — the arithmetic for multipliers is in <a href="/en/hourly-wage-calculator/">the hourly wage calculator guide</a>.</p>
          <p><strong>Notes.</strong> Half day, late delivery, travel, machine breakdown. One or two words, written the same day.</p>

          <h2 class="section-title" style="margin-block-start:34px">An example week, worked out</h2>
          <p>Four full days, one half day, one hour of overtime. At 12.00 an hour:</p>
          <p><strong>Regular hours:</strong> 37.0 total − 1.0 overtime = 36.0 hours × 12.00 = <strong>432.00</strong><br>
          <strong>Overtime:</strong> 1.0 hour × 12.00 × 1.5 = <strong>18.00</strong><br>
          <strong>Week total:</strong> 432.00 + 18.00 = <strong>450.00</strong></p>
          <p>If you are paid by the day instead, the same week is 4 full days plus one half day: 4 × 96.00 + 48.00 = <strong>432.00</strong>, with overtime agreed separately.</p>

          <h2 class="section-title" style="margin-block-start:34px">Turning the table into formulas</h2>
          <p>Suppose the columns sit in A to H and the first day is row 2. Then:</p>
          __C_CODE1__
          <p>The <code>MOD</code> wrapper is what keeps times right when a shift ends after midnight. The full set, with overnight shifts and a pay column, is in <a href="/en/hours-worked-in-excel/">how to calculate hours worked in Excel and Google Sheets</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">If you print it</h2>
          <p>One page per week, pen at the end of the shift. Fill it in before you leave the site or close the laptop, while the times are still fresh — a row written on Friday evening from memory is a guess. If you miss a day, rebuild it the same week from messages or ticket times and mark the note as “from memory”.</p>
          <p>At the end of the month, add the weekly totals on a separate line and compare them with the amount that arrived in your bank. When the two differ by days, that comparison is your case: <a href="/en/work-time-record/">what a work time record must contain</a> shows how to present it.</p>

          <h2 class="section-title" style="margin-block-start:34px">Paper, spreadsheet or phone</h2>
          <p>Paper needs no battery. A spreadsheet is fine if you work at a computer. But the template only works when the row is written the same day — and that is where a phone wins: <a href="/md-work/">MD Work</a> logs full days, half days and days off, hours and rates, and adds up the month for you. Free, no account, offline. More on the fields in <a href="/en/work-hours-tracker/">the work hours tracker guide</a>.</p>
        </div>
      </div>
    </section>

    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">The template, already in your pocket</h2>
          <p class="section-sub">MD Work logs full days, half days and days off, hours and rates, expenses by category, and turns the month into a summary you can send — free, no account, works offline.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="__PLAY__" target="_blank" rel="noopener">Get MD Work on Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/en/hours-worked-in-excel/">Hours worked in Excel</a>
        </div>
      </div>
    </section>
  </main>"""

EN_TABLE_FAQ = [
    ("What should a timesheet template include?",
     "One row per day with the date, start and end time, unpaid break in minutes, hours worked, overtime and a short note. A weekly total row turns the table into a number you can invoice."),
    ("Should the unpaid break be in the timesheet?",
     "Yes, in minutes. The break is time you did not work, so it is subtracted from the hours, but leaving it out of the record is how paid and unpaid breaks get confused at the end of the month."),
    ("How do I calculate hours worked from start and end time?",
     "End minus start, minus the unpaid break. 08:00 to 16:30 is 8.5 hours; minus a 30-minute unpaid break it is 8.0 hours."),
    ("Is a printed timesheet as good as an app?",
     "It counts the same, if the rows are written on the day. A phone app wins on timing, because the phone is with you when the shift ends."),
    ("Does MD Work follow this template?",
     "Yes. Each day is a row with the type of day, hours, rate and expenses, and the app adds them into daily and monthly totals. No account, no connection."),
]

EN_EXCEL_FAQ = [
    ("Why does =B2-A2 give me a small decimal instead of hours?",
     "Excel stores a time as a fraction of a day, so 8.5 hours is 0.354. Multiply the difference by 24 to get hours, and format the cell as Number, not Time."),
    ("How do I subtract an unpaid break in Excel?",
     "Divide the minutes by 60 and subtract them: =MOD(D2-C2,1)*24-E2/60. Keep the break in minutes so 30 and 45 both work."),
    ("How do I calculate a shift that ends after midnight?",
     "Wrap the difference in MOD: =MOD(D2-C2,1)*24. A plain subtraction goes negative when the end time is earlier than the start time."),
    ("How do I total a week and calculate overtime?",
     "Weekly hours: =SUM(F2:F8). Overtime per day: =MAX(0,F2-8), then =SUM(G2:G8) for the week."),
    ("Do the same formulas work in Google Sheets?",
     "Yes. MOD, SUM and MAX behave the same in Google Sheets. Only the formatting menu is in a different place."),
]

EN_EXCEL_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Guide · Hours worked in Excel</p>
        <h1 class="hero-title" style="max-width:26ch">
          <span class="line-1">Hours worked in Excel</span>
          <span class="line-2 grad-text">without broken formulas.</span>
        </h1>
        <p class="hero-sub">Start time minus end time looks simple, and then the cell shows 0.354 or a negative number. Here are the formulas that work for a normal day, an unpaid break, a night shift and a week with overtime — in Excel and Google Sheets.</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          __CSS__
          <h2 class="section-title">The layout the formulas expect</h2>
          <p>Put the day in column A, the start time in C, the end time in D and the unpaid break in minutes in E. The first working day is row 2. Hours worked go in F, overtime in G.</p>
          __C_CODE0__
          <p>Column C and D must be real times (08:00), entered with a colon. Text like “8.00” or “8am” is a word to Excel, and words cannot be subtracted.</p>

          <h2 class="section-title" style="margin-block-start:34px">Why the plain subtraction fails</h2>
          <p>A time in Excel is a fraction of a day: 08:00 is 0.333, 16:30 is 0.6875. So <code>D2-C2</code> gives 0.354166…, which is 8.5 hours as a fraction of 24. Two fixes, always together:</p>
          __C_CODE1__
          <p>Multiplying by 24 gives hours in decimal (8.5). Formatting the cell as <strong>Number with one or two decimals</strong> shows 8.5; if the cell is still formatted as Time, it shows 8:30 instead, which is the same number in a different costume.</p>

          <h2 class="section-title" style="margin-block-start:34px">Adding the unpaid break</h2>
          <p>Keep breaks in minutes. Divide by 60 to turn minutes into hours, and subtract:</p>
          __C_CODE2__
          <p>08:00 to 16:30 with a 30-minute unpaid break gives 8.5 − 0.5 = 8.0 hours. A 45-minute break gives 7.75.</p>

          <h2 class="section-title" style="margin-block-start:34px">Night shifts that cross midnight</h2>
          <p>20:00 to 04:00 gives a negative difference, because 04:00 is “earlier” than 20:00 in the same day. <code>MOD</code> wraps the result back into a positive day:</p>
          __C_CODE3__
          <p>20:00 to 04:00 is 8.0 hours. The same formula also handles the normal day, so you can use it in every row and never think about it again.</p>

          <h2 class="section-title" style="margin-block-start:34px">Weekly total and overtime</h2>
          <p>Hours in F2:F8, overtime in G2:G8, with 8 hours as the agreed full day:</p>
          __C_CODE4__

          <h2 class="section-title" style="margin-block-start:34px">From hours to pay</h2>
          <p>With the rate in a cell — say 12.00 an hour — and the overtime multiplier in another (1.5):</p>
          __C_CODE5__
          <p>For the example week (37.0 hours, 1.0 of them overtime) this gives 36 × 12 + 1 × 12 × 1.5 = 450.00. If you are paid by the day instead, count the days rather than the hours: <code>=COUNTIF(A2:A8,"full")*96+COUNTIF(A2:A8,"half")*48</code> for 4 full days and 1 half day gives 432.00. The day-rate arithmetic is in <a href="/en/day-rate-vs-hourly-rate/">day rate or hourly rate</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">Five mistakes that quietly change the total</h2>
          <p><strong>1. Times typed as text.</strong> If 08:00 sits on the left edge of the cell, it is usually text. Retype it with a colon in a time-formatted cell.</p>
          <p><strong>2. Formatting the result as Time.</strong> 8.5 shown as 8:30 is not wrong, it is a trap when you read it back. Format hours as Number.</p>
          <p><strong>3. Mixing 12-hour and 24-hour entry.</strong> 4:30 can be morning or afternoon to Excel. Type 16:30, or add AM/PM.</p>
          <p><strong>4. A SUM that misses the last row.</strong> When you insert a new day, check that the total range grew. <code>SUM(F2:F8)</code> does not include F9.</p>
          <p><strong>5. Rounding every day.</strong> 7.75 hours rounded to 8 every day adds a fake half hour a week. Round the total once, at the end.</p>

          <h2 class="section-title" style="margin-block-start:34px">Do the same formulas work in Google Sheets?</h2>
          <p>Yes. <code>MOD</code>, <code>SUM</code>, <code>MAX</code>, <code>COUNTIF</code> and the × 24 rule behave the same. If you type a formula in Sheets and the cell shows the formula as text, the cell is formatted as Plain text: change it to Automatic.</p>
          <p>But a spreadsheet only helps if you open it. If the row is written when the shift ends, on the phone in your pocket, the numbers exist before you sit at a computer: <a href="/md-work/">MD Work</a> does the same sum per day and per month, free, no account, offline. The printable version of this sheet is in <a href="/en/timesheet-template/">the timesheet template</a>.</p>
        </div>
      </div>
    </section>

    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">The sum, done for you every day</h2>
          <p class="section-sub">Full days and half days, hours and rates, expenses by category, and a monthly summary ready to share — free, no account, offline.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="__PLAY__" target="_blank" rel="noopener">Get MD Work on Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/en/timesheet-template/">Timesheet template</a>
        </div>
      </div>
    </section>
  </main>"""

# --------------------------------------------------------------------------
#  Arabic
# --------------------------------------------------------------------------
AR_TABLE = """<div class="tblwrap"><table class="ts">
<thead><tr><th>اليوم</th><th>التاريخ</th><th class="num">الدخول</th><th class="num">الراحة (دقيقة، غير مدفوعة)</th><th class="num">الخروج</th><th class="num">ساعات العمل</th><th class="num">إضافي</th><th>ملاحظات</th></tr></thead>
<tbody>
<tr><td>الاثنين</td><td>14 ديسمبر</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8.0</td><td class="num">—</td><td></td></tr>
<tr><td>الثلاثاء</td><td>15 ديسمبر</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8.0</td><td class="num">—</td><td></td></tr>
<tr><td>الأربعاء</td><td>16 ديسمبر</td><td class="num">08:00</td><td class="num">—</td><td class="num">12:00</td><td class="num">4.0</td><td class="num">—</td><td>نصف يوم</td></tr>
<tr><td>الخميس</td><td>17 ديسمبر</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8.0</td><td class="num">—</td><td></td></tr>
<tr><td>الجمعة</td><td>18 ديسمبر</td><td class="num">08:00</td><td class="num">30</td><td class="num">17:30</td><td class="num">9.0</td><td class="num">1.0</td><td>تسليم متأخر</td></tr>
<tr><td>السبت</td><td>19 ديسمبر</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td>راحة</td></tr>
<tr><td>الأحد</td><td>20 ديسمبر</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td>راحة</td></tr>
<tr class="total"><td colspan="5">مجموع الأسبوع</td><td class="num">37.0</td><td class="num">1.0</td><td></td></tr>
</tbody></table></div>"""

AR_TEMPLATE_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>دليل عملي · نموذج سجل</p>
        <h1 class="hero-title" style="max-width:22ch">
          <span class="line-1">نموذج سجل ساعات العمل</span>
          <span class="line-2 grad-text">يكفي لأسبوع واحد.</span>
        </h1>
        <p class="hero-sub">سبعة صفوف وثمانية أعمدة ومجموع واحد. هذا كل ما يحتاجه سجل ساعات العمل ليحوّل «أظنني عملت أربعة أيام» إلى رقم لا يُجادل فيه. انسخ الجدول إلى Excel أو اطبعه وضعه في حقيبتك.</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          __CSS__
          <h2 class="section-title">نموذج السجل الأسبوعي</h2>
          <p>انسخ هذا الجدول إلى Excel أو Google Sheets أو ورقة بيضاء. صف لكل يوم، وجدول لكل أسبوع. العمودان الأخيران هما اللذان يُنسيان — وهما بالذات ما يحدد الأجر.</p>
          __TABLE__
          <p class="tsnote">ساعات العمل = الخروج − الدخول − الراحة غير المدفوعة. الإضافي = ما زاد على الدوام المتفق عليه (هنا 8 ساعات).</p>

          <h2 class="section-title" style="margin-block-start:34px">الأعمدة الثمانية، ولماذا كل واحد منها</h2>
          <p><strong>اليوم والتاريخ.</strong> اكتب الاثنين. «الاثنين» وحده يُنسخ من أسبوع لآخر؛ «الاثنين 14 ديسمبر» لا يُنسخ بالخطأ.</p>
          <p><strong>الدخول والخروج.</strong> الوقت كما هو في جدول الدوام، لا مقرّبًا إلى نصف الساعة لصالحك.</p>
          <p><strong>الراحة غير المدفوعة (بالدقائق).</strong> دقائق لا كلمات. «الغداء» لا تعني شيئًا في معادلة؛ 30 رقم.</p>
          <p><strong>ساعات العمل.</strong> الخروج ناقص الدخول، ناقص الراحة. الحساب موضح أدناه.</p>
          <p><strong>الإضافي.</strong> الساعات الزائدة على الدوام المتفق عليه، في عمود مستقل حتى لو كان المعامل واحدًا اليوم. عندما يتغيّر تجد السجل يوضح أين تجاوزت الحد؛ والحساب في <a href="/saat-idafiya/">دليل الساعات الإضافية</a>.</p>
          <p><strong>ملاحظات.</strong> نصف يوم، تسليم متأخر، سفر، عطل في الآلة. كلمة أو كلمتان، تُكتب في اليوم نفسه.</p>

          <h2 class="section-title" style="margin-block-start:34px">أسبوع كمثال، محسوبًا</h2>
          <p>أربعة أيام كاملة ونصف يوم وساعة إضافية. بأجر 12.00 للساعة:</p>
          <p><strong>الساعات العادية:</strong> 37.0 − 1.0 إضافي = 36.0 ساعة × 12.00 = <strong>432.00</strong><br>
          <strong>الإضافي:</strong> 1.0 ساعة × 12.00 × 1.5 = <strong>18.00</strong><br>
          <strong>مجموع الأسبوع:</strong> 432.00 + 18.00 = <strong>450.00</strong></p>
          <p>وإذا كنت تُدفع باليوم، فالأسبوع نفسه 4 أيام كاملة ونصف يوم: 4 × 96.00 + 48.00 = <strong>432.00</strong>، والإضافي يُتفق عليه منفصلًا. التفصيل في <a href="/ajr-al-sa-a/">حساب أجر الساعة من الراتب الشهري</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">تحويل الجدول إلى معادلات</h2>
          <p>إذا كانت الأعمدة من A إلى H وأول يوم في الصف 2:</p>
          __C_CODE1__
          <p>الدالة <code>MOD</code> هي ما يحفظ النتيجة صحيحة عندما ينتهي الدوام بعد منتصف الليل. مجموعة المعادلات الكاملة، مع الورديات الليلية وعمود الأجر، في <a href="/hasab-saat-al-amal-excel/">كيف تحسب ساعات العمل في Excel؟</a></p>

          <h2 class="section-title" style="margin-block-start:34px">إذا طبعته</h2>
          <p>ورقة لكل أسبوع، والقلم عند نهاية الدوام. املأ الصف قبل أن تغادر الموقع أو تغلق الحاسوب، فالوقت ما زال طازجًا — وصف تُكتبه مساء الجمعة من الذاكرة هو تخمين. وإذا غاب يوم، أعد بناءه في الأسبوع نفسه من الرسائل وأوقات التذاكر واكتب في الملاحظة «من الذاكرة».</p>
          <p>في آخر الشهر اجمع مجاميع الأسابيع في سطر منفصل وقارنها بالمبلغ الذي وصل إلى حسابك. وعندما يختلفان بأيام، تصبح هذه المقارنة هي حجتك: <a href="/work-hours/">دليل سجل ساعات العمل</a> يشرح ما يجب أن يحتويه السجل.</p>

          <h2 class="section-title" style="margin-block-start:34px">ورق، أم جدول، أم هاتف؟</h2>
          <p>الورق لا تنفد بطاريته. وجدول Excel مناسب إن كنت تعمل على الحاسوب طوال اليوم. لكن النموذج لا ينفع إلا إذا كُتب صفه في اليوم نفسه — وهنا يفوز الهاتف: <a href="/ar/md-work/">MD Work</a> يسجّل الأيام الكاملة والأنصاف والساعات والأجور، ويجمع الشهر لك. مجاني، بلا حساب، ويعمل دون إنترنت. وتفصيل الحقول في <a href="/work-hours/">سجل ساعات العمل</a>.</p>
        </div>
      </div>
    </section>

    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">النموذج نفسه، في جيبك</h2>
          <p class="section-sub">أيام كاملة وأنصاف، ساعات وأجور، مصاريف بالفئات، وتقرير شهري جاهز للمشاركة — مجاني، بلا حساب، ويعمل دون إنترنت.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="__PLAY__" target="_blank" rel="noopener">حمّل MD Work من Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/hasab-saat-al-amal-excel/">ساعات العمل في Excel</a>
        </div>
      </div>
    </section>
  </main>"""

AR_TABLE_FAQ = [
    ("ماذا يجب أن يحتوي نموذج سجل ساعات العمل؟",
     "صف لكل يوم فيه التاريخ ووقت الدخول والخروج والراحة غير المدفوعة بالدقائق وساعات العمل والإضافي وملاحظة قصيرة، ثم صف لمجموع الأسبوع يحوّل الجدول إلى رقم قابل للفوترة."),
    ("هل تُكتب الراحة غير المدفوعة في السجل؟",
     "نعم، بالدقائق. الراحة وقت لم تعمل فيه فتُخصم من الساعات، لكن تركها خارج السجل هو ما يجعل الراحة المدفوعة وغير المدفوعة تختلطان آخر الشهر."),
    ("كيف أحسب ساعات العمل من وقت الدخول والخروج؟",
     "الخروج ناقص الدخول، ناقص الراحة غير المدفوعة. من 08:00 إلى 16:30 ثماني ساعات ونصف؛ ومع راحة 30 دقيقة تصبح 8.0 ساعات."),
    ("هل النموذج المطبوع يعادل التطبيق؟",
     "القيمة نفسها إذا كُتبت الصفوف في اليوم نفسه. الهاتف يفوز في التوقيت، لأنه معك عند نهاية الدوام."),
    ("هل يعمل MD Work بهذا النموذج؟",
     "نعم. كل يوم سطر فيه نوع اليوم والساعات والأجر والمصاريف، والتطبيق يجمعها يوميًا وشهريًا. بلا حساب وبلا إنترنت."),
]

AR_EXCEL_FAQ = [
    ("لماذا يعطي =B2-A2 رقمًا عشريًا صغيرًا بدل الساعات؟",
     "إكسل يخزّن الوقت كجزء من اليوم، فثماني ساعات ونصف تساوي 0.354. اضرب الفرق في 24 لتحصل على الساعات، واضبط تنسيق الخلية على رقم لا على وقت."),
    ("كيف أخصم الراحة غير المدفوعة في إكسل؟",
     "اقسم الدقائق على 60 واطرحها: =MOD(D2-C2,1)*24-E2/60. اترك الراحة بالدقائق حتى تعمل معك 30 و45."),
    ("كيف أحسب وردية تنتهي بعد منتصف الليل؟",
     "غلّف الفرق بالدالة MOD: =MOD(D2-C2,1)*24. الطرح العادي يصبح سالبًا عندما يكون وقت الخروج أبكر من وقت الدخول."),
    ("كيف أجمع الأسبوع وأحسب الإضافي؟",
     "مجموع الأسبوع: =SUM(F2:F8). الإضافي لكل يوم: =MAX(0,F2-8)، ثم =SUM(G2:G8) لمجموع الأسبوع."),
    ("هل تعمل المعادلات نفسها في Google Sheets؟",
     "نعم. الدوال MOD وSUM وMAX تتصرّف بالطريقة نفسها. إذا ظهرت المعادلة كنص فالخلية منسّقة كنص عادي، فغيّرها إلى تلقائي."),
]

AR_EXCEL_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>دليل عملي · ساعات العمل في Excel</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">ساعات العمل في Excel</span>
          <span class="line-2 grad-text">بلا معادلات معطوبة.</span>
        </h1>
        <p class="hero-sub">وقت الدخول ناقص وقت الخروج يبدو بسيطًا، ثم تظهر الخلية 0.354 أو رقمًا سالبًا. هذه هي المعادلات التي تعمل مع اليوم العادي، والراحة غير المدفوعة، والوردية الليلية، والأسبوع الذي فيه إضافي — في Excel وGoogle Sheets.</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          __CSS__
          <h2 class="section-title">ترتيب الأعمدة الذي تتوقعه المعادلات</h2>
          <p>اليوم في العمود A، والدخول في C، والخروج في D، والراحة غير المدفوعة بالدقائق في E. أول يوم عمل في الصف 2. ساعات العمل في F، والإضافي في G.</p>
          __C_CODE0__
          <p>العمودان C وD يجب أن يكونا وقتين حقيقيين (08:00) مع النقطتين. النص مثل «8.00» أو «8 صباحًا» كلمة بالنسبة لإكسل، والكلمات لا تُطرح.</p>

          <h2 class="section-title" style="margin-block-start:34px">لماذا يفشل الطرح العادي</h2>
          <p>الوقت في إكسل جزء من اليوم: 08:00 تساوي 0.333 و16:30 تساوي 0.6875. لذلك يعطي <code dir="ltr">D2-C2</code> الناتج 0.354166… وهو 8.5 ساعات كجزء من 24. الحل بخطوتين، دائمًا معًا:</p>
          __C_CODE1__
          <p>الضرب في 24 يعطي الساعات بالنظام العشري (8.5). واضبط تنسيق الخلية على <strong>رقم بخانة أو خانتين عشريتين</strong> لتظهر 8.5؛ وإذا بقي التنسيق وقتًا ظهرت 8:30، وهي القيمة نفسها بلباس آخر.</p>

          <h2 class="section-title" style="margin-block-start:34px">إضافة الراحة غير المدفوعة</h2>
          <p>اترك الراحة بالدقائق. اقسم على 60 لتحويل الدقائق إلى ساعات ثم اطرح:</p>
          __C_CODE2__
          <p>من 08:00 إلى 16:30 مع راحة 30 دقيقة: 8.5 − 0.5 = 8.0 ساعات. ومع راحة 45 دقيقة: 7.75.</p>

          <h2 class="section-title" style="margin-block-start:34px">الورديات التي تعبر منتصف الليل</h2>
          <p>من 20:00 إلى 04:00 يعطي فرقًا سالبًا، لأن 04:00 «أبكر» من 20:00 في اليوم نفسه. الدالة <code>MOD</code> تعيد الناتج إلى اليوم الكامل:</p>
          __C_CODE3__
          <p>من 20:00 إلى 04:00 = 8.0 ساعات. المعادلة نفسها تعمل مع اليوم العادي أيضًا، فاستخدمها في كل الصفوف.</p>

          <h2 class="section-title" style="margin-block-start:34px">مجموع الأسبوع والإضافي</h2>
          <p>الساعات في F2:F8 والإضافي في G2:G8، والدوام الكامل 8 ساعات:</p>
          __C_CODE4__

          <h2 class="section-title" style="margin-block-start:34px">من الساعات إلى الأجر</h2>
          <p>أجر الساعة في خلية — مثلًا 12.00 — ومعامل الإضافي في خلية أخرى (1.5):</p>
          __C_CODE5__
          <p>لأسبوع المثال (37.0 ساعة منها 1.0 إضافي) الناتج: 36 × 12 + 1 × 12 × 1.5 = 450.00. وإذا كنت تُدفع باليوم فاعدّ الأيام لا الساعات: <code dir="ltr">=COUNTIF(A2:A8,"full")*96+COUNTIF(A2:A8,"half")*48</code> لأربعة أيام كاملة ونصف يوم تعطي 432.00. وحساب أجر اليوم في <a href="/saat-al-amal-fi-al-shahr/">كم ساعة عمل في الشهر</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">خمسة أخطاء تغيّر المجموع بصمت</h2>
          <p><strong>1. أوقات مكتوبة كنص.</strong> إذا التصق 08:00 بحافة الخلية فهو غالبًا نص. أعد كتابته بالنقطتين في خلية منسّقة كوقت.</p>
          <p><strong>2. تنسيق الناتج كوقت.</strong> 8.5 تظهر 8:30؛ ليست خطأ لكنها فخ عند القراءة. انسّق الساعات كرقم.</p>
          <p><strong>3. خلط نظام 12 و24 ساعة.</strong> 4:30 قد تكون صباحًا أو مساءً بالنسبة لإكسل. اكتب 16:30 أو أضف ص/م.</p>
          <p><strong>4. مجموع لا يشمل آخر صف.</strong> عند إضافة يوم جديد تأكد أن نطاق الجمع اتسع: <code dir="ltr">SUM(F2:F8)</code> لا تشمل F9.</p>
          <p><strong>5. تقريب كل يوم.</strong> 7.75 ساعة تُقرّب إلى 8 كل يوم تضيف نصف ساعة وهمية في الأسبوع. قرّب المجموع مرة واحدة في النهاية.</p>

          <h2 class="section-title" style="margin-block-start:34px">هل تعمل المعادلات نفسها في Google Sheets؟</h2>
          <p>نعم. <code>MOD</code> و<code>SUM</code> و<code>MAX</code> و<code>COUNTIF</code> وقاعدة الضرب في 24 تعمل بالطريقة نفسها. وإذا كتبت معادلة في Sheets وظهرت كنص فالخلية منسّقة كنص عادي: غيّرها إلى تلقائي.</p>
          <p><strong>ملاحظة عن إكسل العربي:</strong> في بعض نسخ إكسل تُكتب أسماء الدوال بالعربية. إذا لم تُقبل المعادلة، اكتبها بالإنجليزية كما هي هنا، أو بدّل لغة الدوال إلى الإنجليزية من خيارات البرنامج.</p>
          <p>لكن الجدول لا ينفع إن لم تفتحه. إذا كُتب الصف عند نهاية الدوام على الهاتف الذي في جيبك، وُجدت الأرقام قبل أن تجلس إلى الحاسوب: <a href="/ar/md-work/">MD Work</a> يجري الحساب نفسه لكل يوم وللشهر، مجاني، بلا حساب، ويعمل دون إنترنت. والنسخة المطبوعة من هذا الجدول في <a href="/namadhaj-saat-al-amal/">نموذج سجل ساعات العمل</a>.</p>
        </div>
      </div>
    </section>

    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">الحساب جاهز كل يوم</h2>
          <p class="section-sub">أيام كاملة وأنصاف، ساعات وأجور، مصاريف بالفئات، وتقرير شهري جاهز للمشاركة — مجاني، بلا حساب، ويعمل دون إنترنت.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="__PLAY__" target="_blank" rel="noopener">حمّل MD Work من Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/namadhaj-saat-al-amal/">نموذج سجل ساعات العمل</a>
        </div>
      </div>
    </section>
  </main>"""

# --------------------------------------------------------------------------
#  Italian
# --------------------------------------------------------------------------
IT_TABLE = """<div class="tblwrap"><table class="ts">
<thead><tr><th>Giorno</th><th>Data</th><th class="num">Entrata</th><th class="num">Pausa (min, non pagata)</th><th class="num">Uscita</th><th class="num">Ore lavorate</th><th class="num">Straordinario</th><th>Note</th></tr></thead>
<tbody>
<tr><td>Lun</td><td>14 dic</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8,0</td><td class="num">—</td><td></td></tr>
<tr><td>Mar</td><td>15 dic</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8,0</td><td class="num">—</td><td></td></tr>
<tr><td>Mer</td><td>16 dic</td><td class="num">08:00</td><td class="num">—</td><td class="num">12:00</td><td class="num">4,0</td><td class="num">—</td><td>Mezza giornata</td></tr>
<tr><td>Gio</td><td>17 dic</td><td class="num">08:00</td><td class="num">30</td><td class="num">16:30</td><td class="num">8,0</td><td class="num">—</td><td></td></tr>
<tr><td>Ven</td><td>18 dic</td><td class="num">08:00</td><td class="num">30</td><td class="num">17:30</td><td class="num">9,0</td><td class="num">1,0</td><td>Consegna in ritardo</td></tr>
<tr><td>Sab</td><td>19 dic</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td>Riposo</td></tr>
<tr><td>Dom</td><td>20 dic</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td>Riposo</td></tr>
<tr class="total"><td colspan="5">Totale settimana</td><td class="num">37,0</td><td class="num">1,0</td><td></td></tr>
</tbody></table></div>"""

IT_MAIN = """<main>
    <section class="hero">
      <div class="wrap">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Guida · Modello ore lavorate</p>
        <h1 class="hero-title" style="max-width:24ch">
          <span class="line-1">Un modello ore lavorate</span>
          <span class="line-2 grad-text">che sta in una settimana.</span>
        </h1>
        <p class="hero-sub">Sette righe, otto colonne e un totale. È tutto quello che serve a un registro ore per trasformare «credo di aver lavorato quattro giorni» in un numero che il cliente non può contestare. Copia la tabella in Excel, oppure stampala e tienila in borsa.</p>
      </div>
    </section>

    <section class="about">
      <div class="wrap">
        <div class="about-copy">
          __CSS__
          <h2 class="section-title">Il modello settimanale</h2>
          <p>Copia questa tabella in Excel, in Google Sheets o su un foglio bianco. Una riga per giorno, una tabella per settimana. Le due colonne a destra sono quelle che si dimenticano — e sono proprio quelle che decidono la paga.</p>
          __TABLE__
          <p class="tsnote">Ore lavorate = uscita − entrata − pausa non pagata. Straordinario = ore oltre la giornata intera concordata (qui 8 ore).</p>

          <h2 class="section-title" style="margin-block-start:34px">Le otto colonne, e perché esistono</h2>
          <p><strong>Giorno e data.</strong> Scrivi entrambi. «Lun» da solo si copia da una settimana all'altra; «Lun 14 dic» no.</p>
          <p><strong>Entrata e uscita.</strong> Gli orari come sono scritti nel turno, non arrotondati alla mezz'ora a tuo favore.</p>
          <p><strong>Pausa non pagata (minuti).</strong> Minuti, non parole. «Pranzo» non significa nulla in una formula; 30 è un numero.</p>
          <p><strong>Ore lavorate.</strong> Uscita meno entrata, meno la pausa. Il calcolo è qui sotto.</p>
          <p><strong>Straordinario.</strong> Le ore oltre la giornata concordata, in una colonna a parte anche quando la maggiorazione oggi è la stessa. Quando cambia, il registro mostra già dove è stato superato il limite: l'aritmetica è in <a href="/it/paga-oraria/">paga oraria</a>.</p>
          <p><strong>Note.</strong> Mezza giornata, consegna in ritardo, trasferta, guasto. Una o due parole, scritte lo stesso giorno.</p>

          <h2 class="section-title" style="margin-block-start:34px">Una settimana di esempio, calcolata</h2>
          <p>Quattro giornate intere, una mezza giornata, un'ora di straordinario. A 12,00 l'ora:</p>
          <p><strong>Ore ordinarie:</strong> 37,0 − 1,0 di straordinario = 36,0 ore × 12,00 = <strong>432,00</strong><br>
          <strong>Straordinario:</strong> 1,0 ora × 12,00 × 1,5 = <strong>18,00</strong><br>
          <strong>Totale settimana:</strong> 432,00 + 18,00 = <strong>450,00</strong></p>
          <p>Se sei pagato a giornata, la stessa settimana vale 4 giornate intere più una mezza: 4 × 96,00 + 48,00 = <strong>432,00</strong>, con lo straordinario concordato a parte. La formula completa è in <a href="/it/registro-ore-lavorate/">registro ore lavorate</a>.</p>

          <h2 class="section-title" style="margin-block-start:34px">Dalla tabella alle formule</h2>
          <p>Con i giorni in colonna A, entrata in C, uscita in D, pausa in minuti in E, e il primo giorno in riga 2:</p>
          __C_CODE1__
          <p><code>MOD</code> serve a tenere giusto il conto quando il turno finisce dopo mezzanotte: <code>=MOD(D2-C2,1)*24-E2/60</code>.</p>

          <h2 class="section-title" style="margin-block-start:34px">Se lo stampi</h2>
          <p>Un foglio per settimana, penna alla fine del turno. Compila la riga prima di lasciare il cantiere o di chiudere il portatile, finché gli orari sono freschi: una riga scritta il venerdì sera a memoria è una stima. Se salti un giorno, ricostruiscilo nella stessa settimana da messaggi o orari dei ticket e scrivi «a memoria» nelle note.</p>
          <p>A fine mese somma i totali settimanali su una riga a parte e confrontali con l'importo arrivato in banca. Quando la differenza è di giorni, quel confronto è la tua prova: <a href="/it/ore-non-pagate/">ore non pagate</a> spiega come presentarlo.</p>

          <h2 class="section-title" style="margin-block-start:34px">Carta, foglio o telefono</h2>
          <p>La carta non ha bisogno di batteria. Il foglio di calcolo va bene se lavori al computer. Ma il modello funziona solo se la riga è scritta lo stesso giorno — ed è lì che vince il telefono: <a href="/md-work/">MD Work</a> registra giornate intere, mezze giornate e giorni di riposo, ore e tariffe, e fa il totale del mese. Gratis, senza account, offline.</p>
        </div>
      </div>
    </section>

    <section class="products">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow"><span class="dot" aria-hidden="true"></span>MD Work</p>
          <h2 class="section-title">Il modello, già in tasca</h2>
          <p class="section-sub">Giornate intere e mezze, ore e tariffe, spese per categoria, e il riepilogo del mese pronto da inviare — gratis, senza account, offline.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="__PLAY__" target="_blank" rel="noopener">Scarica MD Work su Google Play
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>
          <a class="btn btn-outline" href="/it/registro-ore-lavorate/">Registro ore lavorate</a>
        </div>
      </div>
    </section>
  </main>"""

IT_FAQ = [
    ("Cosa deve contenere un modello per le ore lavorate?",
     "Una riga per giorno con data, entrata, uscita, pausa non pagata in minuti, ore lavorate, straordinario e una nota breve; poi una riga di totale settimanale che trasforma la tabella in un numero da fatturare."),
    ("La pausa non pagata va scritta nel registro?",
     "Sì, in minuti. È tempo non lavorato, quindi si sottrae dalle ore, ma ometterla dal registro è il modo in cui pause pagate e non pagate si confondono a fine mese."),
    ("Come si calcolano le ore lavorate da entrata e uscita?",
     "Uscita meno entrata, meno la pausa non pagata. Dalle 08:00 alle 16:30 sono 8,5 ore; togliendo 30 minuti di pausa restano 8,0 ore."),
    ("Il modello stampato vale come un'app?",
     "Vale lo stesso, se le righe sono scritte il giorno stesso. Un'app sul telefono vince sui tempi, perché il telefono è con te a fine turno."),
    ("MD Work segue questo modello?",
     "Sì: ogni giorno è una riga con tipo di giornata, ore, tariffa e spese, e l'app somma giorno per giorno e mese per mese. Senza account e senza connessione."),
]

CODE_BLOCKS = {
    "en_table": [
        "Hours worked (F2)   =MOD(D2-C2,1)*24-E2/60",
        "Overtime (G2)       =MAX(0,F2-8)",
        "Week total (F9)     =SUM(F2:F8)",
    ],
}

# Spreadsheet formula snippets, shared by all three languages
CODE0 = "A: day   C: start   D: end   E: break (minutes)   F: hours   G: overtime"
CODE1 = "Hours in decimal     = (D2-C2)*24\nFormat the cell as Number, not as Time."
CODE2 = "Hours with break     =MOD(D2-C2,1)*24-E2/60"
CODE3 = "Night shift          =MOD(D2-C2,1)*24"
CODE4 = "Week hours           =SUM(F2:F8)\nOvertime per day     =MAX(0,F2-8)\nWeek overtime        =SUM(G2:G8)"
CODE5 = "Hourly pay           =(F9-G9)*rate + G9*rate*overtime_multiplier\nExample: (37-1)*12 + 1*12*1.5 = 450.00"

# --------------------------------------------------------------------------
#  Pages
# --------------------------------------------------------------------------
PAGES = [
    dict(
        lang="en", path="en/timesheet-template", name="Timesheet template",
        title="Free timesheet template: printable or for Excel and Google Sheets | MD Nexa",
        desc="A one-week timesheet template to print or paste into Excel or Google Sheets: the eight columns to keep, an example week worked out, and the totals that turn into pay.",
        og_desc="The eight columns, an example week and the totals that turn into pay.",
        main=EN_MAIN.replace("__CSS__", TABLE_CSS).replace("__TABLE__", EN_TABLE).replace("__PLAY__", PLAY)
                  .replace("__C_CODE1__", code(CODE_BLOCKS["en_table"][0] + "\n" + CODE_BLOCKS["en_table"][1] + "\n" + CODE_BLOCKS["en_table"][2])),
        faq=EN_TABLE_FAQ,
    ),
    dict(
        lang="en", path="en/hours-worked-in-excel", name="Hours worked in Excel",
        title="How to calculate hours worked in Excel and Google Sheets | MD Nexa",
        desc="The formulas that work for timesheets: start and end time, unpaid breaks, overnight shifts, decimal hours, weekly totals and overtime, with example cells and five common mistakes.",
        og_desc="Formulas for start and end time, unpaid breaks, overnight shifts, weekly totals and overtime.",
        main=EN_EXCEL_MAIN.replace("__CSS__", TABLE_CSS).replace("__PLAY__", PLAY)
                  .replace("__C_CODE0__", code(CODE0)).replace("__C_CODE1__", code(CODE1))
                  .replace("__C_CODE2__", code(CODE2)).replace("__C_CODE3__", code(CODE3))
                  .replace("__C_CODE4__", code(CODE4)).replace("__C_CODE5__", code(CODE5)),
        faq=EN_EXCEL_FAQ,
    ),
    dict(
        lang="ar", path="namadhaj-saat-al-amal", name="نموذج سجل ساعات العمل",
        title="نموذج سجل ساعات العمل: جاهز للطباعة أو Excel | MD Nexa",
        desc="نموذج سجل ساعات العمل الأسبوعي: الأعمدة الثمانية التي يلزم حفظها، أسبوع كامل كمثال محسوب، والمعادلات التي تحوّل الجدول إلى أجر — انسخه إلى Excel أو اطبعه.",
        og_desc="جدول أسبوعي جاهز، مثال محسوب، والمعادلات التي تحوّل الساعات إلى أجر.",
        main=AR_TEMPLATE_MAIN.replace("__CSS__", TABLE_CSS).replace("__TABLE__", AR_TABLE).replace("__PLAY__", PLAY)
                  .replace("__C_CODE1__", code(CODE_BLOCKS["en_table"][0] + "\n" + CODE_BLOCKS["en_table"][1] + "\n" + CODE_BLOCKS["en_table"][2])),
        faq=AR_TABLE_FAQ,
    ),
    dict(
        lang="ar", path="hasab-saat-al-amal-excel", name="ساعات العمل في Excel",
        title="كيف تحسب ساعات العمل في Excel؟ معادلات جاهزة | MD Nexa",
        desc="معادلات حساب ساعات العمل في Excel وGoogle Sheets: الدخول والخروج، الراحة غير المدفوعة، الوردية الليلية، مجموع الأسبوع والإضافي، وخمسة أخطاء تغيّر الناتج.",
        og_desc="معادلات الدخول والخروج والراحة والوردية الليلية والإضافي، مع خمسة أخطاء شائعة.",
        main=AR_EXCEL_MAIN.replace("__CSS__", TABLE_CSS).replace("__PLAY__", PLAY)
                  .replace("__C_CODE0__", code(CODE0)).replace("__C_CODE1__", code(CODE1))
                  .replace("__C_CODE2__", code(CODE2)).replace("__C_CODE3__", code(CODE3))
                  .replace("__C_CODE4__", code(CODE4)).replace("__C_CODE5__", code(CODE5)),
        faq=AR_EXCEL_FAQ,
    ),
    dict(
        lang="it", path="it/modello-ore-lavorate", name="Modello ore lavorate",
        title="Modello ore lavorate: registro settimanale da stampare o Excel | MD Nexa",
        desc="Un modello per le ore lavorate in una settimana: le otto colonne da tenere, una settimana di esempio calcolata e le formule per Excel e Google Sheets.",
        og_desc="Il registro settimanale, una settimana di esempio e le formule per Excel.",
        main=IT_MAIN.replace("__CSS__", TABLE_CSS).replace("__TABLE__", IT_TABLE).replace("__PLAY__", PLAY)
                  .replace("__C_CODE1__", code(CODE_BLOCKS["en_table"][0] + "\n" + CODE_BLOCKS["en_table"][1] + "\n" + CODE_BLOCKS["en_table"][2])),
        faq=IT_FAQ,
    ),
]


def build_jsonld(art, url):
    graph = [
        {
            "@type": "Article",
            "headline": art["title"].split(" | ")[0],
            "description": art["desc"],
            "inLanguage": art["lang"],
            "url": url,
            "datePublished": DATE,
            "dateModified": DATE,
            "author": {"@type": "Organization", "name": "MD Nexa", "url": SITE + "/"},
            "publisher": {
                "@type": "Organization", "name": "MD Nexa", "url": SITE + "/",
                "sameAs": [
                    "https://www.facebook.com/p/MD-Nexa-61596090351733",
                    "https://www.tiktok.com/@mdnexa.studio",
                    "https://www.youtube.com/@mdnexa.studio",
                    "https://www.instagram.com/mdnexa.studio/",
                    "https://mastodon.social/@mdnexa",
                ],
            },
            "about": {"@type": "SoftwareApplication", "name": "MD Work", "url": SITE + "/md-work/"},
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in art["faq"]
            ],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Articles", "item": SITE + "/en/articles/" if art["lang"] == "en" else (SITE + "/it/articoli/" if art["lang"] == "it" else SITE + "/articles/")},
                {"@type": "ListItem", "position": 3, "name": art["name"], "item": url},
            ],
        },
    ]
    return '<script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2) + "\n  </script>"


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
    # canonical + hreflang block
    alts = '<link rel="canonical" href="%s">\n<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">\n' % (url, art["lang"], url, url)
    sub1(r'<link rel="canonical"[\s\S]*?(?=<meta name="robots")', alts)
    sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url)
    sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % art["title"].split(" | ")[0].replace('"', "&quot;"))
    sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % art["og_desc"])
    sub1(r'<meta property="og:locale" content="[^"]*">', '<meta property="og:locale" content="%s">' % LOCALES[art["lang"]])
    sub1(r'<script type="application/ld\+json">[\s\S]*?</script>', build_jsonld(art, url))
    sub1(r"<main>[\s\S]*?</main>", art["main"])
    return out


def write_pages():
    for art in PAGES:
        p = ROOT / art["path"] / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():
            print("keep", art["path"])
            continue
        p.write_text(render(art), encoding="utf-8")
        print("wrote", art["path"], len(p.read_bytes()) // 1024, "KB")


# --------------------------------------------------------------------------
#  Listings, cross-links and sitemap
# --------------------------------------------------------------------------
def add_listing(path, anchor, cards, ld_parts):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    changed = False
    for href, title, blurb in cards:
        if href in s:
            continue
        block = ('          <h2 class="section-title" style="margin-block-start:34px"><a href="%s">%s</a></h2>\n'
                 '          <p>%s</p>\n\n' % (href, title, blurb))
        if anchor not in s:
            raise SystemExit("listing anchor missing in " + path)
        s = s.replace(anchor, block + anchor, 1)
        changed = True
    for name, url in ld_parts:
        if url in s:
            continue
        marker = '"hasPart": ['
        i = s.find(marker)
        if i == -1:
            raise SystemExit("hasPart missing in " + path)
        j = s.find("\n", i)
        line = '\n          { "@type": "Article", "name": "%s", "url": "%s" },' % (name, url)
        s = s[:j] + line + s[j:]
        changed = True
    if changed:
        p.write_text(s, encoding="utf-8")
        print("updated", path)


def add_crosslinks(path, anchor, snippet):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    if snippet in s or ("/namadhaj-saat-al-amal/" in s and "/hasab-saat-al-amal-excel/" in s):
        return
    if anchor not in s:
        print("crosslink anchor missing in", path)
        return
    s = s.replace(anchor, snippet + anchor, 1)
    p.write_text(s, encoding="utf-8")
    print("crosslinked", path)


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
        # insert before the first <loc> that sorts after this one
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


def main():
    write_pages()
    add_listing(
        "en/articles/index.html",
        '          <h2 class="section-title" style="margin-block-start:34px">Then the practical part</h2>',
        [
            ("/en/timesheet-template/", "Timesheet template: one week, eight columns",
             "The weekly sheet to print or paste into Excel, an example week worked out down to the overtime hour, and the columns that settle arguments about pay."),
            ("/en/hours-worked-in-excel/", "Hours worked in Excel and Google Sheets",
             "Start and end time, unpaid breaks, night shifts, weekly totals and overtime — the formulas that work, and the five mistakes that quietly change the total."),
        ],
        [
            ("Timesheet template", SITE + "/en/timesheet-template/"),
            ("Hours worked in Excel", SITE + "/en/hours-worked-in-excel/"),
        ],
    )
    add_listing(
        "it/articoli/index.html",
        '          <h2 class="section-title" style="margin-block-start:34px">E poi c\'è la parte pratica</h2>',
        [
            ("/it/modello-ore-lavorate/", "Modello ore lavorate: una settimana, otto colonne",
             "Il foglio settimanale da stampare o copiare in Excel, una settimana di esempio calcolata fino all'ora di straordinario e le colonne che chiudono le discussioni sulla paga."),
        ],
        [("Modello ore lavorate", SITE + "/it/modello-ore-lavorate/")],
    )
    ar_snip = ('          <p><strong>جاهز للاستخدام:</strong> <a href="/namadhaj-saat-al-amal/">نموذج سجل ساعات العمل</a> — جدول أسبوعي للطباعة أو Excel، '
               'و<a href="/hasab-saat-al-amal-excel/">كيف تحسب ساعات العمل في Excel؟</a> — المعادلات كاملة مع الأمثلة.</p>\n\n')
    add_crosslinks("work-hours/index.html", '        </div>\n      </div>\n    </section>\n\n    <section class="products">', ar_snip)
    add_crosslinks("hisab-saat-al-amal/index.html", '        </div>\n      </div>\n    </section>\n\n    <section class="products">', ar_snip)
    add_sitemap()


if __name__ == "__main__":
    sys.exit(main())
