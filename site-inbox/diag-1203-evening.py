#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SiteOps 每日巡检：近 3 日文章页 + 品牌索引 + 主索引 + articles.json 五段检查"""
import os, re, json, glob, datetime

REPO = os.path.expanduser("~/wiki/najieip-verify")
ART = os.path.expanduser("~/wiki/digital-employees/articles")

def read(p):
    return open(p, encoding="utf-8", errors="replace").read()

# 1. 近 3 日文件
today = datetime.date(2026, 12, 3)
recent = []
for brand in ("mili", "najie", "aipunajie"):
    for f in glob.glob(os.path.join(REPO, brand, "blog", "*.html")):
        fn = os.path.basename(f)
        if fn == "index.html":
            continue
        m = re.match(r"(\d{8})", fn)
        if not m:
            continue
        try:
            d = datetime.datetime.strptime(m.group(1), "%Y%m%d").date()
        except Exception:
            continue
        if (today - d).days <= 3:
            recent.append((brand, fn, f, d))

recent.sort(key=lambda x: x[3], reverse=True)
print("=== RECENT PAGES (<=3d) ===")
idx = {
    "mili": read(os.path.join(REPO, "mili/blog/index.html")),
    "najie": read(os.path.join(REPO, "najie/blog/index.html")),
    "aipunajie": read(os.path.join(REPO, "aipunajie/blog/index.html")) if os.path.exists(os.path.join(REPO, "aipunajie/blog/index.html")) else "",
}
mainidx = read(os.path.join(REPO, "blog/index.html"))

def count_cards(t, slug):
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

for brand, fn, path, d in recent:
    slug = fn[:-5]
    t = read(path)
    h1 = len(re.findall(r"<h1", t))
    ld = t.count("application/ld+json")
    ogimg = "og:image" in t
    mdpath = os.path.join(ART, slug + ".md")
    md_ok = os.path.exists(mdpath)
    # description
    md_ = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = md_.group(1) if md_ else ""
    title = re.search(r"<title>(.*?)</title>", t, re.S)
    tit = title.group(1) if title else ""
    stars = len(re.findall(r"(?<![0-9*])\*\*", t))
    raws = len(re.findall(r"<p>\s*\|", t))
    bcard = count_cards(idx.get(brand, ""), slug)
    mcard = count_cards(mainidx, slug)
    print(f"{brand}/{fn} {os.path.getsize(path)}B h1={h1} ld={ld} og={ogimg} stars={stars} rawtab={raws} brandcard={bcard} maincard={mcard} md={md_ok} desc_len={len(desc)} dupe_desc={desc[:25]==re.sub('&amp;','&',tit)[:25]}")
    # 正文包含断言
    if md_ok:
        md = read(mdpath)
        body = md.split("\n---", 1)[1] if "\n---" in md else md
        body = re.sub(r"^\n+", "", body)
        def norm(s):
            s = re.sub(r"^#.*$", "", s, flags=re.M)
            s = re.sub(r"^\*\*[^*\n]{1,30}\*\*$", "", s, flags=re.M)
            s = re.sub(r"^\s*\d+\.\s+", "", s, flags=re.M)
            s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
            s = re.sub(r"^---+$", "", s, flags=re.M)
            s = re.sub(r"\|", "", s); s = re.sub(r"-{3,}", "", s)
            s = re.sub(r"[“”\"'’「」『』【】:：*]", "", s)
            s = re.sub(r"\s+", "", s)
            return s
        mn = norm(body)
        art = re.search(r"<article.*?</article>", t, re.S)
        pg = art.group(0) if art else t
        pg = re.sub(r"<script.*?</script>", " ", pg, flags=re.S)
        pg = re.sub(r"<h[1-6].*?</h[1-6]>", " ", pg, flags=re.S)
        pn = norm(re.sub(r"<[^>]+>", " ", pg))
        print(f"   md_contained={mn in pn} mdlen={len(mn)} pg_art_len={len(pn)} md_missing={len(mn)-len(pn)}")

# 2. articles.json 前 6
ap = os.path.join(REPO, "articles.json")
try:
    d = json.load(open(ap, encoding="utf-8"))
    arr = d if isinstance(d, list) else d.get("articles", [])
    print("=== ARTICLES.JSON top6 (total %d) ===" % len(arr))
    bad = 0
    for e in arr[:6]:
        u = e.get("url", "")
        loc = os.path.join(REPO, u.lstrip("/"))
        ok = os.path.exists(loc)
        if not ok: bad += 1
        print(("OK " if ok else "MISS") + " " + u)
    print("top6_missing=%d" % bad)
except Exception as ex:
    print("articles.json ERROR", ex)

# 3. sitemap count
sm = read(os.path.join(REPO, "sitemap.xml"))
print("sitemap loc =", sm.count("<loc>"))
