#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SiteOps 2026-11-28 夜班诊断：近 2 日文章五段巡检"""
import os, re, json, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
BRANDS = ["mili", "najie", "aipunajie"]

# 近 2 日候选文章页（文件名 -> 品牌）
targets = [
    ("mili", "20261128-mili-tcm-folk-prescription.html"),
    ("mili", "20261128-mili-ip-asset-securitization-15plan.html"),
]
# 自动补：近 2 日新入库文件
out = subprocess.run(["git", "log", "--since=2.days", "--name-only", "--diff-filter=AM",
                      "--format=", "--", "*/blog/*.html"],
                     cwd=REPO, capture_output=True, text=True).stdout
for line in out.splitlines():
    line = line.strip()
    if not line or line.endswith("index.html"):
        continue
    parts = line.split("/")
    if len(parts) == 3 and parts[0] in BRANDS:
        t = (parts[0], parts[2])
        if t not in targets and re.match(r"^2026\d{4}", parts[2]):
            targets.append(t)

print("=== TARGETS ===")
for b, f in targets:
    print(b, f)

def six_items(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    body = t[t.find("<body"):] if "<body" in t else t
    art = body
    m = re.search(r"<article.*?</article>", body, re.S)
    if m:
        art = m.group(0)
    h1 = len(re.findall(r"<h1[ >]", t))
    ld = t.count('application/ld+json')
    ogimg = 'og:image' in t
    md = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = md.group(1) if md else ""
    ti = re.search(r"<title>(.*?)</title>", t, re.S)
    title = ti.group(1) if ti else ""
    dup = desc.strip() and (desc.strip() in title or title.split(" — ")[0].strip() in desc.strip())
    stars = len(re.findall(r"[^0-9*]\*\*", art))
    baretable = len(re.findall(r"<p>\s*\|", art))
    style = ("<style>" in t) or ('/style.css' in t)
    h2 = len(re.findall(r"<h2[ >]", t))
    can = re.search(r'<link rel="canonical" href="([^"]*)"', t)
    return dict(size=os.path.getsize(path), h1=h1, h2=h2, ld=ld, ogimg=ogimg,
                desc_len=len(desc), desc_dup=bool(dup), stars=stars,
                baretable=baretable, style=style, canonical=(can.group(1) if can else "NONE"))

print("\n=== PAGE SIX ITEMS ===")
issues = []
for b, f in targets:
    p = os.path.join(REPO, b, "blog", f)
    if not os.path.exists(p):
        print("MISSING", b, f)
        issues.append(("missing_page", b, f))
        continue
    d = six_items(p)
    flags = []
    if d["h1"] != 1: flags.append("h1=%d" % d["h1"])
    if d["ld"] < 2: flags.append("ld=%d" % d["ld"])
    if not d["ogimg"]: flags.append("no-og:image")
    if d["desc_dup"]: flags.append("desc-dup")
    if d["stars"]: flags.append("stars=%d" % d["stars"])
    if d["baretable"]: flags.append("baretable=%d" % d["baretable"])
    if not d["style"]: flags.append("no-style")
    exp_can = "/%s/blog/%s" % (b, f)
    if not d["canonical"].endswith(exp_can): flags.append("canonical=%s" % d["canonical"])
    print("%-6s %-58s %6dB h1=%d h2=%d ld=%d og=%d %s" % (b, f, d["size"], d["h1"], d["h2"],
          d["ld"], 1 if d["ogimg"] else 0, "OK" if not flags else "FLAGS:" + ",".join(flags)))
    if flags:
        issues.append(("page", b, f, flags))

print("\n=== INDEX CARDS ===")
idx_main = os.path.join(REPO, "blog", "index.html")
main_t = open(idx_main, encoding="utf-8").read()
for b, f in targets:
    slug = f[:-5]
    # brand index
    bi_path = os.path.join(REPO, b, "blog", "index.html")
    bi = open(bi_path, encoding="utf-8").read() if os.path.exists(bi_path) else ""
    n_brand = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), bi))
    n_main = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), main_t))
    print("%-6s %-58s brand=%d main=%d" % (b, slug, n_brand, n_main))
    if n_brand == 0: issues.append(("no_brand_card", b, slug))
    if n_main == 0: issues.append(("no_main_card", b, slug))

print("\n=== ARTICLES.JSON TOP6 ===")
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
arts = aj["articles"] if isinstance(aj, dict) else aj
top6 = arts[:6]
bad = 0
for a in top6:
    u = a.get("url", "")
    rel = u.lstrip("/")
    ok = os.path.exists(os.path.join(REPO, rel))
    if not ok: bad += 1
    print(("OK  " if ok else "404 ") + u + "  " + str(a.get("title", ""))[:30])
print("total=%d  top6_missing=%d" % (len(arts), bad))
if bad: issues.append(("articles_top6_missing", bad))

print("\n=== ISSUES ===")
for i in issues:
    print(i)
print("ISSUE_COUNT=%d" % len(issues))
