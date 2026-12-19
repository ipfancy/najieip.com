#!/usr/bin/env python3
# SiteOps 12-19 夜班：当日新文五段核验（页面六项 + md 包含 + 品牌卡 + 主卡 + articles.json）
import os, re, json, glob, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
os.chdir(REPO)

def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def git_show(path):
    r = subprocess.run(["git", "show", "origin/main:" + path], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""

# 1. 今日新增文章页
added = subprocess.run(
    ["git", "log", "origin/main", "--since=2026-12-19 00:00", "--name-only", "--pretty=format:", "--diff-filter=AM"],
    capture_output=True, text=True).stdout
arts = sorted({l.strip() for l in added.splitlines()
               if l.strip().endswith(".html") and "/blog/" in l and "index.html" not in l
               and not l.strip().startswith("en/") and not l.strip().startswith("fr/")
               and "site-inbox" not in l})
print("NEW PAGES:", arts)

main_idx = rd("blog/index.html")

for a in arts:
    print("\n=== " + a)
    if not os.path.exists(a):
        print("  MISSING FILE"); continue
    t = rd(a)
    size = os.path.getsize(a)
    h1 = len(re.findall(r"<h1[ >]", t))
    ld = len(re.findall(r'application/ld\+json', t))
    ldtypes = re.findall(r'"@type":\s*"([^"]+)"', t)
    ogimg = 'property="og:image"' in t
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc_v = desc.group(1) if desc else ""
    title = re.search(r"<title>(.*?)</title>", t, re.S)
    title_v = title.group(1) if title else ""
    stars = len(re.findall(r"(?<![0-9*])\*\*", t))
    baretab = len(re.findall(r"<p>\|", t))
    canon = re.search(r'rel="canonical" href="([^"]+)"', t)
    canon_v = canon.group(1) if canon else ""
    hreflang = re.findall(r'hreflang="([^"]+)"', t)
    # frontmatter 泄漏
    fm = re.findall(r"<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]", t)
    fm_dash = re.findall(r"<p>\s*-{3,}\s*</p>", t)
    fm_esc = re.findall(r"<p[^>]*>\s*&gt;", t)
    print(f"  size={size} h1={h1} ld={ld} types={ldtypes} ogimg={ogimg}")
    print(f"  title={title_v[:60]!r}")
    print(f"  desc_len={len(desc_v)} desc_head={desc_v[:70]!r} dup_title={desc_v.strip()==title_v.strip()}")
    print(f"  stars={stars} baretab={baretab} fm={fm} fm_dash={fm_dash} fm_esc={fm_esc}")
    print(f"  canonical={canon_v} hreflang={hreflang}")

    # md 全文包含
    stem = os.path.basename(a).replace(".html", "")
    md_cands = [os.path.expanduser(f"~/wiki/digital-employees/articles/{stem}.md")]
    md_cands += glob.glob(os.path.expanduser(f"~/wiki/digital-employees/articles/*{stem[-30:]}*.md"))
    md_path = next((p for p in md_cands if os.path.exists(p)), None)
    print("  md=", md_path)
    if md_path:
        md = rd(md_path)
        body = md.split("\n---", 1)[1] if "\n---" in md else md
        body = re.sub(r"^\n+", "", body)
        lines = []
        for ln in body.splitlines():
            s = ln.strip()
            if not s: continue
            if s.startswith("##") or s.startswith("# "): continue
            if re.match(r"^<!--.*-->$", s): continue
            if re.match(r"^-{3,}$", s): continue
            if re.match(r"^\*\*[^*\n]{1,30}\*\*$", s): continue
            if re.match(r"^[一二三四五六七八九十]、", s): continue
            s = re.sub(r"^\d+\.\s+", "", s)
            s = re.sub(r"^\*+|\*+$", "", s)
            lines.append(s)
        mdtxt = "".join(lines)
        def norm(x):
            x = re.sub(r"<h[1-6].*?</h[1-6]>", " ", x, flags=re.S)
            x = re.sub(r"<script.*?</script>", " ", x, flags=re.S)
            x = re.sub(r"<[^>]+>", " ", x)
            x = x.replace("&gt;", ">").replace("&amp;", "&").replace("&lt;", "<").replace("&quot;", '"').replace("&#x27;", "'")
            for ch in '“”"\'‘’「」『』【】|*>-: \n\t':
                x = x.replace(ch, "")
            return x
        pg = t[t.find("<article"):] if "<article" in t else t[t.find("<body"):]
        pg = pg[:pg.find("</article>")] if "</article>" in pg else pg
        m, p = norm(mdtxt), norm(pg)
        print(f"  md_contained={m in p} len_md={len(m)} len_pg={len(p)}")
        if m not in p:
            for i,(x,y) in enumerate(zip(m,p)):
                if x != y:
                    print("   diff_at", i, repr(m[max(0,i-40):i+40]), "||", repr(p[max(0,i-40):i+40])); break

    # 品牌索引卡（用 <h[23][^>]*><a href 判据）
    parts = a.split("/")
    if len(parts) == 3:
        brand, _, fn = parts
        bidx = rd(f"{brand}/blog/index.html")
        n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(fn.replace(".html","")) , bidx))
        print(f"  brand_card({brand})={n}")
        # 卡片日期方向
        dates = re.findall(r'<div class="(?:meta|date)">[^<]*(?:<[^>]+>)*\s*(\d{4}-\d{2}-\d{2})', bidx)
        if dates:
            print(f"  brand_idx all_dates head3={dates[:3]} tail2={dates[-2:]} count={len(dates)}")
    n_main = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(os.path.basename(a).replace(".html","")), main_idx))
    print(f"  main_card={n_main}")

# articles.json
aj = json.loads(rd("articles.json"))
if isinstance(aj, dict): aj = aj.get("articles", [])
print("\narticles.json count=", len(aj))
for i, e in enumerate(aj[:8]):
    url = e.get("url","")
    f = url.lstrip("/")
    print(i, "exists=" + str(os.path.exists(f)), e.get("date"), f)

# 违例统计
bad = [e for e in aj if not os.path.exists(e.get("url","").lstrip("/"))]
print("violations=", len(bad), [b.get("url") for b in bad[:5]])
