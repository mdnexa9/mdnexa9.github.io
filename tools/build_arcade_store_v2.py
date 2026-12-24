#!/usr/bin/env python3
"""Publish pages for the four new MD Nexa arcade source products
(Ink Road, Merge Lab, ECHO: Blocks, Flip Rush):
  * products/<slug>/index.html and ar/products/<slug>/index.html
  * store cards in store/index.html and ar/store/index.html (#own-games)
  * product cards in products/index.html and ar/products/index.html
  * URLs in sitemap.xml

Idempotent: an existing product page is rewritten, existing cards are skipped.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY = "2026-12-20"

BUY = ("https://nexa1.gumroad.com/l/{slug}?wanted=true&amp;utm_source=mdnexa"
       "&amp;utm_medium=product&amp;utm_campaign={slug}&amp;utm_content={slug}&amp;code=LAUNCH20")
BUY_STORE = ("https://nexa1.gumroad.com/l/{slug}?wanted=true&amp;utm_source=mdnexa"
             "&amp;utm_medium=store&amp;utm_campaign={slug}&amp;utm_content=store&amp;code=LAUNCH20")
BUY_STORE_AR = ("https://nexa1.gumroad.com/l/{slug}?wanted=true&amp;utm_source=mdnexa"
                "&amp;utm_medium=store&amp;utm_campaign={slug}&amp;utm_content=ar-store&amp;code=LAUNCH20")

GAMES = [
    dict(
        slug="ink-road", name="Ink Road", price="7", price_ar="٧",
        desc="Ink Road is a 100-level draw-the-road physics puzzle in one HTML file, about 145 KB of plain HTML and JavaScript with no engine. You draw the ink, physics rolls the ball. Commercial licence for $7. Play it free first.",
        lead="One draw-the-road puzzle, 100 levels, no engine: $7 with the source.",
        og_alt="Ink Road cover: a glowing glass ball riding a drawn ink line over a floating rock toward a gold star gate",
        specs=[
            ("One file", "<code>index.html</code>, about 145 KB. No build step, no npm, no engine, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
            ("The same build as this site", 'Not a demo: this is the game in <a class="link" href="/play/ink-road/">/play/ink-road/</a>, all 100 levels in 10 worlds.'),
            ("A README that shows the knobs", 'The <code>LEVELS</code> and <code>WORLDS</code> arrays where every board is written, the physics constants at the top of the engine (<code>GRAV</code>, <code>REST</code>, <code>STROKE_R</code>, <code>BOUNCE_BOOST</code>) and the colours in <code>:root</code>.'),
            ("The commercial licence", "Ship it inside unlimited apps and sites of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template."),
        ],
        blurb="Draw the ink, physics rolls the ball: a 100-level puzzle, about 145 KB of plain JavaScript with no engine. Commercial licence.",
        name_key="ink road رسم الطريق فيزياء كرة ألغاز كود مصدر لعبة html5 gumroad",
        desc_ar="Ink Road لعبة ألغاز فيزيائية من ١٠٠ مستوى: ترسم الحبر والكرة تتدحرج عليه إلى بوابة النجمة. ملف HTML واحد نحو ١٤٥ كيلوبايت بجافاسكربت خالصة بلا محرّك. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
        lead_ar="لغز رسم الطريق، ١٠٠ مستوى، بلا محرّك: ٧ دولارات مع الكود المصدري.",
        og_alt_ar="غلاف Ink Road: كرة زجاجية متوهّجة تسير على خط حبر مرسوم فوق صخرة عائمة نحو بوابة نجمة ذهبية",
        specs_ar=[
            ("ملف واحد", "<code>index.html</code>، نحو ١٤٥ كيلوبايت. بلا خطوة بناء ولا npm ولا محرّك ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
            ("النسخة نفسها التي على هذا الموقع", 'ليست عرضاً تجريبياً: هذه هي اللعبة في <a class="link" href="/play/ink-road/">/play/ink-road/</a>، بكل المستويات المئة في ١٠ عوالم.'),
            ("README يشرح الإعدادات", "مصفوفتا <code>LEVELS</code> و<code>WORLDS</code> حيث تُكتب كل لوحة، وثوابت الفيزياء في أعلى المحرّك (<code>GRAV</code> و<code>REST</code> و<code>STROKE_R</code> و<code>BOUNCE_BOOST</code>) والألوان في <code>:root</code>."),
            ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب."),
        ],
        blurb_ar="ارسم الحبر والفيزياء تدحرج الكرة: لغز من ١٠٠ مستوى في نحو ١٤٥ كيلوبايت بجافاسكربت خالصة بلا محرّك. ترخيص تجاري.",
    ),
    dict(
        slug="merge-lab", name="Merge Lab", price="7", price_ar="٧",
        desc="Merge Lab is a drop-and-merge physics puzzle in one HTML file, about 75 KB of plain HTML and JavaScript with no engine: drop blobs into a tilting bowl, evolve eleven tiers up to Nova, keep the pile under the line. Commercial licence for $7. Play it free first.",
        lead="One drop-and-merge physics puzzle, eleven tiers, no engine: $7 with the source.",
        og_alt="Merge Lab cover: smiling lab creatures stacked in a glass beaker under a dropper, with a flask bomb beside it",
        specs=[
            ("One file", "<code>index.html</code>, about 75 KB. Plain HTML, CSS and JavaScript with its own small physics engine. No build step, no npm, no engine library, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
            ("The same build as this site", 'Not a demo: this is the game in <a class="link" href="/play/merge-lab/">/play/merge-lab/</a>, all eleven tiers and the flask bombs.'),
            ("A README that shows the knobs", 'The <code>TIERS</code> array (names, colours, radius, points), the bowl and physics constants near the top of the engine (<code>BOWL</code>, <code>GRAV</code>, <code>TILT_RATE</code>, <code>MERGE_COMBO_WINDOW</code>) and the colours in <code>:root</code>.'),
            ("The commercial licence", "Ship it inside unlimited apps and sites of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template."),
        ],
        blurb="Drop blobs into a tilting bowl, merge eleven tiers up to Nova and keep the pile under the line. About 75 KB of JavaScript, no engine. Commercial licence.",
        name_key="merge lab دمج فيزياء مختبر قوارير ألغاز كود مصدر لعبة html5 gumroad",
        desc_ar="Merge Lab لعبة ألغاز فيزيائية: تُسقط الكائنات في كأس زجاجي ويدمج المتشابه منها إلى المرتبة التالية عبر إحدى عشرة مرتبة حتى Nova، والكأس يميل مع ثقل الكومة. ملف HTML واحد نحو ٧٥ كيلوبايت بلا محرّك. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
        lead_ar="لغز إسقاط ودمج فيزيائي، إحدى عشرة مرتبة، بلا محرّك: ٧ دولارات مع الكود المصدري.",
        og_alt_ar="غلاف Merge Lab: كائنات مختبر مبتسمة متراصّة في كأس زجاجي تحت قطّارة، وبجانبها قارورة",
        specs_ar=[
            ("ملف واحد", "<code>index.html</code>، نحو ٧٥ كيلوبايت. HTML وCSS وجافاسكربت خالصة مع محرّك فيزياء صغير خاص بها. بلا خطوة بناء ولا npm ولا مكتبة محرّك ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
            ("النسخة نفسها التي على هذا الموقع", 'ليست عرضاً تجريبياً: هذه هي اللعبة في <a class="link" href="/play/merge-lab/">/play/merge-lab/</a>، بالمراتب الإحدى عشرة كلها وقوارير التفجير.'),
            ("README يشرح الإعدادات", "مصفوفة <code>TIERS</code> (الأسماء والألوان وأنصاف الأقطار والنقاط)، وثوابت الكأس والفيزياء في أعلى المحرّك (<code>BOWL</code> و<code>GRAV</code> و<code>TILT_RATE</code> و<code>MERGE_COMBO_WINDOW</code>) والألوان في <code>:root</code>."),
            ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب."),
        ],
        blurb_ar="أسقط الكائنات في كأس مائل، وادمج إحدى عشرة مرتبة حتى Nova، وأبقِ الكومة تحت الخط. نحو ٧٥ كيلوبايت بلا محرّك. ترخيص تجاري.",
    ),
    dict(
        slug="echo-blocks", name="ECHO: Blocks", price="9", price_ar="٩",
        desc="ECHO: Blocks is a neon block puzzle in one HTML file, about 420 KB with its instrument samples inside: drag pieces onto an 8x8 board, clear rows and columns, chain combos that play back through the music. 80 levels, daily quests, echo pulse, hold and undo. Commercial licence for $9. Play it free first.",
        lead="One neon block puzzle, 80 levels, music built in: $9 with the source.",
        og_alt="ECHO: Blocks cover: colourful neon blocks on an 8x8 board with a combo counter and a level bar",
        specs=[
            ("One file", "<code>index.html</code>, about 420 KB with the instrument samples inside the file itself. No build step, no npm, no engine, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
            ("The same build as this site", 'Not a demo: this is the game in <a class="link" href="/play/echo-blocks/">/play/echo-blocks/</a>, all 80 adventure levels, daily quests and the 90-second sprint.'),
            ("A README that shows the knobs", 'The <code>SHAPES</code> array of pieces, the <code>COL</code> palette, the level data, and the <code>SB</code> sample table that feeds the soundtrack.'),
            ("The commercial licence", "Ship it inside unlimited apps and sites of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template."),
        ],
        blurb="A neon block puzzle on an 8x8 board with 80 levels, daily quests and music that answers every clear. One HTML file, about 420 KB. Commercial licence.",
        name_key="echo blocks مكعبات نيون ألغاز 8x8 كود مصدر لعبة html5 gumroad",
        desc_ar="ECHO: Blocks لعبة ألغاز مكعبات نيون على لوحة ٨×٨: اسحب القطع، وأكمل الصفوف والأعمدة، وسلسل الإزالات لتُعزف الموسيقى معها. ٨٠ مستوى ومهام يومية ونبضة الصدى والحفظ والتراجع. ملف HTML واحد نحو ٤٢٠ كيلوبايت وفي داخله عيّنات الآلات. ترخيص تجاري بـ٩ دولارات. جرّبها مجاناً أولاً.",
        lead_ar="لغز مكعبات نيون واحد، ٨٠ مستوى، وموسيقى بداخله: ٩ دولارات مع الكود المصدري.",
        og_alt_ar="غلاف ECHO: Blocks: مكعبات نيون ملوّنة على لوحة ٨×٨ مع عدّاد تسلسل وشريط مستوى",
        specs_ar=[
            ("ملف واحد", "<code>index.html</code>، نحو ٤٢٠ كيلوبايت وعيّنات الآلات الموسيقية بداخله. بلا خطوة بناء ولا npm ولا محرّك ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
            ("النسخة نفسها التي على هذا الموقع", 'ليست عرضاً تجريبياً: هذه هي اللعبة في <a class="link" href="/play/echo-blocks/">/play/echo-blocks/</a>، بالمستويات الثمانين كلها والمهام اليومية وسباق الـ٩٠ ثانية.'),
            ("README يشرح الإعدادات", "مصفوفة <code>SHAPES</code> لأشكال القطع، ولوحة الألوان <code>COL</code>، وبيانات المستويات، وجدول العيّنات <code>SB</code> الذي يُغذّي الموسيقى."),
            ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب."),
        ],
        blurb_ar="لغز مكعبات نيون على لوحة ٨×٨، ٨٠ مستوى ومهام يومية وموسيقى تجيب كل إزالة. ملف HTML واحد نحو ٤٢٠ كيلوبايت. ترخيص تجاري.",
    ),
    dict(
        slug="flip-rush", name="Flip Rush", price="7", price_ar="٧",
        desc="Flip Rush is an endless gravity-flip runner in one HTML file, about 75 KB of plain HTML and JavaScript with no engine: tap or press Space to swap floor and ceiling, dodge pink spikes, hop neon blocks, grab sparks. Four palettes, best score saved. Commercial licence for $7. Play it free first.",
        lead="One endless gravity-flip runner, one button, no engine: $7 with the source.",
        og_alt="Flip Rush cover: a small blue runner with pink horns flying upside down along a neon ceiling above a striped retro sun",
        specs=[
            ("One file", "<code>index.html</code>, about 75 KB. Plain HTML and JavaScript with its own pure-logic physics engine (<code>window.FREngine</code>). No build step, no npm, no engine library, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
            ("The same build as this site", 'Not a demo: this is the game in <a class="link" href="/play/flip-rush/">/play/flip-rush/</a>, the whole endless runner with all four palettes.'),
            ("A README that shows the knobs", 'The <code>CEIL_Y</code>, <code>FLOOR_Y</code>, <code>V0</code>, <code>VMAX</code>, <code>GRAV</code> and <code>KICK</code> constants at the top of the engine, and <code>ZONE_LEN</code> for the palette changes.'),
            ("The commercial licence", "Ship it inside unlimited apps and sites of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template."),
        ],
        blurb="Tap to flip gravity, run the floor or the ceiling, dodge pink spikes and grab sparks. About 75 KB of JavaScript, one button. Commercial licence.",
        name_key="flip rush قلب الجاذبية جري لا نهائي كود مصدر لعبة html5 gumroad",
        desc_ar="Flip Rush لعبة جري لا نهائية بلمسة واحدة: كل نقرة أو ضغطة مسافة تقلب الجاذبية فيجري Zip على الأرض أو السقف، يتفادى الأشواك الوردية ويجمع الشرر. ملف HTML واحد نحو ٧٥ كيلوبايت بلا محرّك. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
        lead_ar="لعبة جري لا نهائية بقلب الجاذبية، زرّ واحد، بلا محرّك: ٧ دولارات مع الكود المصدري.",
        og_alt_ar="غلاف Flip Rush: عدّاء أزرق صغير بقرنين ورديين يطير مقلوباً على سقف نيون فوق شمس مخطّطة",
        specs_ar=[
            ("ملف واحد", "<code>index.html</code>، نحو ٧٥ كيلوبايت. HTML وجافاسكربت خالصة مع محرّك فيزياء منطقي خاص بها (<code>window.FREngine</code>). بلا خطوة بناء ولا npm ولا مكتبة محرّك ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
            ("النسخة نفسها التي على هذا الموقع", 'ليست عرضاً تجريبياً: هذه هي اللعبة في <a class="link" href="/play/flip-rush/">/play/flip-rush/</a>، لعبة الجري اللانهائية كاملة بألوانها الأربعة.'),
            ("README يشرح الإعدادات", "ثوابت <code>CEIL_Y</code> و<code>FLOOR_Y</code> و<code>V0</code> و<code>VMAX</code> و<code>GRAV</code> و<code>KICK</code> في أعلى المحرّك، و<code>ZONE_LEN</code> لتغيير الألوان."),
            ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب."),
        ],
        blurb_ar="المس لقلب الجاذبية واجرِ على الأرض أو السقف، وتفادَ الأشواك الوردية واجمع الشرر. نحو ٧٥ كيلوبايت وزرّ واحد. ترخيص تجاري.",
    ),
    dict(
        slug="rubber-grab", name="Rubber Grab", price="7", price_ar="٧",
        desc="Rubber Grab is a 100-room stretchy-arm physics puzzle in one HTML file, about 190 KB of plain HTML and JavaScript with no engine: drag anywhere to throw a rubber hand around walls, grab keys and switches and pull the hero past spikes. Commercial licence for $7. Play it free first.",
        lead="One stretchy-arm puzzle, 100 rooms, no engine: $7 with the source.",
        og_alt="Rubber Grab cover: a stretchy rubber arm reaching across a puzzle room toward a key",
        specs=[
            ("One file", "<code>index.html</code>, about 190 KB. Plain HTML, CSS and JavaScript on one canvas with synthesised sound. No build step, no npm, no engine, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
            ("The same build as this site", 'Not a demo: this is the game in <a class="link" href="/play/rubber-grab/">/play/rubber-grab/</a>, all 100 rooms across five worlds.'),
            ("A README that shows the knobs", 'The <code>ROOMS</code> array (hero start, walls, hazards and pickups for every room), the five palettes in <code>THEMES</code>, and the save keys <code>rubberGrab.best.v1</code> and <code>rubberGrab.mute.v1</code>.'),
            ("The commercial licence", "Ship it inside unlimited apps and sites of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template."),
        ],
        blurb="Stretch a rubber arm around walls, grab keys and switches and pull the hero past spikes across 100 rooms. About 190 KB, no engine. Commercial licence.",
        name_key="rubber grab يد مطاطية ألغاز فيزياء 100 غرفة كود مصدر لعبة html5 gumroad",
        desc_ar="Rubber Grab لعبة ألغاز فيزيائية من ١٠٠ غرفة: ذراعك شريط مطاطي، اسحب في أي مكان لتنطلق اليد حول الجدران وتلتقط المفاتيح والمقابض وتشدّ البطل فوق الأشواك. ملف HTML واحد نحو ١٩٠ كيلوبايت بجافاسكربت خالصة بلا محرّك. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
        lead_ar="لغز الذراع المطاطية، ١٠٠ غرفة، بلا محرّك: ٧ دولارات مع الكود المصدري.",
        og_alt_ar="غلاف Rubber Grab: ذراع مطاطية ممتدة عبر غرفة ألغاز نحو مفتاح",
        specs_ar=[
            ("ملف واحد", "<code>index.html</code>، نحو ١٩٠ كيلوبايت. HTML وCSS وجافاسكربت خالصة على لوحة رسم واحدة بصوت مُصنّع داخلياً. بلا خطوة بناء ولا npm ولا محرّك ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
            ("النسخة نفسها التي على هذا الموقع", 'ليست عرضاً تجريبياً: هذه هي اللعبة في <a class="link" href="/play/rubber-grab/">/play/rubber-grab/</a>، بالمائة غرفة في خمسة عوالم.'),
            ("README يشرح الإعدادات", "مصفوفة <code>ROOMS</code> (بداية البطل والجدران والأخطار والغنائم في كل غرفة)، والألوان الخمسة في <code>THEMES</code>، ومفتاحا الحفظ <code>rubberGrab.best.v1</code> و<code>rubberGrab.mute.v1</code>."),
            ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب."),
        ],
        blurb_ar="اسحب ذراعاً مطاطية حول الجدران والتقط المفاتيح والمقابض واشدد البطل فوق الأشواك في ١٠٠ غرفة. نحو ١٩٠ كيلوبايت بلا محرّك. ترخيص تجاري.",
    ),
    dict(
        slug="one-shot", name="One Shot", price="7", price_ar="٧", date="2026-12-24",
        desc="One Shot is a ricochet puzzle shooter in one HTML file, about 1.7 MB with its fonts inside: drag to aim, bounce arrows off walls and obstacles, clear every monster in 20 rooms with a few shots. Three upgrade cards after each room, bosses every fifth room, a daily challenge and a coin shop. Commercial licence for $7. Play it free first.",
        lead="One ricochet puzzle shooter, 20 rooms and bosses, no engine: $7 with the source.",
        og_alt="One Shot cover: four cartoon heroes and monsters in a forest clearing under the ONE SHOT title",
        specs=[
            ("One file, plus fonts", "<code>index.html</code>, about 1.7 MB, next to a <code>fonts/</code> folder with the Cairo fonts for the Arabic overlay. Plain HTML, CSS and JavaScript on one canvas with synthesised sound. No build step, no npm, no engine, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
            ("The same build as this site", 'Not a demo: this is the game in <a class="link" href="/play/one-shot/">/play/one-shot/</a>, all 20 rooms, the bosses, the upgrades and the daily challenge.'),
            ("A README that shows the knobs", 'The <code>UP</code> array (the three upgrade cards after every room), the <code>SHOP</code> array, <code>END = 20</code> for the room count, the starting stats in <code>up = {bounce, shots, aim, size, boom}</code> and the save keys <code>md</code>, <code>best</code>, <code>run</code> and <code>daily-&lt;date&gt;</code>.'),
            ("The commercial licence", "Ship it inside unlimited apps and sites of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template."),
        ],
        blurb="A ricochet puzzle shooter: drag to aim, bounce arrows off walls and clear every monster in 20 rooms with a few shots. Bosses, upgrades, daily challenge. About 1.7 MB, no engine. Commercial licence.",
        name_key="one shot رمية سهم قوس ألغاز تصويب غابة وحوش 20 غرفة كود مصدر لعبة html5 gumroad",
        desc_ar="One Shot لعبة تصويب ألغاز داخل غابة: تسحب هدفك وتطلق سهماً يرتد عن الجدران والعوائق ليصيب أول وحش في طريقه، وعليك إسقاط كل الوحوش بعدد قليل من الأسهم في ٢٠ غرفة. بطاقات ترقية بعد كل غرفة، وزعماء كل خمس غرف، وتحدٍّ يومي، ومتجر عملات. ملف HTML واحد نحو ١٫٧ ميغابايت مع خطوطه. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
        lead_ar="لعبة تصويب بالارتداد، ٢٠ غرفة وزعماء، بلا محرّك: ٧ دولارات مع الكود المصدري.",
        og_alt_ar="غلاف One Shot: أربعة أبطال ووحوش كرتونية في فسحة غابة تحت عنوان ONE SHOT",
        specs_ar=[
            ("ملف واحد مع الخطوط", "<code>index.html</code>، نحو ١٫٧ ميغابايت، وبجانبه مجلد <code>fonts/</code> فيه خطوط Cairo لطبقة العربية. HTML وCSS وجافاسكربت خالصة على لوحة رسم واحدة بصوت مُصنّع داخلياً. بلا خطوة بناء ولا npm ولا محرّك ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
            ("النسخة نفسها التي على هذا الموقع", 'ليست عرضاً تجريبياً: هذه هي اللعبة في <a class="link" href="/play/one-shot/">/play/one-shot/</a>، بالغرف العشرين كلها والزعماء والترقيات والتحدي اليومي.'),
            ("README يشرح الإعدادات", "مصفوفة <code>UP</code> (بطاقات الترقية الثلاث بعد كل غرفة)، ومصفوفة <code>SHOP</code>، و<code>END = 20</code> لعدد الغرف، وإحصاءات البداية في <code>up = {bounce, shots, aim, size, boom}</code>، ومفاتيح الحفظ <code>md</code> و<code>best</code> و<code>run</code> و<code>daily-&lt;date&gt;</code>."),
            ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب."),
        ],
        blurb_ar="لعبة تصويب ألغاز بالارتداد: اسحب لتصوّب وأطلق سهماً يرتد عن الجدران ليسقط كل وحش في ٢٠ غرفة بأسهم قليلة. زعماء وترقيات وتحدٍّ يومي. نحو ١٫٧ ميغابايت بلا محرّك. ترخيص تجاري.",
    ),
    dict(
        slug="loop", name="Loop", price="7", price_ar="٧", date="2026-12-24",
        desc="Loop is a 3D temple echo puzzle in one HTML file, about 720 KB with three.js inside: record a run, leave an echo on the rune plates and walk through the stone door before the traps reset. 30 rooms across five themed worlds, a daily level, stars and shards. Commercial licence for $7. Play it free first.",
        lead="One 3D temple puzzle, 30 rooms, record-and-repeat echoes: $7 with the source.",
        og_alt="Loop cover: a small hooded explorer on red temple tiles between glowing rune plates and fire wisps",
        specs=[
            ("One file", "<code>index.html</code>, about 720 KB with three.js bundled inside. HTML, CSS and JavaScript on one WebGL canvas. No build step, no npm, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
            ("The same build as this site", 'Not a demo: this is the game in <a class="link" href="/play/loop/">/play/loop/</a>, all 30 rooms across five worlds and the daily level.'),
            ("A README that shows the knobs", 'The <code>L</code> array (the 30 rooms: plate pattern, echo limit and hazard letters), the five world names and palettes in <code>TH</code>, the maze builder <code>mkMaze(GW, GH, rand, row, braid)</code> and the save key <code>mdLoop3</code>.'),
            ("The commercial licence", "Ship it inside unlimited apps and sites of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template."),
        ],
        blurb="Record a run, leave an echo on a rune plate and slip through the stone door in a 3D temple of traps. 30 rooms, five worlds, a daily level. About 720 KB with three.js inside. Commercial licence.",
        name_key="loop معبد ثلاثي الأبعاد صدى ألغاز كود مصدر لعبة html5 gumroad",
        desc_ar="Loop لعبة ألغاز ثلاثية الأبعاد في معبد: سجّل مسارك واترك «صدى» يقف على ألواح الرُّنى فيفتح الباب الحجري بينما تعبر أنت من طريق آخر، وتفادَ ألسنة النار والليزر والأشواك والألواح المتحركة. ٣٠ غرفة في خمسة عوالم وتحدٍّ يومي. ملف HTML واحد نحو ٧٢٠ كيلوبايت مع three.js بالداخل. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
        lead_ar="لغز معبد ثلاثي الأبعاد، ٣٠ غرفة، صدى يسجّل مسارك: ٧ دولارات مع الكود المصدري.",
        og_alt_ar="غلاف Loop: مستكشف صغير بقبعة على بلاط معبد أحمر بين ألواح رُنى متوهجة وألسنة نار",
        specs_ar=[
            ("ملف واحد", "<code>index.html</code>، نحو ٧٢٠ كيلوبايت مع three.js مدمجاً في الملف. HTML وCSS وجافاسكربت على لوحة WebGL واحدة. بلا خطوة بناء ولا npm ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
            ("النسخة نفسها التي على هذا الموقع", 'ليست عرضاً تجريبياً: هذه هي اللعبة في <a class="link" href="/play/loop/">/play/loop/</a>، بالغرف الثلاثين كلها في العوالم الخمسة والمستوى اليومي.'),
            ("README يشرح الإعدادات", "مصفوفة <code>L</code> (الغرف الثلاثون: نمط الألواح وحد الصدى ورموز الأخطار)، والأسماء والألوان الخمسة في <code>TH</code>، ومولّد المتاهة <code>mkMaze(GW, GH, rand, row, braid)</code>، ومفتاح الحفظ <code>mdLoop3</code>."),
            ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب."),
        ],
        blurb_ar="سجّل مسارك واترك صدى يقف على لوح الرُّنى ويفتح الباب الحجري في معبد ثلاثي الأبعاد مليء بالأخطار. ٣٠ غرفة وخمسة عوالم ومستوى يومي. نحو ٧٢٠ كيلوبايت مع three.js بالداخل. ترخيص تجاري.",
    ),
]

HEAD_EN = """<!doctype html><html lang="en"><head><meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());</script><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@title@@</title>
<meta name="description" content="@@desc@@">
<link rel="canonical" href="https://mdnexa.online/products/@@slug@@/">
<link rel="alternate" hreflang="ar" href="https://mdnexa.online/ar/products/@@slug@@/">
<link rel="alternate" hreflang="x-default" href="https://mdnexa.online/products/@@slug@@/">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="product">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:url" content="https://mdnexa.online/products/@@slug@@/">
<meta property="og:title" content="@@ogtitle@@">
<meta property="og:description" content="@@desc@@">
<meta property="og:image" content="https://mdnexa.online/assets/og/@@slug@@.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="@@alt@@">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://mdnexa.online/assets/og/@@slug@@.jpg">
<meta name="twitter:image:alt" content="@@alt@@">
<link rel="stylesheet" href="/assets/site.css">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<script type="application/ld+json">@@ld_article@@</script>
<script src="/assets/track.js" defer></script>
<script type="application/ld+json">@@ld_product@@</script>
</head><body>
<header class="site"><div class="wrap bar"><a class="brand" href="/"><img src="/assets/logo.svg" alt="MD Nexa logo" decoding="async" loading="eager" width="34" height="34">MD NEXA</a><nav class="main" aria-label="Main"><a href="/products/">Products</a><a href="/play/">Browser games</a><a href="/store/">Store</a><a href="/studio/">Studio</a><a href="/contact/">Contact</a><a href="/ar/products/@@slug@@/" hreflang="ar" lang="ar">العربية</a></nav></div></header>
"""

FOOT_EN = """</main>

