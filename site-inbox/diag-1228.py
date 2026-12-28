#!/usr/bin/env python3
import re, os, json, glob
REPO = os.path.expanduser("~/wiki/najieip-verify")
ART = os.path.expanduser("~/wiki/digital-employees/articles")
slugs = ["20261228-mili-expired-patent-marking", "20261227-mili-livestream-trademark",
         "20261226-mili-ai-layoff-defamation"]

def textify(b):
    b = re.sub(r"<script.*?</script>", " ", b, flags=re.S)
    b = re.sub(r"<style.*?</style>", " ", b, flags=re.S)
    b = re.sub(r"<h[1-6].*?</h[1-6]>", " ", b, flags=re.S)
    b = re.sub(r"<[^>]+>", " ", b)
    b = b.replace("&nbsp;", " ").replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<").replace("&quot;", '"').replace("&#x27;", "'")
    for ch in "“”\"'’「」『』|*:>":
        b = b.replace(ch, "")
    b = re.sub(r"-{3,}", "", b)
    return re.sub(r"\s+", "", b)

def mdtext(slug):
    p = os.path.join(ART, slug + ".md")
    if not os.path.exists(p): return None
    md = open(p, encoding="utf-8").read()
    body = md.split("\n---", 1)[1] if md.startswith("---") else md
    lines = []
    for ln in body.split("\n"):
        s = ln.strip()
        if not s: continue
        if s.startswith("<!--") or s.startswith("--->"): continue
        if re.match(r"^#{1,6}\s", s): continue
        if re.match(r"^\*\*[^*]{1,30}\*\*$", s) and not re.search(r"[。！？]$", s): continue
        if re.match(r"^[一二三四五六七八九十]、", s): continue
        lines.append(s)
    txt = " ".join(lines)
    txt = re.sub(r"\*\*", "", txt)
    txt = re.sub(r"^\d+\.\s+", "", txt)
    txt = re.sub(r"\d+\.\s+", " ", txt)
    txt = re.sub(r"^-\s+", "", txt)
    BY1 = "何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰"
    txt = txt.replace(BY1, "")
    return textify(txt)

for s in slugs:
    p = os.path.join(REPO, "mili/blog", s + ".html")
    t = open(p, encoding="utf-8").read()
    h1 = len(re.findall(r"<h1", t))
    ld = t.count('application/ld+json')
    ldtypes = []
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            o = json.loads(m); ldtypes.append(o.get("@type"))
        except Exception as e:
            ldtypes.append("BADJSON:" + str(e)[:40])
    ogimg = 'og:image' in t
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = desc.group(1) if desc else ""
    h1txt = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    h1txt = re.sub(r"<[^>]+>", "", h1txt.group(1)).strip() if h1txt else ""
    stars = len(re.findall(r"[0-9*]\*{2}", t))
    table = t.count("<table")
    rawtable = len(re.findall(r"<p>\|", t))
    art = re.search(r"<article.*?</article>", t, re.S)
    ab = art.group(0) if art else t
    md = mdtext(s)
    contained = None; dlen = None
    if md:
        pg = textify(ab)
        contained = md in pg
        dlen = len(pg) - len(md)
        if not contained:
            i = 0
            while i < min(len(md), len(pg)) and md[i] == pg[i]: i += 1
            print("   DIFF at", i, repr(md[max(0,i-40):i+60]), "||", repr(pg[max(0,i-40):i+60]))
    print(f"[{s}] h1={h1} ld={ld}{ldtypes} ogimg={ogimg} desc_len={len(desc)} "
          f"desc_dup_title={desc.strip()==h1txt} stars={stars} table={table} rawtable={rawtable} "
          f"md_contained={contained} delta={dlen} bytes={os.path.getsize(p)}")
    print("   slug_meta:", re.findall(r"<p>\s*(slug|title|date|brand|style)\s*[:：]", t)[:3],
          "hr_leak:", len(re.findall(r"<p>\s*-{3,}\s*</p>", t)))
