#!/usr/bin/env python3
"""SiteOps 2026-12-31 夜班收尾：清 site-inbox 重复副本 + deploy-log 追加"""
import os, json, re

REPO = "/Users/ziganghe/wiki/najieip-verify"
BRANDS = ["mili", "najie", "aipunajie"]

removed = []
for fn in sorted(os.listdir(os.path.join(REPO, "site-inbox"))):
    if not re.match(r"^2026\d{4}-.*\.html$", fn):
        continue
    p = os.path.join(REPO, "site-inbox", fn)
    a = open(p, "rb").read()
    for b in BRANDS:
        q = os.path.join(REPO, b, "blog", fn)
        if os.path.exists(q) and open(q, "rb").read() == a:
            os.remove(p)
            removed.append(f"site-inbox/{fn}")
            break
print("removed:", removed)

LOG = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(LOG, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-40:])
head = raw[:-len(TAIL)] + "\n  }"
d = json.loads(raw)
last = d["deploys"][-1]

entry = {
    "date": "2026-12-31",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（周四晚间班）",
    "commit": "pending",
    "action": "每日巡检：核心 6 页 200（零瞬断）；12-27~12-31 六篇文章页六项判据全过（h1=1 / ld=2 / og:image / description 真摘要 / **=0 / 无裸表 / 无 frontmatter 泄漏）、md 与页面正文一致性无缺段、品牌索引卡与主索引卡各 1 张；articles.json 344/344 零违例、首页 top6 六条全有页面；sitemap 526 loc 已含今日 slug、feed 70 条含今日 slug；线上今日页与本地字节完全一致（11,863B delta 0）；清 site-inbox 3 个与已发布页字节相同的上游副本",
    "files_changed": 5,
    "cards_added": 0,
    "attribution": "mili 20261231-mili-trademark-law-version",
    "verification": "核心 6 页 200；mili 索引线上 264,153B 与本地一致且今日卡 HIT；主索引 254,708B 一致且今日卡 HIT；sitemap 线上 526 loc = 本地；今日页线上 11,863B 与本地字节相同（ld=2 / og:image / h1=1）；articles.json 守卫 344/344",
    "defects_found": "0 项需修复；记录两条观察：(1) content.db articles 表最新 publish_date 停在 2026-12-06（129 条），12 月新文靠 .published.json 与站点文件核对，属上游登记滞后；(2) <p>---</p> 分隔符为房屋模板产物（42/456 页），非 frontmatter 泄漏，不动",
    "notes": "无补卡、无修复、无隔离；sitemap-auto 看门待跑；deploy-log 文本手术追加（+15 行 / 0 删除）",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

ins = ",\n  {\n" + ",\n".join(
    "   " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False) for k, v in entry.items()
) + "\n  }"
new = head + ins + "\n]\n}"
d2 = json.loads(new)
assert len(d2["deploys"]) == len(d["deploys"]) + 1
open(LOG, "w", encoding="utf-8").write(new)
print("entries now", len(d2["deploys"]))
