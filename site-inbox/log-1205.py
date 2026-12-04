#!/usr/bin/env python3
"""2026-12-05 (第49周 GEO 周班) deploy-log 文本手术追加 — +15 行 / 0 删除"""
import json, os, subprocess, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
P = os.path.join(REPO, "site-inbox/deploy-log.json")
TAIL = "\n  }\n ]\n}"

raw = open(P, encoding="utf-8").read()
r = raw.rstrip("\n")
assert r.endswith(TAIL), "tail mismatch"
d = json.loads(r)
last = d["deploys"][-1]

entry = {
    "date": "2026-12-05",
    "time": "02:00",
    "agent": "SiteOps",
    "round": "第49周 GEO 周班（GEO 追踪 + 多语言同步）",
    "commit": "de5f5f5",
    "action": "第49周 GEO 18 检查点（秘塔 9/9 零墙连续第 7 周 + 元宝 9/9），0 命中，累计 286→304；★新判据：秘塔把已颁布的《中医药传统知识保护条例》（国务院令第850号，2026-11-09 公布/2027-01-01 施行）仍答成『尚未出台』，来源面板是条例草案；多语言同步 ART-2026-0140 祖传药方 → EN 14,977B + FR 15,511B（各 4 h2 / ld=2 / 零 CJK / 数字保真），en|fr 索引卡 36→37、中文页 hreflang 四值、sitemap 461→463",
    "files_changed": [
        "en/blog/20261128-mili-tcm-folk-prescription-en.html",
        "fr/blog/20261128-mili-tcm-folk-prescription-fr.html",
        "en/blog/index.html",
        "fr/blog/index.html",
        "mili/blog/20261128-mili-tcm-folk-prescription.html",
        "sitemap.xml",
        "site-inbox/geo-run-1205-metaso.py",
        "site-inbox/geo-run-1205-yuanbao.py",
        "site-inbox/geo-ingest-1205.py",
        "site-inbox/gen-1205-i18n-translate.py",
        "site-inbox/gen-1205-i18n-pages.py",
        "site-inbox/verify-1205-i18n.py",
        "site-inbox/geo-full-20261205/",
        "site-inbox/geo-metaso-1205.json",
        "site-inbox/geo-yuanbao-1205.json"
    ],
    "cards_added": 2,
    "attribution": "手工补 2 张英文/法文索引卡（本轮 i18n 新页），中文品牌卡与主卡本轮无新增需求",
    "verification": "本地 31 项断言 FAILURES=NONE（EN/FR 各 ld=2 parses / h1=1 / desc>120 / og+twitter / hreflang 四值 / 零 CJK（排除 lang-bar）/ schema.org 计数=2 / 无 ** 泄漏 / h2=4 / 索引卡命中 / 页面>9000B / 数字保真缺项 0；zh hreflang 四值 + canonical 自指 + 链 EN；sitemap 463 loc 且 lastmod 2026-12-05）；GEO：18 检查点全部有效零 blocked，DB 累计 304 检查点 / 1 命中",
    "defects_found": "① 秘塔知识库滞后：850 号令公布 26 天后仍答『条例尚未正式出台施行』，来源面板为『条例（草案）』；② 元宝首版检测脚本 25s 固定等待不足（body 122 字，页面仍『正在搜索资料』），改轮询到稳定后 9/9 正常；③ 元宝 q6『责令提交证据申请书』模板比我方文章更细 → 列入补稿清单",
    "notes": "秘塔本地 CDP 9225 连续第 7 周 9/9 零登录墙；本周起 GEO 全文落盘 site-inbox/geo-full-20261205/（DB 只存摘要）；元宝正文起点按查询词回显定位并剔除尾部 UI 块；i18n 逐语言单独请求（EN 用 30,000 形态 / FR 用 30 000 形态分别核）；中文页 og:image 指向 img/20261128-tcm-folk-prescription.png（仓库已有，324KB）",
    "result": "PASS",
}

assert list(entry.keys()) == list(last.keys()), f"schema mismatch {list(entry.keys())} vs {list(last.keys())}"

head = r[:-len(TAIL)] + "\n  }"
lines = []
for k, v in entry.items():
    lines.append("   " + json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False))
new = head + ",\n  {\n" + ",\n".join(lines) + "\n  }" + "\n ]\n}"

d2 = json.loads(new)
assert len(d2["deploys"]) == len(d["deploys"]) + 1
assert list(d2["deploys"][-1].keys()) == list(last.keys())
assert d2["deploys"][-1]["result"] == "PASS"

open(P, "w", encoding="utf-8").write(new)
print("APPENDED entries", len(d["deploys"]), "->", len(d2["deploys"]))
