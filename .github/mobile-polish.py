#!/usr/bin/env python3
"""Phone polish for the arcade index, applied to its generator.

The desktop layout stays as it is. On a phone the hero now keeps a small cover
strip, the four stat chips share one row evenly, and both buttons are full
width and easy to hit. Idempotent: a second run changes nothing.
"""
import pathlib
import subprocess

p = pathlib.Path('tools/build_catalog.py')
s = p.read_text(encoding='utf-8')

extra = '''
/* phone: a cover strip you can see, even stat chips, full-width buttons */
@media(max-width:620px){{
 .hero{{display:flex;flex-direction:column}}
 .hero .eyebrow{{margin-bottom:10px}}
 .hero-art{{position:static;inset:auto;transform:none;order:-1;display:flex;gap:8px;margin:0 0 15px;overflow:hidden}}
 .hero-art img{{width:84px;height:108px;border-radius:11px;transform:none!important;box-shadow:0 10px 26px -16px #000}}
 .hero-art img:nth-child(3){{display:none}}
 h1{{font-size:clamp(30px,9.4vw,40px)}}
 .lead{{font-size:14.5px;line-height:1.55;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}}
 .stats{{gap:6px;margin-top:15px}}
 .stat{{flex:1 1 0;min-width:0;padding:8px 6px;text-align:center;border-radius:12px}}
 .stat b{{font-size:19px}}
 .stat span{{font-size:8.5px;letter-spacing:.05em;white-space:nowrap;display:block;overflow:hidden;text-overflow:ellipsis}}
 .cta{{flex-direction:column;align-items:stretch;gap:8px;margin-top:16px}}
 .cta .go,.cta .alt{{width:100%;justify-content:center;text-align:center;padding:12px 16px}}
 .week{{padding:13px 13px;border-radius:16px}}
 .spot{{width:74%}}
 .body{{padding:10px 10px 11px}}
 .card h3{{font-size:13.5px}}
 footer{{margin-top:22px}}
}}
</style>'''

if 'phone: a cover strip you can see' not in s:
    anchor = ' .count{{display:none}}\n}}\n</style>'
    if anchor in s:
        s = s.replace(anchor, ' .count{{display:none}}\n}}' + extra)
        p.write_text(s, encoding='utf-8')
        print('builder patched')
    else:
        print('anchor not found, builder left alone')
else:
    print('builder already carries the phone block')

subprocess.run(['python3', 'tools/build_catalog.py'], check=True)