<footer class="site"><div class="wrap"><div class="cols">
<div><h4>Studio</h4><a href="/studio/">About</a><a href="/brand/">Brand</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a></div>
<div><h4>Products</h4><a href="/products/">All products</a><a href="/products/level-liar/">Level Liar</a><a href="/products/tiny-planet/">Tiny Planet</a><a href="/products/echo-survivors/">ECHO: Survivors</a><a href="/products/echo-cosmos/">ECHO: Cosmos</a></div>
<div><h4>Store</h4><a href="/store/">Store</a><a href="/store/#own-games">New arcade games</a><a href="/play/">Play free in the browser</a><a href="/where/">Where to find us</a></div>
<div><h4>Elsewhere</h4><a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a><a href="https://nexa1.gumroad.com?utm_source=mdnexa&utm_medium=product&utm_campaign=storefront&utm_content=@@slug@@">Gumroad</a><a href="https://mdnexa.itch.io">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a><a href="/ar/products/@@slug@@/" hreflang="ar" lang="ar">العربية</a></div>
</div><div class="social"><span style="margin:0 14px 0 0">Follow</span> <a rel="me" style="margin:0 14px 0 0" href="https://bsky.app/profile/mdnexa.bsky.social">Bluesky</a> <a rel="me" style="margin:0 14px 0 0" href="https://x.com/mdnexastudio">X</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.linkedin.com/in/md-nexa-a30631453/">LinkedIn</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.reddit.com/user/MD_NEXA/">Reddit</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.hashnode.dev/">Hashnode</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.itch.io/">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a></div>
<div class="bottom"><span>© 2026 MD Nexa — independent software studio.</span><span>Free on Google Play · kits on Gumroad · games in the browser.</span></div></div></footer>
</body></html>
"""

HEAD_AR = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@title@@</title>
<meta name="description" content="@@desc@@">
<link rel="canonical" href="https://mdnexa.online/ar/products/@@slug@@/">
<link rel="alternate" hreflang="en" href="https://mdnexa.online/products/@@slug@@/">
<link rel="alternate" hreflang="ar" href="https://mdnexa.online/ar/products/@@slug@@/">
<link rel="alternate" hreflang="x-default" href="https://mdnexa.online/products/@@slug@@/">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:url" content="https://mdnexa.online/ar/products/@@slug@@/">
<meta property="og:title" content="@@ogtitle@@">
<meta property="og:description" content="@@desc@@">
<meta property="og:image" content="https://mdnexa.online/assets/og/@@slug@@.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="@@alt@@">
<meta property="og:locale" content="ar_AR">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://mdnexa.online/assets/og/@@slug@@.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<style>body{font-family:'Cairo',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif}.display,h1,h2,h3,h4{font-family:'Cairo',sans-serif}</style>
<script type="application/ld+json">@@ld@@</script>
<script src="/assets/track.js" defer></script></head>
<body>
<header class="site"><div class="wrap bar"><a class="brand" href="/ar/"><img src="/assets/logo.svg" alt="MD Nexa logo" decoding="async" loading="eager" width="34" height="34">MD NEXA</a><nav class="main" aria-label="أقسام الموقع"><a href="/ar/products/">المنتجات</a><a href="/play/">الألعاب أونلاين</a><a href="/ar/store/">المتجر</a><a href="/company/">الاستوديو</a><a href="/support/">الدعم</a><a href="/products/@@slug@@/" hreflang="en" lang="en">English</a></nav></div></header>
"""

