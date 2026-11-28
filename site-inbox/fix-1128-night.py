#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SiteOps 1128 夜班修复：
1) 重建 mili/blog/20261128-mili-tcm-folk-prescription.html（h1/ld/og:image/真摘要/**/引号/裸 ---）
2) mili 索引 + 主索引 补 2 篇 11-28 新文卡（tcm-folk-prescription / ip-asset-securitization）
"""
import os, re, json, shutil, sys, copy

REPO = os.path.expanduser("~/wiki/najieip-verify")
ART = os.path.expanduser("~/wiki/digital-employees/articles")
APPLY = "--apply" in sys.argv

SLUG = "20261128-mili-tcm-folk-prescription"
TITLE = "祖传药方值多少钱？2027年起不申报，还是0"
DESC = ("《中医药传统知识保护条例》2027年1月1日施行，共32条。本文讲清三件事：哪些方子能申报、"
        "入库为何是分钱的前提、条例只给利益分享权利却没定比例；并纠正“境内企业擅用可罚5万到50万”的误读——"
        "第29条罚款只针对境外机构擅自调查，境内侵权走第30条民事责任。")
KW = "中医药传统知识保护条例,经典名方,利益分享,知情同意,中医药法第43条"
ORG = "北京觅理律师事务所"
TAG = "中医药IP"
DATE = "2026-11-28"
IMG = "20261128-tcm-folk-prescription.png"

# ---------- 1. md -> body ----------
md = open(os.path.join(ART, SLUG + ".md"), encoding="utf-8").read()
body_md = md.split("\n---", 1)[1] if md.startswith("---") else md
body_md = re.sub(r"^\n+", "", body_md)  # 只剥前导空行，勿切正文首字符
lines = body_md.split("\n")
blocks, buf = [], []
for ln in lines:
    s = ln.rstrip()
    if not s.strip():
        if buf:
            blocks.append(" ".join(buf)); buf = []
        continue
    if s.startswith("## "):
        if buf:
            blocks.append(" ".join(buf)); buf = []
        blocks.append(("H2", s[3:].strip()))
        continue
    if s.strip().startswith("<!--"):
        continue
    buf.append(s.strip())
if buf:
    blocks.append(" ".join(buf))

def zh_quotes(t):
    out, in_tag = [], False
    for ch in t:
        out.append(ch)
    t = "".join(out)
    return re.sub(r'"([^"<>]{1,200})"', "“\\1”", t)

def inline(t):
    t = t.replace("**", "\x00")
    # **x** -> strong
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = t.replace("\x00", "**")
    return t

def render(t):
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = zh_quotes(t)
    return t

html_parts = []
for b in blocks:
    if isinstance(b, tuple):
        html_parts.append("<h2>%s</h2>" % render(b[1]))
    else:
        txt = b.strip()
        if txt == "---":
            continue
        if txt.startswith("何自刚 |"):
            html_parts.append('<p class="byline">%s</p>' % render(txt))
            continue
        if re.match(r"^\*.*\*$", txt) and txt.count("*") <= 6:
            html_parts.append('<p class="disclaimer">%s</p>' % render(txt.strip("*")))
            continue
        html_parts.append("<p>%s</p>" % render(txt))

body_html = "\n".join(html_parts)

# ---------- 2. house ----------
house = open(os.path.join(REPO, "mili/blog/20261128-mili-ip-asset-securitization-15plan.html"), encoding="utf-8").read()
head = house[:house.find("</head>")]
lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)
objs = [json.loads(x) for x in lds]
art_ld = {"@context": "https://schema.org", **{k: v for k, v in objs[0].items() if k != "@context"}}
bc_ld = {"@context": "https://schema.org", **{k: v for k, v in objs[1].items() if k != "@context"}}
URL = "https://najieip.com/mili/blog/%s.html" % SLUG
IMGURL = "https://najieip.com/img/%s" % IMG
art_ld.update({"headline": TITLE, "datePublished": DATE, "dateModified": DATE,
               "mainEntityOfPage": URL, "image": IMGURL})
bc_ld["itemListElement"][2] = {"@type": "ListItem", "position": 3, "name": TITLE}

def esc_attr(s):
    return s.replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")

new_head = head
new_head = re.sub(r"<title>.*?</title>", "<title>%s — 纳杰觅理</title>" % esc_attr(TITLE), new_head, flags=re.S)
new_head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s">' % esc_attr(DESC), new_head)
new_head = re.sub(r'<meta name="keywords" content="[^"]*">',
                  '<meta name="keywords" content="%s">' % esc_attr(KW), new_head)
new_head = re.sub(r'<meta property="og:title" content="[^"]*">',
                  '<meta property="og:title" content="%s">' % esc_attr(TITLE), new_head)
new_head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  '<meta property="og:description" content="%s">' % esc_attr(DESC), new_head)
new_head = re.sub(r'<meta property="og:url" content="[^"]*">',
                  '<meta property="og:url" content="%s">' % URL, new_head)
new_head = re.sub(r'<meta property="og:image" content="[^"]*">',
                  '<meta property="og:image" content="%s">' % IMGURL, new_head)
new_head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="%s">' % URL, new_head)
# 去 FAQPage 块 + 重写两块 ld
new_head = re.sub(r'<script type="application/ld\+json">\s*\{[^<]*?"@type": "FAQPage".*?</script>', "", new_head, flags=re.S)
new_head = re.sub(r'<script type="application/ld\+json">.*?</script>', "", new_head, flags=re.S)
ld_txt = ('<script type="application/ld+json">%s</script>\n'
          '<script type="application/ld+json">%s</script>') % (
    json.dumps(art_ld, ensure_ascii=False), json.dumps(bc_ld, ensure_ascii=False))
new_head = new_head.rstrip("\n") + "\n" + ld_txt

nav = '<nav><a href="/">← 首页</a> · <a href="https://najieip.com/mili/blog/">觅理博客</a></nav>'
footer = ('<footer>\n<p>© 2026 北京觅理律师事务所</p>\n'
          '<p><a href="https://github.com/ipfancy/najieip.com">Open Source</a></p>\n</footer>')
figure = ('<figure><img src="/img/%s?v=20261128" alt="中医药传统知识保护条例2027年施行与企业自检四问（信息图）" '
          'width="1080" height="1440" loading="lazy" style="max-width:100%%;height:auto"></figure>') % IMG
page = (new_head + "</head>\n<body>\n" + nav + "\n<article>\n<h1>%s</h1>\n%s\n%s\n</article>\n%s\n</body>\n</html>\n"
        % (TITLE, figure, body_html, footer))

# ---------- 3. 断言 ----------
def norm(s):
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<figure.*?</figure>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    for ch in '“”"\'’「」『』【】:*|-#>':
        s = s.replace(ch, "")
    s = re.sub(r"-{3,}", "", s)
    s = re.sub(r"^\d+\.\s+", "", s, flags=re.M)
    s = s.replace("何自刚知识产权律师爱普纳杰觅理纳杰", "")
    s = re.sub(r"\s+", "", s)
    return s

md_text_flat = " ".join(b for b in blocks if not isinstance(b, tuple))
md_norm = norm(md_text_flat)
pg = page[page.find("<article"):page.find("</article>")]
pg_norm = norm(pg)
md_contained = md_norm in pg_norm or pg_norm == md_norm
print("md_len=%d page_len=%d contained=%s" % (len(md_norm), len(pg_norm), md_contained))
if not md_contained:
    for i in range(min(len(md_norm), len(pg_norm))):
        if md_norm[i] != pg_norm[i]:
            print("diff_at", i, repr(md_norm[max(0, i-40):i+40]), "||", repr(pg_norm[max(0, i-40):i+40]))
            break

print("h1=%d ld=%d ogimg=%s stars=%d dash=%d" % (
    len(re.findall(r"<h1[ >]", page)), page.count("application/ld+json"),
    "og:image" in page, len(re.findall(r"[^0-9*]\*\*", page)), page.count("<p>---</p>")))
for m in re.finditer(r".{40}[^0-9*]\*\*.{40}", page, re.S):
    print("STAR CTX:", repr(m.group(0)))

# ---------- 4. 索引补卡 ----------
def cards(t):
    res = []
    for m in re.finditer(r'<div class="article-card">', t):
        i, depth = m.start(), 0
        for tk in re.finditer(r"<div\b|</div>", t[i:]):
            depth += 1 if tk.group(0) == "<div" else -1
            if depth == 0:
                end = i + tk.end()
                blk = t[i:end]
                d = re.search(r"(\d{4}-\d{2}-\d{2})", blk)
                res.append({"start": i, "end": end, "block": blk, "date": d.group(1) if d else ""})
                break
    return res

def build_card(slug, title, date, tag, org, excerpt, main):
    href = "/mili/blog/%s.html" % slug if main else "./%s.html" % slug
    return ('<div class="article-card">\n    <h2><a href="%s">%s</a></h2>\n'
            '    <div class="meta"><span class="tag">%s</span> %s · %s</div>\n'
            '    <p>%s</p>\n  </div>') % (href, esc_attr(title), tag, date, org, excerpt)

def insert_card(path, slug, title, date, tag, org, excerpt, main):
    t = open(path, encoding="utf-8").read()
    if re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t):
        print("SKIP already has card:", path, slug)
        return 0
    cs = cards(t)
    if not cs:
        print("NO CARDS in", path); return 0
    card = build_card(slug, title, date, tag, org, excerpt, main)
    new_block = card + "\n  "
    desc = cs[0]["date"] > cs[-1]["date"] and cs[0]["date"] != ""  # True=降序
    if (desc and date >= cs[0]["date"]) or (not desc and date <= cs[0]["date"]):
        pos = cs[0]["start"]
        if not desc:
            new_block = card + "\n  "
    else:
        pos = cs[-1]["end"]
        new_block = "\n  " + card
    t2 = t[:pos] + new_block + t[pos:]
    # 断言
    assert t2.replace(new_block, "", 1) == t, "block-external change " + path
    assert t2.count('<div class="article-card">') == t.count('<div class="article-card">') + 1
    assert t2.count("<div") - t2.count("</div>") == t.count("<div") - t.count("</div>")
    if not main:
        assert 'href="./%s.html"' % slug in t2
    if APPLY:
        open(path, "w", encoding="utf-8").write(t2)
    print("CARD %s %s cards=%d->%d" % (path.split("najieip-verify/")[1], slug,
          t.count('<div class="article-card">'), t2.count('<div class="article-card">')))
    return 1

EXC1 = "《中医药传统知识保护条例》2027年1月1日施行，国家级库已收3万首古方、2.5万首民间验方，但权利人多年分不到钱。讲清申报通道、经典名方边界、利益分享为何只能靠约定。"
EXC2 = "“十五五”规划把知识产权资产证券化写入第五章第四节。讲清它与专利质押贷款的差别，给出权属清洁、现金流台账、跨境临时登记三步自查。"

n = 0
n += insert_card(os.path.join(REPO, "mili/blog/index.html"), SLUG, TITLE, DATE, TAG, ORG, EXC1, False)
n += insert_card(os.path.join(REPO, "blog/index.html"), SLUG, TITLE, DATE, TAG, ORG, EXC1, True)
n += insert_card(os.path.join(REPO, "mili/blog/index.html"),
                 "20261128-mili-ip-asset-securitization-15plan",
                 "知识产权资产证券化写进国家规划：有专利的企业先做这3件事",
                 DATE, "知识产权金融", ORG, EXC2, False)
n += insert_card(os.path.join(REPO, "blog/index.html"),
                 "20261128-mili-ip-asset-securitization-15plan",
                 "知识产权资产证券化写进国家规划：有专利的企业先做这3件事",
                 DATE, "知识产权金融", ORG, EXC2, True)
n += insert_card(os.path.join(REPO, "najie/blog/index.html"),
                 "20261128-najie-crossborder-data-ip-registration",
                 "数据集要卖、要出海，先证明它是你的——跨境登记的3条路径",
                 DATE, "数据知识产权", "北京纳杰知识产权代理有限公司",
                 "跨境数据知识产权登记的三条可行路径，以及登记前必须先解决的权属证明问题。", False)
n += insert_card(os.path.join(REPO, "blog/index.html"),
                 "20261128-najie-crossborder-data-ip-registration",
                 "数据集要卖、要出海，先证明它是你的——跨境登记的3条路径",
                 DATE, "数据知识产权", "北京纳杰知识产权代理有限公司",
                 "跨境数据知识产权登记的三条可行路径，以及登记前必须先解决的权属证明问题。", True)
print("CARDS_ADDED=%d" % n)

# ---------- 5. 写页面 + 封面 ----------
if APPLY and md_contained:
    open(os.path.join(REPO, "mili/blog", SLUG + ".html"), "w", encoding="utf-8").write(page)
    src = os.path.join(ART, "cover-%s.png" % SLUG)
    dst = os.path.join(REPO, "img", IMG)
    if os.path.exists(src):
        shutil.copy(src, dst)
        print("COVER copied", os.path.getsize(dst))
    print("PAGE written", len(page))
else:
    print("DRY RUN — not written")
