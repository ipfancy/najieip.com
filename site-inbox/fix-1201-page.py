#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fix-1201-page.py — 重建 20261201 najie 动态标志文（裸发布档：h1=0/ld=0/无og:image/desc复读标题）
房屋取自同日近期 najie 精修页 20261129-najie-refurbished-bag-trademark-exhaustion.html
用法: python3 site-inbox/fix-1201-page.py [--apply]
"""
import re, os, sys, json, copy, shutil

REPO = "/Users/ziganghe/wiki/najieip-verify"
BRAND = "najie"
SLUG = "20261201-najie-dynamic-mark-filing"
PAGE = os.path.join(REPO, BRAND, "blog", SLUG + ".html")
TPL = os.path.join(REPO, BRAND, "blog", "20261129-najie-refurbished-bag-trademark-exhaustion.html")
MD = "/Users/ziganghe/wiki/digital-employees/articles/%s.md" % SLUG
APPLY = "--apply" in sys.argv

TITLE = "2027年动态Logo申请商标，12个打回点别踩"
DESC = ("新商标法2027年1月1日施行，动态标志首次入法第14条。视频1个不超10秒、静态图样3到9帧、文字描述不超500字，"
        "申请书须勾选动态标志声明。拆解12项打回点、缺显著性可救而功能性不可救的边界，与关键帧静态检索方法。")
URL = "https://najieip.com/%s/blog/%s.html" % (BRAND, SLUG)
IMG = "https://najieip.com/img/%s.png" % SLUG
KEYWORDS = "动态标志,新商标法2027,商标注册,商标审查审理指南,关键帧检索,商标功能性"
DATE = "2026-12-01"

# ---------- 1. md -> html ----------
def zh_quotes(s):
    s = re.sub(r'<script.*?</script>', lambda m: m.group(0), s, flags=re.S)
    out = []
    for part in re.split(r'(<[^>]+>)', s):
        if part.startswith('<'):
            out.append(part)
        else:
            part = re.sub(r'"([^"\n]*)"', '“\\1”', part)
            out.append(part)
    return "".join(out)

md = open(MD, encoding="utf-8").read()
body_md = re.sub(r'^\n+', '', md.split('\n---', 1)[1])
blocks = [b.strip() for b in re.split(r'\n\s*\n', body_md) if b.strip()]
paras, h2n = [], 0
for b in blocks:
    if b.startswith('<!--'):
        continue
    if b.startswith('## '):
        paras.append("<h2>%s</h2>" % zh_quotes(b[3:].strip())); h2n += 1; continue
    txt = b.replace('\n', ' ')
    txt = re.sub(r'\*\*([^*\n]{1,220})\*\*', r'<strong>\1</strong>', txt)
    paras.append("<p>%s</p>" % zh_quotes(txt))

# ---------- 2. 房屋 ----------
tpl = open(TPL, encoding="utf-8").read()
head_end = tpl.find("</head>") + 7
head = tpl[:head_end]
body_tpl = tpl[head_end:]
tail = body_tpl[body_tpl.find("</article>"):]  # 从 </article> 到文末（footer/script）

# head 改写
head = re.sub(r'<title>.*?</title>', '<title>%s — 纳杰觅理</title>' % TITLE, head, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="%s"' % DESC, head)
head = re.sub(r'<meta property="og:title" content="[^"]*"', '<meta property="og:title" content="%s"' % TITLE, head)
head = re.sub(r'<meta property="og:description" content="[^"]*"', '<meta property="og:description" content="%s"' % DESC, head)
head = re.sub(r'<meta property="og:url" content="[^"]*"', '<meta property="og:url" content="%s"' % URL, head)
head = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s"' % URL, head)
head = re.sub(r'<meta name="keywords" content="[^"]*"', '<meta name="keywords" content="%s"' % KEYWORDS, head)

# og:image / og:site_name / twitter 卡片
add = []
if 'og:image' not in head:
    add.append('<meta property="og:image" content="%s">' % IMG)
if 'og:site_name' not in head:
    add.append('<meta property="og:site_name" content="纳杰觅理">')
if 'name="keywords"' not in head:
    add.append('<meta name="keywords" content="%s">' % KEYWORDS)
head = head.replace("</head>", "\n".join(add) + "\n</head>") if add else head
# twitter 四卡（模板可能只有 card，缺 title/description/image）
if 'twitter:title' not in head:
    head = head.replace('<meta name="twitter:card" content="summary">',
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="%s">\n'
        '<meta name="twitter:description" content="%s">\n'
        '<meta name="twitter:image" content="%s">' % (TITLE, DESC, IMG))
head = head.replace('<meta name="twitter:card" content="summary">', '<meta name="twitter:card" content="summary_large_image">')

# JSON-LD 重写
lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)
new_lds = []
for blk in lds:
    o = json.loads(blk)
    if o.get("@type") == "FAQPage":
        continue
    o = copy.deepcopy(o)
    if o.get("@type") == "Article":
        o["headline"] = TITLE
        o["description"] = DESC
        o["image"] = [IMG]
        o["datePublished"] = DATE
        o["dateModified"] = DATE
        o["keywords"] = KEYWORDS
        o["mainEntityOfPage"] = {"@type": "WebPage", "@id": URL}
        o["url"] = URL
    elif o.get("@type") == "BreadcrumbList":
        items = o.get("itemListElement", [])
        if len(items) >= 3:
            items[2]["name"] = TITLE
            items[2]["item"] = URL
    o = {"@context": "https://schema.org", **{k: v for k, v in o.items() if k != "@context"}}
    new_lds.append(o)

head = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', '', head, flags=re.S)
ld_html = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False) for o in new_lds)
head = head.replace("</head>", ld_html + "\n</head>")

# 正文重组
body = body_tpl[:body_tpl.find("<article>")]
newpage = head + body + "<article>\n<h1>%s</h1>\n" % TITLE + "\n".join(paras) + "\n" + tail

# ---------- 3. 断言 ----------
errs = []
h1 = len(re.findall(r'<h1', newpage))
if h1 != 1: errs.append("h1=%d" % h1)
ld_count = len(re.findall(r'application/ld\+json', newpage))
if ld_count != 2: errs.append("ld=%d" % ld_count)
if 'og:image' not in newpage: errs.append("no og:image")
if newpage.count('https://schema.org') < ld_count: errs.append("@context missing")
if re.search(r'name="description" content="%s"' % re.escape(TITLE), newpage): errs.append("desc==title")
if newpage.count('**') != 0: errs.append("stars")
if re.search(r'<p>\s*\|', newpage): errs.append("bare table")
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', newpage, re.S):
    try: json.loads(blk)
    except Exception as e: errs.append("ld json err %s" % e)

# md 全文包含断言
def norm(s):
    s = re.sub(r'<script.*?</script>', ' ', s, flags=re.S)
    s = re.sub(r'<h[1-6].*?</h[1-6]>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'[“”"\'’「」『』【】]', '', s)
    s = re.sub(r'\s+', '', s)
    s = re.sub(r'-{3,}', '', s)
    s = re.sub(r':', '', s)
    s = s.replace('*', '')
    return s

md_side = []
for b in blocks:
    if b.startswith('<!--'): continue
    line = b.replace('\n', ' ')
    if line.startswith('## ') or (line.startswith('**') and line.endswith('**') and len(line) < 40): continue
    line = re.sub(r'^\d+\.\s+', '', line)
    md_side.append(line)
md_norm = norm(" ".join(md_side))
BYLINE_MD = "何自刚|知识产权律师|爱普纳杰·觅理·纳杰"
page_body = newpage[newpage.find('<article>'):newpage.find('</article>')]
pg_norm = norm(page_body)
BYLINE_N = norm(BYLINE_MD)
md_norm = md_norm.replace(BYLINE_N, "")
pg_norm = pg_norm.replace(BYLINE_N, "")
if md_norm not in pg_norm:
    d = next((i for i, (a, b) in enumerate(zip(md_norm, pg_norm)) if a != b), min(len(md_norm), len(pg_norm)))
    errs.append("md_contained=False diff_at=%d md_len=%d pg_len=%d ctx_md=%r ctx_pg=%r" % (d, len(md_norm), len(pg_norm), md_norm[max(0, d-30):d+30], pg_norm[max(0, d-30):d+30]))

print("REPORT h2=%d paras=%d ld=%d h1=%d bytes=%d" % (h2n, len(paras), ld_count, h1, len(newpage.encode())))
print("ERRS:", errs if errs else "NONE")
if errs:
    sys.exit(1)

if APPLY:
    open(PAGE, "w", encoding="utf-8").write(newpage)
    src = "/Users/ziganghe/wiki/digital-employees/articles/cover-%s.png" % SLUG
    dst = os.path.join(REPO, "img", SLUG + ".png")
    if os.path.exists(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        print("COVER copied ->", dst, os.path.getsize(dst))
    print("APPLIED", PAGE, os.path.getsize(PAGE))