FOOT_AR = """</main>
<footer class="site"><div class="wrap"><div class="cols">
<div><h4>الاستوديو</h4><a href="/company/">عن الاستوديو</a><a href="/brand/">الهوية</a><a href="/support/">الدعم</a><a href="/ar/privacy/">الخصوصية</a></div>
<div><h4>المنتجات</h4><a href="/ar/products/">كل المنتجات</a><a href="/ar/products/level-liar/">Level Liar</a><a href="/ar/products/tiny-planet/">Tiny Planet</a><a href="/ar/products/echo-survivors/">ECHO: Survivors</a><a href="/ar/products/echo-cosmos/">ECHO: Cosmos</a></div>
<div><h4>المتجر</h4><a href="/ar/store/">المتجر</a><a href="/ar/store/#own-games">الألعاب الجديدة</a><a href="/play/">العب مجاناً في المتصفح</a><a href="/ar/products/arcade-bundle/">حزمة Arcade — ١٩$</a></div>
<div><h4>في مكان آخر</h4><a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a><a href="https://nexa1.gumroad.com?utm_source=mdnexa&utm_medium=product&utm_campaign=storefront&utm_content=@@slug@@">Gumroad</a><a href="https://mdnexa.itch.io">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a><a href="/products/@@slug@@/" hreflang="en" lang="en">English</a></div>
</div><div class="social"><span style="margin:0 14px 0 0">Follow</span> <a rel="me" style="margin:0 14px 0 0" href="https://bsky.app/profile/mdnexa.bsky.social">Bluesky</a> <a rel="me" style="margin:0 14px 0 0" href="https://x.com/mdnexastudio">X</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.linkedin.com/in/md-nexa-a30631453/">LinkedIn</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.reddit.com/user/MD_NEXA/">Reddit</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.hashnode.dev/">Hashnode</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.itch.io/">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a></div>
<div class="bottom"><span>© 2026 MD Nexa — استوديو برمجيات مستقل.</span><span>أندرويد اليوم، وليس أندرويد للأبد.</span></div></div></footer>
</body>
</html>
"""


