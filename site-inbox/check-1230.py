#!/usr/bin/env python3
import os, re, json

REPO = os.path.expanduser("~/wiki/najieip-verify")
PAGES = [
    "mili/blog/20261229-mili-trademark-pledge-online.html",
    "mili/blog/20261230-mili-dongcheng-branch-opening.html",
    "mili/blog/20261230-mili-trademark-online-system-shutdown.html",
]

def cards(path, slug):
    t = open(path, encoding="utf-8").read()
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

print("=== SIX CHECKS ===")
for p in PAGES:
    slug = os.path.basename(p)[:-5]
    fp = os.path.join(REPO, p)
    if not os.path.exists(fp):
        print(slug, "MISSING PAGE"); continue
    t = open(fp, encoding="utf-8").read()
    h1 = len(re.findall(r"<h1[\s>]", t))
    ld = t.count("application/ld+json")
    ogimg = "og:image" in t
    tw = re.search(r'name="twitter:card" content="([^"]+)"', t)
    desc = re.search(r'name="description" content="([^"]*)"', t)
    title = re.search(r"<title>(.*?)</title>", t, re.S)
    dt = desc.group(1) if desc else ""
    tt = title.group(1) if title else ""
    repeat = bool(dt) and (dt.strip()[:18] in tt or tt.strip()[:18] in dt)
    stars = len(re.findall(r'[^0-9*]\*\*', re.sub(r'[0-9]\*{2,}[0-9.]*', '', t)))
    baretab = len(re.findall(r'<p>\|', t))
    fm = len(re.findall(r'<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]', t))
    ctx = t.count("https://schema.org")
    canon = re.search(r'rel="canonical" href="([^"]+)"', t)
    print(f"{slug}\n   size={os.path.getsize(fp)} h1={h1} ld={ld} schema={ctx} ogimg={ogimg} tw={tw.group(1) if tw else None} descRep={repeat} descLen={len(dt)} stars={stars} baretab={baretab} fm={fm}\n   canonical={canon.group(1) if canon else None}")

print("\n=== INDEX CARDS / ARTICLES.JSON / FEED ===")
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
arts = aj if isinstance(aj, list) else aj["articles"]
feed = open(os.path.join(REPO, "feed.xml"), encoding="utf-8").read() if os.path.exists(os.path.join(REPO, "feed.xml")) else ""
print("articles.json total:", len(arts))
for p in PAGES:
    slug = os.path.basename(p)[:-5]
    brand = p.split("/")[0]
    bb = cards(os.path.join(REPO, brand, "blog/index.html"), slug)
    mb = cards(os.path.join(REPO, "blog/index.html"), slug)
    hits = [i for i, a in enumerate(arts) if slug in a.get("url", "")]
    print(f"{slug[:50]:52s} brandCard={bb} mainCard={mb} ajPos={hits} feed={feed.count(slug)}")
print("top6:")
for a in arts[:6]:
    u = a.get("url", "")
    print("  ", a.get("date"), u, "exists=", os.path.exists(os.path.join(REPO, u.lstrip("/"))), "keys=", list(a.keys()))
