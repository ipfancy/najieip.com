#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""页面六项 + 正文 + .published.json 近2日 (12-21 evening)"""
import os, re, json, subprocess, time

REPO = os.path.expanduser("~/wiki/najieip-verify")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

pages = [
 "mili/blog/20261221-mili-ip-enforcement-supervision-three-cards.html",
 "mili/blog/20261220-mili-parameter-patent-97-invalid-overturned.html",
 "mili/blog/20261219-mili-fabricated-patent-applicant-penalty.html",
 "najie/blog/20261220-najie-shuzi-fenshen-jizhu.html",
]

def textify(s):
    s = re.sub(r'<h[1-6].*?</h[1-6]>', ' ', s, flags=re.S)
    s = re.sub(r'<script.*?</script>', ' ', s, flags=re.S)
    s = re.sub(r'<style.*?</style>', ' ', s, flags=re.S)
    s = re.sub(r'<figure.*?</figure>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    for ch in '"“”\'’「」『』【】|:：*gt;&amp;>-\n\t ':
        s = s.replace(ch, "")
    s = re.sub(r"-{3,}", "", s)
    return s

def norm_md(md):
    body = md.split("\n---", 1)[1] if md.startswith("---") else md
    out = []
    for ln in body.split("\n"):
        if re.match(r'^\s*#', ln): continue
        if re.match(r'^\s*<!--.*-->\s*$', ln): continue
        if re.match(r'^\s*-{3,}\s*$', ln): continue
        if re.match(r'^\s*\*{2}[^*\n]{1,30}\*{2}\s*$', ln): continue
        if re.match(r'^[一二三四五六七八九十]、', ln.strip()): continue
        s = re.sub(r'^\d+\.\s+', '', ln)
        s = re.sub(r'^\*\*|\*\*$', '', s.strip())
        out.append(s)
    return textify(" ".join(out))

print("=== 页面六项 + 正文包含 ===")
for rel in pages:
    p = os.path.join(REPO, rel)
    t = open(p, encoding="utf-8").read()
    slug = os.path.basename(rel)[:-5].replace(".html","")
    h1 = len(re.findall(r'<h1[^>]*>', t))
    ld = t.count('application/ld+json')
    ogimg = 'og:image' in t
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    dt = desc.group(1) if desc else ""
    tit = re.search(r'<title>(.*?)</title>', t, flags=re.S)
    tt = tit.group(1) if tit else ""
    stars = len(re.findall(r'(?<![0-9*])\*\*', re.sub(r'[0-9]\*{2,}[0-9.]*','',t)))
    bare_tbl = len(re.findall(r'<p>\s*\|', t))
    # md 源
    mdpaths = [os.path.expanduser("~/wiki/digital-employees/articles/%s.md" % slug)]
    md = None
    for mp in mdpaths:
        if os.path.exists(mp): md = open(mp, encoding="utf-8").read(); break
    contained = None
    if md:
        art = t.find('<article'); arte = t.find('</article>')
        seg = t[art:arte] if art >= 0 and arte > art else t[t.find('<body'):]
        pg = textify(seg)
        mn = norm_md(md)
        contained = mn in pg
    print(f"\n{rel}\n  size={os.path.getsize(p)} h1={h1} ld={ld} og:image={ogimg} stars={stars} bare_tbl={bare_tbl}")
    print(f"  desc_len={len(dt)} desc_repeat_title={dt.strip() in tt or dt.strip()==tt}")
    print(f"  md_found={bool(md)} md_contained={contained}")
    if contained is False:
        print("   descl:", dt[:80])

print("\n=== live 校验 ===")
for rel in pages[:1]:
    url = "https://najieip.com/" + rel
    for i in range(3):
        pr = subprocess.run(["curl","-s","-o","/tmp/live_1221.html","-w","%{http_code}","-A",UA,"--max-time","60", url+"?cb=%d"%int(time.time())], capture_output=True, text=True)
        if pr.stdout.strip() == "200": break
        time.sleep(3)
    live = open("/tmp/live_1221.html", encoding="utf-8").read()
    loc = open(os.path.join(REPO, rel), encoding="utf-8").read()
    print("code", pr.stdout.strip(), "live_chars", len(live), "local_chars", len(loc),
          "delta_bytes", os.path.getsize("/tmp/live_1221.html") - os.path.getsize(os.path.join(REPO, rel)))

print("\n=== .published.json 近2日 ===")
pub = os.path.expanduser("~/wiki/digital-employees/articles/.published.json")
if os.path.exists(pub):
    d = json.load(open(pub, encoding="utf-8"))
    items = d.items() if isinstance(d, dict) else [(x.get("slug"), x) for x in d]
    for k, v in items:
        ts = str(v.get("published_at","")) if isinstance(v, dict) else str(v)
        if ts[:10] >= "2026-12-19":
            print(k, ts[:19])
else:
    print("no .published.json")
