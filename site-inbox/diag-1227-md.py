#!/usr/bin/env python3
"""12-26 文章页正文包含校验（md 源已改名为 .bak-20261226-070521）"""
import os, re

REPO = os.path.expanduser("~/wiki/najieip-verify")
MD = os.path.expanduser("~/wiki/digital-employees/articles/20261226-mili-ai-layoff-defamation.md.bak-20261226-070521")
P = os.path.join(REPO, "mili/blog/20261226-mili-ai-layoff-defamation.html")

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
    if "\n---" in md[:400]:
        md = md.split("\n---", 1)[1]
        md = re.sub(r"^\n+", "", md)
    out = []
    for ln in md.split("\n"):
        l = ln.strip()
        if not l: continue
        if l.startswith("<!--") or l == "---": continue
        if l.startswith("#"): continue
        if re.match(r"^[一二三四五六七八九十]、", l): continue
        l = re.sub(r"^\d+\.\s+", "", l)
        out.append(l)
    return textify("\n".join(out))

md = open(MD, encoding="utf-8").read()
t = open(P, encoding="utf-8").read()
b = t[t.find("<body"):]
art = re.search(r"<article.*?</article>", b, re.S)
seg = art.group(0) if art else b
pg = textify(seg)
mn = norm_md(md)
BY = ["何自刚|知识产权律师|爱普纳杰·觅理·纳杰", "北京纳杰知识产权代理有限公司何自刚", "何自刚|知识产权律师|纳杰觅理"]
for by in BY:
    pg = pg.replace(textify(by), ""); mn = mn.replace(textify(by), "")
contained = mn in pg if mn else None
print("md_len", len(mn), "pg_len", len(pg), "contained", contained)
if contained is False:
    for i in range(min(len(mn), len(pg))):
        if mn[i] != pg[i]:
            print("diff_at", i)
            print("md_ctx", mn[max(0, i-40):i+60])
            print("pg_ctx", pg[max(0, i-40):i+60])
            break
    else:
        print("diff_at end", min(len(mn), len(pg)))
        print("md_tail", mn[-80:])
        print("pg_tail", pg[-80:])
