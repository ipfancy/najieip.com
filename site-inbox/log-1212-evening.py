#!/usr/bin/env python3
import json

P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-30:])
head = raw[:-len(TAIL)] + "\n  }"

entry = {
    "date": "2026-12-12",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（周六夜班）",
    "commit": "7e03a9b",
    "action": "核心 6 页 200 巡检；精修 1 篇 mili 裸发布畸形页；两篇 najie 当日文双索引补卡；articles.json 守卫隔离",
    "files_changed": 6,
    "cards_added": 4,
    "attribution": "mili 1 / najie 2 主索引 2",
    "verification": "线上 4 页 200 + cover 200 + 三索引卡 HIT + 文章页字节一致 10099B + live articles.json 317 + Pages run success",
    "defects_found": "mili 行政救济期限页 h1=0/ld=0/无 og:image/desc 复读/8 行裸 markdown 表；najie 两篇 12-12 新文品牌索引与主索引全零卡；articles.json 55 条违例（54 文件不存在 + 7 路径白名单）",
    "notes": "被罚不服别急着告文 6679→10099B，正文归一后逐字相等 1640=1640；自建品牌封面入库 img/；两篇 md（agent-license-revoked 撞题撤稿 / patent-double-filing 12-13 明日稿）确认未发布，不补页",
    "result": "PASS",
}

last = json.loads(raw)["deploys"][-1]
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

body = ",\n  {\n" + ",\n".join(
    f'   "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in entry.items()) + "\n  }\n]\n}"
new = head + body
json.loads(new)
open(P, "w", encoding="utf-8").write(new)
print("appended OK; entries:", len(json.loads(new)["deploys"]))
