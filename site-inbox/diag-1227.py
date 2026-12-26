#!/usr/bin/env python3
"""SiteOps 每日巡检 2026-12-27：五段判据（页面存在→六项+正文→品牌卡→主卡→articles.json）"""
import os, re, json, subprocess, glob

REPO = os.path.expanduser("~/wiki/najieip-verify")
MD_DIR = os.path.expanduser("~/wiki/digital-employees/articles")
TARGETS = [
    ("mili", "20261226-mili-ai-layoff-defamation"),
    ("najie", "20261225-najie-cnipa-706-cleanup"),
    ("mili", "20261224-mili-employee-loan-5000w"),
]

def textify(s):
    s = re.sub(r"<h[1-6][^>]*>.*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<").replace("&quot;", '"').replace("&#x27;", "'")
    for ch in '"“”‘’\'|*:：—-–;；「」『』【】 \t\n\r':
        s = s.replace(ch, "")
    return s

def norm_md(md):
    if "---" in md[:200]:
        md = md.split("\n---", 1)[1]
        md = re.sub(r"^\n+", "", md)
    lines = []
    for ln in md.split("\n"):
        l = ln.strip()
        if not l: continue
        if l.startswith("<!--") or l in ("---",): continue
        if l.startswith("#"): continue
        if re.match(r"^\*\*[^*]{1,30}\*\*$", l) and len(l) < 40 and not l.endswith(("。","！","？")): continue
        if re.match(r"^[一二三四五六七八九十]、", l): continue
        l = re.sub(r"^\d+\.\s+", "", l)
        l = re.sub(r"^[-*]\s+", "", l)
        lines.append(l)
    return textify("\n".join(lines))

res = {"targets": {}, "articles_json": {}, "feed": {}, "sitemap": {}}

for brand, slug in TARGETS:
    p = os.path.join(REPO, brand, "blog", slug + ".html")
    info = {"exists": os.path.exists(p)}
    if info["exists"]:
        t = open(p, encoding="utf-8").read()
        b = t[t.find("<body"):]
        ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
        types = []
        for blk in ld:
            try:
                o = json.loads(blk)
                ar = o if isinstance(o, list) else [o]
                for x in ar:
                    if isinstance(x, dict):
                        ty = x.get("@type")
                        types.append(ty if isinstance(ty, str) else str(ty))
            except Exception as e:
                types.append("BADJSON:" + str(e)[:40])
        h1 = len(re.findall(r"<h1[\s>]", t))
        h2 = len(re.findall(r"<h2[\s>]", t))
        ogimg = bool(re.search(r'property="og:image"', t))
        desc = re.search(r'<meta name="description" content="([^"]*)"', t)
        desc = desc.group(1) if desc else ""
        title = re.search(r"<title>(.*?)</title>", t, re.S)
        title = title.group(1) if title else ""
        stars = re.sub(r"[0-9]\*{2,}[0-9.]*", "", t)
        star_n = stars.count("**")
        baretbl = len(re.findall(r"<p>\s*\|", b))
        info.update({"bytes": os.path.getsize(p), "h1": h1, "h2": h2, "ld": len(ld), "types": types,
                     "og_image": ogimg, "desc_len": len(desc), "desc_eq_title": desc.strip() in title,
                     "stars": star_n, "bare_table": baretbl,
                     "schema_org": t.count("https://schema.org"), "canonical_ok": (f'{brand}/blog/{slug}.html' in (re.search(r'rel="canonical" href="([^"]*)"', t).group(1) if re.search(r'rel="canonical" href="([^"]*)"', t) else ""))})
        # md contained
        md_ok = None
        for cand in (os.path.join(MD_DIR, slug + ".md"),):
            if os.path.exists(cand):
                md = open(cand, encoding="utf-8").read()
                art = re.search(r"<article.*?</article>", b, re.S)
                seg = art.group(0) if art else b
                pg = textify(seg)
                mn = norm_md(md)
                # strip bylines
                for by in ("何自刚|知识产权律师|爱普纳杰·觅理·纳杰", "北京纳杰知识产权代理有限公司何自刚", "何自刚|知识产权律师|纳杰觅理"):
                    pg = pg.replace(textify(by), ""); mn = mn.replace(textify(by), "")
                md_ok = mn in pg if mn else None
                info["md_len"] = len(mn); info["pg_len"] = len(pg)
                if md_ok is False and mn:
                    # find diff point
                    for i in range(min(len(mn), len(pg))):
                        if mn[i] != pg[i]:
                            info["diff_at"] = i; info["md_ctx"] = mn[max(0,i-30):i+40]; info["pg_ctx"] = pg[max(0,i-30):i+40]; break
                    else:
                        info["diff_at"] = min(len(mn), len(pg))
            else:
                md_ok = "no-md"
        info["md_contained"] = md_ok
    # brand index & main index card count
    bi = open(os.path.join(REPO, brand, "blog", "index.html"), encoding="utf-8").read()
    mi = open(os.path.join(REPO, "blog", "index.html"), encoding="utf-8").read()
    info["brand_card"] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), bi))
    info["main_card"] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), mi))
    feed = open(os.path.join(REPO, "feed.xml"), encoding="utf-8").read()
    sm = open(os.path.join(REPO, "sitemap.xml"), encoding="utf-8").read()
    info["in_feed"] = slug in feed
    info["in_sitemap"] = slug in sm
    res["targets"][f"{brand}/{slug}"] = info

# articles.json
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
arts = aj if isinstance(aj, list) else aj.get("articles", [])
missing = []
for a in arts:
    u = a.get("url", "")
    if not u: continue
    fp = os.path.join(REPO, u.lstrip("/"))
    if not os.path.exists(fp):
        missing.append(u)
top6 = arts[:6]
top6_paths = []
for a in top6:
    u = a.get("url", "")
    top6_paths.append((u, os.path.exists(os.path.join(REPO, u.lstrip("/")))))
res["articles_json"] = {"total": len(arts), "missing": len(missing), "missing_sample": missing[:5], "top6": top6_paths}
print(json.dumps(res, ensure_ascii=False, indent=1))
