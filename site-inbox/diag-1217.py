#!/usr/bin/env python3
import os, re, json, glob, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
MDDIR = os.path.expanduser("~/wiki/digital-employees/articles/published")
slug = "20261217-mili-fake-invoice-ten-thousand"

# 1. page existence across brands
found = []
for b in ("mili", "najie", "aipunajie"):
    p = os.path.join(REPO, b, "blog", slug + ".html")
    if os.path.exists(p):
        found.append((b, p, os.path.getsize(p)))
print("PAGES:", found)

# 2. six checks + md containment
def textify(h):
    h = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    h = h.replace("&nbsp;", " ").replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<").replace("&quot;", '"').replace("&#x27;", "'")
    h = re.sub(r"[“”\"「」『』【】]", "", h)
    h = re.sub(r"[*]", "", h)
    h = re.sub(r"-{3,}", "", h)
    return re.sub(r"\s+", "", h)

def strip_fm(md):
    if md.startswith("---"):
        body = md.split("\n---", 1)[1]
        return re.sub(r"^\n+", "", body)
    return md

for b, p, sz in found:
    t = open(p, encoding="utf-8").read()
    h1 = len(re.findall(r"<h1[^>]*>", t))
    ld = len(re.findall(r'application/ld\+json', t))
    ldtypes = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            o = json.loads(m.group(1))
            ldtypes.append(o.get("@type"))
        except Exception as e:
            ldtypes.append("ERR:" + str(e)[:40])
    ogimg = "og:image" in t
    mdesc = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = mdesc.group(1) if mdesc else ""
    title = re.search(r"<title>(.*?)</title>", t, re.S)
    title = title.group(1).strip() if title else ""
    stars = len(re.findall(r"(?<![0-9*])\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", t)))
    rawtbl = len(re.findall(r"<p>\s*\|", t))
    canon = re.search(r'<link rel="canonical" href="([^"]*)"', t)
    print(f"[{b}] size={sz} h1={h1} ld={ld} types={ldtypes} ogimg={ogimg} desc_len={len(desc)} desc_echo={desc[:60]==title[:60]} stars={stars} rawtbl={rawtbl} canonical={canon.group(1) if canon else None}")
    # md containment
    mdf = os.path.join(MDDIR, slug + ".md")
    if os.path.exists(mdf):
        md = strip_fm(open(mdf, encoding="utf-8").read())
        # md normalize: drop h1/h2 heading lines and bold-only short heading lines, ol numbers
        mlines = []
        for line in md.split("\n"):
            s = line.strip()
            if not s: continue
            if s.startswith("<!--") or s.startswith("--"): continue
            if re.match(r"^#{1,6}\s+", s): continue
            if re.match(r"^\*\*([^*\n]{1,40})\*\*$", s) and len(s) <= 40 and not s.endswith(("。", "！", "？")):
                continue
            if re.match(r"^[一二三四五六七八九十]、", s) and len(s) <= 30:
                continue
            s = re.sub(r"^\d+\.\s+", "", s)
            mlines.append(s)
        md_norm = textify(" ".join(mlines))
        art = re.search(r"<article.*?</article>", t, re.S)
        pg = art.group(0) if art else t[t.find("<body"):]
        pg = re.sub(r"<h[1-6].*?</h[1-6]>", " ", pg, flags=re.S)
        pg_norm = textify(pg)
        # byline normalize
        for BY in ["何自刚|知识产权律师|爱普纳杰·觅理·纳杰", "北京纳杰知识产权代理有限公司何自刚"]:
            md_norm = md_norm.replace(BY, "")
            pg_norm = pg_norm.replace(BY, "")
        contained = md_norm in pg_norm
        print(f"   MD contained={contained} mdlen={len(md_norm)} pglen={len(pg_norm)}")
    else:
        print("   NO MD FILE", mdf)

# 3/4. indices
MAIN = os.path.join(REPO, "blog", "index.html")
for name, path in [("main", MAIN), ("mili", os.path.join(REPO, "mili/blog/index.html")), ("najie", os.path.join(REPO, "najie/blog/index.html"))]:
    t = open(path, encoding="utf-8").read()
    cards = re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', t)
    print(f"INDEX {name}: cards={len(cards)}")

# 5. articles.json
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
d = aj if isinstance(aj, list) else aj["articles"]
print("articles.json len:", len(d))
hits = [i for i, x in enumerate(d) if slug in x.get("url", "")]
print("articles.json hits:", hits)
print("top6 urls:", [x.get("url") for x in d[:6]])
for u in [x.get("url") for x in d[:6]]:
    f = os.path.join(REPO, u.lstrip("/"))
    print("   exists", os.path.exists(f), u)

# other recent articles (yesterday) check
for s2 in ["20261216-mili-trade-secret-arbitration-evidence"]:
    for name, path in [("main", MAIN), ("mili", os.path.join(REPO, "mili/blog/index.html"))]:
        t = open(path, encoding="utf-8").read()
        print(f"YDAY {name} cards:", len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(s2) + r'[^"]*"', t)))
    print("YDAY page exists:", os.path.exists(os.path.join(REPO, "mili/blog", s2 + ".html")))
# sitemap
sm = open(os.path.join(REPO, "sitemap.xml"), encoding="utf-8").read()
print("sitemap slug:", slug in sm, "loc count:", sm.count("<loc>"))
