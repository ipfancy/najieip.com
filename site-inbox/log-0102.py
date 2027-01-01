import json, os

p = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(p, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-40:])
d = json.loads(raw)
last = d["deploys"][-1]
KEYS = list(last.keys())

entry = {
    "date": "2027-01-02",
    "time": "02:25",
    "agent": "SiteOps",
    "round": "weekly-geo-i18n（第53周 周六 02:00）",
    "commit": "ce7b3a4",
    "action": "GEO 第53周双平台 18 检查点（秘塔 9/9 + 元宝 9/9，0 命中）+ 多语言同步 ART-2026-0152 法释〔2026〕22号 → EN 17,611B + FR 18,763B + 双索引卡 + 中文页 hreflang + sitemap 527→529 + GEO 周报",
    "files_changed": 10,
    "cards_added": 2,
    "attribution": "mili/blog/20261231-mili-trademark-law-version（ART-2026-0152，据源文 h2 现补 5 个 EN + 5 个 FR 路标）",
    "verification": "GEO：18/18 实际出答案（秘塔 9/9 零登录墙连续第 4 周、CDP 9232；元宝 9/9 零配额连续第 3 周、CDP 9227），正文品牌命中 0，DB 入库 18 行 + 三篇 stats=6/0/0.0，累计 358→376；i18n 本地 verify-0102-i18n.py FAILURES=NONE（EN/FR 各 h1=1 / h2=5 / ld=2 json 合法 / schema.org=2 / og:image 自托管 / twitter 卡 / **=0 / 无表 / 零 CJK / hreflang 四值 / 数字保真 EN12+FR12 全中），索引 en/fr 各 34→35、sitemap 527→529、中文页 hreflang 四值；线上验证未执行——git push 被审批闸门拦下（BLOCKED: command writes to a remote repository），本地已提交 ce7b3a4",
    "defects_found": "0 项站点缺陷需修复；GEO 侧观察到 4 处 AI 答旧（秘塔 0152-q3 无效宣告锚点答错+旧法写成 2013 年修订版、0153-q1 称注销自收到申请之日起终止、0154-q1/q3 引 2010 版细则第八十四条）、1 处元宝比我方深（引 CNIPA 712号办法第 2 条实体从旧/程序从新）→ 已写进周报补稿清单与选题建议",
    "notes": "push 待何律批准：本地已提交 ce7b3a4（未 push，线上仍是旧版）；建议把 approvals.cron_mode 设为 approve 以恢复 cron 自动 push。deploy-log 文本手术追加（+15 行 / 0 删除）；geo_checks snippet 只存 400 字摘要，全文落盘 site-inbox/geo-full-20270102/（18 txt）",
    "result": "PASS（本地闭环，push 与线上验证待批）",
}
assert list(entry.keys()) == KEYS, (list(entry.keys()), KEYS)

body = ",\n  {\n"
for k in KEYS:
    body += '   ' + json.dumps(k) + ": " + json.dumps(entry[k], ensure_ascii=False) + ",\n"
body = body.rstrip(",\n") + "\n  }"

head = raw[:-len(TAIL)] + "\n  }"
new = head + body + "\n]\n}"
json.loads(new)
out = json.loads(new)
assert list(out["deploys"][-1].keys()) == KEYS
assert len(out["deploys"]) == len(d["deploys"]) + 1
open(p, "w", encoding="utf-8").write(new)
print("APPENDED, entries:", len(out["deploys"]))
print("lines:", new.count("\n") - raw.count("\n"))
