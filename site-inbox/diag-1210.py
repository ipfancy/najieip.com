#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-10 夜班巡检：页面六项 + md 包含 + 索引卡 + articles.json"""
import os, re, json, glob

REPO = os.path.expanduser("~/wiki/najieip-verify")
MD = os.path.expanduser("~/wiki/digital-employees/articles")

def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()

# 近 3 日被 git 触及的文章页
targets = []
for brand in ("mili", "najie", "aipunajie"):
    for p in glob.glob(os.path.join(REPO, brand, "blog", "*.html")):
        if os.path.basename(p) == "index.html":
            continue
        st = os.stat(p)
        if st.st_mtime >= 1765000000:  # 2025-12 前粗滤，实际用 git 判
            targets.append(p)

import subprocess
out = subprocess.run(["git", "-C", REPO, "log", "--since=3.days", "--name-only",
                      "--diff-filter=AM", "--pretty=format:"], capture_output=True, text=True).stdout
recent = sorted({l.strip() for l in out.splitlines()
                 if l.strip().endswith(".html") and "/blog/" in l.strip()
                 and "index.html" not in l})
print("=== 近3日 git 触及文章页 ===")
for r in recent:
    print(" ", r)

def six(path):
    t = read(path)
    body = t[t.find("<body"):] if "<body" in t else t
    ld = len(re.findall(r'application/ld\+json', t))
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    ld_types = []
    for s in lds:
        try:
            o = json.loads(s)
            ld_types.append(o.get("@type", "?"))
        except Exception as e:
            ld_types.append("BADJSON:" + str(e)[:40])
    h1 = len(re.findall(r'<h1[ >]', body))
    h2 = len(re.findall(r'<h2[ >]', body))
    ogimg = 'og:image' in t
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    title = re.search(r'<title>(.*?)</title>', t, re.S)
    descv = desc.group(1) if desc else ""
    ttl = title.group(1) if title else ""
    ttl_core = re.sub(r'\s*[—-]\s*纳杰.*$', '', ttl).strip()
    rep = (descv.strip() == ttl_core.strip()) or (len(descv) < 60)
    stars = len(re.findall(r'(?<![0-9*])\*\*', body))
    rawtable = len(re.findall(r'<p>\s*\|', body))
    fm = len(re.findall(r'<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]', body))
    return dict(ld=ld, types=ld_types, h1=h1, h2=h2, ogimg=ogimg,
                desc_len=len(descv), desc=descv, rep=rep, stars=stars,
                rawtable=rawtable, fm=fm, size=len(t.encode()))

print("\n=== 页面六项 ===")
for r in recent:
    p = os.path.join(REPO, r)
    if not os.path.exists(p):
        print(f"  MISSING FILE: {r}")
        continue
    m = six(p)
    flags = []
    if m['h1'] != 1: flags.append(f"h1={m['h1']}")
    if m['ld'] < 2: flags.append(f"ld={m['ld']}")
    if m['ld'] and any(str(x).startswith('BADJSON') for x in m['types']): flags.append("BADJSON")
    if not m['ogimg']: flags.append("no-og:image")
    if m['rep']: flags.append("desc=title/短")
    if m['stars']: flags.append(f"stars={m['stars']}")
    if m['rawtable']: flags.append(f"rawtable={m['rawtable']}")
    if m['fm']: flags.append(f"fm_leak={m['fm']}")
    print(f"  {r} size={m['size']} h1={m['h1']} h2={m['h2']} ld={m['ld']}{m['types']} desc={m['desc_len']} {'OK' if not flags else 'DEFECT ' + ','.join(flags)}")

# md 包含断言
print("\n=== md 全文包含断言 ===")
BYLINE_PAGE = "北京纳杰知识产权代理有限公司 何自刚"
for r in recent:
    p = os.path.join(REPO, r)
    stem = os.path.basename(r)[:-5]
    # md 候选：去掉日期前缀后的 slug 变体
    cands = glob.glob(os.path.join(MD, stem + ".md"))
    if not cands:
        # 试 日期-品牌-剩余 变体
        m2 = re.match(r'^(\d{8})-(mili|najie|aipunajie)-(.*)$', stem)
        if m2:
            cands = glob.glob(os.path.join(MD, "*" + m2.group(3) + "*.md"))
    if not cands:
        print(f"  {stem}: NO_MD (跳过)")
        continue
    md = read(cands[0])
    body = md.split("\n---", 1)[1] if "\n---" in md else md
    body = re.sub(r"^\n+", "", body)
    lines = []
    for ln in body.split("\n"):
        s = ln.strip()
        if not s: continue
        if s.startswith("<!--") or s.startswith("-->"): continue
        if re.match(r'^-{3,}$', s): continue
        if s.startswith("#"): continue
        if re.match(r'^\*\*[^*\n]{1,30}\*\*$', s) and len(s) < 40 and s[-1] not in "。！？": continue
        if re.match(r'^[一二三四五六七八九十]、', s): continue
        s = re.sub(r'^\d+\.\s+', '', s)
        s = re.sub(r'^[-*]\s+', '', s)
        lines.append(s)
    md_txt = "".join(lines)
    def norm(x):
        x = x.replace(BYLINE_PAGE, "")
        x = x.replace("何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰", "")
        x = re.sub(r'<[^>]+>', ' ', x)
        x = re.sub(r'<script.*?</script>', ' ', x, flags=re.S)
        x = re.sub(r'[|\-*`\[\]()（）#>"“”\'’「」『』【】:：,，。．\.\s]', '', x)
        return x
    t = read(p)
    art = t[t.find("<article"):t.find("</article>")] if "<article" in t else t
    art = re.sub(r'<h[1-6].*?</h[1-6]>', ' ', art, flags=re.S)
    a, b = norm(md_txt), norm(art)
    print(f"  {stem}: md={len(a)} page={len(b)} contained={a in b if a else 'NA'}")

# 索引卡
print("\n=== 索引卡（品牌 + 主索引） ===")
MAIN = os.path.join(REPO, "blog", "index.html")
main_t = read(MAIN)
for r in recent:
    stem = os.path.basename(r)[:-5]
    brand = r.split("/")[0]
    idx = os.path.join(REPO, brand, "blog", "index.html")
    t = read(idx) if os.path.exists(idx) else ""
    bc = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(stem), t))
    mc = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(stem), main_t))
    print(f"  {stem}: brand({brand})={bc} main={mc}")

# articles.json 前 6
print("\n=== articles.json 前 6 ===")
aj = json.loads(read(os.path.join(REPO, "articles.json")))
items = aj if isinstance(aj, list) else aj.get("articles", [])
print("  total:", len(items))
for i, it in enumerate(items[:6]):
    u = it.get("url", "")
    fp = os.path.join(REPO, u.lstrip("/"))
    print(f"  {i+1}. {u} exists={os.path.exists(fp)}")
