#!/usr/bin/env python3
# 2026-12-08 夜班：mili 索引卡 + 主索引卡 + articles.json + feed
import re, os, sys, json
from datetime import datetime, timezone, timedelta

REPO = "/Users/ziganghe/wiki/najieip-verify"
APPLY = "--apply" in sys.argv
S07 = "20261207-mili-patent-legitimate-source-defense"
S08 = "20261208-mili-corporate-veil-piercing"
T07 = "专利法第77条：能免赔，不能接着卖"
D07 = "合法来源抗辩只免赔偿、不免停止销售：第77条三要件、销售者与使用者两格差别、函到后的时间线、三张纸怎么对上。"
T08 = "<title>"
t08 = open(os.path.join(REPO, "mili/blog", S08 + ".html"), encoding="utf-8").read()
T08 = re.search(r"<h1>(.*?)</h1>", t08, re.S).group(1)
m8 = re.search(r'<meta name="description" content="([^"]*)"', t08)
D08 = m8.group(1) if m8 else ""

def card_blocks(t):
    """返回 [(start,end,block)]，按 div 深度配对"""
    out, i = [], 0
    while True:
        s = t.find('<div class="article-card">', i)
        if s < 0: break
        d, j = 0, s
        while True:
            m = re.compile(r"<(/?)div\b").search(t, j)
            if not m: raise RuntimeError("unbalanced near %d" % s)
            d += -1 if m.group(1) else 1
            j = m.end()
            if d == 0:
                j = t.find(">", j) + 1     # 收尾 '>' 必须包含，否则新卡缺 </div>
                break
        out.append((s, j, t[s:j]))
        i = j
    return out

def card_date(blk):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", blk)
    return m.group(1) if m else ""

def insert_card(t, newblk, date, tag_label):
    blocks = card_blocks(t)
    # 找插入点：第一张日期 < date 的卡之前；否则插到首张卡之前
    pos = None
    for s, e, b in blocks:
        d = card_date(b)
        if d and d < date:
            pos = s; break
    if pos is None:
        pos = blocks[0][0] if blocks else t.find('<div class="container">')
    return t[:pos] + newblk + "\n  " + t[pos:], len(blocks)

def build_from(tpl_blk, slug, title, desc, date, url, tag):
    b = tpl_blk
    # href
    b = re.sub(r'(<h[23][^>]*><a href=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), b, count=1)
    b = re.sub(r'(<h[23][^>]*><a href="[^"]*">).*?(</a></h[23]>)', lambda m: m.group(1) + title + m.group(2), b, count=1, flags=re.S)
    # 整段重建 meta：<div class="meta"><span class="tag">X</span> DATE · ORG</div>
    mm = re.search(r'<div class="meta">(.*?)</div>', b, re.S)
    org = "北京觅理律师事务所"
    if mm:
        om = re.search(r'·\s*([^<]+)$', mm.group(1).strip())
        if om: org = om.group(1).strip()
    b = re.sub(r'<div class="meta">.*?</div>',
               '<div class="meta"><span class="tag">' + tag + '</span> ' + date + ' · ' + org + '</div>',
               b, count=1, flags=re.S)
    b = re.sub(r'<div class="date">[^<]*</div>', '<div class="date">' + date + '</div>', b)
    b = re.sub(r'(<p>).*?(</p>)', lambda m: m.group(1) + desc + m.group(2), b, count=1, flags=re.S)
    return b

report = {}

# ---------- 1. mili 品牌索引 ----------
p = os.path.join(REPO, "mili/blog/index.html")
t = open(p, encoding="utf-8").read()
have = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(S07), t))
report["mili_before"] = have
if have == 0:
    blocks = card_blocks(t)
    tplb = next((b for s, e, b in blocks if S08 in b), None)
    assert tplb, "no template card in mili index"
    nb = build_from(tplb, S07, T07, D07, "2026-12-07", "./" + S07 + ".html", "觅理")
    t2, ncards = insert_card(t, nb, "2026-12-07", "觅理")
    assert t2.replace(nb + "\n  ", "", 1) == t, "block-outside changed"
    report["mili_cards"] = (ncards, len(card_blocks(t2)))
    if APPLY: open(p, "w", encoding="utf-8").write(t2)
