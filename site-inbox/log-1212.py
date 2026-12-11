#!/usr/bin/env python3
"""追加 2026-12-12 deploy-log 条目（文本手术：+15 行 / 0 删除）"""
import json

P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
TAIL = "\n  }\n]\n}"
raw = open(P).read()
assert raw.endswith(TAIL), repr(raw[-20:])
d = json.loads(raw)
last = d["deploys"][-1]

entry = {
    "date": "2026-12-12",
    "time": "02:00",
    "agent": "SiteOps",
    "round": "GEO 周追踪（第50周，周六班）",
    "commit": "18e8632",
    "action": "第50周 GEO 双平台 18 检查点（秘塔 3 通+6 墙 / 元宝 7 通+2 配额）+ ART-2026-0143 中医药四部法 EN/FR 同步",
    "files_changed": 27,
    "cards_added": 2,
    "attribution": "ART-2026-0143 文件名带 mili- 但落地 najie/blog（canonical 一致），i18n 按落地目录为准，不改路径",
    "verification": "本地 verify-1212-i18n.py CHECKS=75 FAILURES=0（h1=1 / h2=3 / tables=2 / ld=2 含 @context / 去 lang-bar 后 CJK=0 / EN-FR 数字按语言分别保真）；索引 en 39→40、fr 39→40（div 各 +2/+2）；中文页 hreflang 四值唯一；sitemap 484→486；DB 累计 322 检查点 / 1 命中",
    "defects_found": "秘塔第 4 条起登录墙（周配额由 9 回落至 3）；元宝 profile 登录态失效改走匿名（7 条后配额上限）；9224 端口被其他 agent（chrome-feiguanguan）占用，改挂 9227；元宝把采集罚则挂《人类遗传资源管理条例》第 41 条（应为第 36 条）= AI 条号错，非本站缺陷",
    "notes": "元宝对 0143/0144/0145 三篇均逐句复述我方论点（9 日/6 日吸收）但 0 署名；三张相关视频卡全被竞品占据（力邦海特财务、烙嘉知识产权前天发布、暨大广州医院宣讲）；秘塔 0143-q1 自认「无法给出统一最高罚款」= 最硬的可争夺引用位；元宝补出「2027 前口径=现行第 68 条第 4 款」与「第 81 条恶意诉讼」进补稿清单；deploy-log 文本手术 +15 行 / 0 删除",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

body = raw[:-len(TAIL)]
head = body + "\n  }"
lines = ",\n".join('   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in entry.items())
out = head + ",\n  {\n" + lines + "\n  }" + "\n]\n}"
json.loads(out)
open(P, "w").write(out)
print("appended; deploys:", len(json.loads(out)["deploys"]))
