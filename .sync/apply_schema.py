#!/usr/bin/env python3
import json, pathlib, re, sys

HEAD = '</head>'
SCRIPT = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
EN = 'https://mdnexa.online'


def insert_before_head(path, blocks):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    marker = json.dumps(blocks[0], ensure_ascii=False)[:60]
    if marker in s:
        print(f'skip {path}: already present')
        return
    if s.count(HEAD) != 1:
        sys.exit(f'FAIL {path}: expected one {HEAD}')
    payload = ''.join(
        '<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + '</script>\n'
        for b in blocks
    )
    p.write_text(s.replace(HEAD, payload + HEAD), encoding='utf-8')
    print(f'ok  {path}: {len(payload)} bytes added')


def item_list(name, items):
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(items),
        "itemListOrder": "https://schema.org/ItemListOrderAscending",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "url": EN + u}
            for i, (n, u) in enumerate(items, 1)
        ],
    }


def breadcrumb(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u}
            for i, (n, u) in enumerate(items, 1)
        ],
    }


en_items = [
    ('Play Launch Kit', '/products/play-launch-kit/'),
    ('MD Nexa Game Kit', '/products/game-kit/'),
    ('MD Nexa Landing Kit', '/products/landing-kit/'),
    ('Nexa Dodge', '/products/nexa-dodge/'),
    ('The Trailer Kit', '/products/trailer-kit/'),
    ('The Launch Audit', '/products/launch-audit/'),
    ('The Launch Copy Pack', '/products/launch-copy-pack/'),
]

ar_items = [
    ('حزمة النشر على Play', '/ar/play-launch-kit/'),
    ('حزمة الألعاب', '/products/game-kit/'),
    ('حزمة الصفحات', '/products/landing-kit/'),
    ('Nexa Dodge', '/products/nexa-dodge/'),
    ('حزمة الفيديو', '/products/trailer-kit/'),
    ('تدقيق الإطلاق', '/products/launch-audit/'),
    ('حزمة نصوص الإطلاق', '/products/launch-copy-pack/'),
]

insert_before_head('store/index.html', [
    item_list('MD Nexa Store — seven digital products', en_items),
    breadcrumb([('MD Nexa', EN + '/'), ('Store', EN + '/store/')]),
])

insert_before_head('ar/store/index.html', [
    item_list('متجر MD Nexa — سبعة منتجات رقمية', ar_items),
    breadcrumb([('MD Nexa', EN + '/'), ('المتجر', EN + '/ar/store/')]),
])

insert_before_head('products/nexa-dodge/index.html', [{
    "@context": "https://schema.org",
    "@type": "Product",
    "name": "Nexa Dodge",
    "description": "One finished HTML5 arcade game in two files and about 9 KB, plain JavaScript, no engine and no build step, with a commercial licence.",
    "image": [EN + '/assets/covers/dodge.svg'],
    "sku": "md-nexa-nexa-dodge",
    "brand": {"@type": "Brand", "name": "MD Nexa"},
    "offers": {
        "@type": "Offer",
        "url": "https://nexa1.gumroad.com/l/nexa-dodge",
        "priceCurrency": "USD",
        "price": "12.00",
        "availability": "https://schema.org/InStock",
        "seller": {"@type": "Organization", "name": "MD Nexa"},
    },
}])

fixed = []
for path in sorted(pathlib.Path('.').rglob('*.html')):
    html = path.read_text(encoding='utf-8')
    state = {'changed': False}

    def repair(m, state=state):
        blob = m.group(2)
        try:
            json.loads(blob)
            return m.group(0)
        except Exception:
            pass
        try:
            json.loads('[' + blob.strip() + ']')
        except Exception as exc:
            sys.exit(f'FAIL {path}: block not repairable: {exc}')
        state['changed'] = True
        return m.group(1) + '[' + blob.strip() + ']' + m.group(3)

    new = SCRIPT.sub(repair, html)
    if state['changed']:
        path.write_text(new, encoding='utf-8')
        fixed.append(str(path))

for f in fixed:
    print('repaired', f)

bad = 0
for path in sorted(pathlib.Path('.').rglob('*.html')):
    for m in SCRIPT.finditer(path.read_text(encoding='utf-8')):
        try:
            json.loads(m.group(2))
        except Exception as exc:
            print('INVALID', path, exc)
            bad += 1
if bad:
    sys.exit(1)
print('schema pass complete; every ld+json block parses')
