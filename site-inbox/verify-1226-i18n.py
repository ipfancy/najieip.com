#!/usr/bin/env python3
"""2026-12-26 i18n 本地校验：EN/FR 页 + 双索引卡 + 中文页 hreflang + sitemap + 数字保真"""
import json, os, re

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261221-mili-ip-enforcement-supervision-three-cards"
ZH = os.path.join(REPO, "mili/blog", SLUG + ".html")
ZH_URL = f"https://najieip.com/mili/blog/{SLUG}.html"
checks = []
fails = []


def ok(name, cond, extra=""):
    checks.append(name)
    if not cond:
        fails.append(f"{name} {extra}")
    print(("PASS " if cond else "FAIL ") + name + (f" [{extra}]" if extra else ""))


for lang in ("en", "fr"):
    p = os.path.join(REPO, f"{lang}/blog/{SLUG}-{lang}.html")
    t = open(p, encoding="utf-8").read()
    ok(f"{lang} exists", os.path.exists(p), f"{len(t.encode())}B")
    ok(f"{lang} h1==1", t.count("<h1") == 1)
    ok(f"{lang} ld==2", t.count("application/ld+json") == 2)
    ok(f"{lang} schema.org==2", t.count("https://schema.org") == 2)
    ok(f"{lang} no ***", "https://***" not in t)
    nb = re.sub(r'<div class="lang-bar">.*?</div>', "", t, flags=re.S)
    ok(f"{lang} CJK==0", len(re.findall(r"[\u4e00-\u9fff]", nb)) == 0, str(len(re.findall(r"[\u4e00-\u9fff]", nb))))
    ok(f"{lang} h2==5", t.count("<h2") == 5, str(t.count("<h2")))
    ok(f"{lang} table==1", t.count("<table") == 1)
    ok(f"{lang} hreflang 4", sorted(set(re.findall(r'hreflang="([^"]+)"', t))) == sorted(["zh-CN", "en", "fr", "x-default"]))
    ok(f"{lang} canonical", f'rel="canonical" href="https://najieip.com/{lang}/blog/{SLUG}-{lang}.html"' in t)
    ok(f"{lang} og:image", f'property="og:image" content="https://najieip.com/img/{SLUG}.png"' in t)
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        json.loads(s)
    ok(f"{lang} ld json loads", True)
    idx = open(os.path.join(REPO, f"{lang}/blog/index.html"), encoding="utf-8").read()
    ok(f"{lang} index has slug", f'{SLUG}-{lang}.html' in idx)
    ok(f"{lang} index card count 34", idx.count('class="article-card"') == 34, str(idx.count('class="article-card"')))

en = open(os.path.join(REPO, f"en/blog/{SLUG}-en.html"), encoding="utf-8").read()
fr = open(os.path.join(REPO, f"fr/blog/{SLUG}-fr.html"), encoding="utf-8").read()
for tok in ["Article 557", "Article 559(2)", "Article 113", "Article 110(3)", "Article 117",
            "Article 141", "Article 145", "Article 8", "12309", "132", "80", "10 specialised",
            "within three days", "nine months", "October 2026", "January 2021", "November 2026"]:
    ok("EN num " + tok, tok in en)
for tok in ["articles 557", "559, deuxième alinéa", "article 113", "article 110", "article 117",
            "article 141", "article 145", "article 8", "12309", "132", "80", "10 bases",
            "trois jours", "neuf mois", "octobre 2026", "janvier 2021", "novembre 2026"]:
    ok("FR num " + tok, tok in fr)

zh = open(ZH, encoding="utf-8").read()
ok("zh hreflang 4", sorted(re.findall(r'hreflang="([^"]+)"', zh)) == sorted(["zh-CN", "en", "fr", "x-default"]))
ok("zh canonical intact", f'rel="canonical" href="{ZH_URL}"' in zh)
sm = open(os.path.join(REPO, "sitemap.xml"), encoding="utf-8").read()
ok("sitemap has en", f"https://najieip.com/en/blog/{SLUG}-en.html" in sm)
ok("sitemap has fr", f"https://najieip.com/fr/blog/{SLUG}-fr.html" in sm)
ok("sitemap loc 516", sm.count("<loc>") == 516, str(sm.count("<loc>")))
print(f"CHECKS={len(checks)} FAILURES={len(fails)}")
for f in fails:
    print("  !", f)
