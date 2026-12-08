#!/usr/bin/env python3
# 2026-12-08 夜班：补建 1207 专利法77条 缺失页面
import re, os, sys, json, copy, shutil, html as htmlmod

REPO = "/Users/ziganghe/wiki/najieip-verify"
MD = os.path.expanduser("~/wiki/digital-employees/articles/published/20261207-mili-patent-legitimate-source-defense.md")
TPL = os.path.join(REPO, "mili/blog/20261208-mili-corporate-veil-piercing.html")
SLUG = "20261207-mili-patent-legitimate-source-defense"
OUT = os.path.join(REPO, "mili/blog", SLUG + ".html")
URL = "https://najieip.com/mili/blog/" + SLUG + ".html"
IMG = "https://najieip.com/img/" + SLUG + ".png"
TITLE = "专利法第77条：能免赔，不能接着卖"
DESC = ("合法来源抗辩只免赔偿、不免停止销售。本文拆开《专利法》第77条的三个条件、销售者与使用者的两格差别，"
        "讲清律师函之后的时间线，以及采购合同、发票、银行回单三张纸怎么对上，附最高法（2022）知民终2869号等裁判要点。")
KEYWORDS = "专利法第77条,合法来源抗辩,免赔不免停,专利侵权,合理对价"
APPLY = "--apply" in sys.argv

# ---------- md ----------
md = open(MD, encoding="utf-8").read()
mdb = re.sub(r"^\n+", "", md.split("\n---", 1)[1])
lines = [l.rstrip() for l in mdb.split("\n")]

def zh_quotes(s):
    out, odd = [], True
    for ch in s:
        if ch == '"':
            out.append("“" if odd else "”"); odd = not odd
        else:
            out.append(ch)
    return "".join(out)

def inline(s):
    s = re.sub(r"\*\*([^*\n]{1,200})\*\*", r"<strong>\1</strong>", s)
    return zh_quotes(s)

blocks = []   # (kind, payload)
i = 0
while i < len(lines):
    l = lines[i]
    if not l.strip():
        i += 1; continue
    if l.strip().startswith("<!--"):
        i += 1; continue
    if l.startswith("## "):
        blocks.append(("h2", l[3:].strip())); i += 1; continue
    if l.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            rows.append(lines[i]); i += 1
        blocks.append(("table", rows)); continue
    if l.startswith("> "):
        buf = []
        while i < len(lines) and lines[i].startswith("> "):
            buf.append(lines[i][2:].strip()); i += 1
        blocks.append(("quote", " ".join(buf))); continue
    blocks.append(("p", l.strip())); i += 1

def cell(s):
    return inline(s.strip())

parts = ["<h1>" + zh_quotes(TITLE) + "</h1>"]
for kind, val in blocks:
    if kind == "h2":
        parts.append("<h2>" + zh_quotes(val) + "</h2>")
    elif kind == "p":
        t = val
        if re.fullmatch(r"\*[^*].*\*", t):      # 斜体免责
            parts.append("<p><em>" + zh_quotes(t.strip("*")) + "</em></p>")
        else:
            parts.append("<p>" + inline(t) + "</p>")
    elif kind == "quote":
        parts.append("<blockquote><p>" + inline(val) + "</p></blockquote>")
    elif kind == "table":
        rows = [r for r in val if not re.fullmatch(r"\|[\s:\-|]+\|", r.strip())]
        hdr = [c.strip() for c in rows[0].strip().strip("|").split("|")]
        body_rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows[1:]]
        tb = "<table class=\"data\"><thead><tr>" + "".join("<th>" + cell(c) + "</th>" for c in hdr) + "</tr></thead><tbody>"
        for r in body_rows:
            tb += "<tr>" + "".join("<td>" + cell(c) + "</td>" for c in r) + "</tr>"
        tb += "</tbody></table>"
        parts.append(tb)
article_html = "\n<br>\n".join(parts)

# ---------- 模板 ----------
tpl = open(TPL, encoding="utf-8").read()
he = tpl.find("</head>") + 7
head, body = tpl[:he], tpl[he:]
a0 = body.find("<article")
a1 = body.find("</article>") + len("</article>")

head2 = head
tm = re.search(r"<title>(.*?)</title>", head2, re.S)
suffix = tm.group(1)[len(tm.group(1).split(" — ")[0]):] if " — " in tm.group(1) else ""
newtitle = TITLE + suffix
head2 = re.sub(r"<title>.*?</title>", "<title>" + newtitle + "</title>", head2, flags=re.S)
head2 = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + htmlmod.escape(DESC, quote=True) + m.group(2), head2, count=1)
for prop in ("og:title", "twitter:title"):
    head2 = re.sub(r'(<meta (?:property|name)="' + prop + r'" content=")[^"]*(")', lambda m: m.group(1) + htmlmod.escape(newtitle, quote=True) + m.group(2), head2, count=1)
