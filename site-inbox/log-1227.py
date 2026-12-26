#!/usr/bin/env python3
"""SiteOps 12-27 每日运营 deploy-log 追加（文本手术，+15 行 / 0 删除）"""
import json, subprocess, os

REPO = os.path.expanduser("~/wiki/najieip-verify")
P = os.path.join(REPO, "site-inbox/deploy-log.json")

raw = subprocess.check_output(["git", "-C", REPO, "show", "origin/main:site-inbox/deploy-log.json"]).decode()
d = json.loads(raw)
last = d["deploys"][-1]

entry = {
    "date": "2026-12-27",
    "time": "04:06",
    "agent": "SiteOps",
    "round": "每日运营（周日早间班）",
    "commit": "",
    "action": "每日巡检：核心6页HTTP + 近3日新文页面六项/正文md包含 + 三索引卡逐slug核对 + articles.json守卫 + 索引/feed对账 + sitemap看门 + 线上字节终验",
    "files_changed": ["site-inbox/diag-1227.py", "site-inbox/diag-1227-md.py", "site-inbox/log-1227.py", "site-inbox/deploy-log.json"],
    "cards_added": 0,
    "attribution": "n/a",
    "verification": "核心6页 6/6=200（零瞬断，无需重试）；近3日三篇文逐篇过五段判据 —— mili 12-26 AI编裁员谣言判赔2.3万：11773B / h1=1 / ld=2(Article+BreadcrumbList, schema.org 2) / og:image 有 / desc 261 字非标题复读 / ** 0 / 裸表 0 / canonical 指本目录 / 正文 md 全文包含 True（1720==1720，源档已改名为 .md.bak-20261226-070521）；najie 12-25 706号公告清理 11743B / mili 12-24 员工贷款5000万 11833B（h2=6）：六项全过；三篇品牌索引卡=1、主索引卡=1、feed 含 slug、sitemap 含 slug（零补卡）；3 个 FAQ 页 12-24 卡各 1；articles.json 守卫 338/338 零违例、首页 slice(0,6) 六条全有页面；site-index-sync 干跑 334 篇缺口 0；sitemap-auto 看门 exit 0 静默（517 loc 无 diff）；线上字节终验：文章页 / 三索引 / feed.xml / articles.json 六项全部 IDENTICAL —— FAILURES=NONE",
    "defects_found": 0,
    "notes": "零缺陷日。① 12-26 文源 md 被上游改名为 .md.bak-20261226-070521，正文包含校验改用该档通过（1720==1720），页尾未截断；② 该页 h2=0（源文小标题写为独立加粗行，正文一字未少）记录不修，避免改正文；③ articles 目录有 4 篇未发布 md（mili 12-25 gaoqi-reuse-ip / nice-class-2027、12-26 ai-cover-four-rights / employee-departure-secrets），.published.json 无记录、站上无页属排期未到，非「已发布缺页」；④ content.db articles 表最新 publish_date 仍为 2026-12-06（表陈旧），发布判据一律以 .published.json 为准。",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-12:])
head = raw[:-len(TAIL)] + "\n  }"
lines = []
for k, v in entry.items():
    lines.append("   " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False))
new = head + ",\n  {\n" + ",\n".join(lines) + "\n  }" + "\n]\n}"
json.loads(new)  # self check
open(P, "w", encoding="utf-8").write(new)
print("OK deploys", len(json.loads(new)["deploys"]))
