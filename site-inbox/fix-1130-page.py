#!/usr/bin/env python3
"""11-30 SiteOps: 重建 mili 裸发布畸形页 + 修 11-28 tcm 摘要（跨文复制+直引号截断）"""
import os, re, json, shutil, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
ART = os.path.expanduser("~/wiki/digital-employees/articles")
SLUG = "20261130-mili-layoff-recording-evidence"
TITLE = "劳动争议调解仲裁法第6条：录音被搅成白噪音，证据在谁手里谁吃亏"
DESC = ("录音被搅成白噪音，不等于证据归零。本文用《劳动争议调解仲裁法》第6条、第39条与"
        "《民事诉讼证据规定》第90条、第95条讲清举证责任在谁身上，并给出谈话前后立刻能做的取证动作。")
KEYWORDS = "劳动争议调解仲裁法第6条,录音证据,白噪音,举证责任,劳动仲裁"

applied = "--apply" in sys.argv

# ---------- md -> blocks ----------
md = open(os.path.join(ART, SLUG + ".md"), encoding="utf-8").read()
body_md = md.split("\n---", 1)[1]
body_md = re.sub(r"^\n+", "", body_md)

blocks = []   # ('h2'|'p', text)
for raw in body_md.split("\n\n"):
    s = raw.strip()
    if not s:
        continue
    if s.startswith("<!--") and s.endswith("-->"):
        continue
    s = re.sub(r"\s*\n\s*", "", s)          # 段内换行合并
    m = re.fullmatch(r"\*\*(.{1,60}?)\*\*", s)
    if m:
        blocks.append(("h2", m.group(1)))
    else:
        blocks.append(("p", s))

state = {"open": True}
def zh(s):
    out = []
    for ch in s:
        if ch == '"':
            out.append("“" if state["open"] else "”")
            state["open"] = not state["open"]
        else:
            out.append(ch)
    return "".join(out)

def inline(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return zh(s)

parts = ["<h1>%s</h1>" % TITLE,
         '<figure><img src="/img/%s.png?v=20261130" alt="%s（信息图）" width="1080" height="1440" '
         'loading="lazy" style="max-width:100%%;height:auto"></figure>' % (SLUG, TITLE)]
for kind, txt in blocks:
    if kind == "h2":
        parts.append("<h2>%s</h2>" % zh(txt))
    else:
        parts.append("<p>%s</p>" % inline(txt))
article_html = "\n".join(parts)

ld1 = {"@context": "https://schema.org", "@type": "Article", "headline": TITLE,
       "author": {"@type": "Person", "name": "何自刚", "jobTitle": "知识产权律师"},
       "publisher": {"@type": "Organization", "name": "北京觅理律师事务所"},
       "datePublished": "2026-11-30", "dateModified": "2026-11-30",
       "mainEntityOfPage": "https://najieip.com/mili/blog/%s.html" % SLUG,
       "image": "https://najieip.com/img/%s.png" % SLUG,
       "description": DESC, "keywords": KEYWORDS}
ld2 = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "首页", "item": "https://najieip.com/"},
    {"@type": "ListItem", "position": 2, "name": "觅理视角", "item": "https://najieip.com/mili/blog/"},
    {"@type": "ListItem", "position": 3, "name": TITLE}]}

URL = "https://najieip.com/mili/blog/%s.html" % SLUG
head = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{TITLE} — 纳杰觅理</title>
<meta name="description" content="{DESC}">
<meta name="keywords" content="{KEYWORDS}">
<meta property="og:type" content="article">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESC}">
<meta property="og:site_name" content="北京觅理律师事务所">
<meta property="og:locale" content="zh_CN">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://najieip.com/img/{SLUG}.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{TITLE}">
<meta name="twitter:description" content="{DESC}">
<meta name="twitter:image" content="https://najieip.com/img/{SLUG}.png">
<link rel="canonical" href="{URL}">
<link rel="stylesheet" href="/style.css">
<script type="application/ld+json">{json.dumps(ld1, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld2, ensure_ascii=False)}</script>
</head>
<body>
<nav><a href="/">← 首页</a> · <a href="https://najieip.com/mili/blog/">觅理博客</a></nav>
<article>
{article_html}
</article>
<footer>
<p>© 2026 纳杰觅理 · 愛普納傑专利所 &amp; 觅理律所</p>
<p><a href="https://github.com/ipfancy/najieip.com">Open Source</a></p>
</footer>
</body>
</html>
"""

page_path = os.path.join(REPO, "mili/blog", SLUG + ".html")
print("new page bytes:", len(head.encode("utf-8")))
print("h2 count:", len(re.findall(r"<h2>", head)), "stars:", head.count("**"))

if applied:
    open(page_path, "w", encoding="utf-8").write(head)
    src_png = os.path.join(ART, "cover-%s.png" % SLUG)
    dst_png = os.path.join(REPO, "img", SLUG + ".png")
    if os.path.exists(src_png):
        os.makedirs(os.path.dirname(dst_png), exist_ok=True)
        shutil.copyfile(src_png, dst_png)
        print("cover copied:", os.path.getsize(dst_png), "B")
    else:
        print("!! cover missing:", src_png)

# ---------- fix 11-28 tcm description ----------
TCM = os.path.join(REPO, "mili/blog/20261128-mili-tcm-folk-prescription.html")
TCM_DESC = ("《中医药传统知识保护条例》2027年1月1日施行，共32条。3万首古方、2.5万首民间验方已入库，"
            "但持有人至今拿不到利益分享。本文拆解哪些方子能报、能分多少钱、老中医后人今天该问的四个问题。")
t = open(TCM, encoding="utf-8").read()
t2 = re.sub(r'(<meta name="description" content=")[\s\S]*?("\s*>)', lambda m: (m.group(1) or '') + TCM_DESC + (m.group(2) or ''), t, count=1)
t2 = re.sub(r'(<meta property="og:description" content=")[\s\S]*?("\s*>)', lambda m: (m.group(1) or '') + TCM_DESC + (m.group(2) or ''), t2, count=1)
print("tcm desc changed:", t2 != t)
if applied and t2 != t:
    open(TCM, "w", encoding="utf-8").write(t2)

if applied:
    # 终验
    n = open(page_path, encoding="utf-8").read()
    print("VERIFY h1=%d h2=%d ld=%d ogimg=%s stars=%d" % (
        len(re.findall(r"<h1[\s>]", n)), len(re.findall(r"<h2[\s>]", n)),
        len(re.findall(r"application/ld\+json", n)),
        'property="og:image"' in n, n.count("**")))
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', n, re.S):
        json.loads(m)
    print("ld json.loads OK")
    t3 = open(TCM, encoding="utf-8").read()
    md3 = re.search(r'<meta name="description" content="([^"]*)"', t3).group(1)
    print("tcm desc len:", len(md3))
