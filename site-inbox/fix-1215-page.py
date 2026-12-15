#!/usr/bin/env python3
import re, os, json, copy, shutil, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261215-mili-wellknown-crossclass"
BRAND = "mili"
PAGE = os.path.join(REPO, f"{BRAND}/blog/{SLUG}.html")
HOUSE = os.path.join(REPO, "mili/blog/20261214-mili-exhibition-novelty.html")
TITLE = "商标法第21条：没注册的驰名商标，赢了也拿不到钱"
DESC = ("新《商标法》第21条删去“已经在中国注册”的限制，未注册驰名商标也能跨类拦住他人，"
        "但第二款只给“不予注册并禁止使用”九个字，没有赔偿。EVISU 案里 2013 年 100 万元广告投放没认驰名、"
        "2018 年 40 多家门店年营收近 5 亿元才认；“今日头条”告“今日油条”又被广州知识产权法院全案驳回。"
        "驰名按年度、按个案确认，跨类保护要凑齐四件，且不能套反法第7条——先注册，才有钱赔。")
KW = "商标法第21条,驰名商标,未注册驰名商标,跨类保护,驰名商标认定,商标法2026"
IMG = f"https://najieip.com/img/{SLUG}.png"
URL = f"https://najieip.com/{BRAND}/blog/{SLUG}.html"

t = open(PAGE, encoding="utf-8").read()
if "application/ld+json" in t:
    print("ALREADY FIXED — abort"); sys.exit(0)

house = open(HOUSE, encoding="utf-8").read()
lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', house, re.S)
assert len(lds) == 2, lds
art = json.loads(lds[0]); bc = json.loads(lds[1])
assert art["@type"] == "Article" and bc["@type"] == "BreadcrumbList"

art = copy.deepcopy(art)
art["headline"] = TITLE
art["description"] = DESC
art["datePublished"] = "2026-12-15"
art["dateModified"] = "2026-12-15"
art["mainEntityOfPage"] = {"@type": "WebPage", "@id": URL}
art["url"] = URL
art["image"] = IMG
art["keywords"] = KW
bc = copy.deepcopy(bc)
bc["itemListElement"][2]["name"] = TITLE
bc["itemListElement"][2]["item"] = URL

ld_html = ("\n<script type=\"application/ld+json\">" + json.dumps(art, ensure_ascii=False) + "</script>"
           + "\n<script type=\"application/ld+json\">" + json.dumps(bc, ensure_ascii=False) + "</script>")

head_end = t.find("</head>")
head = t[:head_end]
body = t[head_end:]

def setattr_(h, pat, repl):
    h2, n = re.subn(pat, repl, h, flags=re.S)
    assert n >= 1, pat[:50]
    return h2

head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + DESC + '">', head, count=1)
head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + DESC + '">', head, count=1)
head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + TITLE + ' — 纳杰觅理">', head, count=1)
head = head.replace('<meta name="twitter:card" content="summary">', '<meta name="twitter:card" content="summary_large_image">')
extra = (
    f'\n<meta name="keywords" content="{KW}">'
    f'\n<meta property="og:site_name" content="北京觅理律师事务所">'
    f'\n<meta property="og:locale" content="zh_CN">'
    f'\n<meta property="og:image" content="{IMG}">'
    f'\n<meta name="twitter:title" content="{TITLE} — 纳杰觅理">'
    f'\n<meta name="twitter:description" content="{DESC}">'
    f'\n<meta name="twitter:image" content="{IMG}">'
)
head = head + ld_html + extra + "\n"
new = head + body

# validate
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', new, re.S):
    json.loads(blk)
assert new.count("https://schema.org") == 2 and new.count("https://***") == 0
assert new[new.find("</head>")+7:] == body[7:], "BODY CHANGED"
assert re.search(r'<link rel="canonical" href="([^"]+)"', new).group(1) == URL

if "--apply" in sys.argv:
    open(PAGE, "w", encoding="utf-8").write(new)
    cov_src = "/Users/ziganghe/wiki/digital-employees/articles/published/cover-" + SLUG + ".png"
    cov_dst = os.path.join(REPO, "img", SLUG + ".png")
    shutil.copyfile(cov_src, cov_dst)
    print("APPLIED page", len(new.encode()), "cover", os.path.getsize(cov_dst))
    print("h1", len(re.findall(r"<h1[ >]", new)), "ld", new.count("application/ld+json"),
          "ogimg", "og:image" in new, "desc", len(DESC), "strong", new.count("<strong>"))
else:
    print("DRY OK", len(new.encode()), "body untouched", len(body))
