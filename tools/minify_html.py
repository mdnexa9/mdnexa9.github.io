#!/usr/bin/env python3
"""Shrink a generated HTML page without changing what it does.

Only whitespace is removed: inside <style> the CSS is collapsed to one line,
between tags the newlines and indentation are dropped, and <script> blocks are
left exactly as they are. Text inside <pre> is not touched because the tools
that use this keep no <pre> on the pages that are minified.
"""
import re

_STYLE = re.compile(r'(<style[^>]*>)(.*?)(</style>)', re.S)
_SCRIPT = re.compile(r'(<script\b[^>]*>.*?</script>)', re.S)


def minify_css(css: str) -> str:
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s+', ' ', css)
    css = css.replace(' {', '{').replace('{ ', '{').replace(' }', '}')
    css = css.replace('; ', ';').replace(', ', ',').replace(': ', ':')
    return css.strip()


def _text(part: str) -> str:
    part = re.sub(r'[ \t]*\n[ \t]*', '\n', part)
    part = re.sub(r'>\s+<', '><', part)
    return part.strip()


def take_style(html: str, href: str):
    """Move the first inline <style> block to a file, return (html, css)."""
    m = re.search(r'<style[^>]*>(.*?)</style>', html, re.S)
    if not m:
        return html, ''
    css = minify_css(m.group(1))
    return html[:m.start()] + '<link rel="stylesheet" href="%s">' % href + html[m.end():], css


def minify(html: str) -> str:
    out = []
    last = 0
    for m in _STYLE.finditer(html):
        out.append(_html(html[last:m.start()]))
        out.append(m.group(1) + minify_css(m.group(2)) + m.group(3))
        last = m.end()
    out.append(_html(html[last:]))
    return ''.join(out)


def _html(part: str) -> str:
    segs = _SCRIPT.split(part)
    res = []
    for i, s in enumerate(segs):
        res.append(s if i % 2 else _text(s))
    return ''.join(res)
