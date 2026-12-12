#!/usr/bin/env python3
"""SiteOps 2026-12-12: 精修 mili 裸发布畸形页（h1=0 / ld=0 / 无 og:image / desc 复读 / 裸 markdown 表）"""
import os, re, json, copy, shutil, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
ART = os.path.expanduser("~/wiki/digital-employees/articles")
SLUG = "20261212-mili-administrative-review-time-limit"
TARGET = os.path.join(REPO, "mili/blog", SLUG + ".html")
TPL = os.path.join(REPO, "mili/blog/20261209-mili-patent-inventive-step-own-spec.html")
APPLY = "--apply" in sys.argv

t = open(TARGET, encoding="utf-8").read()
tpl = open(TPL, encoding="utf-8").read()

# ---------- 1. body transforms ----------
body_start = t.find("</head>") + 7
head_orig, body = t[:body_start], t[body_start:]

art_m = re.search(r"(<article[^>]*>)", body)
assert art_m, "no <article>"

lines = body
# a. drop escaped comment paragraphs
lines = re.sub(r"<p[^>]*>\s*&lt;!--.*?--&gt;\s*</p>\s*", "", lines, flags=re.S)
# b. pipe table -> table.data
def conv(m):
    rows = re.findall(r"<p>\s*\|(.*?)\|\s*</p>", m.group(0))
    cells = [[c.strip() for c in r.split("|")] for r in rows]
    cells = [c for c in cells if not all(re.fullmatch(r":?-{2,}:?", x or "-") for x in c)]
    if not cells:
        return ""
    th = "".join(f"<th>{c}</th>" for c in cells[0])
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:])
    return f'<table class="data"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>\n  '
lines, ntab = re.subn(r'(?:<p>\s*\|.*?\|\s*</p>\s*)+', conv, lines, flags=re.S)

# c. ASCII quotes in text nodes only
def zh(s):
    s = re.sub(r'"([^"<>]{1,120})"', "\u201c\\1\u201d", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff])'([^'<>]{1,60})'(?=[\u4e00-\u9fff])", "\u2018\\1\u2019", s)
    return s
parts = re.split(r"(<[^>]+>)", lines)
lines = "".join(p if p.startswith("<") else zh(p) for p in parts)

# d. insert h1 after <article ...>
title = "被罚不服别急着告：60日、6个月、15日，错过一个就翻不了案"
if not re.search(r"<h1[\s>]", lines):
    lines = re.sub(r"(<article[^>]*>)", r"\1\n  <h1>" + title + "</h1>", lines, count=1)

body_new = lines

