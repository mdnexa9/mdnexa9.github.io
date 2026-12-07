#!/usr/bin/env python3
import pathlib, sys

def rep(path, old, new, count=1):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    n = s.count(old)
    if n != count:
        sys.exit(f"FAIL {path}: expected {count}, found {n}: {old[:70]!r}")
    p.write_text(s.replace(old, new), encoding='utf-8')
    print(f"ok  {path}")

rep('feed.xml',
    '<title>Five products, five gaps</title>',
    '<title>Seven files, seven gaps</title>')
rep('feed.xml',
    '$71.40 for the set',
    '$90.40 for the set')
rep('feed.xml',
    '<title>Why $12, $5, $39 and free</title>',
    '<title>Why $5, $7, $12, $29, $39 and free</title>')

rep('articles/index.html',
    '<h3>Five products, five gaps</h3>',
    '<h3>Seven files, seven gaps</h3>')
rep('articles/index.html',
    '$71.40 for the set',
    '$90.40 for the set')
rep('articles/index.html',
    '<h3>Why $12, $5, $39 and free</h3>',
    '<h3>Why $5, $7, $12, $29, $39 and free</h3>')

rep('products/trailer-kit/index.html',
    '<meta property="og:title" content="Five products, five gaps">',
    '<meta property="og:title" content="The Trailer Kit \u2014 $7, free for now">')
rep('products/trailer-kit/index.html',
    '"description": "What each file in the store is for, what the four paid ones cost together, why there is no bundle, and the sales figure printed next to the price list."',
    '"description": "Two zero-dependency scripts: record a running browser game to frames, then encode the 16:9 trailer and the 2:3 portrait video a portal asks for, plus the poster frame."')
rep('products/trailer-kit/index.html',
    '"name": "Five products, five gaps", "item": "https://mdnexa.online/products/trailer-kit/"',
    '"name": "The Trailer Kit", "item": "https://mdnexa.online/products/trailer-kit/"')

print('done')
