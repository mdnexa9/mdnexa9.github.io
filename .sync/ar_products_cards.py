#!/usr/bin/env python3
import pathlib, sys

p = pathlib.Path('ar/products/index.html')
s = p.read_text(encoding='utf-8')

def once2(old, new, label):
    global s
    n = s.count(old)
    if n != 2:
        sys.exit(f'FAIL {label}: expected 2, found {n}')
    s = s.replace(old, new)
    print(f'ok  {label}')

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit(f'FAIL {label}: expected 1, found {n}')
    s = s.replace(old, new)
    print(f'ok  {label}')

once2('وأربعة منتجات كود مصدر', 'وخمسة منتجات كود مصدر', 'lead+description: خمسة منتجات كود')
once('<span>١٣ منتجاً</span>', '<span>١٦ منتجاً</span>', 'trust: ١٦ منتجاً')
once('الكل ١٤', 'الكل ١٦', 'chip: الكل ١٦')

cards = '''<a class="pitem" data-t="kit" data-name="nexa dodge نيكسا دودج كود مصدر لعبة واحدة اثنا عشر دولار gumroad" href="/ar/products/nexa-dodge/">
<div class="thumb"><img src="/assets/covers/dodge.svg" alt="Nexa Dodge — لعبة واحدة بكودها" loading="lazy"></div>
<div class="body"><p class="meta">لعبة · كود مصدر</p><h3>Nexa Dodge — الكود</h3><p>اللعبة نفسها التي تلعبها فوق، في ملفين ونحو ٩ كيلوبايت، مع ترخيص تجاري ودليل تعديل من أربعة أسطر.</p><p class="price">١٢ دولاراً <em>دفعة واحدة · ترخيص تجاري</em></p></div>
</a>
<a class="pitem" data-t="free" data-name="حزمة الفيديو تسجيل لعبة مقاس 16:9 وفيديو رأسي 2:3 مجانية الان سبعة دولارات" href="/ar/products/trailer-kit/">
<div class="thumb"><img src="/assets/covers/trailer-kit.svg" alt="حزمة الفيديو — سكربتان لتحويل لعبة إلى فيديو" loading="lazy"></div>
<div class="body"><p class="meta">حزمة · أدوات فيديو</p><h3>حزمة الفيديو</h3><p>سكربتان يحوّلان لعبة تعمل في المتصفح إلى فيديو 16:9 وفيديو رأسي 2:3 وصورة غلاف — مجاناً الآن، و٧ دولارات حين يُفتح الدفع.</p><p class="price">مجاني الآن <em>٧ دولارات لاحقاً</em></p></div>
</a>
'''
once('<p class="empty-state" id="empty" hidden>', cards + '<p class="empty-state" id="empty" hidden>', 'two cards inserted')

p.write_text(s, encoding='utf-8')
print('cards now:', s.count('class="pitem"'))
