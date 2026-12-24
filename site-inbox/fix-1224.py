import os, re, json
from PIL import Image, ImageDraw, ImageFont

R = "/Users/ziganghe/wiki/najieip-verify"
PAGES = [
    ("najie/blog/faq-trademark-renewal.html", "faq-trademark-renewal", "商标续展怎么算：什么时候办、宽展期还来得及吗", "纳杰 · 商标"),
    ("najie/blog/faq-annual-fee-overdue.html", "faq-annual-fee-overdue", "专利年费逾期怎么办：6 个月滞纳期、滞纳金、终止与恢复", "纳杰 · 年费"),
    ("najie/blog/faq-overseas-search.html", "faq-overseas-search", "出海要不要先检索：商标和专利，出海前查什么", "纳杰 · 海外"),
]

FONT_CANDIDATES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
]
fp = next(p for p in FONT_CANDIDATES if os.path.exists(p))
f_title = ImageFont.truetype(fp, 54)
f_small = ImageFont.truetype(fp, 30)

def wrap(text, font, maxw, draw):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) <= maxw:
            cur += ch
        else:
            lines.append(cur); cur = ch
    if cur: lines.append(cur)
    return lines

def make_og(slug, title, kicker):
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#12243b")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 108], fill="#1F4E79")
    d.text((60, 34), "纳杰知识产权  NAJIE IP", font=f_small, fill="#ffffff")
    y = 170
    for line in wrap(title, f_title, W - 130, d)[:4]:
        d.text((60, y), line, font=f_title, fill="#ffffff")
        y += 78
    d.rectangle([60, H - 130, 200, H - 122], fill="#C0A060")
    d.text((60, H - 100), kicker, font=f_small, fill="#C0A060")
    d.text((W - 430, H - 100), "najieip.com", font=f_small, fill="#8fa8c0")
    out = os.path.join(R, "img", slug + ".png")
    img.save(out, "PNG", optimize=True)
    return out

def add_meta(path, slug):
    t = open(path, encoding="utf-8").read()
    if 'og:image' in t:
        return "SKIP(already)"
    anchor = '<link rel="canonical"'
    url = "https://najieip.com/img/%s.png" % slug
    # title/desc reuse existing og tags
    ogt = re.search(r'<meta property="og:title" content="([^"]*)"', t).group(1)
    ogd = re.search(r'<meta property="og:description" content="([^"]*)"', t).group(1)
    ins = ('<meta property="og:image" content="%s">\n'
           '<meta property="og:image:width" content="1200">\n'
           '<meta property="og:image:height" content="630">\n'
           '<meta name="twitter:card" content="summary_large_image">\n'
           '<meta name="twitter:title" content="%s">\n'
           '<meta name="twitter:description" content="%s">\n'
           '<meta name="twitter:image" content="%s">\n' % (url, ogt, ogd, url))
    assert anchor in t
    t2 = t.replace(anchor, ins + anchor, 1)
    open(path, "w", encoding="utf-8").write(t2)
    # verify
    assert t2.count('property="og:image" content=') == 1 and 'twitter:card' in t2
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t2, re.S):
        json.loads(m)
    return "OK"

for rel, slug, title, kicker in PAGES:
    p = os.path.join(R, rel)
    if not os.path.exists(os.path.join(R, "img", slug + ".png")):
        print("og:", make_og(slug, title, kicker))
    print(rel, add_meta(p, slug))

# remove byte-identical site-inbox duplicate
si = os.path.join(R, "site-inbox/20261224-mili-employee-loan-5000w.html")
pub = os.path.join(R, "mili/blog/20261224-mili-employee-loan-5000w.html")
if os.path.exists(si):
    a = open(si, "rb").read(); b = open(pub, "rb").read()
    if a == b:
        os.remove(si); print("removed site-inbox dup")
    else:
        print("site-inbox differs — kept")
