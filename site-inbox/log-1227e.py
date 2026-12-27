#!/usr/bin/env python3
# SiteOps 12-27 晚班：清理 site-inbox 上游副本 + deploy-log 追加（文本手术 +15/0）
import json, os

REPO = os.path.expanduser("~/wiki/najieip-verify")
SLUG = "20261227-mili-livestream-trademark"
dup = f"{REPO}/site-inbox/{SLUG}.html"
page = f"{REPO}/mili/blog/{SLUG}.html"
if os.path.exists(dup):
    assert open(dup, "rb").read() == open(page, "rb").read(), "副本与已发布页不同，不删"
    os.remove(dup)
    print("removed inbox dup")

p = f"{REPO}/site-inbox/deploy-log.json"
raw = open(p, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-20:])
d = json.loads(raw)
last = d["deploys"][-1]

entry = {
    "date": "2026-12-27",
    "time": "22:05",
    "agent": "SiteOps",
    "round": "每日运营（周日晚间班）",
    "commit": "",
    "action": "每日巡检：核心6页HTTP + 当日新文页面六项/JSON-LD解析 + 三索引卡逐slug + articles.json守卫 + sitemap/feed收录 + site-inbox上游副本清理",
    "files_changed": ["site-inbox/diag-1227e.py", "site-inbox/log-1227e.py", "site-inbox/deploy-log.json", "site-inbox/20261227-mili-livestream-trademark.html(删除副本)"],
    "cards_added": 0,
    "attribution": "mili/blog/20261227-mili-livestream-trademark.html",
    "verification": "核心6页 6/6=200（首轮即通，零瞬断）；当日文 11,992B：h1=1/h2 有/ld=2 两块 json.loads 全通（Article+BreadcrumbList）/og:image+twitter 齐/description 182 字非标题复读/** 0/裸表 0/schema.org×2 且 https://*** 0；品牌索引 mili 该 slug 卡 1 张（238 卡）、主索引 1 张（412 卡）；articles.json 339/339 零违例、首页 top6 六条全有页面；sitemap 收录 1 处、feed.xml 2 处；site-inbox 副本与已发布页字节全等 → 按行规删除",
    "defects_found": "无（当日文上游发布已含站点页+双索引+BlogPosting+封面图；早班已报零缺陷）",
    "notes": "当日 md 基源缺失（articles/ 仅有 _163/_zhihu/_bilibili/_toutiao/_weibo 渠道副本），正文包含判据本轮未复验——早班 diag-1227-md.py 已过；行规：md 基源缺失时从已发布 HTML <article> 抽正文，勿判缺损。",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

def kv(k, v):
    return "   " + json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)

block = ",\n  {\n" + ",\n".join(kv(k, entry[k]) for k in entry) + "\n  }"
new = raw[:-len(TAIL)] + "\n  }" + block + "\n]\n}"
chk = json.loads(new)
assert len(chk["deploys"]) == len(d["deploys"]) + 1
assert list(chk["deploys"][-1].keys()) == list(last.keys())
open(p, "w", encoding="utf-8").write(new)
print("appended, entries:", len(chk["deploys"]))
