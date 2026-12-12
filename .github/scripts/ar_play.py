#!/usr/bin/env python3
"""Give the Arabic arcade the same search and phone order as the English one."""
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
p = ROOT / "tools/build_arabic.py"
s = open(p, encoding="utf-8", newline="").read()
E = "\r\n" if "\r\n" in s else "\n"

# 1) Phone order: games first, counters after the first row, smaller hero.
css_anchor = "/* game page */"
assert s.count(css_anchor) == 1
mobile = E.join([
    "@media(max-width:620px){",
    " .wrap{display:flex;flex-direction:column}",
    " .top{order:1}.hero{order:2}.tools{order:3}#list{order:4}.week{order:5}.note{order:6}footer{order:7}",
    " .hero{padding:20px 16px 18px;border-radius:18px}",
    " h1{font-size:26px}",
    " .lead{font-size:14px}",
    " .xp{display:none}",
    " .cta{margin-top:14px}.cta a{padding:10px 16px;font-size:13px}",
    "}",
    "",
    css_anchor,
])
s = s.replace(css_anchor, mobile, 1)

# 2) Aliases in the card text, so a search by the classic name finds the game.
old = ("        return f'''<article class=\"card\" data-name=\"{esc(g['title'] + ' ' + name + ' ' + GENRES[g['category']] + ' ' + blurb)}\" data-cat=\"{g['category']}\">")
assert s.count(old) == 1, "card line"
new = ("        alias = ALIASES.get(g['slug'], '') + ' ' + AR_ALIAS.get(g['slug'], '')\n"
       "        return f'''<article class=\"card\" data-name=\"{esc(g['title'] + ' ' + name + ' ' + GENRES[g['category']] + ' ' + blurb + ' ' + alias)}\" data-cat=\"{g['category']}\">")
s = s.replace(old, new)

# 3) The counters leave the hero.
stats_block = re.compile(r'<div class="stats">[\s\S]*?</div>\s*</div>\s*<div class="cta">')
assert len(stats_block.findall(s)) == 1, "stats block"
s = stats_block.sub('<div class="cta">', s, count=1)

old = '<div id="list">{\'\'.join(sections)}</div>'
assert s.count(old) == 1, "list block"
s = s.replace(old, '<div id="list">{body}</div>')

anchor = "    sections = []"
assert s.count(anchor) == 1
stats_py = E.join([
    "    stats = ('<div class=\"stats\">'",
    "             '<div class=\"stat\"><b>%d</b><span>لعبة</span></div>'",
    "             '<div class=\"stat\"><b>%d</b><span>تصنيف</span></div>'",
    "             '<div class=\"stat\"><b>0</b><span>تحميل</span></div>'",
    "             '<div class=\"stat\"><b>1</b><span>نقرة للعب</span></div>'",
    "             '</div>') % (total, len(cats))",
    "    sections = []",
])
s = s.replace(anchor, stats_py, 1)

old = "    genre_row = \"\".join("
assert s.count(old) == 1
s = s.replace(old, "    body = sections[0] + stats + \"\".join(sections[1:])\n" + old, 1)

# 4) Empty state offers a way to suggest a game.
old = '<p class="note" id="empty" hidden>لا يوجد شيء بهذا الاسم — جرّب كلمة أقصر أو اختر «الكل».</p>'
assert s.count(old) == 1, "empty note"
s = s.replace(old,
    '<p class="note" id="empty" hidden>لا يوجد شيء بهذا الاسم — جرّب كلمة أقصر أو اختر «الكل». '
    '<a href="mailto:mdnexa9@gmail.com?subject=لعبة%20ناقصة%20في%20الأركيد">لعبة ناقصة؟ اقترحها ←</a></p>')