def esc(s):
    return html.escape(s, quote=True)


def fill(tpl, **kw):
    out = tpl
    for k, v in kw.items():
        out = out.replace("@@" + k + "@@", str(v))
    return out


def game_page_en(g):
    slug = g["slug"]
    title = f"{esc(g['name'])} — ${g['price']} — MD Nexa"
    buy = BUY.format(slug=slug)
    cover = slug + ".jpg"
    article = {
        "@context": "https://schema.org", "@type": "Article", "headline": f"{g['name']} — ${g['price']}",
        "description": g["desc"], "datePublished": g.get("date", TODAY), "dateModified": g.get("date", TODAY), "inLanguage": "en",
        "author": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
        "publisher": {"@type": "Organization", "name": "MD Nexa", "logo": {"@type": "ImageObject", "url": "https://mdnexa.online/assets/icon-512.png"}},
        "mainEntityOfPage": {"@type": "WebPage", "@id": f"https://mdnexa.online/products/{slug}/"},
        "image": f"https://mdnexa.online/assets/og/{slug}.jpg",
    }
    ld_article = json.dumps([
        article,
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": "https://mdnexa.online/"},
            {"@type": "ListItem", "position": 2, "name": "Store", "item": "https://mdnexa.online/store/"},
            {"@type": "ListItem", "position": 3, "name": g["name"], "item": f"https://mdnexa.online/products/{slug}/"}]}])
    ld_product = json.dumps({
        "@context": "https://schema.org", "@type": "Product", "name": g["name"], "description": g["desc"],
        "image": [f"https://mdnexa.online/assets/og/{slug}.jpg"], "sku": "md-nexa-" + slug,
        "brand": {"@type": "Brand", "name": "MD Nexa"},
        "offers": {"@type": "Offer", "url": f"https://nexa1.gumroad.com/l/{slug}", "priceCurrency": "USD",
                   "price": f"{g['price']}.00", "availability": "https://schema.org/InStock",
                   "seller": {"@type": "Organization", "name": "MD Nexa"}}})
    specs = "\n".join(f"<li><b>{esc(t)}</b><span>{d}</span></li>" for t, d in g["specs"])
    body = f"""<main>
<section class="blk"><div class="wrap phead">
<div class="pbody"><h1 class="display">{esc(g['name'])}</h1>
<p class="lead">{esc(g['lead'])}</p>
<div class="cta"><a class="btn" href="/play/{slug}/">Play it free first</a>
<a class="btn ghost" href="{buy}">Buy on Gumroad — ${g['price']}</a></div></div>
<figure class="pcover"><img src="/assets/covers/{cover}" width="1280" height="720" alt="{esc(g['og_alt'])}" loading="eager" decoding="async"></figure>
</div></section>
<section class="blk alt"><div class="wrap">
<h2 class="sec">What ${g['price']} gets you</h2>
<ol class="specs">
{specs}
</ol>
</div></section>
<section class="blk"><div class="wrap">
<h2 class="sec">Try it, then decide</h2>
<p class="sec">The whole game is free in your browser — no install and no account: <a class="link" href="/play/{slug}/">play {esc(g['name'])}</a>.
If you want the file to change, rebrand and ship, the Gumroad ZIP has <code>index.html</code>, a README and the commercial licence.
Every other new MD Nexa game is in the store: <a class="link" href="/store/#own-games">own arcade games</a>.</p>
<div class="cta"><a class="btn" href="{buy}">Buy on Gumroad — ${g['price']}</a>
<a class="btn ghost" href="/store/#own-games">In the store</a></div>
<p class="fineprint">Gumroad checkout, 30-day refund: reply to the receipt and the files are yours. Questions: <a class="link" href="mailto:mdnexa9@gmail.com">mdnexa9@gmail.com</a>.</p>
</div></section>
"""
    out = fill(HEAD_EN, title=title, desc=esc(g["desc"]), slug=slug, ogtitle=esc(f"{g['name']} — ${g['price']}"),
               alt=esc(g["og_alt"]), ld_article=ld_article, ld_product=ld_product)
    return out + body + fill(FOOT_EN, slug=slug)


