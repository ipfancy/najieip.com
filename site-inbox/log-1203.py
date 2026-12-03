#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1203 夜班：deploy-log 文本手术追加 + 日报落盘"""
import json, os, re, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
LOG = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(LOG, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
print("LAST_KEYS", list(last.keys()))
print("LAST", last.get("date"), last.get("result"))

entry = {
    "date": "2026-12-03",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜间）",
    "commit": "1e92461",
    "action": "精修当日商标注销页（og/twitter 全套+真摘要+**→strong+清 &gt; 泄漏）；articles.json 守卫第 25 次隔离",
    "files_changed": ["najie/blog/20261203-mili-trademark-after-company-deregistration.html",
                      "img/20261203-mili-trademark-after-company-deregistration.png",
                      "articles.json", "articles-quarantine-20261203.json"],
    "cards_added": 0,
    "attribution": "上游已发品牌卡+主卡（各 1 张），本轮零补卡",
    "verification": "线上 200 且与本地字节 IDENTICAL 9,611B；h1=1 ld=2 og:image/site_name twitter 全套 keywords 齐备 desc 120 字 stars=0；封面 200；live articles.json=295；sitemap loc=460 (看门 exit 0 无回灌)；6/6 核心页 200",
    "defects_found": ["当日页 og:image/twitter 缺、description 复读标题、** 未转 strong、<p>&gt; 泄漏"],
    "notes": "articles.json 297→295；三项 live 判据脚本因 curl 截断误报，直连复验字节一致",
    "result": "PASS",
}
txt = json.dumps(entry, ensure_ascii=False)
if list(entry.keys()) != list(last.keys()):
    raise SystemExit("SCHEMA MISMATCH %s vs %s" % (list(entry.keys()), list(last.keys())))

# 文本手术：行内嵌式追加
TAIL = "\n  }\n ]\n}"
r = raw.rstrip("\n")
assert r.endswith(TAIL), "TAIL mismatch"
head = r[:-len(TAIL)] + "\n  }"
keys = list(entry.keys())
lines = []
for k in keys:
    v = json.dumps(entry[k], ensure_ascii=False, indent=None)
    lines.append('   "%s": %s' % (k, v))
ins = ",\n  {\n" + ",\n".join(lines) + "\n  }"
new = head + ins + "\n ]\n}"
json.loads(new)
open(LOG, "w", encoding="utf-8").write(new)
print("LOG_OK entries", len(json.loads(new)["deploys"]))

# 日报
rep = os.path.expanduser("~/wiki/digital-employees/reports/siteops-daily-20261203.md")
body = """# SiteOps 日报 — 2026-12-03（夜间 22:00）

## 核心页面
✅ 6/6 返回 200（首页 / mili / najie / blog / sitemap.xml / llms.txt）

## 近 3 日文章五段巡检（6 篇）
✅ 页面存在 + 六项判据：6/6 通过（1 篇修复后达标）
✅ 品牌索引卡 6/6、主索引卡 6/6（零补卡）
✅ articles.json 首页 top6 六条全部有页面

## 本轮修复
⚠️→✅ 当日「商标注销」页：上游已补 h1+JSON-LD，仍缺 og:image/og:site_name/keywords/twitter 标题图像、description 复读标题（21 字）、`**` 4 处未转、`<p>&gt;` 泄漏
   → 7,704B 修至 9,611B，正文一字未改（剥 h1/h2/`*` 后逐字相等），封面 308KB 入库
   → 线上 200 且与本地字节 IDENTICAL，封面 200

## 数据卫生
✅ articles.json 守卫第 25 次隔离：297 → 295（违例 2 条路径不在品牌白名单），隔离档累计 53 条
✅ sitemap 看门 exit 0（460 loc 不变，无回灌）

## 结论
全站健康；本轮 4 项缺陷已修并线上验证。
"""
os.makedirs(os.path.dirname(rep), exist_ok=True)
open(rep, "w", encoding="utf-8").write(body)
print("REPORT", rep, os.path.getsize(rep))
