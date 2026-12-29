#!/usr/bin/env python3
"""SiteOps 2026-12-29: 补建 mili/blog/20261229-mili-trademark-pledge-online.html
以 20261228-mili-expired-patent-marking.html 为房屋（同日同品牌精修页）。
用法: python3 gen-1229-page.py [--apply]
"""
import copy, json, os, re, shutil, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
SLUG = "20261229-mili-trademark-pledge-online"
BRAND = "mili"
TPL = os.path.join(REPO, "mili/blog/20261228-mili-expired-patent-marking.html")
MD = os.path.expanduser(f"~/wiki/digital-employees/articles/published/{SLUG}.md")
COVER = os.path.expanduser(
    f"~/wiki/digital-employees/visual/tietu/{SLUG}/01-封面.png")
APPLY = "--apply" in sys.argv


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def zh_quotes(s):
    """只作用于文本节点：ASCII 双引号 -> 中文引号，成对替换"""
    out, open_q = [], True
    for ch in s:
        if ch == '"':
            out.append("“" if open_q else "”")
            open_q = not open_q
        else:
            out.append(ch)
    return "".join(out)


def inline(s):
    s = zh_quotes(s)
    s = re.sub(r"\*\*([^*\n]{1,220})\*\*", r"<strong>\1</strong>", s)
    return s


# ---------- 1. 解析 md ----------
md = read(MD)
body_md = md.split("\n---", 1)[1]
body_md = re.sub(r"^\n+", "", body_md)
blocks = []
for raw in body_md.split("\n"):
    s = raw.rstrip()
    t = s.strip()
    if not t:
        continue
    if t.startswith("<!--"):
        continue
    if t == "---":
        continue
    if t.startswith("# "):
        continue  # h1 单独处理
    if t.startswith("> "):
        blocks.append(("bq", t[2:]))
    else:
        blocks.append(("p", t))

title = re.search(r"^title:\s*(.+)$", md, re.M).group(1).strip()
date = re.search(r"^date:\s*(.+)$", md, re.M).group(1).strip()

# 正文 -> HTML
parts = []
for kind, txt in blocks:
    if kind == "bq":
        parts.append("<blockquote>" + inline(txt) + "</blockquote>")
    else:
        parts.append("<p>" + inline(txt) + "</p>")
body_html = "\n<br>\n".join(parts)

# 摘要（取实义首段，非复读标题）
desc = ""
for kind, txt in blocks:
    if kind == "p" and len(txt) > 40 and not txt.startswith("①") and not txt.startswith("我说"):
        desc = zh_quotes(txt)
        break
if not desc:
    desc = "《注册商标专用权质押登记程序规定》第八条第三项：有效期满未续展的商标不予质权登记。"
desc = re.sub(r"\*\*", "", desc)
desc = re.sub(r'["<>]', "“", desc)
# 首段偏短则续接第二段，目标 150-260 字
if len(desc) < 150:
    for kind, txt in blocks:
        if kind == "p" and txt != desc and len(txt) > 60 and not txt.startswith("①"):
            cand = re.sub(r"\*\*", "", zh_quotes(txt))
            cand = re.sub(r'["<>]', "“", cand)
            if cand not in desc:
                desc = (desc + cand)[:260]
            break

h1 = title
tpl = read(TPL)
head_old = tpl[: tpl.find("</head>") + 7]
body_old = tpl[tpl.find("</head>") + 7:]

# ---------- 2. head 重建 ----------
url = f"https://najieip.com/{BRAND}/blog/{SLUG}.html"
img = f"https://najieip.com/img/{SLUG}.png"
kw = ("商标质押,商标专用权质权登记,国知办发运字2026第34号,商标无纸化办理,商标续展,"
      "商标法第三十九条,商标法第四十条,注册商标专用权质押登记程序规定,民法典第四百四十四条,何自刚")

head = head_old
head = head.replace(
    "<title>专利过期还印在包装上，就是假冒专利：专利法第68条 — 纳杰觅理</title>",
    f"<title>{h1} — 纳杰觅理</title>")
# description / og / twitter 三处同步
head = re.sub(r'(<meta name="description" content=")[^"]*(">)',
              lambda m: m.group(1) + desc + m.group(2), head, count=1)
head = re.sub(r'(<meta property="og:description" content=")[^"]*(">)',
              lambda m: m.group(1) + desc + m.group(2), head, count=1)
head = re.sub(r'(<meta name="twitter:description" content=")[^"]*(">)',
              lambda m: m.group(1) + desc + m.group(2), head, count=1)
head = head.replace("专利过期还印在包装上，就是假冒专利：专利法第68条 — 纳杰觅理", f"{h1} — 纳杰觅理")

