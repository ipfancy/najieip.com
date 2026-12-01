#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""log-1201.py — 追加 12-01 夜班 deploy-log 条目（文本手术，+15 行 / 0 删除）"""
import json, subprocess, os, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
P = os.path.join(REPO, "site-inbox", "deploy-log.json")
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
print("LAST KEYS:", list(last.keys()))
print("LAST RESULT:", last.get("result"), "| count:", len(d["deploys"]))

entry = {
    "date": "2026-12-01",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜间班）",
    "commit": "326adc1",
    "action": "重建 najie 动态标志裸发布页（h1=0/ld=0/无og:image/description复读标题）+ 封面入库 + articles.json 隔离 2 条",
    "files_changed": [
        "najie/blog/20261201-najie-dynamic-mark-filing.html",
        "img/20261201-najie-dynamic-mark-filing.png",
        "articles.json",
        "articles-quarantine-20261201.json",
        "site-inbox/fix-1201-page.py",
        "site-inbox/guard-0918-articles-json.py",
        "site-inbox/log-1201.py"
    ],
    "cards_added": 0,
    "attribution": "najie",
    "verification": "核心 6 页 200（/najie/ 首轮 000 重试即 200）；线上文章页 10,315B 与本地字节一致；h1=1 / ld=2（Article+BreadcrumbList，含 @context）/ og:image=1 / **=0；封面 315,386B 线上 200；najie 索引 149 卡、主索引 344 卡，当日文各 hit=1；live articles.json 291 条；sitemap 456 loc（当日文已在，看门 exit 0 无 diff）",
    "defects_found": "上游裸发布档 1 例：h1=0 / ld=0 / 无 og:image / og:site_name / keywords / twitter 标题图像 / description 复读标题（7,353B）；articles.json 2 条路径不在品牌白名单",
    "notes": "正文按 md 源整页重建（房屋取 11-29 najie 精修页），md 全文包含断言=True 一字未改；3 个 h2 路标与 md 一致；直引号转中文引号",
    "result": "PASS"
}
assert list(entry.keys()) == list(last.keys()), "schema mismatch %s vs %s" % (list(entry.keys()), list(last.keys()))

TAIL = "\n  }\n ]\n}"
r = raw.rstrip("\n")
assert r.endswith(TAIL), "tail mismatch: %r" % r[-40:]
head = r[:-len(TAIL)] + "\n  }"
lines = []
for k, v in entry.items():
    lines.append('   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)))
body = ",\n  {\n" + ",\n".join(lines) + "\n  }"
new = head + body + "\n ]\n}" + ("\n" if raw.endswith("\n") else "")

json.loads(new)
assert len(json.loads(new)["deploys"]) == len(d["deploys"]) + 1
open(P, "w", encoding="utf-8").write(new)
print("APPENDED, now", len(json.loads(new)["deploys"]), "entries")
print(subprocess.run(["git", "-C", REPO, "diff", "--stat", "site-inbox/deploy-log.json"], capture_output=True, text=True).stdout)
