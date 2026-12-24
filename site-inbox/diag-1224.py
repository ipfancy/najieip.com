import re, os, json, subprocess, hashlib

REPO = "/Users/ziganghe/wiki/najieip-verify"
MD = "/Users/ziganghe/wiki/digital-employees/articles"

def read(p):
    return open(p, encoding="utf-8").read()

def strip_fm(md):
    if md.startswith("---"):
        body = md.split("\n---", 1)[1]
        return re.sub(r"^\n+", "", body)
    return md

def page_checks(path):
    t = read(path)
    body = t[t.find("<body"):]
    ld = t.count('application/ld+json')
    types = re.findall(r'"@type":\s*"([^"]+)"', t)
    h1 = len(re.findall(r"<h1[^>]*>", t))
    ogimg = "og:image" in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    ti = re.search(r"<title>(.*?)</title>", t, re.S)
    title = ti.group(1) if ti else ""
    stars = len(re.findall(r"[0-9*]\*{2}", body))
    stars += len(re.findall(r"\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", body)))
    rawtable = len(re.findall(r"<p>\s*\|", body))
    schema = t.count("https://schema.org")
    return dict(size=os.path.getsize(path), h1=h1, ld=ld, types=types, ogimg=ogimg,
                desc=desc[:60], desclen=len(desc), title=title[:50],
                stars=stars, rawtable=rawtable, schema=schema,
                desc_dup=bool(desc and title and desc.strip() == title.replace(" — 纳杰觅理","").strip()))

def md_check(slug, page_path):
    t = read(page_path)
    art = re.search(r"<article.*?</article>", t, re.S)
    if not art:
        return "NO_ARTICLE"
    pg = art.group(0)
    pg = re.sub(r"<h[1-6].*?</h[1-6]>", " ", pg, flags=re.S)
    pg = re.sub(r"<script.*?</script>", " ", pg, flags=re.S)
    pg = re.sub(r"<[^>]+>", " ", pg)
    mdp = os.path.join(MD, slug + ".md")
    if not os.path.exists(mdp):
        return "NO_MD"
    md = strip_fm(read(mdp))
    normchars = "|#*`>:-–—“”\"'’ \t\n　」「『』【】()（）…"
    def norm(s):
        s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
        s = re.sub(r"[0-9]\*{2,}[0-9.]*", " ", s)
        out = []
        for ln in s.split("\n"):
            l = ln.strip()
            if not l:
                continue
            if l.startswith("##") or l.startswith("# "):
                continue
            if re.match(r"^[一二三四五六七八九十]、", l):
                continue
            if re.match(r"^\*\*[^*\n]{1,30}\*\*$", l) and not l.rstrip("*").endswith(("。","！","？")):
                continue
            if re.match(r"^-{3,}$", l):
                continue
            out.append(l)
        s = " ".join(out)
        s = re.sub(r"^\d+\.\s+", " ", s)
        for ch in normchars:
            s = s.replace(ch, "")
        return re.sub(r"\s+", "", s)
    a, b = norm(md), norm(pg)
    return dict(contained=a in b, len_md=len(a), len_pg=len(b), diff_at=next((i for i in range(min(len(a),len(b))) if a[i]!=b[i]), -1))

TODAY = "20261224"
cands = []
for root, dirs, files in os.walk(os.path.join(REPO)):
    if "/.git" in root: continue
    for f in files:
        if f.startswith(TODAY) and f.endswith(".html"):
            cands.append(os.path.join(root, f))

print("=== TODAY PAGES ===")
for p in sorted(cands):
    print(os.path.relpath(p, REPO), page_checks(p))
    slug = os.path.basename(p)[:-5]
    print("   md:", md_check(slug, p))

print("=== FAQ PAGES (04b724a) ===")
for f in ["najie/blog/faq-trademark-renewal.html","najie/blog/faq-annual-fee-overdue.html","najie/blog/faq-overseas-search.html"]:
    p = os.path.join(REPO, f)
    if os.path.exists(p):
        print(f, page_checks(p))

print("=== INDEX CARDS ===")
mili = read(os.path.join(REPO, "mili/blog/index.html"))
main = read(os.path.join(REPO, "blog/index.html"))
najie = read(os.path.join(REPO, "najie/blog/index.html"))
for slug in ["20261224-mili-employee-loan-5000w","20261223-mili-trademark-rules-pending"]:
    print(slug, "mili:", len(re.findall(r'<h[23][^>]*><a href="[^"]*'+slug, mili)),
          "main:", len(re.findall(r'<h[23][^>]*><a href="[^"]*'+slug, main)),
          "najie:", len(re.findall(r'<h[23][^>]*><a href="[^"]*'+slug, najie)))
for slug in ["faq-trademark-renewal","faq-annual-fee-overdue","faq-overseas-search"]:
    print("FAQ", slug, "najie:", len(re.findall(r'<h[23][^>]*><a href="[^"]*'+slug, najie)),
          "main:", len(re.findall(r'<h[23][^>]*><a href="[^"]*'+slug, main)))

print("=== ARTICLES.JSON ===")
aj = json.load(open(os.path.join(REPO, "articles.json")))
arts = aj if isinstance(aj, list) else aj["articles"]
print("count", len(arts))
bad = []
for i, a in enumerate(arts):
    u = a.get("url","")
    fp = os.path.join(REPO, u.lstrip("/"))
    if not os.path.exists(fp):
        bad.append((i+1, u))
print("no-page entries:", len(bad), "first6:", [a.get("url") for a in arts[:6]])
print("first6 all exist:", all(os.path.exists(os.path.join(REPO, a.get("url","").lstrip("/"))) for a in arts[:6]))

print("=== site-inbox dup check ===")
si = os.path.join(REPO, "site-inbox/20261224-mili-employee-loan-5000w.html")
pub = os.path.join(REPO, "mili/blog/20261224-mili-employee-loan-5000w.html")
if os.path.exists(si) and os.path.exists(pub):
    print("dup identical:", hashlib.md5(read(si).encode()).hexdigest() == hashlib.md5(read(pub).encode()).hexdigest())
print("newest 8 articles.json urls:", [a.get("url") for a in sorted(arts, key=lambda x: x.get("date",""), reverse=True)[:8]])

print("=== sitemap loc ===")
sm = read(os.path.join(REPO, "sitemap.xml"))
print("locs", sm.count("<loc>"), "employee-loan in sitemap:", "20261224-mili-employee-loan-5000w" in sm,
      "faqs:", [s for s in ["faq-trademark-renewal","faq-annual-fee-overdue","faq-overseas-search"] if s in sm])
