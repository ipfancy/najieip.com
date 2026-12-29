#!/usr/bin/env python3
"""补卡: mili 品牌索引 + 主索引（20261229-mili-trademark-pledge-online）
用法: python3 gen-1229-cards.py [--apply]
"""
import json, os, re, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
SLUG = "20261229-mili-trademark-pledge-online"
BRAND = "mili"
DATE = "2026-12-29"
APPLY = "--apply" in sys.argv


def read(p):
    return open(p, encoding="utf-8").read()


def card_block(t, idx_path):
    """从索引里取 20261228 卡的整段（div 深度配对）"""
    anchor = re.search(r'<h2><a href="[^"]*20261228-mili-expired-patent-marking', t)
    if not anchor:
        return None
    start = t.rfind('<div class="article-card">', 0, anchor.start())
    depth, i = 0, start
    while i < len(t):
        m = re.match(r"</?div\b", t[i:])
        if m:
            tag = t[i:i+4]
            depth += -1 if tag.startswith("</") else 1
            if depth == 0:
                return t[start:i + 6]
        i += 1
    return None


def build_card(tpl_card, is_main):
    c = tpl_card
    c = c.replace("/mili/blog/20261228-mili-expired-patent-marking.html",
                  f"/{BRAND}/blog/{SLUG}.html")
    # title
    c = re.sub(r'(<h2><a href="[^"]*">)[^<]*(</a></h2>)',
               r"\1" + "商标质押第34号通知：450元续展费没交，质权就落空" + r"\2", c, count=1)
    # tag spans
    c = re.sub(r'(?:<span class="tag">[^<]*</span>\s*)+',
               '<span class="tag">觅理</span> ', c, count=1)
    # date
    c = re.sub(r"\d{4}-\d{2}-\d{2}", DATE, c, count=1)
    # excerpt
    desc = ("国家知识产权局办公室、金融监管总局办公厅国知办发运字〔2026〕34号：银行可在线提交商标专用权质权登记。"
            "少跑腿是真的，放款是另一回事。第八条第三项，有效期满未续展的商标不予登记，登记之后丧失专用权的还要撤销登记；"
            "质押押哪几件不是企业定，相同近似商标要一并登记；续展窗口期满前十二个月，宽展期再加六个月。")
    c = re.sub(r"<p>.*?</p>", "<p>" + desc + "</p>", c, count=1, flags=re.S)
    return c


def card_dates(t):
    """返回 [(pos_of_card_start, date)]"""
    out = []
    for m in re.finditer(r'<div class="article-card">', t):
        seg = t[m.start():m.start() + 900]
        d = re.search(r"(\d{4}-\d{2}-\d{2})", seg)
        out.append((m.start(), d.group(1) if d else ""))
    return out


for target, path in (("brand", os.path.join(REPO, BRAND, "blog/index.html")),
                     ("main", os.path.join(REPO, "blog/index.html"))):
    t = read(path)
    if re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(SLUG), t):
        print(f"{target}: already has card, skip")
        continue
    tpl_card = card_block(t, path)
    if not tpl_card:
        print(f"{target}: NO TEMPLATE CARD")
        continue
    card = build_card(tpl_card, target == "main")
    # 插入点：日期降序 -> 第一张日期 < 新日期 的卡之前；否则末尾卡之后
    pos = None
    for p, d in card_dates(t):
        if d and d < DATE:
            pos = p
            break
    if pos is None:
        # 插到最后一个卡之后（取最后一个卡的结束）
        last = [p for p, _ in card_dates(t)][-1]
        depth, i = 0, last
        while i < len(t):
            m = re.match(r"</?div\b", t[i:])
            if m:
                depth += -1 if t[i:i+4].startswith("</") else 1
                if depth == 0:
                    pos = i + 6
                    break
            i += 1
        t2 = t[:pos] + "\n  " + card + t[pos:]
    else:
        t2 = t[:pos] + card + "\n  " + t[pos:]
    # 结构自检
    ok_rt = t2.replace(card + "\n  ", "", 1) == t or t2.replace("\n  " + card, "", 1) == t
    n0 = t.count('class="article-card"')
    n1 = t2.count('class="article-card"')
    op0, cl0 = len(re.findall(r"<div\b", t)), t.count("</div>")
    op1, cl1 = len(re.findall(r"<div\b", t2)), t2.count("</div>")
    malformed = len(re.findall(r'<div class="article-card">\s*(?!<h2>)', t2))
    print(f"{target}: cards {n0}->{n1} divs {op0}/{cl0} -> {op1}/{cl1} roundtrip={ok_rt} "
          f"first_h2={card.lstrip(chr(10)+' ')[:22]!r}")
    if not ok_rt or n1 != n0 + 1 or (op1 - op0) != (cl1 - cl0):
        print(f"{target}: ASSERT FAIL, abort")
        sys.exit(1)
    if APPLY:
        open(path, "w", encoding="utf-8").write(t2)
        print(f"{target}: WROTE {path}")

# articles.json
ajp = os.path.join(REPO, "articles.json")
aj = json.loads(read(ajp))
if not isinstance(aj, list):
    aj = aj.get("articles", [])
has = any(SLUG in json.dumps(x, ensure_ascii=False) for x in aj)
print("articles.json has entry:", has, "total", len(aj))
if not has:
    entry = {"url": f"/{BRAND}/blog/{SLUG}.html",
             "title": "商标质押第34号通知：450元续展费没交，质权就落空",
             "date": DATE, "site": "纳杰觅理"}
    aj.insert(0, entry)
    print("would insert at 0; new total", len(aj))
    if APPLY:
        open(ajp, "w", encoding="utf-8").write(json.dumps(aj, ensure_ascii=False, indent=2) + "\n")
        print("WROTE articles.json")
