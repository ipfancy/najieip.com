#!/usr/bin/env python3
import re, os
REPO = "/Users/ziganghe/wiki/najieip-verify"
stem = "20261210-mili-trademark-nonuse-ex-officio"
t = open(os.path.join(REPO, "najie/blog", stem + ".html"), encoding="utf-8").read()
art = t[t.find("<article"):t.find("</article>")]
print("ART HEAD:\n", art[:1500])
print("\nTAGS:", re.findall(r"<(h[1-6]|p|pre|figure|div|ul|ol|table)[ >]", art)[:40])
# 正文正确性：md body 是否在页面（以纯文本形式）
md = open("/Users/ziganghe/wiki/digital-employees/articles/" + stem + ".md", encoding="utf-8").read()
body = md.split("\n---\n")[1] if md.count("\n---\n") >= 2 else md
print("\nMD BODY HEAD:", repr(body[:200]))

def tx(s):
    s = re.sub(r"<[^>]+>", "", s)
    for ch in "\"\u201c\u201d'\u2018\u2019*| \t\r\n:-":
        s = s.replace(ch, "")
    return s

md_t = tx(body)
pg_t = tx(art)
print("\npg contains md body:", md_t in pg_t, len(md_t), len(pg_t))

# 第二篇正确切片
stem2 = "20261211-mili-trademark-revocation-review-deadline"
m2 = open(os.path.join(REPO, "..", "digital-employees", "articles", stem2 + ".md"), encoding="utf-8").read() if False else open("/Users/ziganghe/wiki/digital-employees/articles/" + stem2 + ".md", encoding="utf-8").read()
parts = m2.split("\n---\n")
b2 = parts[2] if len(parts) >= 3 else parts[-1]
t2 = open(os.path.join(REPO, "najie/blog", stem2 + ".html"), encoding="utf-8").read()
a2 = t2[t2.find("<article"):t2.find("</article>")]
b2 = "\n".join(l for l in b2.split("\n") if not re.match(r"^\s*#", l) and not re.match(r"^\s*-{3,}\s*$", l))
print("P2 contains md body:", tx(b2) in tx(a2), len(tx(b2)), len(tx(a2)))