for prop in ("og:description", "twitter:description"):
    head2 = re.sub(r'(<meta (?:property|name)="' + prop + r'" content=")[^"]*(")', lambda m: m.group(1) + htmlmod.escape(DESC, quote=True) + m.group(2), head2, count=1)
for prop in ("og:image", "twitter:image"):
    head2 = re.sub(r'(<meta (?:property|name)="' + prop + r'" content=")[^"]*(")', lambda m: m.group(1) + IMG + m.group(2), head2, count=1)
head2 = re.sub(r'(<meta name="keywords" content=")[^"]*(")', lambda m: m.group(1) + KEYWORDS + m.group(2), head2, count=1)
# 所有指向模板 slug 的绝对 URL（canonical / og:url / hreflang）改为新 slug
head2 = head2.replace("20261208-mili-corporate-veil-piercing", SLUG)

# JSON-LD 覆写
ld_blocks = re.findall(r'(<script type="application/ld\+json">)(.*?)(</script>)', head2, re.S)
assert len(ld_blocks) == 2, "template ld count %d" % len(ld_blocks)
for opener, blk, closer in ld_blocks:
    old = opener + blk + closer
    o = json.loads(blk)
    if o.get("@type") == "Article":
        o["headline"] = newtitle
        o["description"] = DESC
        o["datePublished"] = "2026-12-07"
        o["dateModified"] = "2026-12-07"
        o["keywords"] = KEYWORDS
        o["url"] = URL
        if "image" in o: o["image"] = IMG
        if isinstance(o.get("mainEntityOfPage"), dict):
            o["mainEntityOfPage"] = {"@type": "WebPage", "@id": URL}
        elif "mainEntityOfPage" in o:
            o["mainEntityOfPage"] = URL
        if isinstance(o.get("author"), dict):
            o["author"] = {"@type": "Person", "name": "何自刚"}
    elif o.get("@type") == "BreadcrumbList":
        items = o["itemListElement"]
        if len(items) >= 3:
            items[2]["name"] = TITLE
            items[2]["item"] = URL
    o = {"@context": "https://schema.org", **{k: v for k, v in o.items() if k != "@context"}}
    head2 = head2.replace(old, opener + json.dumps(o, ensure_ascii=False) + closer, 1)

page = head2 + body[:a0] + "<article>\n" + article_html + "\n</article>" + body[a1:]

# ---------- 断言 ----------
errs = []
if len(re.findall(r"<h1[\s>]", page)) != 1: errs.append("h1")
ldn = len(re.findall(r'application/ld\+json', page))
if ldn != 2: errs.append("ld=%d" % ldn)
if "og:image" not in page or IMG not in page: errs.append("ogimg")
m = re.search(r'<meta name="description" content="([^"]*)"', page)
if not m or len(m.group(1)) < 80: errs.append("desc")
if m and m.group(1)[:15] == TITLE[:15]: errs.append("desc_dup")
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
    json.loads(blk)
if page.count("https://schema.org") != 2: errs.append("ctx=%d" % page.count("https://schema.org"))
art = page[page.find("<article"):page.find("</article>")]
if "**" in art: errs.append("stars")
if re.search(r"<p>\s*\|", art): errs.append("baretable")
if len(re.findall(r"<p>\s*(slug|title|date|brand)\s*[:：]", art)): errs.append("fmleak")
# md 全文包含（归一：丢 h2 行/表格分隔行/注释行，剥 ** | - : 空白 引号）
def norm(s):
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("**", "").replace("*", "")
    return re.sub(r"[\s|:\-—“”\"'`>&]", "", s)
md_for_norm = "\n".join(l for l in mdb.split("\n") if not l.startswith("## ") and not l.strip().startswith("<!--"))
md_norm = norm(md_for_norm)
pg_norm = norm(art)
if md_norm not in pg_norm:
    # 定位
    k = 0
    while k < min(len(md_norm), len(pg_norm)) and md_norm[k] == pg_norm[k]: k += 1
    errs.append("md_contained diff_at=%d len %d/%d md=...%s page=...%s" % (k, len(md_norm), len(pg_norm), md_norm[max(0, k-30):k+30], pg_norm[max(0, k-30):k+30]))
print("ERRORS:", errs if errs else "NONE")
print("page len", len(page), "article", len(article_html), "md_norm", len(md_norm), "pg_norm", len(pg_norm))
if APPLY and not errs:
    open(OUT, "w", encoding="utf-8").write(page)
    src = os.path.expanduser("~/wiki/digital-employees/articles/cover-20261207-mili-patent-legitimate-source-defense-wide.png")
    dst = os.path.join(REPO, "img", SLUG + ".png")
    if os.path.exists(src):
        shutil.copy(src, dst); print("cover copied", os.path.getsize(dst))
    else:
        print("!! cover missing", src)
    print("WROTE", OUT, os.path.getsize(OUT))
else:
    print("DRY-RUN (no write)")
    print(page[-700:])
