#!/usr/bin/env python3
# md 全文包含核验（修正 md frontmatter 判据：仅当首行是 --- 才剥）
import os, re

REPO = os.path.expanduser("~/wiki/najieip-verify")
os.chdir(REPO)
P = "mili/blog/20261219-mili-fabricated-patent-applicant-penalty.html"
MD = os.path.expanduser("~/wiki/digital-employees/articles/20261219-mili-fabricated-patent-applicant-penalty_163.md")

md = open(MD, encoding="utf-8").read()
print("md head:", repr(md[:40]))
if md.lstrip().startswith("---"):
    md = md.lstrip()[3:]
    md = md.split("\n---", 1)[1]
body = re.sub(r"^\n+", "", md)

lines = []
for ln in md.splitlines():
    s = ln.strip()
    if not s: continue
    if s.startswith("#"): continue
    if re.match(r"^<!--.*-->$", s): continue
    if re.match(r"^-{3,}$", s): continue
    if re.match(r"^\*\*[^*\n]{1,30}\*\*$", s): continue
    if re.match(r"^[一二三四五六七八九十]、", s): continue
    s = re.sub(r"^\d+\.\s+", "", s)
    s = re.sub(r"^\*+|\*+$", "", s)
    lines.append(s)
mdtxt = "".join(lines)
mdtxt = mdtxt.replace("完整版和往期文章在公众号：纳杰觅理（同名可搜）。", "")
mdtxt = mdtxt.replace("何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰", "")
mdtxt = mdtxt.replace("何自刚知识产权律师爱普纳杰·觅理·纳杰", "")

def norm(x):
    x = re.sub(r"<h[1-6].*?</h[1-6]>", " ", x, flags=re.S)
    x = re.sub(r"<script.*?</script>", " ", x, flags=re.S)
    x = re.sub(r"<[^>]+>", " ", x)
    x = x.replace("&gt;", ">").replace("&amp;", "&").replace("&lt;", "<").replace("&quot;", '"').replace("&#x27;", "'")
    for ch in '“”"\'‘’「」『』【】|*>-: \n\t':
        x = x.replace(ch, "")
    return x

t = open(P, encoding="utf-8").read()
pg = t[t.find("<article"):]
pg = pg[:pg.find("</article>")]
m, p = norm(mdtxt), norm(pg)
print("md_contained=", m in p, "len_md=", len(m), "len_pg=", len(p))
if m not in p:
    for i, (x, y) in enumerate(zip(m, p)):
        if x != y:
            print("diff_at", i, "\n  md:", repr(m[max(0,i-50):i+50]), "\n  pg:", repr(p[max(0,i-50):i+50]))
            break
    else:
        print("prefix equal; tail:", repr(p[len(m):len(m)+100]))
