#!/usr/bin/env python3
import re, os, json, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261223-mili-trademark-rules-pending"
PAGE = f"{REPO}/mili/blog/{SLUG}.html"
MD = f"/Users/ziganghe/wiki/digital-employees/articles/{SLUG}.md"

t = open(PAGE, encoding="utf-8").read()
print("bytes", os.path.getsize(PAGE))
print("h1", len(re.findall(r"<h1", t)))
lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
print("ld", len(lds), end=" ")
types = []
for b in lds:
    try:
        o = json.loads(b)
        types.append(o.get("@type"))
    except Exception as e:
        types.append("BAD:" + str(e)[:60])
print(types)
print("breadcrumb ok:", "BreadcrumbList" in str(types), "article ok:", "Article" in str(types) or "BlogPosting" in str(types))
print("type:", re.search(r"<title>(.*?)</title>", t, re.S).group(1)[:120])
m = re.search(r'<meta name="description" content="(.*?)"', t, re.S)
print("desc:", (m.group(1)[:160] if m else "NONE"), "len", len(m.group(1)) if m else 0)
ogimg = re.search(r'<meta property="og:image" content="(.*?)"', t, re.S)
print("og:image:", ogimg.group(1) if ogimg else "NONE")
print("og:type:", bool(re.search(r'og:type', t)), "og:site_name:", bool(re.search(r'og:site_name', t)),
      "keywords:", bool(re.search(r'name="keywords"', t)), "tw:title:", bool(re.search(r'twitter:title', t)),
      "tw:image:", bool(re.search(r'twitter:image', t)))
canon = re.search(r'<link rel="canonical" href="(.*?)"', t)
ogurl = re.search(r'<meta property="og:url" content="(.*?)"', t)
print("canonical:", canon.group(1) if canon else "NONE", "| og:url:", ogurl.group(1) if ogurl else "NONE")
print("h2", len(re.findall(r"<h2", t)), "h3", len(re.findall(r"<h3", t)), "table", t.count("<table"))
print("stars(**) count excl masks:", len(re.findall(r"\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", t))))
print("bare table rows:", len(re.findall(r"<p>\s*\|", t)))
print("frontmatter leak:", re.findall(r"<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]", t)[:5],
      "raw hr:", len(re.findall(r"<p>\s*-{3,}\s*</p>", t)))
print("style inline:", "<style>" in t, "| ext css:", "/style.css" in t)
body = t[t.find("<body"):]
print("body stars:", body.count("**"))
print("schema.org count:", t.count("https://schema.org"), "| masked ***:", t.count("https://***"))

# md containment
if os.path.exists(MD):
    md = open(MD, encoding="utf-8").read()
    if md.startswith("---"):
        md = re.split(r"\n---\s*\n", md, 1)[1] if re.match(r"---\s*\n.*?\n---", md, re.S) else md
        parts = re.split(r"\n---\s*\n", open(MD, encoding="utf-8").read(), 1)
        md = parts[1] if len(parts) > 1 else md
    def norm(s):
        s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
        s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
        s = re.sub(r"<[^>]+>", " ", s)
        s = s.replace("&gt;", ">").replace("&amp;", "&").replace("&nbsp;", " ")
        return s
    # md side
    lines = []
    for ln in md.split("\n"):
        ls = ln.strip()
        if not ls: continue
        if ls.startswith("#"): continue
        if ls.startswith("<!--") or ls.startswith("-->"): continue
        if re.fullmatch(r"-{3,}", ls): continue
        if re.fullmatch(r"\*\*[^*]{1,30}\*\*", ls) and not ls.endswith(("。", "！", "？")): continue
        if re.match(r"^[一二三四五六七八九十]、", ls): continue
        lines.append(ls)
    md_txt = "\n".join(lines)
    def stripall(s):
        s = re.sub(r"[*`|>#\[\]()「」『』【】“”\"':：]", "", s)
        s = re.sub(r"-{3,}", "", s)
        s = re.sub(r"^\d+\.\s*", "", s, flags=re.M)
        s = re.sub(r"\s+", "", s)
        return s
    md_n = stripall(md_txt)
    art = re.search(r"<article.*?</article>", body, re.S)
    pg = norm(art.group(0) if art else body)
    pg_n = stripall(pg)
    # remove byline variants
    for s in ["何自刚|知识产权律师|爱普纳杰·觅里·纳杰", "北京纳杰知识产权代理有限公司何自刚", "北京觅理律师事务所何自刚"]:
        md_n = md_n.replace(s, ""); pg_n = pg_n.replace(s, "")
    print("md_len", len(md_n), "pg_len", len(pg_n), "contained", md_n in pg_n)
    if md_n not in pg_n:
        for i, ch in enumerate(md_n):
            if i >= len(pg_n) or pg_n[i] != ch:
                print("diff_at", i, repr(md_n[max(0,i-30):i+30]), "||", repr(pg_n[max(0,i-30):i+30]))
                break
else:
    print("MD missing", MD)

# site-inbox duplicate check
si = f"{REPO}/site-inbox/{SLUG}.html"
pub = f"{REPO}/mili/blog/{SLUG}.html"
if os.path.exists(si):
    print("site-inbox dup identical:", open(si,'rb').read() == open(pub,'rb').read(), os.path.getsize(si))
else:
    print("site-inbox dup: none")

# articles.json top6 page-exists
a = json.load(open(f"{REPO}/articles.json"))
a = a if isinstance(a, list) else a["articles"]
print("articles.json n=", len(a))
top = a[:6]
for x in top:
    u = x["url"] if isinstance(x, dict) else x
    f = os.path.join(REPO, u.lstrip("/"))
    print("  top:", u, os.path.exists(f), (x.get("date") if isinstance(x,dict) else ""))
missing = 0
for x in a:
    u = x["url"] if isinstance(x, dict) else x
    if not os.path.exists(os.path.join(REPO, u.lstrip("/"))):
        missing += 1
print("articles.json missing pages:", missing)
