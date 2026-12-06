import re, json, hashlib

P = "najie/blog/20261207-mili-trademark-malicious-application-penalty.html"
SLUG = "20261207-mili-trademark-malicious-application-penalty"
OGIMG = "https://najieip.com/assets/og-najie.png"

t = open(P, encoding="utf-8").read()
orig_hash = hashlib.md5(t.encode()).hexdigest()
if "og:image" in t:
    print("ALREADY has og:image -> no change")
    raise SystemExit(0)

head_end = t.find("</head>")
head, body = t[:head_end], t[head_end:]

title = re.search(r'<meta property="og:title" content="([^"]*)"', head).group(1)
desc = re.search(r'<meta property="og:description" content="([^"]*)"', head).group(1)
url = re.search(r'<meta property="og:url" content="([^"]*)"', head).group(1)

# 1) og:image right after og:url
head = head.replace(
    f'<meta property="og:url" content="{url}">',
    f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{OGIMG}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">',
    1,
)

# 2) twitter block upgrade (card summary -> summary_large_image + title/desc/image)
if "twitter:title" not in head:
    head = head.replace(
        '<meta name="twitter:card" content="summary">',
        f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{title}">\n<meta name="twitter:description" content="{desc}">\n<meta name="twitter:image" content="{OGIMG}">',
        1,
    )

t2 = head + body
assert t2.count("<h1") == 1, "h1 broken"
assert t2.count("application/ld+json") == 2
assert t2.count("https://***") == 0
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t2, re.S):
    json.loads(blk)
# body untouched
assert t2[t2.find("</head>"):] == t[t.find("</head>"):], "body changed"
open(P, "w", encoding="utf-8").write(t2)
print("OK", len(t), "->", len(t2), "h1", t2.count("<h1"), "ld", t2.count("application/ld+json"), "ogimg", "og:image" in t2)