# ---------- 2. text equality guard ----------
def textify(s):
    s = re.sub(r"&lt;!--.*?--&gt;", " ", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<h1.*?</h1>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    for ch in '|"\'“”‘’':
        s = s.replace(ch, "")
    return re.sub(r"\s+", "", s)

tb, nb = textify(body), textify(body_new)
print("text_equal:", tb == nb, "| orig", len(tb), "new", len(nb))
if tb != nb:
    import difflib
    for i, (a, b) in enumerate(zip(tb, nb)):
        if a != b:
            print("diff_at", i, repr(tb[max(0,i-40):i+40]), "||", repr(nb[max(0,i-40):i+40]))
            break
    if len(tb) != len(nb) and tb[:min(len(tb),len(nb))] == nb[:min(len(tb),len(nb))]:
        print("tail diff:", repr(tb[min(len(tb),len(nb)):][:80]), "||", repr(nb[min(len(tb),len(nb)):][:80]))

# ---------- 3. head rebuild ----------
summary = "2025年全国办理行政复议111.5万件，比新法实施前增长173%。本文只讲时间：申请复议60日、直接起诉6个月、不服复议决定再起诉15日，以及未告知救济权的最长1年与5年/20年最长保护期，并给出送达日期、起算点、中断情形的核对清单。"
OGIMG = "https://najieip.com/img/" + SLUG + ".png"
head_tpl = tpl[:tpl.find("</head>")]
head_tpl = re.sub(r"<title>.*?</title>", f"<title>{title} — 纳杰觅理</title>", head_tpl, flags=re.S)
head_tpl = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + summary + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + " — 纳杰觅理" + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + summary + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + title + " — 纳杰觅理" + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + summary + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + f"https://najieip.com/mili/blog/{SLUG}.html" + m.group(2), head_tpl)
head_tpl = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + f"https://najieip.com/mili/blog/{SLUG}.html" + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta property="og:image" content=")[^"]*(")', lambda m: m.group(1) + OGIMG + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', lambda m: m.group(1) + OGIMG + m.group(2), head_tpl)
head_tpl = re.sub(r'(<meta name="keywords" content=")[^"]*(")', lambda m: m.group(1) + "行政复议期限,行政诉讼起诉期限,60日,6个月,15日,救济权告知,最长保护期" + m.group(2), head_tpl)

# JSON-LD: deepcopy template objects, override
blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', head_tpl, re.S)
new_blocks = []
for b in blocks:
    o = json.loads(b)
    if isinstance(o, dict):
        o = {"@context": "https://schema.org", **{k: v for k, v in o.items() if k != "@context"}}
    s = json.dumps(o, ensure_ascii=False)
    if o.get("@type") == "Article":
        o.update({"headline": title, "description": summary, "image": OGIMG,
                  "datePublished": "2026-12-12", "dateModified": "2026-12-12",
                  "keywords": "行政复议期限,行政诉讼起诉期限,60日,6个月,15日,救济权告知"})
        if "mainEntityOfPage" in o:
            o["mainEntityOfPage"] = {"@type": "WebPage", "@id": f"https://najieip.com/mili/blog/{SLUG}.html"}
        if "url" in o:
            o["url"] = f"https://najieip.com/mili/blog/{SLUG}.html"
        if isinstance(o.get("author"), dict):
            o["author"] = {"@type": "Person", "name": "何自刚", "jobTitle": "知识产权律师"}
    elif o.get("@type") == "BreadcrumbList":
        il = o.get("itemListElement", [])
        if len(il) >= 3:
            il[2].update({"name": title, "item": f"https://najieip.com/mili/blog/{SLUG}.html"})
    new_blocks.append(json.dumps(o, ensure_ascii=False))

# replace block bodies in order
it = iter(new_blocks)
head_new = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)',
                  lambda m: m.group(1) + next(it) + m.group(3), head_tpl, flags=re.S)

page = head_new + "</head>" + body_new

# ---------- 4. assertions ----------
h1 = len(re.findall(r"<h1[\s>]", page))
ld = page.count("application/ld+json")
stars = re.sub(r"[0-9]\*{2,}[0-9.]*", "", page).count("**")
pipe = len(re.findall(r"<p>\s*\|", page))
desc = re.search(r'<meta name="description" content="([^"]*)"', page).group(1)
print(f"h1={h1} ld={ld} stars={stars} pipe={pipe} desc_len={len(desc)} tables={page.count('<table')}")
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
    json.loads(blk)
print("ld json all parse OK")
print("schema.org count:", page.count("https://schema.org"), "| mask:", page.count("https://***"))
assert h1 == 1 and ld == 2 and stars == 0 and pipe == 0 and len(desc) > 80 and tb == nb

if APPLY:
    open(TARGET, "w", encoding="utf-8").write(page)
    print("WROTE", len(page.encode()), "bytes (was", len(t.encode()), ")")

# ---------- 5. cover ----------
cands = [os.path.join(ART, f"cover-{SLUG}.png"), os.path.join(ART, f"cover-{SLUG}-wide.png")]
cover = next((c for c in cands if os.path.exists(c)), None)
if not cover:
    alt = [g for g in __import__("glob").glob(os.path.join(ART, "cover-2026121*.png")) if "administrative" in g]
    cover = alt[0] if alt else None
print("cover:", cover)
if cover and APPLY:
    dst = os.path.join(REPO, "img", SLUG + ".png")
    shutil.copyfile(cover, dst)
    print("cover copied ->", dst, os.path.getsize(dst))
