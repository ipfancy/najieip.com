#!/usr/bin/env python3
import os, re, json

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUGS = ["20261212-najie-priority-claim-by-claim", "20261212-najie-pre-review-vs-priority-review",
         "20261212-mili-administrative-review-time-limit"]
fails = []

aj = json.load(open(os.path.join(REPO, "articles.json")))
lst = aj if isinstance(aj, list) else aj.get("articles", [])
print("articles.json:", len(lst))
for i, e in enumerate(lst[:6]):
    u = e.get("url", "")
    p = os.path.join(REPO, u.lstrip("/"))
    ok = os.path.exists(p)
    print(f"  top{i+1} {'OK ' if ok else 'MISS'} {u}")
    if not ok:
        fails.append("homepage_top6_missing:" + u)

for idx, is_main in (("blog/index.html", True), ("najie/blog/index.html", False), ("mili/blog/index.html", False)):
    t = open(os.path.join(REPO, idx), encoding="utf-8").read()
    op, cl = t.count("<div"), t.count("</div>")
    print(f"{idx}: cards={len(re.findall(r'<div class=\"article-card\">', t))} div={op}/{cl} balance={op-cl} stars={t.count('**')}")
    if op - cl != 0:
        fails.append(f"div_unbalanced:{idx}:{op-cl}")
    for s in SLUGS:
        n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(s), t))
        if n != 1:
            fails.append(f"card_count:{idx}:{s}:{n}")
    mal = len([1 for m in re.finditer(r'<div class="article-card">', t)
               if not t[m.end():m.end()+200].lstrip().startswith("<h2><a href=")])
    print("  malformed:", mal)
    if mal:
        fails.append(f"malformed:{idx}:{mal}")

# page six-item check
for rel in ["mili/blog/20261212-mili-administrative-review-time-limit.html",
            "najie/blog/20261212-najie-priority-claim-by-claim.html",
            "najie/blog/20261212-najie-pre-review-vs-priority-review.html"]:
    t = open(os.path.join(REPO, rel), encoding="utf-8").read()
    h1 = len(re.findall(r"<h1[\s>]", t)); ld = t.count("application/ld+json")
    ogimg = 'property="og:image"' in t
    desc = re.search(r'<meta name="description" content="([^"]*)"', t).group(1)
    title = re.search(r"<title>(.*?)</title>", t, re.S).group(1)
    stars = re.sub(r"[0-9]\*{2,}[0-9.]*", "", t).count("**")
    pipe = len(re.findall(r"<p>\s*\|", t))
    okd = len(desc) > 80 and desc[:15] != title[:15]
    print(f"{rel[-50:]}: h1={h1} ld={ld} ogimg={ogimg} desc={len(desc)} real={okd} stars={stars} pipe={pipe}")
    if not (h1 == 1 and ld >= 2 and ogimg and okd and stars == 0 and pipe == 0):
        fails.append("page_six:" + rel)

print("\nFAILS:", fails if fails else "NONE")
