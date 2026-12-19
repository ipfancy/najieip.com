#!/usr/bin/env python3
# SiteOps 12-19 夜班：清理当日新页两类泄漏标记（<p>---</p> / <p>&gt; 前缀）
import os, re, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
os.chdir(REPO)
P = "mili/blog/20261219-mili-fabricated-patent-applicant-penalty.html"
MD = os.path.expanduser("~/wiki/digital-employees/articles/20261219-mili-fabricated-patent-applicant-penalty_163.md")

t = open(P, encoding="utf-8").read()
orig = t
# 1) 裸 hr 残渣 → <hr>
n_hr = t.count("<p>---</p>\n<br>\n")
t = t.replace("<p>---</p>\n<br>\n", "<hr>\n")
# 2) 转义 blockquote 前缀
n_q = t.count("<p>&gt; ")
t = t.replace("<p>&gt; ", "<p>")

assert n_hr == 1 and n_q == 1, (n_hr, n_q)
assert t.count("<p>---</p>") == 0 and "<p>&gt; " not in t
assert t.count("<h1") == 1 and t.count("application/ld+json") == 2
assert re.search(r"<hr>", t)
# 结构配平
assert t.count("<div") == orig.count("<div") and t.count("</div>") == orig.count("</div>")

if "--apply" in sys.argv:
    open(P, "w", encoding="utf-8").write(t)
    # site-inbox 字节相同副本按「已接管」删除
    dup = "site-inbox/20261219-mili-fabricated-patent-applicant-penalty.html"
    if os.path.exists(dup) and open(dup, encoding="utf-8").read() == orig:
        os.remove(dup)
        print("removed inbox dup:", dup)
    print("APPLIED size=", os.path.getsize(P))
else:
    print("DRY n_hr=%d n_q=%d" % (n_hr, n_q))

# md 全文包含核验
def norm(x):
    x = re.sub(r"<h[1-6].*?</h[1-6]>", " ", x, flags=re.S)
    x = re.sub(r"<script.*?</script>", " ", x, flags=re.S)
    x = re.sub(r"<[^>]+>", " ", x)
    x = x.replace("&gt;", ">").replace("&amp;", "&").replace("&lt;", "<").replace("&quot;", '"').replace("&#x27;", "'")
    for ch in '“”"\'‘’「」『』【】|*>-: \n\t':
        x = x.replace(ch, "")
    return x

md = open(MD, encoding="utf-8").read()
body = md.split("\n---", 1)[1] if "\n---" in md else md
body = re.sub(r"^\n+", "", body)
lines = []
for ln in body.splitlines():
    s = ln.strip()
    if not s: continue
    if s.startswith("#") : continue
    if re.match(r"^<!--.*-->$", s): continue
    if re.match(r"^-{3,}$", s): continue
    if re.match(r"^\*\*[^*\n]{1,30}\*\*$", s): continue
    if re.match(r"^[一二三四五六七八九十]、", s): continue
    s = re.sub(r"^\d+\.\s+", "", s)
    s = re.sub(r"^\*+|\*+$", "", s)
    lines.append(s)
mdtxt = "".join(lines)
mdtxt = mdtxt.replace("完整版和往期文章在公众号：纳杰觅理（同名可搜）。", "")
mdtxt = mdtxt.replace("何自刚知识产权律师爱普纳杰·觅理·纳杰", "")

pg = t[t.find("<article"):] if "<article" in t else t[t.find("<body"):]
pg = pg[:pg.find("</article>")] if "</article>" in pg else pg
m, p = norm(mdtxt), norm(pg)
print("md_contained=", m in p, "len_md=", len(m), "len_pg=", len(p))
if m not in p:
    for i, (x, y) in enumerate(zip(m, p)):
        if x != y:
            print(" diff_at", i, repr(m[max(0, i-40):i+40]), "||", repr(p[max(0, i-40):i+40]))
            break
    else:
        print(" prefix equal, tail extra:", repr(p[len(m):len(m)+80]))
