import os, re, subprocess, json
REPO = os.path.expanduser("~/wiki/najieip-verify")
SLUG = "20261228-mili-expired-patent-marking"

# feed.xml 收录
for f in ["feed.xml", "en/feed.xml", "fr/feed.xml"]:
    p = os.path.join(REPO, f)
    if os.path.exists(p):
        t = open(p, encoding="utf-8").read()
        print(f, "slug_hit", t.count(SLUG))

# 结构断言（三索引）
for f in ["mili/blog/index.html", "blog/index.html"]:
    t = open(os.path.join(REPO, f), encoding="utf-8").read()
    cards = len(re.findall(r'<div class="article-card">', t))
    print(f, "cards", cards, "malformed", len(re.findall(r'<div class="article-card">\s*<h[23]', t)))

# site-inbox 副本清理（字节全等才删）
src = os.path.join(REPO, "site-inbox", SLUG + ".html")
pub = os.path.join(REPO, "mili/blog", SLUG + ".html")
if os.path.exists(src):
    a = open(src, "rb").read(); b = open(pub, "rb").read()
    if a == b:
        os.remove(src)
        print("removed identical site-inbox copy", len(a))
    else:
        print("NOT identical, kept", len(a), len(b))
else:
    print("no site-inbox copy")
