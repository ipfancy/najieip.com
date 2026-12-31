#!/usr/bin/env python3
"""SiteOps 2026-12-31 夜班：五段巡检（页面存在 → 六项+正文包含 → 品牌卡 → 主卡 → articles.json 前6）"""
import os, re, json, subprocess, glob

REPO = "/Users/ziganghe/wiki/najieip-verify"
BRANDS = ["mili", "najie", "aipunajie"]

STAGE = ["20261231", "20261230", "20261229", "20261228", "20261227"]

def find_page(slug_stem):
    """slug_stem like 20261231-mili-trademark-law-version or 20261231-..."""
    hits = []
    for b in BRANDS:
        for p in glob.glob(os.path.join(REPO, b, "blog", "*.html")):
            fn = os.path.basename(p)
            if fn == "index.html":
                continue
            if fn.startswith(slug_stem) or slug_stem in fn:
                hits.append((b, p))
    return hits

def txt(h):
    return h

def textify(s):
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return s

def norm(s):
    s = s.replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<").replace("&nbsp;", " ")
    s = re.sub(r"[“”\"'‘’「」『』【】\[\]:：*|#\-\s]", "", s)
    return s

def check_page(path, html):
    issues = []
    body = html[html.find("<body"):] if "<body" in html else html
    h1 = len(re.findall(r"<h1[ >]", html))
    ld = len(re.findall(r'application/ld\+json', html))
    ogimg = "og:image" in html
    md = re.search(r'<meta name="description" content="([^"]*)"', html)
    desc = md.group(1) if md else ""
    ttag = re.search(r"<title>(.*?)</title>", html, flags=re.S)
    title = ttag.group(1).strip() if ttag else ""
    if h1 != 1: issues.append(f"h1={h1}")
    if ld < 2: issues.append(f"ld={ld}")
    if not ogimg: issues.append("no-ogimage")
    if desc and title and desc.strip() == title.strip(): issues.append("desc=title")
    if len(desc) < 60: issues.append(f"desc-short({len(desc)})")
    # markdown star leak, exclude patent-number masks
    bstar = re.sub(r"[0-9*]\*{2,}[0-9.]*", "", body)
    if "**" in bstar: issues.append("**leak")
    if re.search(r"<p>\s*\|.*\|\s*</p>", body): issues.append("raw-md-table")
    # frontmatter leak
    if re.findall(r"<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]", body): issues.append("fm-leak")
    if re.search(r"<p>\s*-{3,}\s*</p>", body): issues.append("hr-p-leak")
    # JSON-LD parse
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, flags=re.S):
        try: json.loads(blk)
        except Exception as e: issues.append(f"ld-json-bad:{str(e)[:30]}")
    # canonical vs landing dir
    return issues, desc, title

def card_count(idx_path, slug):
    if not os.path.exists(idx_path): return -1
    t = open(idx_path, encoding="utf-8").read()
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

def main():
    report = []
    # gather recent pages by file mtime from git log names? use brand dirs date prefix
    recent = []
    for b in BRANDS:
        for p in sorted(glob.glob(os.path.join(REPO, b, "blog", "*.html"))):
            fn = os.path.basename(p)
            if fn == "index.html": continue
            if re.match(r"^2026(12(2[7-9]|3[01]))", fn):
                recent.append((b, p, fn))
    print("=== recent pages (12-27..12-31) ===")
    for b, p, fn in recent:
        slug = fn[:-5]
        html = open(p, encoding="utf-8").read()
        issues, desc, title = check_page(p, html)
        mc = card_count(os.path.join(REPO, b, "blog", "index.html"), slug)
        mainc = card_count(os.path.join(REPO, "blog", "index.html"), slug)
        # md contained
        mdpath = os.path.join("/Users/ziganghe/wiki/digital-employees/articles", slug + ".md")
        mdflag = "md-missing"
        if os.path.exists(mdpath):
            md = open(mdpath, encoding="utf-8").read()
            if md.startswith("---"):
                md = md.split("\n---", 1)[1]
            art = re.search(r"<article.*?</article>", html, flags=re.S)
            pg = art.group(0) if art else html
            pg = re.sub(r"<h[1-6].*?</h[1-6]>", " ", pg, flags=re.S)
            pg = re.sub(r"<figure.*?</figure>", " ", pg, flags=re.S)
            mdflag = "contained" if norm(md) in norm(textify(pg)) else "NOT-CONTAINED"
        print(f"{b} | {fn} | len={len(html)}B | issues={issues} | brandcard={mc} maincard={mainc} | {mdflag}")
        print(f"    desc[{len(desc)}]={desc[:70]}")
    # articles.json top6
    aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
    arr = aj if isinstance(aj, list) else aj.get("articles", [])
    print("\n=== articles.json ===")
    print("total:", len(arr))
    print("top6:")
    for i, e in enumerate(arr[:6], 1):
        u = e.get("url", "")
        rel = u.lstrip("/")
        exists = os.path.exists(os.path.join(REPO, rel))
        print(f"  {i}. {e.get('date')} {u} exists={exists}")
    # guard check
    print("\n=== guard ===")
    g = subprocess.run(["python3", os.path.join(REPO, "site-inbox/guard-0918-articles-json.py"), "--check"],
                       capture_output=True, text=True)
    print(g.stdout.strip()[-800:], g.stderr.strip()[-300:])
    # site-inbox duplicate check for today
    print("\n=== site-inbox dup check ===")
    for p in sorted(glob.glob(os.path.join(REPO, "site-inbox/2026*.html")))[-5:]:
        fn = os.path.basename(p)
        a = open(p, "rb").read()
        for b in BRANDS:
            q = os.path.join(REPO, b, "blog", fn)
            if os.path.exists(q):
                bq = open(q, "rb").read()
                print(fn, b, "identical" if a == bq else f"diff({len(a)} vs {len(bq)})")

main()
