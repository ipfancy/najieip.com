#!/usr/bin/env python3
"""2026-12-12 i18n 成品校验（本地）：结构 / 数字保真（按语言）/ CJK / meta 长度"""
import json, os, re

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261202-mili-tcm-investigation-ban"
FAIL = []
CHECKS = 0

# 数字保真清单（按语言分别核）
NUM_EN = ["500,000", "5 million", "1 million", "10 million", "50,000", "by a factor of 20", "10 to 20 times",
          "082702J", "Article 14", "Article 29", "Article 80", "No. 57 of 2023", "53 projects",
          "20 investigation teams", "January 1, 2027", "July 1, 2019", "April 15, 2021", "December 21, 2023",
          "Article 59", "Article 36", "Article 56"]
NUM_FR = ["500 000", "5 millions", "1 million", "10 millions", "50 000", "vingt fois", "10 à 20 fois",
          "082702J", "article 14", "article 29", "article 80", "n° 57 de 2023", "53 projets",
          "20 équipes", "1er janvier 2027", "1er juillet 2019", "15 avril 2021", "21 décembre 2023",
          "article 59", "36", "article 56"]


def chk(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAIL.append(msg)


for lang, nums in (("en", NUM_EN), ("fr", NUM_FR)):
    p = os.path.join(REPO, f"{lang}/blog/{SLUG}-{lang}.html")
    chk(os.path.exists(p), f"{lang} page missing")
    if not os.path.exists(p):
        continue
    t = open(p, encoding="utf-8").read()
    body = t[t.find("<body"):]
    chk(t.count("<h1") == 1, f"{lang} h1={t.count('<h1')}")
    chk(t.count("<h2") == 3, f"{lang} h2={t.count('<h2')}")
    chk(t.count("<table") == 2, f"{lang} tables={t.count('<table')}")
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    chk(len(lds) == 2, f"{lang} ld={len(lds)}")
    for i, s in enumerate(lds):
        try:
            json.loads(s)
        except Exception as e:
            chk(False, f"{lang} ld{i} json fail {e}")
    chk(t.count("https://schema.org") == len(lds), f"{lang} schema.org={t.count('https://schema.org')}")
    chk("https://***" not in t, f"{lang} masked schema.org")
    chk(t.count('og:image') == 1 and t.count('twitter:card') == 1, f"{lang} og/twitter missing")
    chk('hreflang="zh-CN"' in t and 'hreflang="en"' in t and 'hreflang="fr"' in t and 'hreflang="x-default"' in t,
        f"{lang} hreflang incomplete")
    no_langbar = re.sub(r'<div class="lang-bar">.*?</div>', '', t, flags=re.S)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", no_langbar))
    chk(cjk == 0, f"{lang} CJK leak {cjk}")
    for n in nums:
        chk(n in t, f"{lang} number missing: {n}")
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    d = desc.group(1) if desc else ""
    chk(len(d) >= 100, f"{lang} desc len {len(d)}")
    title = re.search(r"<title>(.*?)</title>", t).group(1)
    chk(d.lower()[:60] != title.lower()[:60], f"{lang} desc repeats title")
    chk("**" not in body, f"{lang} markdown stars leaked")
    chk("&quot;" not in re.sub(r'<[^>]+>', ' ', body), f"{lang} &quot; in body text")

# 索引卡
for lang in ("en", "fr"):
    idx = open(os.path.join(REPO, f"{lang}/blog/index.html"), encoding="utf-8").read()
    chk(idx.count(f"{SLUG}-{lang}.html") >= 1, f"{lang} index card missing")

# 中文页 hreflang + sitemap
zh = open(os.path.join(REPO, "najie/blog", f"{SLUG}.html"), encoding="utf-8").read()
vals = re.findall(r'hreflang="([^"]+)"', zh)
chk(sorted(vals) == sorted(["zh-CN", "en", "fr", "x-default"]), f"zh hreflang {vals}")
sm = open(os.path.join(REPO, "sitemap.xml"), encoding="utf-8").read()
for u in (f"https://najieip.com/en/blog/{SLUG}-en.html", f"https://najieip.com/fr/blog/{SLUG}-fr.html"):
    chk(u in sm, f"sitemap missing {u}")
print(f"CHECKS={CHECKS} FAILURES={len(FAIL)}")
for f in FAIL:
    print("FAIL:", f)
