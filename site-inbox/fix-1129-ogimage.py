#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11-29: 把 og/twitter/JSON-LD 封面从通用 assets/og-najie.png 升级为本文专属封面（自托管 img/<slug>.png）"""
import re, shutil, os, json

REPO = "/Users/ziganghe/wiki/najieip-verify"
SRC = "/Users/ziganghe/wiki/digital-employees/articles/cover-20261129-najie-refurbished-bag-trademark-exhaustion.png"
slug = "20261129-najie-refurbished-bag-trademark-exhaustion"
dst = os.path.join(REPO, "img", slug + ".png")
page = os.path.join(REPO, "najie", "blog", slug + ".html")

if not os.path.exists(dst):
    shutil.copy2(SRC, dst)
print("img bytes", os.path.getsize(dst))

new_url = f"https://najieip.com/img/{slug}.png"
t = open(page, encoding="utf-8").read()
old_url = "https://najieip.com/assets/og-najie.png"
n_before = t.count(old_url)
t2 = t.replace(old_url, new_url)
print("replaced", n_before, "->", t2.count(new_url))
open(page, "w", encoding="utf-8").write(t2)

# verify ld json still parses
blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t2, re.S)
for i, b in enumerate(blocks):
    try:
        o = json.loads(b)
        print("ld", i, "ok", o.get("@type"))
    except Exception as e:
        print("ld", i, "FAIL", e)
print("h1", len(re.findall(r"<h1[\s>]", t2)), "ld", t2.count("application/ld+json"),
      "ogimg", "og:image" in t2, "stars", len(re.findall(r"(?<![0-9])\*\*", t2)))
