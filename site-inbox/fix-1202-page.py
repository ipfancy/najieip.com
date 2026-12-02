import re, os, json, copy, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261202-mili-tcm-investigation-ban"
BRAND = "najie"                         # 落地目录为准（不改路径）
MD = "/Users/ziganghe/wiki/digital-employees/articles/%s.md" % SLUG
HOUSE = os.path.join(REPO, "najie/blog/20261201-najie-dynamic-mark-filing.html")
OUT = os.path.join(REPO, BRAND, "blog", SLUG + ".html")
BASE = "https://najieip.com"
URL = "%s/%s/blog/%s.html" % (BASE, BRAND, SLUG)

raw = open(MD, encoding="utf-8").read()
fm = raw.split("\n---", 1)
head_fm, body_md = fm[0], fm[1]
title = re.search(r"title:\s*(.+)", head_fm).group(1).strip()
date = re.search(r"date:\s*(\d{4}-\d{2}-\d{2})", head_fm).group(1)

DESC = ("境外机构来华收集中医药验方，不只是中医药条例第14条一道闸：调研按第29条最高罚50万，"
        "一旦采血样、唾液就落进人遗条例与生物安全法第80条，100万到1000万且并处；"
        "炮制工艺出境撞2023年第57号目录禁止出口，可追刑责。拆解调研、采样、出境三段红线的时间线、"
        "四问自查表与合规路径。")
KW = "中医药条例,生物安全法,人类遗传保护,技术出口目录,57号目录,涉外中医药合作"

def zh_quotes(s):
    # 仅文本节点调用：ASCII 双引号成对转中文引号
    out, open_q = [], True
    for ch in s:
        if ch == '"':
            out.append("“" if open_q else "”")
            open_q = not open_q
        else:
            out.append(ch)
    return "".join(out)

def inline(s):
    s = re.sub(r"\*\*([^*\n]{1,220})\*\*", r"<strong>\1</strong>", s)
    return s

def para_html(p):
    # 逐标签切分，只对非标签段做引号归一
    parts = re.split(r"(<[^>]+>)", p)
    return "".join(x if x.startswith("<") else zh_quotes(x) for x in parts)

blocks = [b for b in body_md.split("\n\n")]
blocks = [b.strip("\n") for b in blocks if b.strip()]
out = []
h2_count = 0
table_count = 0
i = 0
while i < len(blocks):
    b = blocks[i]
    if b.lstrip().startswith("<!--"):
        i += 1
        continue
    if b.startswith("## "):
        out.append("<h2>%s</h2>" % para_html(inline(b[3:].strip())))
        h2_count += 1
        i += 1
        continue
    lines = [l for l in b.split("\n") if l.strip()]
    if all(l.strip().startswith("|") for l in lines) and len(lines) >= 2:
        rows = []
        for l in lines:
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                continue
            rows.append(cells)
        if rows:
            th = "".join("<th>%s</th>" % para_html(inline(c)) for c in rows[0])
            trs = []
            for r in rows[1:]:
                trs.append("<tr>" + "".join("<td>%s</td>" % para_html(inline(c)) for c in r) + "</tr>")
            out.append('<table class="data"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (th, "".join(trs)))
            table_count += 1
        i += 1
        continue
    txt = para_html(inline(b.replace("\n", "")))
    out.append("<p>%s</p>" % txt)
    i += 1

article_inner = "\n<h1>%s</h1>\n" % para_html(title) + "\n".join(out)

house = open(HOUSE, encoding="utf-8").read()
house_head = house[:house.find("</head>") + 7]
house_footer = house[house.find("<footer>"):]

head = house_head
head = re.sub(r"<title>.*?</title>", "<title>%s — 纳杰觅理</title>" % title, head, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*">',
              '<meta name="description" content="%s">' % DESC, head)
head = re.sub(r'<meta property="og:title" content="[^"]*">',
              '<meta property="og:title" content="%s">' % title, head)
head = re.sub(r'<meta property="og:description" content="[^"]*">',
              '<meta property="og:description" content="%s">' % DESC, head)
head = re.sub(r'<meta property="og:url" content="[^"]*">',
              '<meta property="og:url" content="%s">' % URL, head)
head = re.sub(r'<meta property="og:image" content="[^"]*">',
              '<meta property="og:image" content="%s/img/%s.png">' % (BASE, SLUG), head)
head = re.sub(r'<link rel="canonical" href="[^"]*">',
              '<link rel="canonical" href="%s">' % URL, head)
head = re.sub(r'<meta name="keywords" content="[^"]*">',
              '<meta name="keywords" content="%s">' % KW, head)
head = re.sub(r'<meta name="twitter:card"[^>]*>', '<meta name="twitter:card" content="summary_large_image">', head)
head = re.sub(r'<meta name="twitter:title"[^>]*>', '<meta name="twitter:title" content="%s">' % title, head)
head = re.sub(r'<meta name="twitter:description"[^>]*>', '<meta name="twitter:description" content="%s">' % DESC, head)
head = re.sub(r'<meta name="twitter:image"[^>]*>', '<meta name="twitter:image" content="%s/img/%s.png">' % (BASE, SLUG), head)

# JSON-LD: deepcopy house objects, override fields
tpls = [json.loads(m.group(1)) for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', house, re.S)]
art = copy.deepcopy(tpls[0]); bc = copy.deepcopy(tpls[1])
art["headline"] = title
art["description"] = DESC
art["datePublished"] = date
art["dateModified"] = date
art["mainEntityOfPage"] = {"@type": "WebPage", "@id": URL}
art["url"] = URL
art["image"] = ["%s/img/%s.png" % (BASE, SLUG)]
art["keywords"] = KW.replace(",", ",")
bc["itemListElement"][1]["name"] = "纳杰博客"
bc["itemListElement"][1]["item"] = "%s/najie/blog/" % BASE
bc["itemListElement"][2]["name"] = title
bc["itemListElement"][2]["item"] = URL

ld_new = ""
for o in (art, bc):
    assert o.get("@context") == "https://schema.org", "missing @context"
    ld_new += '<script type="application/ld+json">%s</script>\n' % json.dumps(o, ensure_ascii=False)
head = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', "", head, flags=re.S)
head = head.replace("</head>", ld_new + "</head>")

page = head + "\n<body>\n<nav><a href=\"/\">← 首页</a></nav>\n<article>\n" + article_inner + "\n</article>\n" + house_footer

if "--apply" not in sys.argv:
    print("[DRY] h1=%d h2=%d tables=%d len=%d" % (1, h2_count, table_count, len(page)))
    for k in ('<h1>', 'og:image', 'canonical', 'keywords'):
        print(" ", k, page.count(k))
    print("  ld blocks:", page.count("application/ld+json"), "schema.org:", page.count("https://schema.org"))
    print("  stars in body:", page[page.find("<body"):].count("**"))
else:
    open(OUT, "w", encoding="utf-8").write(page)
    print("[APPLY] wrote", OUT, len(page), "chars")
