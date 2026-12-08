#!/usr/bin/env python3
# SiteOps 每日巡检 2026-12-08 夜班
import json, os, re, subprocess

REPO = "/Users/ziganghe/wiki/najieip-verify"
PUB = os.path.expanduser("~/wiki/digital-employees/articles/.published.json")

raw = json.load(open(PUB))
items = raw if isinstance(raw, list) else raw.get("published", [])
print("published.json top-level:", type(raw).__name__, "n=", len(items))
print("keys sample:", list(items[-1].keys()) if items else None)

BRANDS = ("mili", "najie", "aipunajie")
recent = items[-6:]
for e in recent:
    print("---")
    print(json.dumps(e, ensure_ascii=False)[:300])

def find_slug(e):
    for k in ("slug", "id", "stem", "file"):
        v = e.get(k)
        if v:
            return os.path.basename(str(v)).replace(".html", "").replace(".md", "")
    p = e.get("path") or e.get("source") or ""
    return os.path.basename(str(p)).replace(".html", "").replace(".md", "")

# index contents
def load(p):
    return open(os.path.join(REPO, p), encoding="utf-8").read()

idx = {
    "main": load("blog/index.html"),
    "mili": load("mili/blog/index.html"),
    "najie": load("najie/blog/index.html"),
    "aipunajie": load("aipunajie/blog/index.html"),
}
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
ajl = aj if isinstance(aj, list) else aj.get("articles", [])
aj_urls = [a.get("url", "") for a in ajl]
print("\narticles.json n=", len(ajl), "top6=", [a.get("url") for a in ajl[:6]])

# six-point check for pages modified recently
def six(t):
    ld = len(re.findall(r'application/ld\+json', t))
    h1 = len(re.findall(r'<h1[\s>]', t))
    ogimg = 'og:image' in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    ti = re.search(r'<title>(.*?)</title>', t, re.S)
    title = ti.group(1) if ti else ""
    body = t[t.find('<body'):]
    stars = len(re.findall(r'\*\*', body))
    baretab = len(re.findall(r'<p>\s*\|', body))
    return dict(ld=ld, h1=h1, ogimg=ogimg, desclen=len(desc), desc_dup=desc.strip()[:20] == title.strip()[:20],
                stars=stars, baretable=baretab)

print("\n=== RECENT PAGES & CARDS ===")
for e in recent:
    slug = find_slug(e)
    if not slug:
        print("!! cannot derive slug:", e); continue
    where = []
    for b in BRANDS:
        p = os.path.join(REPO, b, "blog", slug + ".html")
        if os.path.exists(p):
            where.append((b, p))
    line = {"slug": slug, "date": str(e.get("published_at"))[:10], "pages": [w[0] for w in where]}
    for b in BRANDS:
        key = b
        t = idx[key]
        line["card_" + key] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))
    line["card_main"] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), idx["main"]))
    line["in_articles_json"] = any(slug in u for u in aj_urls)
    print(json.dumps(line, ensure_ascii=False))
    for b, p in where:
        t = open(p, encoding="utf-8").read()
        print("   ", b, "size", os.path.getsize(p), six(t))
