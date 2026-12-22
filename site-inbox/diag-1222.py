#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SiteOps 每日巡检 diag 2026-12-22 (evening)"""
import os, re, json, glob, subprocess, time

REPO = os.path.expanduser("~/wiki/najieip-verify")
MD_DIR = os.path.expanduser("~/wiki/digital-employees/articles")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

main_idx = open(os.path.join(REPO, "blog/index.html"), encoding="utf-8").read()
brand_idx = {}
for b in ("mili", "najie", "aipunajie"):
    p = os.path.join(REPO, b, "blog/index.html")
    brand_idx[b] = open(p, encoding="utf-8").read() if os.path.exists(p) else ""

def card_hits(t, slug):
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

def strip_fm(md):
    if md.startswith("---"):
        parts = md.split("\n---", 1)
        if len(parts) > 1:
            return re.sub(r"^\n+", "", parts[1])
    return md

def norm_md(md):
    md = strip_fm(md)
    lines = []
    for ln in md.split("\n"):
        s = ln.strip()
        if s.startswith("#"):
            continue
        if re.match(r"^\*\*[^*\n]{1,40}\*\*$", s) and len(s) < 60:
            continue
        if re.match(r"^[一二三四五六七八九十]+、", s) and len(s) < 40:
            continue
        if s.startswith("<!--") or s.startswith("---"):
            continue
        lines.append(s)
    s = "\n".join(lines)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"^\|\s*:?-{2,}.*$", "", s, flags=re.M)
    s = re.sub(r"^:?-{2,}:?(\s*\|\s*:?-{2,}:?)*\s*\|?\s*$", "", s, flags=re.M)
    s = re.sub(r"^\d+\.\s+", "", s, flags=re.M)
    s = s.replace("**", "").replace("*", "")
    for ch in "\"“”'‘’「」『』【】`>—-":
        s = s.replace(ch, "")
    s = s.replace("|", "").replace(":", "").replace("·", "")
    s = re.sub(r"\s+", "", s)
    return s

def norm_page(html):
    b = html[html.find("<body"):] if "<body" in html else html
    m = re.search(r"<article.*?</article>", b, flags=re.S)
    if m:
        b = m.group(0)
    b = re.sub(r"<script.*?</script>", " ", b, flags=re.S)
    b = re.sub(r"<style.*?</style>", " ", b, flags=re.S)
    b = re.sub(r"<h[1-6].*?</h[1-6]>", " ", b, flags=re.S)
    b = re.sub(r"<[^>]+>", " ", b)
    for ch in "\"“”'‘’「」『』【】`>—-":
        b = b.replace(ch, "")
    b = b.replace("|", "").replace(":", "").replace("·", "")
    b = re.sub(r"\s+", "", b)
    return b

print("=== 近3日品牌博客文章页体检 ===")
recent = []
for b in ("mili", "najie", "aipunajie"):
    d = os.path.join(REPO, b, "blog")
    for f in sorted(glob.glob(os.path.join(d, "*.html")), key=os.path.getmtime, reverse=True)[:8]:
        fn = os.path.basename(f)
        if fn == "index.html":
            continue
        mm = re.match(r"^(\d{8})", fn)
        if mm and mm.group(1) >= "20261220":
            recent.append((b, fn, f))

for b, fn, f in recent:
    t = open(f, encoding="utf-8").read()
    slug = fn[:-5]
    sz = os.path.getsize(f)
    h1 = len(re.findall(r"<h1[ >]", t))
    ld = t.count("application/ld+json")
    ogimg = "og:image" in t
    mdesc = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = mdesc.group(1) if mdesc else ""
    title = re.search(r"<title>(.*?)</title>", t)
    title = title.group(1) if title else ""
    h1txt = re.search(r"<h1[^>]*>(.*?)</h1>", t, flags=re.S)
    h1t = re.sub(r"<[^>]+>", "", h1txt.group(1)).strip() if h1txt else ""
    dup = bool(desc) and (desc.strip() == h1t.strip() or desc.strip() in title.strip() and len(desc) < 60)
    stars = len(re.findall(r"\*\*", re.sub(r"[0-9*]\*{2,}[0-9.]*", "", t)))
    baretable = len(re.findall(r"<p>\s*\|", t))
    md_p = os.path.join(MD_DIR, slug + ".md")
    contained = "NOMD"
    if os.path.exists(md_p):
        mdt = norm_md(open(md_p, encoding="utf-8").read())
        pgt = norm_page(t)
        contained = "True" if mdt.replace("何自刚知识产权律师爱普纳杰觅理纳杰", "").replace("北京纳杰知识产权代理有限公司何自刚", "") in pgt.replace("何自刚知识产权律师爱普纳杰觅理纳杰", "").replace("北京纳杰知识产权代理有限公司何自刚", "") else "False(%d vs %d)" % (len(mdt), len(pgt))
    in_main = card_hits(main_idx, slug)
    in_brand = card_hits(brand_idx[b], slug) if brand_idx[b] else -1
    print(f"{b}/{fn}")
    print(f"  {sz}B h1={h1} ld={ld} ogimg={ogimg} desc={len(desc)} dup={dup} stars={stars} baretable={baretable} md={contained}")
    print(f"  main_cards={in_main} brand_cards={in_brand}")

print("\n=== articles.json 首页 top6 曝光检查 ===")
aj = os.path.join(REPO, "articles.json")
d = json.load(open(aj, encoding="utf-8"))
arts = d if isinstance(d, list) else d.get("articles", [])
print("total", len(arts))
for a in arts[:6]:
    url = a.get("url", "")
    fp = os.path.join(REPO, url.lstrip("/"))
    print(("OK " if os.path.exists(fp) else "404 "), url, a.get("date", ""))

print("\n=== sitemap / feed 最新1条 ===")
sm = open(os.path.join(REPO, "sitemap.xml"), encoding="utf-8").read()
locs = re.findall(r"<loc>(.*?)</loc>", sm)
print("sitemap locs", len(locs), "| today:", [l for l in locs if "20261222" in l])
feed = open(os.path.join(REPO, "feed.xml"), encoding="utf-8").read()
print("feed has today:", "20261222-mili-platform-takedown-15days" in feed)
