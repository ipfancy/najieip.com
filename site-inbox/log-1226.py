#!/usr/bin/env python3
"""追加第52周 GEO+i18n entry 到 deploy-log.json（文本手术，+N 行 / 0 删除）"""
import json

P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-30:])
head = raw[:-len(TAIL)] + "\n  }"
assert head.endswith("\n  }")

entry = {
    "date": "2026-12-26",
    "time": "02:00",
    "agent": "SiteOps",
    "round": "GEO 周追踪（第52周，周六班）",
    "commit": "",
    "action": "第52周 GEO 双平台 18 检查点（秘塔 9/9 零墙 + 元宝 9/9 全通，0 命中）+ ART-2026-0153 最高检三张牌 EN/FR 同步",
    "files_changed": ["site-inbox/geo-run-1226-metaso.py", "site-inbox/geo-run-1226-yuanbao.py",
                      "site-inbox/geo-ingest-1226.py", "site-inbox/geo-full-20261226/",
                      "site-inbox/gen-1226-i18n-translate.py", "site-inbox/gen-1226-i18n-pages.py",
                      "site-inbox/verify-1226-i18n.py", "site-inbox/live-1226.py",
                      "site-inbox/log-1226.py",
                      "en/blog/20261221-mili-ip-enforcement-supervision-three-cards-en.html",
                      "fr/blog/20261221-mili-ip-enforcement-supervision-three-cards-fr.html",
                      "mili/blog/20261221-mili-ip-enforcement-supervision-three-cards.html",
                      "en/blog/index.html", "fr/blog/index.html", "sitemap.xml",
                      "site-inbox/deploy-log.json"],
    "cards_added": 2,
    "attribution": "n/a",
    "verification": "GEO：秘塔 CDP9232 9/9 零墙、元宝 CDP9227 9/9（editor_ready 全 True），18 检查点 0 命中，累计 358/1；三篇 7–9 日龄首次有效判定；秘塔 0149-q2 数额标准答错（30万写成数额较大，实为50万起）、0150-q4 两平台同题误读（查询歧义）、元宝 0151-q9 比稿深（令77号第八条）；渠道覆盖秘塔 93 来源位 najieip.com 0。i18n：EN 17707B / FR 17939B，各 5 h2 + 1 表 + ld=2 + CJK 0；en/fr 索引 33→34 卡（div +2/+2）；中文页 hreflang 四值；sitemap 514→516；verify-1226-i18n.py CHECKS=67 FAILURES=0",
    "defects_found": 0,
    "notes": "第52周 GEO 周报已写 reports/geo-weekly-20261226.md。本周固化行规：①元宝编辑器就绪轮询（contenteditable 未就绪会只读首页）②选词须含可判定名词（口语设问两读法必误读）③「数额标准答错」独立成档可争夺位 ④i18n 数字核对放行复数/列举写法（articles 557 et 559）⑤索引卡计数用 class=\"article-card\" 不用子串 ⑥deploy-log 尾部现为 `\\n  }\\n]\\n}`（`]` 列 0），手术前须 repr 现看。",
    "result": "PASS",
}

last = json.loads(raw)["deploys"][-1]
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

lines = "".join(f'   {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)},\n'
                if k != "result" else f'   "result": {json.dumps(v, ensure_ascii=False)}\n'
                for k, v in entry.items())
new = head + ",\n  {\n" + lines + "  }\n]\n}"
json.loads(new)
open(P, "w", encoding="utf-8").write(new)
print("entries now", len(json.loads(new)["deploys"]))
