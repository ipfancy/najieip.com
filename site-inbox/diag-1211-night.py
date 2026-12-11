#!/usr/bin/env python3
# SiteOps 1211 夜检：五段巡检（页面存在 / 六项+正文 / 品牌卡 / 主卡 / articles.json top6）
import os, re, json, subprocess, datetime

REPO = "/Users/ziganghe/wiki/najieip-verify"
ART = "/Users/ziganghe/wiki/digital-employees/articles"
TODAY = datetime.date.today()

def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()

print("HEAD", sh(f"cd {REPO} && git rev-parse --short HEAD"),
      "ORIGIN", sh(f"cd {REPO} && git rev-parse --short origin/main"),
      "DIRTY", len(sh(f"cd {REPO} && git status --porcelain")))

# 1) 近 3 日 md 新文（去渠道副本后缀）
mds = []
for f in os.listdir(ART):
    if not f.endswith(".md"): continue
    p = os.path.join(ART, f)
    mt = datetime.date.fromtimestamp(os.path.getmtime(p))
    if mt < TODAY - datetime.timedelta(days=3): continue
    if re.search(r"_(zhihu|toutiao|bilibili|weibo|sohu|baijiahao)\.md$", f): continue
    if not re.match(r"^2026\d{4}", f): continue
    mds.append((f, mt.isoformat(), os.path.getsize(p)))
mds.sort()
print("\n== RECENT MD ==")
for m in mds: print(m)

# 2) 页面存在性：按 slug 在三品牌目录找
def find_page(stem):
    for b in ("mili", "najie", "aipunajie"):
        p = os.path.join(REPO, b, "blog", stem + ".html")
        if os.path.exists(p): return b, p
    for d in ("blog",):
        p = os.path.join(REPO, d, stem + ".html")
        if os.path.exists(p): return "main", p
    return None, None

main_idx = open(os.path.join(REPO, "blog/index.html"), encoding="utf-8").read()
idxs = {b: open(os.path.join(REPO, b, "blog/index.html"), encoding="utf-8").read() for b in ("mili", "najie", "aipunajie")}
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
aj = aj if isinstance(aj, list) else aj.get("articles", [])
aj_urls = [a.get("url", "") for a in aj]

print("\n== PAGE / SIX / CARDS ==")
locs = []
for f, mt, sz in mds:
    stem = f[:-3]
    b, p = find_page(stem)
    if not p:
        print(f"{stem}: NO-PAGE")
        continue
    t = open(p, encoding="utf-8").read()
    h1 = len(re.findall(r"<h1[ >]", t))
    ld = len(re.findall(r'application/ld\+json', t))
    ogimg = 'og:image' in t
    md = re.search(r'<meta name="description" content="([^"]*)"', t)
    mdesc = md.group(1) if md else ""
    title = re.search(r"<title>(.*?)</title>", t)
    title = title.group(1) if title else ""
    drep = bool(mdesc) and (mdesc.strip()[:20] in title or title.strip()[:20] in mdesc)
    stars = len(re.findall(r"\*\*", t))
    rawtbl = len(re.findall(r"<p>\s*\|", t))
    brand_card = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(stem), idxs.get(b, "")))
    main_card = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(stem), main_idx))
    aj_hit = any(stem in u for u in aj_urls)
    print(f"{stem} [{b}] bytes={os.path.getsize(p)} h1={h1} ld={ld} ogimg={ogimg} drep={drep} stars={stars} rawtbl={rawtbl} brand_card={brand_card} main_card={main_card} aj={aj_hit}")
    locs.append((stem, b, p))

print("\n== articles.json top6 ==")
for i, a in enumerate(aj[:6]):
    u = a.get("url", "")
    fp = os.path.join(REPO, u.lstrip("/"))
    print(i + 1, a.get("date", "")[:10], u, "EXISTS" if os.path.exists(fp) else "MISSING-PAGE")

print("\nAJ_TOTAL", len(aj))
print("MAIN_CARDS", len(re.findall(r'<div class="article-card">', main_idx)))