else:
    report["mili_cards"] = "already"

# ---------- 2. 主索引 ----------
p = os.path.join(REPO, "blog/index.html")
t = open(p, encoding="utf-8").read()
report["main_have_07"] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(S07), t))
report["main_have_08"] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(S08), t))
blocks = card_blocks(t)
tplb = next((b for s, e, b in blocks if "/mili/blog/" in b), None) or blocks[0]
for slug, title, desc, date in ((S08, T08, D08, "2026-12-08"), (S07, T07, D07, "2026-12-07")):
    cnt = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))
    if cnt: continue
    nb = build_from(tplb, slug, title, desc, date, "/mili/blog/" + slug + ".html", "觅理")
    t, ncards = insert_card(t, nb, date, "觅理")
    assert t.replace(nb + "\n  ", "", 1).count('<div class="article-card">') == ncards, "card count mismatch"
report["main_cards"] = len(card_blocks(t))
if APPLY: open(p, "w", encoding="utf-8").write(t)

# ---------- 3. articles.json ----------
p = os.path.join(REPO, "articles.json")
raw = open(p, encoding="utf-8").read()
aj = json.loads(raw)
lst = aj if isinstance(aj, list) else aj["articles"]
if not any(S07 in (a.get("url") or "") for a in lst):
    entry = {"url": "/mili/blog/" + S07 + ".html", "title": T07, "date": "2026-12-07", "site": "mili"}
    lst.insert(1, entry)   # 1208 已在 index0
    report["articles_json"] = "inserted at 1, n=%d" % len(lst)
    if APPLY:
        open(p, "w", encoding="utf-8").write(json.dumps(aj, ensure_ascii=False, indent=2) + "\n")
else:
    report["articles_json"] = "already"

# ---------- 4. feed.xml ----------
p = os.path.join(REPO, "feed.xml")
t = open(p, encoding="utf-8").read()
if S07 not in t:
    m = re.search(r"<item>.*?</item>", t, re.S)
    it = m.group(0)
    pub = datetime(2026, 12, 7, 16, 15, 19, tzinfo=timezone(timedelta(hours=8)))
    wd = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][pub.weekday()]
    pubdate = "%s, %02d %s %d %02d:%02d:%02d +0800" % (wd, pub.day, pub.strftime("%b"), pub.year, pub.hour, pub.minute, pub.second)
    new = it
    new = re.sub(r"<title>.*?</title>", "<title>" + T07.replace("&", "&amp;") + "</title>", new, flags=re.S)
    new = re.sub(r"<link>.*?</link>", "<link>https://najieip.com/mili/blog/" + S07 + ".html</link>", new, count=1, flags=re.S)
    new = re.sub(r"<guid[^>]*>.*?</guid>", '<guid isPermaLink="true">https://najieip.com/mili/blog/' + S07 + '.html</guid>', new, count=1, flags=re.S)
    new = re.sub(r"<pubDate>.*?</pubDate>", "<pubDate>" + pubdate + "</pubDate>", new, count=1, flags=re.S)
    new = re.sub(r"<description>.*?</description>", "<description>" + D07.replace("&", "&amp;") + "</description>", new, count=1, flags=re.S)
    t = t.replace(it, new + "\n    " + it, 1)
    report["feed"] = "inserted, pubDate=" + pubdate
    if APPLY: open(p, "w", encoding="utf-8").write(t)
else:
    report["feed"] = "already"

print(json.dumps(report, ensure_ascii=False, indent=1))
if not APPLY: print("DRY-RUN")
