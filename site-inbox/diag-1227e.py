#!/usr/bin/env python3
# SiteOps 12-27 晚班：当日新文五段巡检（页面存在→六项+正文包含→品牌卡→主卡→articles.json）
import json, os, re, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
SLUG = "20261227-mili-livestream-trademark"
BRAND = "mili"
page = f"{REPO}/{BRAND}/blog/{SLUG}.html"
md = os.path.expanduser(f"~/wiki/digital-employees/articles/{SLUG}.md")
out = {}

t = open(page, encoding="utf-8").read()
out["size"] = os.path.getsize(page)
out["h1"] = len(re.findall(r"<h1[ >]", t))
out["h2"] = len(re.findall(r"<h2[ >]", t))
out["ld"] = len(re.findall(r'application/ld\+json', t))
out["ogimg"] = "og:image" in t
out["twitter"] = "twitter:card" in t
m = re.search(r'<meta name="description" content="([^"]*)"', t)
out["desc_len"] = len(m.group(1)) if m else 0
out["desc_dup_title"] = (m.group(1).strip() in re.search(r"<title>(.*?)</title>", t, re.S).group(1)) if m else False
out["stars"] = len(re.findall(r"[^0-9*]\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", t)))
out["rawtable"] = len(re.findall(r"<p>\s*\|", t))
out["ld_types"] = re.findall(r'"@type":\s*"([^"]+)"', t)
out["schema_ctx"] = t.count("https://schema.org")
out["star_ctx"] = t.count("https://***")
for i, blk in enumerate(re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)):
    try:
        json.loads(blk)
        out.setdefault("ld_ok", []).append(True)
    except Exception as e:
        out.setdefault("ld_ok", []).append(str(e)[:80])

# md 全文包含判据
if os.path.exists(md):
    raw = open(md, encoding="utf-8").read()
    body = raw.split("\n---", 1)[1] if raw.startswith("---") else raw
    body = re.sub(r"^\n+", "", body)
    lines = []
    for ln in body.split("\n"):
        s = ln.strip()
        if s.startswith("<!--") or s in ("---", ""):
            continue
        if s.startswith("# "):
            continue
        if re.match(r"^\d+\.\s+", s):
            lines.append(re.sub(r"^\d+\.\s+", "", s))
            continue
        lines.append(s)
    md_norm = "".join(lines)
    for ch in " \t*“”\"'「」『』【】:：|-#>":
        md_norm = md_norm.replace(ch, "")
    art = t[t.find("<article"): t.find("</article>")] if "<article" in t else t[t.find("<body"):]
    pg = re.sub(r"<h[1-6][^>]*>.*?</h[1-6]>", " ", art, flags=re.S)
    pg = re.sub(r"<[^>]+>", "", pg)
    for ch in " \t*“”\"'「」『』【】:：|-#>":
        pg = pg.replace(ch, "")
    out["md_len"] = len(md_norm)
    out["pg_len"] = len(pg)
    out["md_contained"] = md_norm in pg
    if not out["md_contained"]:
        for i in range(min(len(md_norm), len(pg))):
            if md_norm[i] != pg[i]:
                out["diff_at"] = i
                out["md_ctx"] = md_norm[max(0, i - 30):i + 30]
                out["pg_ctx"] = pg[max(0, i - 30):i + 30]
                break
else:
    out["md"] = "missing"

# 索引卡
def cardcount(path, slug):
    s = open(path, encoding="utf-8").read()
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + slug, s)), len(re.findall(r'class="article-card"', s))

out["mili_index"] = cardcount(f"{REPO}/{BRAND}/blog/index.html", SLUG)
out["main_index"] = cardcount(f"{REPO}/blog/index.html", SLUG)
out["najie_index_cards"] = len(re.findall(r'class="article-card"', open(f"{REPO}/najie/blog/index.html", encoding="utf-8").read()))

# articles.json
aj = json.load(open(f"{REPO}/articles.json", encoding="utf-8"))
arts = aj if isinstance(aj, list) else aj.get("articles", [])
out["articles_json_total"] = len(arts)
u = [a for a in arts if SLUG in a.get("url", "")]
out["articles_json_hit"] = len(u)
missing = [a["url"] for a in arts[:6] if not os.path.exists(REPO + a["url"].split("?")[0])]
out["top6_missing"] = missing

# site-inbox 上游副本
dup = f"{REPO}/site-inbox/{SLUG}.html"
if os.path.exists(dup):
    out["inbox_dup_total"], out["inbox_dup_nul"] = subprocess.run(
        ["git", "diff", "--no-index", "--quiet", dup, page], cwd=REPO
    ).returncode, 0
    out["inbox_dup_identical"] = (open(dup, "rb").read() == open(page, "rb").read())
else:
    out["inbox_dup"] = "absent"

print(json.dumps(out, ensure_ascii=False, indent=1))
