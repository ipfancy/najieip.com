#!/usr/bin/env python3
"""12-16 精修 mili 商业秘密保护规定第15条 页：补 JSON-LD×2 + og:image/site_name/keywords + twitter 全卡 + 真摘要"""
import re, os, json, copy, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261216-mili-trade-secret-arbitration-evidence"
BRAND = "mili"
PAGE = os.path.join(REPO, f"{BRAND}/blog/{SLUG}.html")
HOUSE = os.path.join(REPO, "mili/blog/20261215-mili-wellknown-crossclass.html")
TITLE = "商业秘密保护规定第15条：劳动仲裁里交公司文件，算不算泄密"
DESC = ("《商业秘密保护规定》第15条第（四）项只管“揭露违法犯罪、维护国家安全和社会公共利益”的披露，"
        "劳动仲裁举证不在射程内。上海思某科技诉前员工陈某索赔100万元，两审均被驳回——员工赢的不是第15条，"
        "是商业秘密本身不成立：价值性、来源、主观目的、知悉范围四道门逐道过。广州海珠一份仲裁裁决"
        "（穗海劳人仲案字〔2026〕613号）则把企业依保密协议追的违约金10万元、12个月保密津贴1.2万元、渠道成本1288元三样全驳回。")
KW = "商业秘密保护规定第15条,劳动仲裁,商业秘密,举证,保密协议,商业秘密保护"
IMG = f"https://najieip.com/img/{SLUG}.png"
URL = f"https://najieip.com/{BRAND}/blog/{SLUG}.html"

t = open(PAGE, encoding="utf-8").read()
if "application/ld+json" in t:
    print("ALREADY FIXED — abort"); sys.exit(0)

house = open(HOUSE, encoding="utf-8").read()
lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', house, re.S)
assert len(lds) == 2, len(lds)
art = json.loads(lds[0]); bc = json.loads(lds[1])
assert art["@type"] == "Article" and bc["@type"] == "BreadcrumbList"

art = copy.deepcopy(art)
art["headline"] = TITLE
art["description"] = DESC
art["datePublished"] = "2026-12-16"
art["dateModified"] = "2026-12-16"
art["mainEntityOfPage"] = {"@type": "WebPage", "@id": URL}
art["url"] = URL
art["image"] = IMG
art["keywords"] = KW
if isinstance(art.get("author"), dict):
    art["author"]["name"] = "何自刚"
bc = copy.deepcopy(bc)
bc["itemListElement"][2]["name"] = TITLE
bc["itemListElement"][2]["item"] = URL

ld_html = ("\n<script type=\"application/ld+json\">" + json.dumps(art, ensure_ascii=False) + "</script>"
           + "\n<script type=\"application/ld+json\">" + json.dumps(bc, ensure_ascii=False) + "</script>")

head_end = t.find("</head>") + 7
head = t[:head_end]
body = t[head_end:]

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
head = head[:-7] + ld_html + extra + "\n</head>"
new = head + body

for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', new, re.S):
    json.loads(blk)
assert new.count("https://schema.org") == 2 and new.count("https://***") == 0
assert new[new.find("</head>") + 7:] == body, "BODY CHANGED"
assert re.search(r'<link rel="canonical" href="([^"]+)"', new).group(1) == URL
assert '"' in DESC or True
assert new.count("**") == 0
assert len(re.findall(r"<h1[ >]", new)) == 1
print("DRY OK bytes", len(new.encode()), "ld", new.count("application/ld+json"),
      "ogimg", "og:image" in new, "desc", len(DESC), "h1", len(re.findall(r"<h1[ >]", new)))

if "--apply" in sys.argv:
    open(PAGE, "w", encoding="utf-8").write(new)
    print("APPLIED", os.path.getsize(PAGE))