# JSON-LD：deepcopy 模板 + 覆写
lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)
new_lds = []
for raw in lds:
    o = json.loads(raw)
    if o.get("@type") == "Article":
        o["headline"] = h1
        o["description"] = desc
        o["datePublished"] = date
        o["dateModified"] = date
        o["mainEntityOfPage"]["@id"] = url
        o["url"] = url
        o["image"] = img
        o["keywords"] = kw
        o["inLanguage"] = "zh-CN"
    elif o.get("@type") == "BreadcrumbList":
        o["itemListElement"][2]["name"] = h1
        o["itemListElement"][2]["item"] = url
    o = {"@context": "https://schema.org", **o}
    new_lds.append(o)
for old_raw, o in zip(lds, new_lds):
    head = head.replace(old_raw, json.dumps(o, ensure_ascii=False))

# url / image 残留
head = head.replace("20261228-mili-expired-patent-marking", SLUG)
head = head.replace("https://najieip.com/img/" + SLUG + ".png", img)
head = head.replace(f'<meta name="keywords" content="[^"]*"', f'<meta name="keywords" content="{kw}"')
head = re.sub(r'<meta name="keywords" content="[^"]*"',
              f'<meta name="keywords" content="{kw}"', head)
head = head.replace(date, date)  # noop

# ---------- 3. body 重建 ----------
nav = '<nav><a href="/">← 首页</a></nav>'
footer = body_old[body_old.find("<footer>"):]
sig_block = ('<p>---</p>\n<br>\n<p><strong>何自刚</strong>｜北京觅理律师事务所｜执业证号 11101201510263403<br>'
             '涉外知识产权、商标与专利、知识产权及相关诉讼 · <a href="/authors/hezigang.html">何自刚 · 作者页</a><br>'
             '电话 010-65150974｜手机 13911268604</p>\n<br>\n'
             '<p>本文由 AI 辅助生成与整理，观点与判断由作者审定。</p>\n<br>\n'
             '<p>本文仅代表作者个人观点，不构成法律意见。如需具体案件分析，欢迎评论区留言，或关注公众号「纳杰觅理」。</p>')
newpage = ("\n<body>\n" + nav + "\n\n<article>\n<h1>" + h1 + "</h1>\n<br>\n"
           + body_html + "\n<br>\n" + sig_block + "\n<br>\n<br>\n</article>\n" + footer)
newpage = head + newpage

# ---------- 4. 自检 ----------
def norm(s):
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&gt;", ">").replace("&amp;", "&")
    s = re.sub(r"^\d+\.\s+", "", s)
    s = re.sub(r"[|*#>`\"'“”‘’「」『』【】:：\-—]", " ", s)
    return re.sub(r"\s+", "", s)

mdtxt = []
for kind, txt in blocks:
    mdtxt.append(txt)
pg = newpage[newpage.find("<article"):newpage.find("</article>")]
pg_clean = pg[pg.find("</h1>"):]
# 去掉签名块（页面上有、md 里是另一串）
cut = pg_clean.find("<p>---</p>")
if cut > 0:
    pg_clean = pg_clean[:cut]
mdtxt2 = "\n".join(mdtxt)
cut2 = mdtxt2.find("何自刚 | 知识产权律师")
if cut2 > 0:
    mdtxt2 = mdtxt2[:cut2]
mdtxt2 = mdtxt2.replace("何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰", "")
a, b = norm(mdtxt2), norm(pg_clean)
print("md_len", len(a), "page_len", len(b), "contained", a in b)
if a not in b:
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            print("DIFF_AT", i, repr(a[i:i+60]), "||", repr(b[i:i+60]))
            break
print("h1", newpage.count("<h1"), "ld", newpage.count("application/ld+json"),
      "ogimg", 'og:image' in newpage, "stars", newpage.count("**"),
      "schema", newpage.count("https://schema.org"), "dashed_p", len(re.findall(r"<p>\s*-{3,}\s*</p>", newpage)))
for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', newpage, re.S):
    json.loads(raw)
print("ld_json_ok")
print("desc_len", len(desc))

if not APPLY:
    print("DRY-RUN, would write", len(newpage), "chars")
    sys.exit(0)

p = os.path.join(REPO, BRAND, "blog", SLUG + ".html")
open(p, "w", encoding="utf-8").write(newpage)
print("WROTE", p, os.path.getsize(p))
# 封面入库
dst = os.path.join(REPO, "img", SLUG + ".png")
if not os.path.exists(dst):
    shutil.copy(COVER, dst)
print("COVER", dst, os.path.getsize(dst))
