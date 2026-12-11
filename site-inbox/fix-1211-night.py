#!/usr/bin/env python3
# SiteOps 1211 夜修：articles.json 去 /site-inbox/ 违例条目（有品牌规范页的重复项）+ 清冗余副本 + 正文包含/canonical 校验
import os, re, json, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
ART = "/Users/ziganghe/wiki/digital-employees/articles"
APPLY = "--apply" in sys.argv

ajp = os.path.join(REPO, "articles.json")
raw = open(ajp, encoding="utf-8").read()
d = json.loads(raw)
arr = d if isinstance(d, list) else d.get("articles", [])

def canon_of(site_inbox_url):
    fn = os.path.basename(site_inbox_url)
    for b in ("mili", "najie", "aipunajie"):
        if os.path.exists(os.path.join(REPO, b, "blog", fn)):
            return f"/{b}/blog/{fn}"
    return None

drop, repoint = [], []
for e in arr:
    u = e.get("url", "")
    if u.startswith("/site-inbox/"):
        c = canon_of(u)
        if c:
            repoint.append((u, c, e.get("title", "")[:40]))
        else:
            drop.append((u, e.get("title", "")[:40]))

print("REPOINT", repoint)
print("DROP(no canon page)", drop)

new = []
for e in arr:
    u = e.get("url", "")
    m = dict((a, b) for a, b, _ in repoint)
    if u in m:
        c = m[u]
        # 若品牌规范页已有同文条目 → 直接去重；否则改指向
        if any(x.get("url") == c for x in arr):
            continue
        e = dict(e); e["url"] = c
    elif u in dict((a, _) for a, _ in drop):
        continue
    new.append(e)

print("AJ", len(arr), "->", len(new))

# 正文包含 + canonical 校验（近 2 日两篇线上文章）
def textify(s):
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<")
    for ch in "\"\u201c\u201d'\u2018\u2019*| \t\r\n:-":
        s = s.replace(ch, "")
    return s

NEWFILES = ["20261210-mili-trademark-nonuse-ex-officio", "20261211-mili-trademark-revocation-review-deadline"]
for stem in NEWFILES:
    md = open(os.path.join(ART, stem + ".md"), encoding="utf-8").read()
    body = md.split("\n---", 1)[1] if md.startswith("---") else md
    md_txt = textify(body)
    p = os.path.join(REPO, "najie/blog", stem + ".html")
    t = open(p, encoding="utf-8").read()
    art = t[t.find("<article"):t.find("</article>")] if "<article" in t else t[t.find("<body"):]
    pg = textify(art)
    can = re.search(r'<link rel="canonical" href="([^"]+)"', t)
    print(f"{stem}: md_contained={md_txt in pg} len_md={len(md_txt)} len_pg={len(pg)} canonical={can.group(1) if can else None}")

if APPLY:
    if isinstance(d, list):
        out = new
    else:
        d["articles"] = new; out = d
    open(ajp, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    # 清冗余 site-inbox 副本（与品牌页字节相同才删）
    removed = []
    for u, c, _ in repoint:
        sp = os.path.join(REPO, u.lstrip("/"))
        cp = os.path.join(REPO, c.lstrip("/"))
        if os.path.exists(sp) and os.path.exists(cp):
            if open(sp, "rb").read() == open(cp, "rb").read():
                os.remove(sp); removed.append(u)
            else:
                print("KEEP-DIFF", u)
    print("REMOVED", removed)
    print("APPLIED")
