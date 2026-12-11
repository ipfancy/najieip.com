#!/usr/bin/env python3
# 重建 20261210 裸正文页（正文以裸文本+frontmatter 泄漏形式落页）→ 套 12-11 同日同品牌房屋
import re, os, json, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
ART = "/Users/ziganghe/wiki/digital-employees/articles"
STEM = "20261210-mili-trademark-nonuse-ex-officio"
HOUSE = "20261211-mili-trademark-revocation-review-deadline"
APPLY = "--apply" in sys.argv

TITLE = "商标法第57条：三年没用的商标，明年起商标局可以主动撤销"
DESC = ("《商标法》第57条新增「国务院商标管理部门可以主动撤销」：撤三从「等人申请」变成商标局可主动动手，"
        "并设九个月审限。被撤销商标专用权自公告之日起终止（不是决定日），旧法第50条给被撤销商标的一年隔离期"
        "也只保留给「商标注册人申请注销」。存量商标不重审，但维持靠「用」。")
KW = "商标法第57条,依职权撤销,撤三,三年不使用,商标撤销复审,商标隔离期"
URL = f"https://najieip.com/najie/blog/{STEM}.html"
IMG = f"https://najieip.com/img/{STEM}.png"

def zh_quotes(s):
    out, q = [], 0
    for ch in s:
        if ch == '"':
            out.append("“" if q == 0 else "”"); q ^= 1
        else:
            out.append(ch)
    return "".join(out)

def inline(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return zh_quotes(s)

# ---- md → 正文块 ----
md = open(os.path.join(ART, STEM + ".md"), encoding="utf-8").read()
parts = md.split("\n---\n")
body = parts[2] if len(parts) >= 3 else md
blocks, buf = [], []

def flush():
    global buf
    if buf:
        blocks.append(("<p>", " ".join(buf))); buf = []

for line in body.split("\n"):
    l = line.rstrip()
    if not l.strip():
        flush(); continue
    if l.startswith("<!--"):
        continue
    if re.match(r"^-{3,}$", l.strip()):
        flush(); blocks.append(("<hr/>", "")); continue
    if l.startswith("## "):
        flush(); blocks.append(("<h2>", l[3:].strip())); continue
    if re.match(r"^\*本文(由|仅代表)", l.strip()) or l.strip().startswith("何自刚｜"):
        flush(); continue   # 落款与免责行由房屋 footer 统一重建
    buf.append(l.strip())
flush()

html_parts = ["<h1>" + TITLE + "</h1>"]
# figure 沿用原页（img + figcaption）
old = open(os.path.join(REPO, "najie/blog", STEM + ".html"), encoding="utf-8").read()
fig = re.search(r"<figure>.*?</figure>", old, flags=re.S).group(0)
html_parts.append(fig)
for tag, txt in blocks:
    if tag == "<hr/>":
        html_parts.append("<hr>")
    elif tag == "<h2>":
        html_parts.append(f"<h2>{inline(txt)}</h2>")
    else:
        html_parts.append(f"<p>{inline(txt)}</p>")
while html_parts and html_parts[-1] == "<hr>":
    html_parts.pop()

# 房屋 article 的收口段（<hr><hr> + 两句免责 + 落款 + CTA），原样取用
house = open(os.path.join(REPO, "najie/blog", HOUSE + ".html"), encoding="utf-8").read()
art2 = house[house.find("<article>"):house.find("</article>")]
house_footer = art2[art2.find("<hr>"):] if "<hr>" in art2 else ""
new_article = "<article>\n" + "\n".join(html_parts) + "\n" + house_footer + "</article>"

# ---- head 从房屋取，逐字段覆写 ----
head = house[house.find("<head>"):house.find("</head>") + 7]
head_end_tag = "</head>"
tail_html = house[house.find("</head>") + 7:]  # = body+footer+nav 结构

h = head
h = re.sub(r"<title>.*?</title>", f"<title>{TITLE} — 纳杰觅理</title>", h, flags=re.S)
for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
    h = re.sub(r'<meta ' + re.escape(attr) + r' content="[^"]*">',
               f'<meta {attr} content="{DESC}">', h)
h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', h)
h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{URL}">', h)
h = re.sub(r'<meta (property="og:title"|name="twitter:title") content="[^"]*">',
           lambda m: f'<meta {m.group(1)} content="{TITLE}">', h)
h = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{IMG}">', h)
h = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{IMG}">', h)
h = re.sub(r'<meta name="keywords" content="[^"]*">', f'<meta name="keywords" content="{KW}">', h)

lds = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, flags=re.S)
new_lds = []
for raw in lds:
    o = json.loads(raw)
    typ = o.get("@type")
    if typ == "Article" or typ == "BlogPosting":
        o["headline"] = TITLE
        o["description"] = DESC
        o["image"] = IMG
        o["datePublished"] = "2026-12-10"
        o["dateModified"] = "2026-12-11"
        o["mainEntityOfPage"] = URL
        o["url"] = URL
        if "keywords" in o: o["keywords"] = KW
        if "name" in o: o["name"] = TITLE
    elif typ == "BreadcrumbList":
        items = o.get("itemListElement", [])
        if len(items) >= 3:
            items[2]["name"] = TITLE
            items[2]["item"] = URL
    if "@context" not in o:
        o = {"@context": "https://schema.org", **o}
    new_lds.append(json.dumps(o, ensure_ascii=False, indent=2))
