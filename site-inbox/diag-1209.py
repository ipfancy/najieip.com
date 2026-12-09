#!/usr/bin/env python3
"""SiteOps 2026-12-09 夜检：近3日文章 五段判据"""
import os, re, json, subprocess, glob

REPO = "/Users/ziganghe/wiki/najieip-verify"
ARTS = "/Users/ziganghe/wiki/digital-employees/articles"

recent = []
for d in ("blog", "mili/blog", "najie/blog", "aipunajie/blog"):
    p = os.path.join(REPO, d)
    if not os.path.isdir(p):
        continue
    for fn in sorted(os.listdir(p)):
        if not fn.endswith(".html") or fn == "index.html":
            continue
        fp = os.path.join(p, fn)
        mt = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%ci", "--", fp],
                            capture_output=True, text=True).stdout.strip()
        if mt[:10] >= "2026-12-07":
            recent.append((d, fn, mt[:10], fp))

print("=== RECENT PAGES (%d) ===" % len(recent))
issues = []

def textify(s):
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "").replace("&gt;", "").replace("&lt;", "")
    s = re.sub(r"[\s“”\"'’「」『』【】:：|>]+", "", s)
    s = re.sub(r"-{3,}", "", s)
    s = s.replace("*", "")
    return s

def strip_fm(md):
    if md.startswith("---"):
        parts = md.split("\n---", 1)
        if len(parts) > 1:
            return re.sub(r"^\n+", "", parts[1])
    return md

def md_norm(md):
    body = strip_fm(md)
    lines = []
    for ln in body.split("\n"):
        s = ln.strip()
        if not s: continue
        if s.startswith("<!--") or s.startswith("#"): continue
        if s.startswith("---") or s == "|": continue
        if re.match(r"^\|?\s*:?-{2,}", s): continue
        if re.match(r"^[一二三四五六七八九十]、", s) and len(s) < 40: continue
        if re.match(r"^\*\*[^*\n]{1,30}\*\*$", s) and len(s) <= 34: continue
        s = re.sub(r"^\d+\.\s+", "", s)
        lines.append(s)
    return textify("\n".join(lines))

for d, fn, mt, fp in recent:
    t = open(fp, encoding="utf-8").read()
    brand = d.split("/")[0]
    slug = fn[:-5]
    h1 = len(re.findall(r"<h1[ >]", t))
    ld = t.count('application/ld+json')
    ogimg = 'og:image' in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    title_m = re.search(r"<title>(.*?)</title>", t, re.S)
    title = re.sub(r"\s*—.*$", "", title_m.group(1)).strip() if title_m else ""
    dupdesc = desc.strip() == title.strip() or (len(desc) < 40 and desc[:20] in title)
    stars = len(re.findall(r"(?<![0-9*])\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", t)))
    baretab = len(re.findall(r"<p>\s*\|", t))
    six = "OK" if (h1 == 1 and ld >= 2 and ogimg and not dupdesc and stars == 0 and baretab == 0) else "DEFECT"
    # md contained
    mdp = os.path.join(ARTS, slug + ".md")
    mdok = "n/a"
    if os.path.exists(mdp):
        md = open(mdp, encoding="utf-8").read()
        a = t.find("<article")
        b = t.find("</article>") + 10 if a > 0 else -1
        seg = t[a:b] if a > 0 and b > 0 else t[t.find("<body"):]
        pg = textify(seg)
        mdn = md_norm(md)
        mdok = "True" if mdn and mdn[:200] in pg and mdn[-120:] in pg else "False(%d/%d)" % (len(mdn), len(pg))
    # cards
    brand_idx = os.path.join(REPO, brand, "blog", "index.html")
    bcard = 0
    if os.path.exists(brand_idx):
        bcard = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', open(brand_idx, encoding="utf-8").read()))
    mcard = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', open(os.path.join(REPO, "blog/index.html"), encoding="utf-8").read()))
    aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
    ajl = aj if isinstance(aj, list) else aj.get("articles", [])
    ajhit = sum(1 for x in ajl if slug in str(x.get("url", "")))
    print("%-14s %-58s %s h1=%d ld=%d og=%s desc=%d dup=%s **=%d tab=%d SIX=%s md=%s | bcard=%d mcard=%d aj=%d" % (
        d, slug, mt, h1, ld, ogimg, len(desc), dupdesc, stars, baretab, six, mdok, bcard, mcard, ajhit))
    if six != "OK" or mdok.startswith("False") or bcard != 1 or mcard != 1:
        issues.append((brand, slug, six, mdok, bcard, mcard))

print("\n=== TOP6 articles.json ===")
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
ajl = sorted(aj if isinstance(aj, list) else aj.get("articles", []), key=lambda x: str(x.get("date", "")), reverse=True)
for x in ajl[:6]:
    u = str(x.get("url", ""))
    fp2 = os.path.join(REPO, u.lstrip("/"))
    print("%s exists=%s %s" % (x.get("date"), os.path.exists(fp2), u))

print("\n=== ISSUES ===")
for i in issues: print(i)
print("total issues", len(issues))
