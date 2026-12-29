#!/usr/bin/env python3
"""修 2026-12-29 两处：① articles.json 缩进改回 indent=1 ② mili 索引新卡 href 相对路径"""
import json, os, subprocess, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
SLUG = "20261229-mili-trademark-pledge-online"
BASE = "56393bb"
APPLY = "--apply" in sys.argv

# --- ① articles.json 回到上游版本再插条目 ---
old = subprocess.run(["git", "-C", REPO, "show", f"{BASE}:articles.json"],
                     capture_output=True, text=True).stdout
d = json.loads(old)
arr = d if isinstance(d, list) else d["articles"]
entry = {"url": f"/mili/blog/{SLUG}.html",
         "title": "商标质押第34号通知：450元续展费没交，质权就落空",
         "date": "2026-12-29", "site": "纳杰觅理"}
arr = [x for x in arr if SLUG not in json.dumps(x, ensure_ascii=False)]
arr.insert(0, entry)
trail = "\n" if old.endswith("\n") else ""
new = json.dumps(arr, ensure_ascii=False, indent=1) + trail
print("articles.json total", len(arr), "new_bytes", len(new.encode()), "old_bytes", len(old.encode()))
if APPLY:
    open(os.path.join(REPO, "articles.json"), "w", encoding="utf-8").write(new)

# --- ② mili 索引新卡 href 修正 ---
p = os.path.join(REPO, "mili/blog/index.html")
t = open(p, encoding="utf-8").read()
bad = f'<h2><a href="./20261228-mili-expired-patent-marking.html">商标质押第34号通知'
good = f'<h2><a href="./{SLUG}.html">商标质押第34号通知'
print("bad_href_found", t.count(bad))
if t.count(bad) == 1:
    t2 = t.replace(bad, good)
    print("new card title occurrences:", len(__import__("re").findall(r'<h2><a href="[^"]*' + SLUG, t2)))
    if APPLY:
        open(p, "w", encoding="utf-8").write(t2)
        print("WROTE mili index")
