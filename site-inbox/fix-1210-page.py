#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建 2026-12-10 裸发布畸形页（najie/blog/20261210-mili-trademark-nonuse-ex-officio.html）
房屋模板取自同日 najie 精修页，JSON-LD 剔除模板 FAQPage，只留 Article + BreadcrumbList。
用法: python3 site-inbox/fix-1210-page.py [--apply]
"""
import os, re, sys, json, shutil

REPO = os.path.expanduser("~/wiki/najieip-verify")
ART = os.path.expanduser("~/wiki/digital-employees/articles")
SLUG = "20261210-mili-trademark-nonuse-ex-officio"
BRAND = "najie"
TARGET = os.path.join(REPO, BRAND, "blog", SLUG + ".html")
TPL = os.path.join(REPO, "najie", "blog", "20261209-najie-shanghai-data-product-ip-registration.html")
APPLY = "--apply" in sys.argv
BASE = "https://najieip.com"
URL = f"{BASE}/{BRAND}/blog/{SLUG}.html"

md = open(os.path.join(ART, SLUG + ".md"), encoding="utf-8").read()

# frontmatter（前面可能还有一行 <!-- ... --> 注释，不能用 ^--- 锚定开头）
fm = {}
m = re.search(r"^---\s*$\n(.*?)\n^---\s*$", md, re.S | re.M)
if m:
    for ln in m.group(1).splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            fm[k.strip()] = v.strip()
TITLE = fm.get("title", "")
DATE = fm.get("date", "2026-12-10")
body_md = md.split("\n---", 1)[1]
body_md = re.sub(r"^\n+", "", body_md)
body_md = re.sub(r"<!--.*?-->", "", body_md, flags=re.S)

def zh_quotes(s):
    out = []
    for i, seg in enumerate(re.split(r"(<[^>]+>)", s)):
        if seg.startswith("<"):
            out.append(seg)
        else:
            toggled = 0
            buf = ""
            for ch in seg:
                if ch == '"':
                    buf += "“" if toggled % 2 == 0 else "”"
                    toggled += 1
                else:
                    buf += ch
            out.append(buf)
    return "".join(out)

def inline(s):
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    return s

blocks = []
raw = [b for b in re.split(r"\n\s*\n", body_md.strip())]
for b in raw:
    s = b.strip()
    if not s:
        continue
    if re.match(r"^-{3,}$", s):
        blocks.append(("hr", ""))
        continue
    if s.startswith("## "):
        blocks.append(("h2", s[3:].strip()))
        continue
    if s.startswith("# "):
        blocks.append(("h2", s[2:].strip()))
        continue
    # 全文斜体行（免责声明）
    if re.match(r"^\*[^*].*\*$", s) and "\n" not in s:
        inner = s.strip("*").strip()
        blocks.append(("p", f"<em>{zh_quotes(inline(inner))}</em>"))
        continue
    # 编号列表
    if re.match(r"^\d+\.\s+", s):
        items = []
        for ln in s.splitlines():
            ln = re.sub(r"^\d+\.\s+", "", ln.strip())
            if ln:
                items.append(f"<li>{zh_quotes(inline(ln))}</li>")
        blocks.append(("ul", "<ul>" + "".join(items) + "</ul>"))
        continue
    if re.match(r"^[-*]\s+", s):
        items = []
        for ln in s.splitlines():
            ln = re.sub(r"^[-*]\s+", "", ln.strip())
            if ln:
                items.append(f"<li>{zh_quotes(inline(ln))}</li>")
        blocks.append(("ul", "<ul>" + "".join(items) + "</ul>"))
        continue
    # 普通段落（可能多行）
    txt = " ".join(x.strip() for x in s.splitlines() if x.strip())
    blocks.append(("p", zh_quotes(inline(txt))))

# 落款行单独成段（md 中已是独立段）
h2_count = sum(1 for k, _ in blocks if k == "h2")

DESC = ("新《商标法》第57条给撤三加了半句：国务院商标管理部门可以主动撤销，商标局不必再等他人申请。"
        "本文拆三层：第57条射程（退化通用名称＋连续三年不使用）、他人提撤三的2个月举证期与四种正当理由、"
        "新法九个月审限与撤销后无一年隔离期的新风险，并提示依职权撤销的具体程序至今未公布。")
KEYWORDS = "商标法第57条,依职权撤销,撤三,连续三年不使用,商标撤销复审,新商标法2026"
IMG_NAME = SLUG + ".png"
IMG_URL = f"{BASE}/img/{IMG_NAME}"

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
<meta property="og:site_name" content="北京纳杰知识产权代理有限公司">
<meta property="og:locale" content="zh_CN">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{IMG_URL}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{TITLE}">
<meta name="twitter:description" content="{DESC}">
<meta name="twitter:image" content="{IMG_URL}">
<link rel="canonical" href="{URL}">
<link rel="stylesheet" href="/style.css">
"""

article_ld = {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": TITLE,
    "description": DESC,
    "author": {"@type": "Person", "name": "何自刚", "jobTitle": "知识产权律师"},
    "publisher": {"@type": "Organization", "name": "北京纳杰知识产权代理有限公司"},
    "datePublished": DATE,
    "dateModified": DATE,
    "mainEntityOfPage": URL,
    "image": IMG_URL,
    "inLanguage": "zh-CN",
    "keywords": KEYWORDS,
}
crumb_ld = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "纳杰博客", "item": f"{BASE}/{BRAND}/blog/"},
        {"@type": "ListItem", "position": 3, "name": TITLE},
    ],
}
for o in (article_ld, crumb_ld):
    head += '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>\n"