def game_page_ar(g):
    slug = g["slug"]
    title = f"{esc(g['name'])} — ${g['price']} — MD Nexa"
    buy = BUY.format(slug=slug)
    cover = slug + ".jpg"
    ld = json.dumps([
        {"@context": "https://schema.org", "@type": "Product", "name": g["name"], "description": g["desc_ar"],
         "image": [f"https://mdnexa.online/assets/og/{slug}.jpg"], "sku": "md-nexa-" + slug,
         "brand": {"@type": "Brand", "name": "MD Nexa"},
         "offers": {"@type": "Offer", "url": f"https://nexa1.gumroad.com/l/{slug}", "priceCurrency": "USD",
                    "price": f"{g['price']}.00", "availability": "https://schema.org/InStock",
                    "seller": {"@type": "Organization", "name": "MD Nexa"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": "https://mdnexa.online/"},
            {"@type": "ListItem", "position": 2, "name": "المتجر", "item": "https://mdnexa.online/ar/store/"},
            {"@type": "ListItem", "position": 3, "name": g["name"], "item": f"https://mdnexa.online/ar/products/{slug}/"}]}])
    specs = "\n".join(f"<li><b>{esc(t)}</b><span>{d}</span></li>" for t, d in g["specs_ar"])
    body = f"""<main>
<section class="blk"><div class="wrap">
<h1 class="display">{esc(g['name'])}</h1>
<p class="lead">{esc(g['lead_ar'])}</p>
<div class="cta"><a class="btn" href="/play/{slug}/">جرّبها مجاناً أولاً</a>
<a class="btn ghost" href="{buy}">الشراء على Gumroad — ${g['price']}</a></div>
<figure class="pcover"><img src="/assets/covers/{cover}" width="1280" height="720" alt="{esc(g['og_alt_ar'])}" loading="eager" decoding="async"></figure>
</div></section>
<section class="blk alt"><div class="wrap">
<h2 class="sec">ماذا يمنحك ${g['price']}</h2>
<ol class="specs">
{specs}
</ol>
</div></section>
<section class="blk"><div class="wrap">
<h2 class="sec">جرّبها ثم قرّر</h2>
<p class="sec">اللعبة كاملة مجاناً في متصفحك — بلا تثبيت وبلا حساب: <a class="link" href="/play/{slug}/">العب {esc(g['name'])}</a>.
إن أردت الملف لتعدّله وتعيد تسميته وتنشره، فملف ZIP على Gumroad فيه <code>index.html</code> وREADME والترخيص التجاري.
وكل ألعاب MD Nexa الجديدة في المتجر: <a class="link" href="/ar/store/#own-games">ألعابنا من الأركيد</a>.</p>
<div class="cta"><a class="btn" href="{buy}">الشراء على Gumroad — ${g['price']}</a>
<a class="btn ghost" href="/ar/store/#own-games">في المتجر</a></div>
<p class="fineprint">الدفع على Gumroad، واسترجاع خلال ٣٠ يوماً: ردّ على الإيصال وتبقى الملفات لك. الأسئلة: <a class="link" href="mailto:mdnexa9@gmail.com">mdnexa9@gmail.com</a>.</p>
</div></section>
</main>
"""
    out = fill(HEAD_AR, title=title, desc=esc(g["desc_ar"]), slug=slug, ogtitle=esc(f"{g['name']} — ${g['price']}"),
               alt=esc(g["og_alt_ar"]), ld=ld)
    return out + body + fill(FOOT_AR, slug=slug)


def gcard_en(g):
    s = g["slug"]
    return (f'<article class="gcard" id="{s}">\n'
            f'<a class="gcover" href="/play/{s}/" aria-label="Play free: {esc(g["name"])}"><img src="/assets/covers/{s}.jpg" width="1280" height="720" alt="{esc(g["name"])} cover" loading="lazy" decoding="async"><span class="playdot"><b>&#9654;</b> Play free</span></a>\n'
            f'<div class="gbody">\n'
            f'<div class="gtop"><h3><a href="/products/{s}/" style="color:inherit;text-decoration:none">{esc(g["name"])}</a></h3><span class="gprice">${g["price"]}</span></div>\n'
            f'<p class="gdesc">{esc(g["blurb"])}</p>\n'
            f'<p class="gmeta">Game source · one HTML file</p>\n'
            f'<div class="gacts"><a class="gplay" href="/play/{s}/">Play free</a><a class="gbuy" href="{BUY_STORE.format(slug=s)}">Buy the source — ${g["price"]}</a></div>\n'
            f'</div>\n</article>\n')


def gcard_ar(g):
    s = g["slug"]
    return (f'<article class="gcard" id="{s}">\n'
            f'<a class="gcover" href="/play/{s}/" aria-label="جرّب مجاناً: {esc(g["name"])}"><img src="/assets/covers/{s}.jpg" width="1280" height="720" alt="غلاف {esc(g["name"])}" loading="lazy" decoding="async"><span class="playdot"><b>&#9654;</b> جرّب مجاناً</span></a>\n'
            f'<div class="gbody">\n'
            f'<div class="gtop"><h3><a href="/ar/products/{s}/" style="color:inherit;text-decoration:none">{esc(g["name"])}</a></h3><span class="gprice">{g["price_ar"]}</span></div>\n'
            f'<p class="gdesc">{esc(g["blurb_ar"])}</p>\n'
            f'<p class="gmeta">مصدر اللعبة · ملف HTML واحد</p>\n'
            f'<div class="gacts"><a class="gplay" href="/play/{s}/">جرّب مجاناً</a><a class="gbuy" href="{BUY_STORE_AR.format(slug=s)}">اشترِ المصدر — {g["price_ar"]}$</a></div>\n'
            f'</div>\n</article>\n')


def pitem_en(g):
    s = g["slug"]
    return (f'<a class="pitem" data-t="kit" data-name="{esc(g["name_key"])}" href="/products/{s}/">\n'
            f'<div class="thumb"><img src="/assets/covers/{s}.jpg" alt="{esc(g["name"])}" loading="lazy" decoding="async" width="1280" height="720"></div>\n'
            f'<div class="body"><p class="meta">Game source · Gumroad</p><h3>{esc(g["name"])} — one HTML file</h3>'
            f'<p>{esc(g["blurb"])}</p><p class="price">${g["price"]} <em>one-time · commercial licence</em></p></div>\n</a>\n')


def pitem_ar(g):
    s = g["slug"]
    return (f'<a class="pitem" data-t="kit" data-name="{esc(g["name_key"])}" href="/ar/products/{s}/">\n'
            f'<div class="thumb"><img src="/assets/covers/{s}.jpg" alt="{esc(g["name"])}" loading="lazy" decoding="async" width="1280" height="720"></div>\n'
            f'<div class="body"><p class="meta">مصدر لعبة · Gumroad</p><h3>{esc(g["name"])} — ملف HTML واحد</h3><p>{esc(g["blurb_ar"])}</p><p class="price">${g["price"]} <em>دفعة واحدة · ترخيص تجاري</em></p></div>\n</a>\n')


def insert_after_article(text, article_id, block):
    i = text.find(f'id="{article_id}"')
    assert i != -1, "article not found: " + article_id
    j = text.find("</article>", i)
    assert j != -1
    j += len("</article>")
    return text[:j] + "\n" + block + text[j:]


def main():
    for g in GAMES:
        s = g["slug"]
        for d, page in ((ROOT / "products" / s, game_page_en(g)), (ROOT / "ar" / "products" / s, game_page_ar(g))):
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(page, encoding="utf-8")
        print("page", s)

    # store EN
    sp = ROOT / "store" / "index.html"
    t = sp.read_text(encoding="utf-8")
    added = [g["slug"] for g in GAMES if f'id="{g["slug"]}"' not in t]
    if added:
        block = "\n".join(gcard_en(g) for g in GAMES if g["slug"] in added)
        t = insert_after_article(t, "rubber-grab", block)
        t = t.replace("New &mdash; nine games from our own arcade", "New &mdash; eleven games from our own arcade")
        t = t.replace("Flip Rush and Rubber Grab. Every one", "Flip Rush, Rubber Grab, One Shot and Loop. Every one")
        sp.write_text(t, encoding="utf-8")
    print("store EN added", added)

    # store AR
    sp = ROOT / "ar" / "store" / "index.html"
    t = sp.read_text(encoding="utf-8")
    added = [g["slug"] for g in GAMES if f'id="{g["slug"]}"' not in t]
    if added:
        block = "\n".join(gcard_ar(g) for g in GAMES if g["slug"] in added)
        t = insert_after_article(t, "rubber-grab", block)
        t = t.replace("جديد &mdash; تسع ألعاب من أركيدنا", "جديد &mdash; إحدى عشرة لعبة من أركيدنا")
        t = t.replace("و Flip Rush و Rubber Grab. كل واحدة", "و Flip Rush و Rubber Grab و One Shot و Loop. كل واحدة")
        sp.write_text(t, encoding="utf-8")
    print("store AR added", added)

    # products EN
    pp = ROOT / "products" / "index.html"
    t = pp.read_text(encoding="utf-8")
    added = [g["slug"] for g in GAMES if f'href="/products/{g["slug"]}/"' not in t]
    if added:
        block = "".join(pitem_en(g) for g in GAMES if g["slug"] in added)
        assert "<!-- arcade-new:end -->" in t
        t = t.replace("<!-- arcade-new:end -->", block + "<!-- arcade-new:end -->", 1)
        t = t.replace("<span>31 products</span>", "<span>33 products</span>")
        t = t.replace(">All 31</button>", ">All 33</button>")
        pp.write_text(t, encoding="utf-8")
    print("products EN added", added)

    # products AR
    pp = ROOT / "ar" / "products" / "index.html"
    t = pp.read_text(encoding="utf-8")
    added = [g["slug"] for g in GAMES if f'href="/ar/products/{g["slug"]}/"' not in t]
    if added:
        block = "".join(pitem_ar(g) for g in GAMES if g["slug"] in added)
        assert "<!-- arcade-new-ar:end -->" in t
        t = t.replace("<!-- arcade-new-ar:end -->", block + "<!-- arcade-new-ar:end -->", 1)
        t = t.replace("٣٠ منتجاً", "٣٢ منتجاً")
        t = t.replace("الكل ٣٠", "الكل ٣٢")
        pp.write_text(t, encoding="utf-8")
    print("products AR added", added)

    # sitemap
    sm = ROOT / "sitemap.xml"
    x = sm.read_text(encoding="utf-8")
    entries = []
    for g in GAMES:
        for prefix in ("", "ar/"):
            loc = f"https://mdnexa.online/{prefix}products/{g['slug']}/"
            if loc in x:
                continue
            entries.append(f"""<url>
      <loc>{loc}</loc>
      <lastmod>{g.get('date', TODAY)}</lastmod>
      <changefreq>monthly</changefreq>
      <priority>0.7</priority>
    </url>
""")
    if entries:
        x = x.replace("</urlset>", "".join(entries) + "</urlset>")
        sm.write_text(x, encoding="utf-8")
    print("sitemap entries", len(entries))


if __name__ == "__main__":
    main()
