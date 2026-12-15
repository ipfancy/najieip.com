#!/usr/bin/env python3
import re, os, json, glob, subprocess, time

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261215-mili-wellknown-crossclass"
MD = "/Users/ziganghe/wiki/digital-employees/articles/published/" + SLUG + ".md"
PAGE = os.path.join(REPO, "mili/blog", SLUG + ".html")
FAIL = []

def norm(s):
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("“", "").replace("”", "").replace('"', "").replace("「", "").replace("」", "")
    s = re.sub(r"^\s*\d+\.\s+", "", s, flags=re.M)
    s = re.sub(r"-{3,}", "", s)
    s = re.sub(r"[:：|]", "", s)
    s = re.sub(r"\s+", "", s)
    return s

t = open(PAGE, encoding="utf-8").read()
b = t[t.find("<article"):t.find("</article>")]
md = open(MD, encoding="utf-8").read()
mdb = md.split("\n---", 1)[1]
mdb = re.sub(r"^\n+", "", mdb)
lines = []
for ln in mdb.split("\n"):
    s = ln.strip()
    if not s: continue
    if s.startswith("#"): continue
    if s.startswith("<!--"): continue
    if re.match(r"^\*?\*?[一二三四五六七八九十]、", s) is None and re.match(r"^\*\*[^*]{1,30}\*\*$", s) and not s.endswith("。"): continue
    lines.append(s)
md_txt = norm(" ".join(lines))
pg_txt = norm(b)
# strip bylines/ disclaimers from both
for x in ["何自刚｜知识产权律师｜爱普纳杰·觅理·纳杰", "本文由AI辅助生成与整理，观点与判断由作者审定。",
          "本文仅代表作者个人观点，不构成法律意见。如需具体案件分析，欢迎联系我们。"]:
    md_txt = md_txt.replace(norm(x), ""); pg_txt = pg_txt.replace(norm(x), "")
print("MD_LEN", len(md_txt), "PAGE_LEN", len(pg_txt))
contained = md_txt in pg_txt or pg_txt == md_txt
print("md_contained", contained)
if not contained:
    for i,(a,bb) in enumerate(zip(md_txt, pg_txt)):
        if a != bb:
            print("DIFF_AT", i, repr(md_txt[max(0,i-40):i+40]), "||", repr(pg_txt[max(0,i-40):i+40])); break
    FAIL.append("md_contained")

# six criteria on pages touched in last 3 days
out = subprocess.run(["git", "-C", REPO, "log", "--since=3.days", "--name-only", "--diff-filter=AM", "--format="],
                     capture_output=True, text=True).stdout
files = sorted(set(f for f in out.split("\n") if re.match(r"(mili|najie|aipunajie)/blog/.+\.html$", f) and not f.endswith("index.html")))
print("RECENT_PAGES", len(files))
for f in files:
    p = os.path.join(REPO, f)
    if not os.path.exists(p): continue
    x = open(p, encoding="utf-8").read()
    h1 = len(re.findall(r"<h1[ >]", x)); ld = x.count("application/ld+json")
    ogimg = "og:image" in x
    m = re.search(r'<meta name="description" content="([^"]*)"', x)
    desc = m.group(1) if m else ""
    ttl = re.search(r"<title>(.*?)</title>", x, re.S)
    tt = ttl.group(1).split(" — ")[0] if ttl else ""
    stars = re.sub(r"[0-9]\*{2,}[0-9.]*", "", x).count("**")
    bare = len(re.findall(r"<p>\s*\|", x))
    probs = []
    if h1 != 1: probs.append(f"h1={h1}")
    if ld < 2: probs.append(f"ld={ld}")
    if not ogimg: probs.append("no-og:image")
    if len(desc) < 40 or desc == tt: probs.append(f"desc={len(desc)}")
    if stars: probs.append(f"stars={stars}")
    if bare: probs.append(f"baretable={bare}")
    print(("  OK   " if not probs else "  DEFECT ") + f, os.path.getsize(p), ",".join(probs))
    if probs: FAIL.append(f + ":" + ",".join(probs))

# cards for today
for idx in ["mili/blog/index.html", "blog/index.html", "feed.xml"]:
    it = open(os.path.join(REPO, idx), encoding="utf-8").read()
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + SLUG, it)) or it.count(SLUG)
    print("CARD", idx, n)
    if n == 0: FAIL.append("card:" + idx)

# articles.json
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
arr = aj if isinstance(aj, list) else aj.get("articles", [])
miss = [e["url"] for e in arr if not os.path.exists(os.path.join(REPO, e["url"].lstrip("/")))]
print("articles.json", len(arr), "missing_pages", len(miss), miss[:3])
top6 = arr[:6]
print("top6_all_have_page", all(os.path.exists(os.path.join(REPO, e["url"].lstrip("/"))) for e in top6))
print("FAILURES", FAIL if FAIL else "NONE")
