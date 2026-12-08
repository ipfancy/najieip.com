#!/usr/bin/env python3
# 2026-12-08 夜班 本地结构终验
import re, os, json, xml.etree.ElementTree as ET
REPO = "/Users/ziganghe/wiki/najieip-verify"
S07 = "20261207-mili-patent-legitimate-source-defense"
S08 = "20261208-mili-corporate-veil-piercing"
fails = []
def cnt(t, pat): return len(re.findall(pat, t))
def get(p): return open(os.path.join(REPO, p), encoding="utf-8").read()

for cur, bak in (("mili/blog/index.html", "/tmp/mili_idx.bak"), ("blog/index.html", "/tmp/main_idx.bak")):
    t, b = get(cur), open(bak, encoding="utf-8").read()
    o, c = cnt(t, r"<div\b"), cnt(t, r"</div>")
    ob, cb = cnt(b, r"<div\b"), cnt(b, r"</div>")
    print(cur, "div", o, c, "delta", o - ob, c - cb, "cards", cnt(b, r'article-card'), '->', cnt(t, r'article-card'))
    if o - ob != c - cb: fails.append(cur + " div delta asymmetric")
    if cnt(b, r"<p>\s*\*\*") or "**" in t: fails.append(cur + " stars")

for p, slug in (("mili/blog/index.html", S07), ("blog/index.html", S07), ("blog/index.html", S08)):
    t = get(p)
    n = cnt(t, r'<h[23][^>]*><a href="[^"]*' + re.escape(slug))
    print("card", p, slug[:20], n)
    if n != 1: fails.append("card count %s %s=%d" % (p, slug, n))

# 日期降序（仅插入点附近）
t = get("blog/index.html")
for s, e, b in [(m.start(), m.end(), m.group(0)) for m in re.finditer(r'<div class="article-card">(?:(?!<div class="article-card">).)*?</div>\s*</div>|<div class="article-card">(?:(?!<div class="article-card">).)*?</p>\s*</div>', t, re.S)][:8]:
    d = re.search(r'(\d{4}-\d{2}-\d{2})', b)
    print("  main top date", d.group(1) if d else None)

aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
lst = aj if isinstance(aj, list) else aj["articles"]
print("articles.json n", len(lst), "top3", [a["url"] for a in lst[:3]])
if lst[0]["url"].find(S08) < 0 or lst[1]["url"].find(S07) < 0: fails.append("articles.json order")
for a in lst[:6]:
    fp = os.path.join(REPO, a["url"].lstrip("/"))
    if not os.path.exists(fp): fails.append("top6 missing page " + a["url"])

try:
    root = ET.parse(os.path.join(REPO, "feed.xml")).getroot()
    items = root.findall(".//item")
    print("feed items", len(items), "first", items[0].findtext("link"), "|", items[0].findtext("pubDate"))
    if S07 not in items[0].findtext("link"): fails.append("feed first item wrong")
except Exception as e:
    fails.append("feed parse " + str(e))

p7 = get("mili/blog/" + S07 + ".html")
print("1207 page", len(p7.encode()), "B ld", cnt(p7, r"application/ld\+json"), "h1", cnt(p7, r"<h1[\s>]"), "ogimg", "og:image" in p7)
print("FAILS:", fails if fails else "NONE")
