#!/usr/bin/env python3
"""给主索引补 20261209-ai-law-charter 卡（同品牌同日卡为模板，日期降序插首）"""
import re, sys

P = "/Users/ziganghe/wiki/najieip-verify/blog/index.html"
SLUG = "20261209-ai-law-charter"
TPL = "20261209-mili-trademark-agency-verify-706"
t0 = open(P, encoding="utf-8").read()
t = t0

def find_card_span(s, slug):
    m = re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', s)
    if not m: return None
    start = s.rfind('<div class="article-card">', 0, m.start())
    if start < 0: return None
    i = start; depth = 0
    for mo in re.finditer(r'<div\b|</div>', s[start:]):
        if mo.group(0) == "</div>": depth -= 1
        else: depth += 1
        if depth == 0:
            return start, start + mo.end()
    return None

sp = find_card_span(t, TPL)
if not sp:
    print("NO TEMPLATE"); sys.exit(1)
card = t[sp[0]:sp[1]]
print("TPL:", repr(card[:90]))

new = card
new = new.replace('href="./%s.html"' % TPL, 'href="/mili/blog/%s.html"' % SLUG)
new = new.replace('href="/%s/blog/%s.html"' % ("mili", TPL), 'href="/mili/blog/%s.html"' % SLUG)
new = re.sub(r'<h2><a href="[^"]*">.*?</a></h2>',
             '<h2><a href="/mili/blog/%s.html">AI 与法律实务专业委员会（AI·Law）章程与招募</a></h2>' % SLUG,
             new, flags=re.S)
new = re.sub(r'(?:\s*<span class="tag">[^<]*</span>)+',
             '<span class="tag">觅理</span>', new, count=1)
new = new.replace("2026-12-09", "2026-12-09")
new = re.sub(r'<p>.*?</p>', '<p>AI 与法律实务专业委员会（AI·Law）章程与招募：先把 AI 用起来，再弄明白责任谁担。公开招募共学成员。</p>', new, flags=re.S)

if SLUG in t:
    print("ALREADY PRESENT"); sys.exit(0)

# 插在首个 article-card 之前（现有首卡同为 2026-12-09，保持非递增）
pos = t.find('<div class="article-card">')
t2 = t[:pos] + new + "\n  " + t[pos:]
assert t2.replace(new + "\n  ", "", 1) == t, "outer change"
op0, cl0 = t0.count("<div"), t0.count("</div>")
op1, cl1 = t2.count("<div"), t2.count("</div>")
print("div delta:", op1 - op0, cl1 - cl0, "cards:", t0.count('class="article-card"'), "->", t2.count('class="article-card"'))
assert (op1 - op0) == (cl1 - cl0) and (op1 - op0) >= 1
assert t2.count("<h2><a href=") - t0.count("<h2><a href=") == 1
# depth check
depth = 0; bad = 0; dd2 = 0
for mo in re.finditer(r'<(/?)div\b[^>]*>', t2[t2.find("<body"):]):
    if mo.group(1): depth -= 1
    else:
        depth += 1
        if depth == 1 and mo.group(0).startswith('<div class="article-card"'):
            dd2 += 1
        if depth == 2 and mo.group(0).startswith('<div class="article-card"'):
            dd2 += 1
print("final depth:", depth, "card@depth1/2:", dd2, "total cards:", t2.count('class="article-card"'))
assert depth == 0
open(P, "w", encoding="utf-8").write(t2)
print("WROTE")
