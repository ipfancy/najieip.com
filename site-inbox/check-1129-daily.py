#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SiteOps 11-29 每日巡检：页面六项 + md 包含 + 双索引卡 + articles.json 前6位"""
import os, re, json, subprocess

REPO = "/Users/ziganghe/wiki/najieip-verify"
MD_DIR = "/Users/ziganghe/wiki/digital-employees/articles"
BLOGS = ["mili", "najie", "aipunajie"]

TARGETS = [
    ("najie", "20261129-najie-refurbished-bag-trademark-exhaustion"),
    ("mili", "20261128-mili-tcm-folk-prescription"),
    ("najie", "20261128-najie-crossborder-data-ip-registration"),
    ("mili", "20261128-mili-ip-asset-securitization-15plan"),
    ("mili", "20261127-mili-pregnant-blood-smuggling"),
]

def strip_fm(md):
    if md.startswith("---"):
        return re.sub(r"^\n+", "", md.split("\n---", 1)[1])
    return md

def norm(s):
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[「」『』【】“”\"'’\-:：*|#>`]", "", s)
    s = re.sub(r"-{3,}", "", s)
    return s

def textify(html):
    h = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    h = re.sub(r"<h[1-6].*?</h[1-6]>", " ", h, flags=re.S)
    h = re.sub(r"<figure.*?</figure>", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return h

BYLINES = [
    "何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰",
    "何自刚|知识产权律师|爱普纳杰·觅理·纳杰",
    "北京纳杰知识产权代理有限公司 何自刚",
]

results = []
for brand, stem in TARGETS:
    path = os.path.join(REPO, brand, "blog", stem + ".html")
    row = {"brand": brand, "slug": stem}
    if not os.path.exists(path):
        row["err"] = "PAGE_MISSING"
        results.append(row); continue
    t = open(path, encoding="utf-8").read()
    row["bytes"] = len(t.encode())
    row["h1"] = len(re.findall(r"<h1[\s>]", t))
    row["ld"] = t.count("application/ld+json")
    row["ogimg"] = "og:image" in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    h1txt = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    h1s = re.sub(r"<[^>]+>", "", h1txt.group(1)).strip() if h1txt else ""
    row["desc_len"] = len(desc)
    row["desc_dup"] = (desc.strip() == h1s.strip()) or (desc[:20] in h1s and len(desc) < 40)
    stars = re.findall(r"(?<![0-9])\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", t))
    row["stars"] = len(stars)
    row["baretable"] = len(re.findall(r"<p>\s*\|", t))
    row["schema_ok"] = t.count("https://schema.org") >= row["ld"] > 0
    # md containment
    mdp = os.path.join(MD_DIR, stem + ".md")
    row["md_contained"] = None
    if os.path.exists(mdp):
        md = strip_fm(open(mdp, encoding="utf-8").read())
        lines = []
        for ln in md.split("\n"):
            s = ln.strip()
            if s.startswith("<!--") or s == "---": continue
            if re.match(r"^#{1,6}\s", s): continue
            if re.match(r"^\*\*[^*\n]{1,30}\*\*$", s): continue
            if re.match(r"^[一二三四五六七八九十]、", s) and len(s) < 30: continue
            if re.match(r"^\d+\.\s+", s): s = re.sub(r"^\d+\.\s+", "", s)
            lines.append(s)
        mds = norm("".join(lines))
        art = re.search(r"<article.*?</article>", t, re.S)
        pgs = norm(textify(art.group(0) if art else t))
        for b in BYLINES:
            mds = mds.replace(norm(b), "")
            pgs = pgs.replace(norm(b), "")
        row["md_contained"] = mds in pgs
        row["md_len"] = len(mds); row["pg_len"] = len(pgs)
    # index cards
    missing = []
    for idx in [os.path.join(REPO, "blog", "index.html")] + [os.path.join(REPO, b, "blog", "index.html") for b in BLOGS]:
        if not os.path.exists(idx): continue
        it = open(idx, encoding="utf-8").read()
        n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(stem), it))
        rel = os.path.relpath(idx, REPO)
        if rel == os.path.join("blog", "index.html") or rel == "blog/index.html":
            if n == 0: missing.append("MAIN")
        else:
            if n == 0: missing.append(rel.split(os.sep)[0])
    row["missing_cards"] = missing
    results.append(row)

print(json.dumps(results, ensure_ascii=False, indent=1))

# articles.json top6 exposure
aj = os.path.join(REPO, "articles.json")
if os.path.exists(aj):
    d = json.load(open(aj, encoding="utf-8"))
    arr = d if isinstance(d, list) else d.get("articles", [])
    print("\n=== articles.json count:", len(arr))
    for i, e in enumerate(arr[:6], 1):
        u = e.get("url", "")
        fn = os.path.join(REPO, u.lstrip("/"))
        print(i, "OK" if os.path.exists(fn) else "MISSING", u)

# stars/star-mask sanity on today's page