for old_ld, new_ld in zip(re.findall(r'<script type="application/ld\+json">.*?</script>', h, flags=re.S), new_lds):
    h = h.replace(old_ld, '<script type="application/ld+json">\n' + new_ld + '\n</script>', 1)

# 房屋 body 里把 <article>…</article> 换成本文新正文；nav/footer/figure 结构来自房屋
tpl_body = tail_html
m_art = re.search(r"<article>.*?</article>", tpl_body, flags=re.S)
if m_art:
    tpl_body = tpl_body[:m_art.start()] + new_article + tpl_body[m_art.end():]
else:
    raise SystemExit("house article block not found")

page = h + tpl_body

# ---- 校验 ----
art_txt = page[page.find("<article>"):page.find("</article>")]
def tx(s):
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    for ch in "\"\u201c\u201d'\u2018\u2019*| \t\r\n:-":
        s = s.replace(ch, "")
    return s

md_lines = [l for l in body.split("\n") if l.strip() and not l.startswith("<!--")
            and not re.match(r"^\s*#", l) and not re.match(r"^-{3,}$", l.strip())
            and not l.strip().startswith("*本文") and not l.strip().startswith("何自刚｜")]
md_t = tx("".join(md_lines))
# 正文侧剔除房屋自带的收口 CTA/免责（已由 footer 提供，md 侧已剔）
pg_t = tx(art_txt)
h1n = len(re.findall(r"<h1[ >]", page)); ldn = len(re.findall(r"application/ld\+json", page))
ogimg = 'og:image' in page; h2n = len(re.findall(r"<h2", art_txt))
leak = re.findall(r"<p>\s*(title|date|brand|slug|ai_smell)\s*[:：]", art_txt)
stars = len(re.findall(r"\*\*", page))
# 逐段包含：按段落切，逐段在页面里找
miss = [l for l in md_lines if tx(l) not in pg_t]
print(f"CHECK h1={h1n} ld={ldn} ogimg={ogimg} h2={h2n} leak={len(leak)} stars={stars} missing={len(miss)}")
if miss:
    for m in miss[:3]: print("  MISS:", m[:80])
print("md_len", len(md_t), "pg_len", len(pg_t), "contained", md_t in pg_t)

if APPLY and h1n == 1 and ldn == 2 and ogimg and not leak:
    open(os.path.join(REPO, "najie/blog", STEM + ".html"), "w", encoding="utf-8").write(page)
    print("WROTE", len(page.encode()), "bytes")
else:
    print("APPLY=False" if not APPLY else "VALIDATION-FAILED")
