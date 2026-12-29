#!/usr/bin/env python3
"""SiteOps 每日巡检 diag 2026-12-29: 页面存在 -> 六项+正文 -> 品牌卡 -> 主卡 -> articles.json top6"""
import json, os, re

REPO = os.path.expanduser("~/wiki/najieip-verify")
SLUGS = [
    ("20261226-mili-ai-layoff-defamation", "mili"),
    ("20261227-mili-livestream-trademark", "mili"),
    ("20261228-mili-expired-patent-marking", "mili"),
    ("20261229-mili-trademark-pledge-online", "mili"),
]

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

main_idx = read(os.path.join(REPO, "blog/index.html"))
idx = {b: read(os.path.join(REPO, b, "blog/index.html")) for b in ("mili", "najie")}
aj = json.loads(read(os.path.join(REPO, "articles.json")))
if not isinstance(aj, list):
    aj = aj.get("articles", [])

def cardcount(t, slug):
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

for slug, brand in SLUGS:
    p = os.path.join(REPO, brand, "blog", slug + ".html")
    print("=" * 70)
    if not os.path.exists(p):
        # look for it elsewhere
        found = []
        for alt in ("mili", "najie", "aipunajie"):
            q = os.path.join(REPO, alt, "blog", slug + ".html")
            if os.path.exists(q):
                found.append(alt)
        print(f"{slug}: NO PAGE at {brand} (found elsewhere: {found})")
        continue
    t = read(p)
    size = os.path.getsize(p)
    h1 = len(re.findall(r"<h1[ >]", t))
    ld = len(re.findall(r'application/ld\+json', t))
    ogimg = 'og:image' in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    title_m = re.search(r"<title>(.*?)</title>", t, re.S)
    title = title_m.group(1) if title_m else ""
    stars = len(re.findall(r'[0-9*]\*\*', t))
    rawstars = t.count("**")
    raws = re.findall(r'<p>\s*\|', t)
    tables = t.count("<table")
    print(f"{slug}: size={size} h1={h1} ld={ld} ogimg={ogimg} stars={rawstars} rawtbl={len(raws)} tables={tables}")
    print(f"  desc[{len(desc)}]={desc[:110]}")
    print(f"  title={title[:70]}")
    dup = (desc.strip() == re.sub(r"\s*—.*$", "", title).strip())
    print(f"  desc_is_title_dup={dup}")
    # leak markers
    leaks = re.findall(r'<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]', t)
    print(f"  frontmatter_leak={len(leaks)} dashed_p={len(re.findall(r'<p>\s*-{3,}\s*</p>', t))}")
    # md containment
    md = os.path.expanduser(f"~/wiki/digital-employees/articles/{slug}.md")
    if os.path.exists(md):
        mdt = read(md)
        body = mdt.split("\n---", 1)[1] if "\n---" in mdt else mdt
        body = re.sub(r"^\n+", "", body)
        lines = []
        for ln in body.split("\n"):
            s = ln.strip()
            if not s or s.startswith("<!--") or s.startswith("# ") or s.startswith("## ") or s.startswith("---"):
                continue
            if re.match(r"^\*\*[^*\n]{1,30}\*\*$", s) or re.match(r"^[一二三四五六七八九十]、", s):
                continue
            lines.append(s)
        def norm(s):
            s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
            s = re.sub(r"<[^>]+>", " ", s)
            s = s.replace("&gt;", ">").replace("&amp;", "&").replace("&nbsp;", " ")
            s = re.sub(r"^\d+\.\s+", "", s)
            s = re.sub(r"[|*#>`\"'“”‘’「」『』【】:：\-—]", " ", s)
            s = re.sub(r"\s+", "", s)
            return s
        md_norm = norm(" ".join(lines))
        pg = t[t.find("<body"):]
        pg = re.sub(r"<script.*?</script>", " ", pg, flags=re.S)
        pg_norm = norm(pg)
        print(f"  md_contained={md_norm in pg_norm} md_len={len(md_norm)} pg_len={len(pg_norm)}")
    else:
        print("  NO MD SOURCE")
    print(f"  brand_card({brand})={cardcount(idx[brand], slug)} main_card={cardcount(main_idx, slug)}")
    pos = next((i for i, a in enumerate(aj, 1) if slug in json.dumps(a, ensure_ascii=False)), None)
    print(f"  articles.json_pos={pos}")

print("=" * 70)
print(f"articles.json total={len(aj)}")
top6 = aj[:6]
missing = [a.get("url") for a in top6 if not os.path.exists(os.path.join(REPO, a.get("url", "").lstrip("/")))]
print(f"top6_missing_pages={missing}")
