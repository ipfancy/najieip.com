#!/usr/bin/env python3
"""2026-12-19 i18n 成品校验（本地）：结构 / 数字保真（按语言）/ CJK / meta 长度"""
import json, os, re

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261214-mili-exhibition-novelty"
BRAND = "mili"
FAIL = []
CHECKS = 0

NUM_EN = ["Article 22", "Article 24", "Article 33", "Article 38", "Article 45",
          "six months", "two months", "September 20", "three days", "three months",
          "Bureau International des Expositions", "square metres"]
NUM_FR = ["article 22", "article 24", "article 33", "article 38", "Article 45",
          "six mois", "deux mois", "20 septembre", "trois jours", "trois mois",
          "Bureau international des expositions", "mètres carrés"]

for lang, nums in (("en", NUM_EN), ("fr", NUM_FR)):
    p = os.path.join(REPO, f"{lang}/blog/{SLUG}-{lang}.html")
    CHECKS += 1
    if not os.path.exists(p):
        FAIL.append(f"{lang} page missing"); continue
    t = open(p, encoding="utf-8").read()
    body = t[t.find("<body"):]
    CHECKS += 1
    if t.count("<h1") != 1: FAIL.append(f"{lang} h1={t.count('<h1')}")
    CHECKS += 1
    if t.count("<h2") != 4: FAIL.append(f"{lang} h2={t.count('<h2')}")
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    CHECKS += 1
    if len(lds) != 2: FAIL.append(f"{lang} ld={len(lds)}")
    for i, s in enumerate(lds):
        CHECKS += 1
        try:
            json.loads(s)
        except Exception as e:
            FAIL.append(f"{lang} ld{i} json fail {e}")
    CHECKS += 1
    if t.count("https://schema.org") != len(lds): FAIL.append(f"{lang} schema.org={t.count('https://schema.org')}")
    CHECKS += 1
    if "https://***" in t: FAIL.append(f"{lang} masked schema.org")
    CHECKS += 1
    if not (t.count('og:image') == 1 and t.count('twitter:card') == 1): FAIL.append(f"{lang} og/twitter missing")
    CHECKS += 1
    if not all(h in t for h in ('hreflang="zh-CN"', 'hreflang="en"', 'hreflang="fr"', 'hreflang="x-default"')):
        FAIL.append(f"{lang} hreflang incomplete")
    no_langbar = re.sub(r'<div class="lang-bar">.*?</div>', '', t, flags=re.S)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", no_langbar))
    CHECKS += 1
    if cjk != 0: FAIL.append(f"{lang} CJK leak {cjk}")
    for n in nums:
        CHECKS += 1
        if n not in t: FAIL.append(f"{lang} number missing: {n}")
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    d = desc.group(1) if desc else ""
    CHECKS += 1
    if len(d) < 100: FAIL.append(f"{lang} desc len {len(d)}")
    title = re.search(r"<title>(.*?)</title>", t).group(1)
    CHECKS += 1
    if d.lower()[:60] == title.lower()[:60]: FAIL.append(f"{lang} desc repeats title")
    CHECKS += 1
    if "**" in body: FAIL.append(f"{lang} markdown stars leaked")
    CHECKS += 1
    if "&quot;" in re.sub(r'<[^>]+>', ' ', body): FAIL.append(f"{lang} &quot; in body text")

for lang in ("en", "fr"):
    idx = open(os.path.join(REPO, f"{lang}/blog/index.html"), encoding="utf-8").read()
    CHECKS += 1
    if idx.count(f"{SLUG}-{lang}.html") < 1: FAIL.append(f"{lang} index card missing")

zh = open(os.path.join(REPO, BRAND, "blog", f"{SLUG}.html"), encoding="utf-8").read()
vals = re.findall(r'hreflang="([^"]+)"', zh)
CHECKS += 1
if sorted(vals) != sorted(["zh-CN", "en", "fr", "x-default"]): FAIL.append(f"zh hreflang {vals}")
sm = open(os.path.join(REPO, "sitemap.xml"), encoding="utf-8").read()
for u in (f"https://najieip.com/en/blog/{SLUG}-en.html", f"https://najieip.com/fr/blog/{SLUG}-fr.html"):
    CHECKS += 1
    if u not in sm: FAIL.append(f"sitemap missing {u}")
print(f"CHECKS={CHECKS} FAILURES={len(FAIL)}")
for f in FAIL:
    print("FAIL:", f)
