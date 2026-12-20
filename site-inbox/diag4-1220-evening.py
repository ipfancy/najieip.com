#!/usr/bin/env python3
import re, os
REPO = os.path.expanduser("~/wiki/najieip-verify")
t = open(os.path.join(REPO, "blog/index.html"), encoding="utf-8").read()
# main index: find top 3 cards blocks
def blocks(t, start=0):
    out = []
    for m in re.finditer(r'<div class="article-card">', t):
        i = m.start(); d = 0; j = i
        while True:
            mo = re.compile(r'<div\b|</div>').search(t, j)
            if not mo: break
            d += 1 if mo.group(0) == '<div' else -1
            j = mo.end()
            if d == 0:
                out.append((i, j)); break
    return out
bl = blocks(t)
print("MAIN_CARDS", len(bl))
print("SLOTS_CTX", repr(t[bl[0][0]-80:bl[0][0]]))
for i, j in bl[:3]:
    print("=== BLOCK", repr(t[i:j])[:900])
# date sequence
dates = [re.search(r'(\d{4}-\d{2}-\d{2})', t[i:j]).group(1) if re.search(r'(\d{4}-\d{2}-\d{2})', t[i:j]) else None for i, j in bl[:8]]
print("DATES_TOP8", dates)
# najie index cards for the three slugs
ni = open(os.path.join(REPO, "najie/blog/index.html"), encoding="utf-8").read()
for slug in ("shuzi-fenshen-jizhu", "sep-licensing-guideline", "trademark-system-filing-forms"):
    m = re.search(r'<h[23][^>]*><a href="[^"]*' + slug, ni)
    if m:
        s = m.start() - 300
        print("=== NAJIE_CARD", slug, repr(ni[max(0, s):m.start() + 700])[:1100])
