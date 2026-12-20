#!/usr/bin/env python3
"""12-20 夜检 2：ASCII 引号上下文 + og:image 文件 + md 全文包含"""
import os, re, glob, json

REPO = os.path.expanduser("~/wiki/najieip-verify")
MD = os.path.expanduser("~/wiki/digital-employees/articles")
PAGES = [
    ("najie/blog/20261220-najie-shuzi-fenshen-jizhu.html", "20261220-najie-shuzi-fenshen-jizhu.md"),
    ("najie/blog/20261216-najie-sep-licensing-guideline.html", "20261216-mili-sep-licensing-guideline.md"),
    ("najie/blog/20261216-najie-trademark-system-filing-forms.html", "20261216-mili-trademark-system-filing-forms.md"),
]

for rel, mdf in PAGES:
    t = open(os.path.join(REPO, rel), encoding="utf-8").read()
    m = re.search(r"<article.*?</article>", t, re.S)
    art = m.group(0) if m else ""
    # ascii quote contexts
    ctx = [art[max(0, x.start()-45):x.start()+45].replace("\n", " ") for x in re.finditer(r'"', art)][:6]
    print("=== ", rel, " ascii_quotes:", art.count('"'))
    for c in ctx[:4]:
        print("   ", c)
    print("   og:", re.findall(r'<meta property="og:image"[^>]*>', t), "tw:", re.findall(r'<meta name="twitter:image"[^>]*>', t))
    print("   img_exists:", [os.path.basename(p) for p in glob.glob(os.path.join(REPO, "img", "*")) if "shuzi" in p or "sep-licens" in p or "trademark-filing" in p])
    # md candidates
    cands = glob.glob(os.path.join(MD, "*" + rel.split("/")[-1][:-5].split("-", 1)[1] + "*.md"))
    print("   md_cands:", [os.path.basename(c) for c in cands][:5])
