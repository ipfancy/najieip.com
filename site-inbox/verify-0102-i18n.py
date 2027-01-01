#!/usr/bin/env python3
"""2027-01-02 i18n 本地验证：页面结构 + 索引卡 + sitemap + 中文页 hreflang + 数字保真"""
import json, os, re

R = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261231-mili-trademark-law-version"
ZH = os.path.join(R, "mili/blog", f"{SLUG}.html")
EN = os.path.join(R, "en/blog", f"{SLUG}-en.html")
FR = os.path.join(R, "fr/blog", f"{SLUG}-fr.html")
fails = []


def chk(cond, label):
    print(("PASS " if cond else "FAIL ") + label)
    if not cond:
        fails.append(label)


for lang, p in (("en", EN), ("fr", FR)):
    t = open(p, encoding="utf-8").read()
    chk(len(t) > 12000, f"[{lang}] size {len(t)}B")
    chk(t.count("<h1") == 1, f"[{lang}] h1==1")
    chk(t.count("<h2>") == 5, f"[{lang}] h2==5 ({t.count('<h2>')})")
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    chk(len(lds) == 2, f"[{lang}] ld blocks == 2")
    ok = True
    for s in lds:
        try:
            json.loads(s)
        except Exception:
            ok = False
    chk(ok, f"[{lang}] ld json parses")
    chk(t.count("https://schema.org") == len(lds), f"[{lang}] schema.org count")
    chk("https://***" not in t, f"[{lang}] no masked schema")
    chk("og:image" in t and f"/img/{SLUG}.png" in t, f"[{lang}] og:image self-hosted")
    chk("twitter:card" in t and "summary_large_image" in t, f"[{lang}] twitter card")
    chk("**" not in t, f"[{lang}] no markdown stars")
    chk(t.count("<table") == 0, f"[{lang}] no tables")
    no_bar = re.sub(r'<div class="lang-bar">.*?</div>', "", t, flags=re.S)
    nzh = len(re.findall(r"[\u4e00-\u9fff]", no_bar))
    chk(nzh == 0, f"[{lang}] zero CJK outside lang-bar ({nzh})")
    chk(re.findall(r'hreflang="([^"]+)"', t) == ["zh-CN", "en", "fr", "x-default"], f"[{lang}] hreflang 4")
    chk(f"{SLUG}-{lang}.html" in open(os.path.join(R, f"{lang}/blog/index.html"), encoding="utf-8").read(),
        f"[{lang}] index card present")

zt = open(ZH, encoding="utf-8").read()
hv = re.findall(r'hreflang="([^"]+)"', zt)
chk(sorted(hv) == sorted(["zh-CN", "en", "fr", "x-default"]), f"[zh] hreflang four ({hv})")
sm = open(os.path.join(R, "sitemap.xml"), encoding="utf-8").read()
chk(f"{SLUG}-en.html" in sm and f"{SLUG}-fr.html" in sm, "[sitemap] both locs present")
chk(sm.count("<loc>") == 529, f"[sitemap] loc count 529 ({sm.count('<loc>')})")
chk(os.path.exists(os.path.join(R, "img", f"{SLUG}.png")), "[img] cover in repo")

# number fidelity
en = open(EN, encoding="utf-8").read()
fr = open(FR, encoding="utf-8").read()
en_tokens = ["22 [2026]", "Article 8", "Article 33", "January 1, 2027", "December 28, 2026",
             "December 30, 2026", "three months", "two months", "2001", "712", "2019", "2026"]
fr_tokens = ["n° 22 [2026]", "1er janvier 2027", "28 décembre 2026", "30 décembre 2026",
             "trois mois", "deux mois", "2001", "712", "2019"]
for tok in en_tokens:
    chk(tok in en, f"[en] token {tok}")
for tok in fr_tokens:
    chk(tok in fr, f"[fr] token {tok}")
# FR article refs allow plural/enumeration forms
for n in ("8", "33", "57"):
    chk(re.search(r"article[s]?\s+(?:[\d, et]+\s)?" + n + r"\b", fr, re.I) is not None, f"[fr] article {n}")

print("\nFAILURES:", fails if fails else "NONE")
