#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""精修 20261203 商标注销页：补 og/twitter 全套 + 真摘要 + **→strong + 清 &gt; 泄漏"""
import re, os, json, shutil

REPO = os.path.expanduser("~/wiki/najieip-verify")
slug = "20261203-mili-trademark-after-company-deregistration"
path = os.path.join(REPO, "najie/blog", slug + ".html")
img = os.path.join(REPO, "img", slug + ".png")
cover = os.path.expanduser(f"~/wiki/digital-employees/articles/cover-{slug}.png")

DESC = ("公司注销后商标不会自动归股东，也不存在「一年内办完」的宽限期：2002 年《商标法实施条例》第 47 条"
        "已随 2014 年修订删除，国知局答复明确不再适用。本文拆解商标移转与转让的区别、商标局要的那几张纸，"
        "以及清算报告漏写商标后怎么防撤三。")
KW = "商标移转,公司注销,商标撤三,商标法实施条例,清算报告,商标转让"
OGIMG = f"https://najieip.com/img/{slug}.png"
TITLE = "一年。商标注销这条规矩，2014 年就没了"

t = open(path, encoding="utf-8").read()
orig = t

# ---- 1. body 文本节点处理：** → <strong>，<p>&gt; → <p>
def fix_text_nodes(s):
    parts = re.split(r"(<[^>]+>)", s)
    out = []
    for p in parts:
        if p.startswith("<"):
            out.append(p)
        else:
            p = re.sub(r"\*\*([^*\n]{1,200})\*\*", r"<strong>\1</strong>", p)
            out.append(p)
    return "".join(out)

body_start = t.find("<body")
head_end = t.find("</head>") + 7
head, body = t[:head_end], t[head_end:]
body2 = fix_text_nodes(body)
body2 = re.sub(r"<p>&gt;\s*", "<p>", body2)
assert body2.count("&gt;") == 0, "剩余 &gt;"
assert len(re.findall(r"(?<![0-9*])\*\*", body2)) == 0, "剩余 **"

# ---- 2. head meta
old_meta = re.search(r'<meta name="description" content="[^"]*">', head)
assert old_meta, "no description"
head = head.replace(old_meta.group(0), f'<meta name="description" content="{DESC}">')

if "og:description" in head:
    head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  f'<meta property="og:description" content="{DESC}">', head)
if "og:site_name" not in head:
    head = head.replace(f'<meta property="og:url" content="https://najieip.com/najie/blog/{slug}.html">',
                        f'<meta property="og:url" content="https://najieip.com/najie/blog/{slug}.html">\n'
                        f'<meta property="og:image" content="{OGIMG}">\n'
                        f'<meta property="og:site_name" content="纳杰觅理">')
else:
    if "og:image" not in head:
        head = re.sub(r'(<meta property="og:site_name"[^>]*>)', rf'\1\n<meta property="og:image" content="{OGIMG}">', head)
head = re.sub(r'<meta name="twitter:card" content="[^"]*">',
              '<meta name="twitter:card" content="summary_large_image">', head)
tw = (f'<meta name="twitter:title" content="{TITLE}">\n'
      f'<meta name="twitter:description" content="{DESC}">\n'
      f'<meta name="twitter:image" content="{OGIMG}">')
if "twitter:title" not in head:
    head = head.replace('<meta name="twitter:card" content="summary_large_image">',
                        '<meta name="twitter:card" content="summary_large_image">\n' + tw)
if 'name="keywords"' not in head:
    head = head.replace("</head>", f'<meta name="keywords" content="{KW}">\n</head>')

# JSON-LD 加 image（Article 块）
lds = re.findall(r'(<script type="application/ld\+json">)(.*?)(</script>)', head, re.S)
new_head = head
for open_tag, body_ld, close_tag in lds:
    try:
        obj = json.loads(body_ld)
    except Exception as e:
        raise SystemExit("LD parse fail %s" % e)
    if obj.get("@type") == "Article" and "image" not in obj:
        obj["image"] = OGIMG
        obj["description"] = DESC
        new_head = new_head.replace(open_tag + body_ld + close_tag,
                                    open_tag + json.dumps(obj, ensure_ascii=False) + close_tag)
head = new_head
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S):
    json.loads(blk)

t2 = head + body2

# ---- 3. 断言：正文文本不变（剥 h1/h2/标签/strong/&gt; 后）
def textify(s):
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&gt;", "").replace("&nbsp;", " ").replace("*", "")
    return re.sub(r"\s+", "", s)
a1 = textify(orig[orig.find("<body"):])
a2 = textify(t2[t2.find("<body"):])
a1n = a1.replace("**", "")
if a1n != a2:
    import difflib
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a1n, a2, autojunk=False).get_opcodes():
        if tag != "equal":
            print(tag, repr(a1n[max(0,i1-30):i2+30]), "||", repr(a2[max(0,j1-30):j2+30]))
    raise SystemExit("正文文本被改动 len %d vs %d" % (len(a1n), len(a2)))

open(path, "w", encoding="utf-8").write(t2)
if not os.path.exists(img):
    shutil.copy(cover, img)
print("WROTE", path, len(t2.encode()), "img", os.path.exists(img), os.path.getsize(img))
