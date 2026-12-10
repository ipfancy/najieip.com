#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-10 夜班 deploy-log 追加（文本手术，schema 对齐当前 7 键档）"""
import json, os

REPO = os.path.expanduser("~/wiki/najieip-verify")
P = os.path.join(REPO, "site-inbox", "deploy-log.json")
raw = open(P, encoding="utf-8").read()
prev = json.loads(raw)
last = prev["deploys"][-1]
print("LAST KEYS:", list(last.keys()), "n=", len(prev["deploys"]))

entry = {
    "date": "2026-12-10",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "cc9c324",
    "action": ("重建今日裸发布畸形页 najie/blog/20261210-mili-trademark-nonuse-ex-officio（原 h1=0、ld=0、无 og:image、描述复读标题 28 字）"
               "→ 按 md 源整页重建套同日 najie 房屋，6,953B→10,825B：h1=1 / 6 个 h2 / Article+BreadcrumbList JSON-LD（剔模板 FAQPage）"
               "schema.org=2 / 真摘要 178 字 / 封面 316KB 入库 / 正文逐段包含 1570=1570 一字未改；"
               "articles.json 守卫隔离 2 条（312→310，首页 top6 全有页面）；sitemap 看门 exit 0（479 loc 无 diff）。"
               "线上 ACTIONS cc9c324 completed/success：文章页 200（h1=1 ld=2 schema=2 ogimg=True stars=0）、封面 200、"
               "najie 索引卡 1、主索引卡 1、articles.json=310、sitemap 命中 1。"
               "另：12-08/12-09 两篇 md 包含断言初判 False 属源文缺失（仅存 _163/_zhihu 渠道变体）假失败；"
               "12-10 另两篇 md 未在 .published.json 登记，属未发布草稿，不补页。"),
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), "schema mismatch"

TAIL = "\n]\n}"
r = raw.rstrip("\n")
assert r.endswith(TAIL), repr(r[-20:])
idx = r.rfind("\n]")
head = r[:idx]          # 以最后一条 entry 的 } 结尾
lines = ",\n  {\n" + ",\n".join(
    f'   {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in entry.items()
) + "\n  }"
new = head + lines + "\n]\n}"
out = json.loads(new)
assert list(out["deploys"][-1].keys()) == list(last.keys())
print("OK entries:", len(out["deploys"]))
open(P, "w", encoding="utf-8").write(new)
print("WROTE", len(new.encode()), "bytes")