head += "</head>\n\n"

figure = (f'<figure><img src="/img/{IMG_NAME}?v=20261210" alt="{TITLE}" '
          f'width="1080" height="1440" loading="lazy" style="max-width:100%;height:auto">'
          f'<figcaption>一图速览：{TITLE}</figcaption></figure>')

parts = [f"<h1>{TITLE}</h1>", figure]
for k, v in blocks:
    if k == "h2":
        parts.append(f"<h2>{v}</h2>")
    elif k == "hr":
        parts.append("<hr>")
    else:
        parts.append(v)

cta = ('<!--CTA-STD-->\n<div style="margin:36px 0;padding:18px 24px;border-left:3px solid #4A2C6E;'
       'background:#F6F3FA;border-radius:6px"><p style="margin:0 0 6px"><strong>'
       '这篇文章的场景，落到你公司身上是什么样？</strong></p>'
       '<p style="margin:0;font-size:14px;color:#555">欢迎在评论区留言，或直接联系我们。</p></div>\n<!--/CTA-STD-->')

page = (head +
        "<body>\n"
        '<nav><a href="/">← 首页</a> · <a href="https://najieip.com/najie/blog/">纳杰博客</a></nav>\n'
        "<article>\n" + "\n".join(parts) + "\n" + cta + "\n</article>\n"
        "<footer>\n<p>© 2026 北京纳杰知识产权代理有限公司</p>\n"
        '<p><a href="https://github.com/ipfancy/najieip.com">Open Source</a></p>\n</footer>\n</body>\n</html>\n')

# ---- 断言 ----
errs = []
h1 = len(re.findall(r"<h1[ >]", page))
if h1 != 1: errs.append(f"h1={h1}")
if page.count("application/ld+json") != 2: errs.append("ld!=2")
for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
    try: json.loads(s)
    except Exception as e: errs.append("BADJSON:" + str(e)[:50])
if page.count("https://schema.org") != 2: errs.append("schema.org!=2")
if "og:image" not in page: errs.append("no og:image")
if len(DESC) < 80 or DESC == TITLE: errs.append("desc bad")
if re.search(r"(?<![0-9*])\*\*", page): errs.append("stars")
if re.search(r"<p>\s*\|", page): errs.append("rawtable")
if re.search(r"<p>\s*(slug|title|date|brand|style)\s*[:：]", page): errs.append("fm_leak")
if h2_count != len(re.findall(r"<h2[ >]", page)): errs.append(f"h2 {h2_count} vs {len(re.findall(r'<h2[ >]', page))}")
if not page.rstrip().endswith("</html>"): errs.append("tail")

# md 全文包含断言
BYLINE = "何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰"
def norm(x):
    x = x.replace("何自刚｜知识产权律师｜爱普纳杰 · 觅理 · 纳杰", "").replace(BYLINE, "")
    x = re.sub(r"<script.*?</script>", " ", x, flags=re.S)
    x = re.sub(r"<h[1-6].*?</h[1-6]>", " ", x, flags=re.S)
    x = re.sub(r"<[^>]+>", " ", x)
    x = re.sub(r"[|\-*`\[\]()（）#>\"“”'’「」『』【】:：,，。．\.\s]", "", x)
    return x
md_txt = "\n".join(l.strip() for l in body_md.splitlines()
                   if l.strip() and not l.strip().startswith("<!--")
                   and not re.match(r"^#{1,6}\s", l.strip()))
art = page[page.find("<article"):page.find("</article>")]
art = re.sub(r"<figure.*?</figure>", " ", art, flags=re.S)
art = re.sub(r"<!--CTA-STD-->.*?<!--/CTA-STD-->", " ", art, flags=re.S)
a, b = norm(md_txt), norm(art)
# 逐段包含判据（h2 已在两侧各自剥离；figcaption/CTA 属房屋，不入正文比对）
missing = []
for k, v in blocks:
    if k == "ul":
        for li in re.findall(r"<li>(.*?)</li>", v, re.S):
            if norm(li) and norm(li) not in b:
                missing.append(li[:40])
    elif k == "p":
        nv = norm(v)
        if nv and nv not in b:
            missing.append(re.sub(r"<[^>]+>", "", v)[:40])
contained = (len(missing) == 0)
print(f"md_norm={len(a)} page_norm={len(b)} missing_paras={len(missing)} contained={contained}")
print(f"TITLE={TITLE}")
print(f"blocks={len(blocks)} h2={h2_count} size={len(page.encode())}B")
if missing:
    print("  MISSING:", missing)
print("ERRS=", errs if errs else "NONE")

if not APPLY:
    print("[dry-run] 未写盘")
    sys.exit(0)
if errs:
    print("[abort] 断言未过")
    sys.exit(1)

open(TARGET, "w", encoding="utf-8").write(page)
print("WROTE", TARGET)

# 封面入库
src = os.path.join(ART, "cover-" + SLUG + ".png")
dst = os.path.join(REPO, "img", IMG_NAME)
if os.path.exists(src):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    print("IMG", dst, os.path.getsize(dst))
else:
    print("IMG MISSING SRC", src)
