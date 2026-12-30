#!/usr/bin/env python3
import os, re, json, subprocess, glob

REPO = os.path.expanduser("~/wiki/najieip-verify")
BRANDS = ["mili", "najie", "aipunajie"]

def cart(path, slug):
    t = open(path, encoding="utf-8").read()
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t)), t

# 1. article pages touched in last 2 days (git)
out = subprocess.run(["git", "-C", REPO, "log", "--since=2.days", "--name-only",
                      "--diff-filter=AM", "--format="], capture_output=True, text=True).stdout
pages = sorted(set(l.strip() for l in out.splitlines()
                   if re.match(r'^(mili|najie|aipunajie)/blog/.+\.html$', l.strip())
                   and not l.strip().endswith("/index.html")))

print("PAGES_TOUCHED_2D:", len(pages))
for p in pages:
    print("  -", p)

# 2. six checks
print("\n=== SIX CHECKS ===")
for p in pages:
    slug = os.path.basename(p)[:-5]
    brand = p.split("/")[0]
    fp = os.path.join(REPO, p)
    t = open(fp, encoding="utf-8").read()
    h1 = len(re.findall(r"<h1[\s>]", t))
    ld = t.count("application/ld+json")
    ogimg = "og:image" in t
    twcard = re.search(r'name="twitter:card" content="([^"]+)"', t)
    desc = re.search(r'name="description" content="([^"]*)"', t)
    title = re.search(r"<title>(.*?)</title>", t, re.S)
    dt = desc.group(1) if desc else ""
    tt = title.group(1) if title else ""
    repeat = bool(dt) and (dt.strip()[:20] in tt or tt.strip()[:20] in dt)
    stars = len(re.findall(r'[^0-9*]\*\*', re.sub(r'[0-9]\*{2,}[0-9.]*', '', t)))
    baretab = len(re.findall(r'<p>\|', t))
    frontm = len(re.findall(r'<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]', t))
    print(f"{slug[:52]:54s} size={os.path.getsize(fp):6d} h1={h1} ld={ld} ogimg={ogimg} tw={twcard.group(1) if twcard else None} descRep={repeat} descLen={len(dt)} stars={stars} baretab={baretab} fm={frontm}")

# 3. index cards
print("\n=== INDEX CARDS ===")
main_idx = os.path.join(REPO, "blog/index.html")
for p in pages:
    slug = os.path.basename(p)[:-5]
    brand = p.split("/")[0]
    bidx = os.path.join(REPO, brand, "blog/index.html")
    mb, _ = cart(main_idx, slug)
    bb, _ = cart(bidx, slug) if os.path.exists(bidx) else (-1, "")
    own = cart(os.path.join(REPO, p), slug)[0]
    print(f"{slug[:52]:54s} brand({brand})={bb} main={mb}")

# 4. articles.json
print("\n=== ARTICLES.JSON ===")
aj_p = os.path.join(REPO, "articles.json")
aj = json.load(open(aj_p, encoding="utf-8"))
arts = aj if isinstance(aj, list) else aj["articles"]
print("total:", len(arts))
slugs = [os.path.basename(p)[:-5] for p in pages]
for s in slugs:
    hits = [i for i, a in enumerate(arts) if s in a.get("url", "")]
    print(f"{s[:52]:54s} in_articles_json={hits}")
print("top6:", [(a.get("url"), a.get("date")) for a in arts[:6]])
print("top6 exist:", [(a.get("url"), os.path.exists(os.path.join(REPO, a.get("url","").lstrip("/")))) for a in arts[:6]])

# 5. feed
print("\n=== FEED ===")
fp = os.path.join(REPO, "feed.xml")
if os.path.exists(fp):
    f = open(fp, encoding="utf-8").read()
    for s in slugs:
        print(f"{s[:52]:54s} in_feed={f.count(s)}")
