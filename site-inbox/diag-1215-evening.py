#!/usr/bin/env python3
import re, json, os, glob

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261215-mili-wellknown-crossclass"
PAGE = os.path.join(REPO, "mili/blog", SLUG + ".html")

t = open(PAGE, encoding="utf-8").read()
print("PAGE bytes", os.path.getsize(PAGE), "chars", len(t))
print("h1", len(re.findall(r"<h1[ >]", t)), "h2", len(re.findall(r"<h2[ >]", t)))
print("ld", t.count("application/ld+json"), "og:image", "og:image" in t, "style", ("<style>" in t) or ("/style.css" in t))
m = re.search(r'<meta name="description" content="([^"]*)"', t)
d = m.group(1) if m else ""
print("desc len", len(d), repr(d[:90]))
tt = re.search(r"<title>(.*?)</title>", t, re.S)
print("title", tt.group(1) if tt else None)
print("stars", t.count("**"), "baretable", len(re.findall(r"<p>\s*\|", t)))
print("schema.org", t.count("https://schema.org"), "***", t.count("https://***"))
print("canonical", (re.search(r'<link rel="canonical" href="([^"]+)"', t) or [None, None])[1])

# md containment
md_path = "/Users/ziganghe/wiki/digital-employees/articles/" + SLUG + ".md"
if os.path.exists(md_path):
    md = open(md_path, encoding="utf-8").read()
    body_md = md.split("\n---", 1)[1] if md.startswith("---") else md
    body_md = re.sub(r"^\n+", "", body_md)
    print("md len", len(body_md))
else:
    print("md MISSING", md_path)

# index cards
for idx in ["mili/blog/index.html", "blog/index.html"]:
    it = open(os.path.join(REPO, idx), encoding="utf-8").read()
    hits = re.findall(r'<h[23][^>]*><a href="[^"]*' + SLUG, it)
    print(idx, "cards", len(hits), "slugcount", it.count(SLUG))

# articles.json
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
arr = aj if isinstance(aj, list) else aj.get("articles", [])
print("articles.json total", len(arr))
missing = []
for i, e in enumerate(arr[:8]):
    u = e.get("url", "")
    p = os.path.join(REPO, u.lstrip("/"))
    print("  top", i, u, os.path.exists(p), e.get("date"))
for e in arr:
    u = e.get("url", "")
    if not os.path.exists(os.path.join(REPO, u.lstrip("/"))):
        missing.append(u)
print("missing pages in articles.json:", len(missing), missing[:5])

# feed
for f in ["feed.xml", "mili/feed.xml"]:
    fp = os.path.join(REPO, f)
    if os.path.exists(fp):
        ft = open(fp, encoding="utf-8").read()
        print("feed", f, "has", ft.count(SLUG))

# recent commits diffstat for articles.json