# 5) Search: aliases, and the closest games instead of an empty list.
start = s.index("(function(){{var q=document.getElementById('q')")
end = s.index("</script>", start)
new_js = """(function(){{var q=document.getElementById('q'),cards=[].slice.call(document.querySelectorAll('.card')),groups=[].slice.call(document.querySelectorAll('.group')),empty=document.getElementById('empty'),chips=[].slice.call(document.querySelectorAll('.chip')),cat='all';
function grams(s){{var o={{}},i;for(i=0;i+2<s.length;i++)o[s.substr(i,3)]=1;return o;}}
function close(t,hay){{
  if(hay.indexOf(t)>-1)return 1;
  if(t.length>=3&&hay.indexOf(t.substr(0,3))>-1)return .7;
  var g=grams(t),h=grams(hay),hit=0,k,n=0;
  for(k in g){{n++;if(h[k])hit++;}}
  return n?hit/n:0;
}}
function render(){{
  var t=q.value.trim().toLowerCase(),n=0,near=[];
  cards.forEach(function(el){{
    var ok=(cat==='all'||el.getAttribute('data-cat')===cat)&&(!t||el.getAttribute('data-name').toLowerCase().indexOf(t)>-1);
    el.hidden=!ok;if(ok)n++;
  }});
  if(!n&&t){{
    cards.forEach(function(el){{
      if(cat!=='all'&&el.getAttribute('data-cat')!==cat)return;
      var hay=(el.getAttribute('data-name')||'').toLowerCase();
      if(close(t,hay)>=.45)near.push([close(t,hay),el]);
    }});
    near.sort(function(a,b){{return b[0]-a[0];}});
    near.slice(0,6).forEach(function(p){{p[1].hidden=false;n++;}});
  }}
  groups.forEach(function(g){{g.hidden=g.querySelectorAll('.card:not([hidden])').length===0;}});
  if(near.length){{
    empty.hidden=false;
    empty.firstChild.nodeValue='لا يوجد تطابق تام لـ«'+t+'» — أقرب الألعاب:';
  }}else{{
    empty.hidden=n>0;
    empty.firstChild.nodeValue='لا يوجد شيء بهذا الاسم — جرّب كلمة أقصر أو اختر «الكل». ';
  }}
}};
q.addEventListener('input',render);chips.forEach(function(c){{c.addEventListener('click',function(){{cat=c.getAttribute('data-cat');chips.forEach(function(x){{x.setAttribute('aria-pressed',x===c?'true':'false');}});render();}});}});render();}})();
"""
s = s[:start] + new_js + s[end:]

# 6) The alias tables.
anchor = "FONT = ("
assert s.count(anchor) == 1
head = E.join([
    "from build_catalog import ALIASES  # noqa: E402  same alias table as the English page",
    "",
    "# Arabic names people search for. Kept here, next to the other Arabic copy.",
    "AR_ALIAS = {",
    "    \"block-out\": \"تتريس مكعبات\",",
    "    \"blockrain\": \"تتريس مكعبات\",",
    "    \"hextris\": \"تتريس سداسي\",",
    "    \"solitaire\": \"سوليتير ورق كوتشينة\",",
    "    \"mahjong-solitaire\": \"ماهجونج سوليتير\",",
    "    \"chess\": \"شطرنج\",",
    "    \"draughts\": \"ضامة\",",
    "    \"snakes\": \"ثعبان\",",
    "    \"voxelcraft\": \"ماين كرافت مكعبات بناء\",",
    "    \"invaders\": \"غزاة الفضاء\",",
    "    \"2048\": \"٢٠٤٨ دمج أرقام\",",
    "    \"bubble-shooter\": \"فقاعات\",",
    "    \"classic-pool\": \"بلياردو بليارد\",",
    "}",
    "",
    anchor,
])
s = s.replace(anchor, head, 1)

# 7) Keep the analytics tag and the tracking script: rebuilding must not drop
#    them from 116 game pages.
GTM = ('<meta charset="utf-8"><!-- Google tag (gtag.js) -->'
       + '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script>'
       + '<script>window.dataLayer=window.dataLayer||[];'
       + 'function gtag(){{dataLayer.push(arguments);}}gtag(' + "'js'" + ',new Date());</script>')
VIEW = '<meta name="viewport" content="width=device-width,initial-scale=1">'
TITLE = '<title>{esc(title)}</title>'
old = '<meta charset="utf-8">' + E + VIEW + E + TITLE
assert s.count(old) == 1, "head charset"
s = s.replace(old, GTM + E + VIEW + E + TITLE)

old = '<style>{CSS}</style>' + E + '{blocks}' + E + '</head>' + '"""'
assert s.count(old) == 1, "head end"
s = s.replace(old, '<style>{CSS}</style>' + E + '{blocks}' + E
              + '<script src="/assets/track.js" defer></script></head>' + '"""')

open(p, "w", encoding="utf-8", newline="").write(s)
print("patched tools/build_arabic.py")
subprocess.run([sys.executable, "build_arabic.py"], cwd=str(ROOT / "tools"), check=True)
