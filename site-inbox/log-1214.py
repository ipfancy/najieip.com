#!/usr/bin/env python3
import json, sys

P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-30:])

entry = {
    "date": "2026-12-14",
    "time": "22:08",
    "agent": "SiteOps",
    "round": "每日运营（周一夜班）",
    "commit": "41d15ef",
    "action": "精修 mili 展会新颖性部分裸发布页 + articles.json 隔离 48 条",
    "files_changed": [
        "mili/blog/20261214-mili-exhibition-novelty.html (3,187→10,202B)",
        "img/20261214-mili-exhibition-novelty.png (55KB 入库)",
        "articles.json (368→320，隔离 48 条)",
        "site-inbox/fix-1214-page.py (新增脚本)"
    ],
    "cards_added": 0,
    "attribution": "mili（觅理律所博客）",
    "verification": "本地：h1=1 / ld=2（Article+BreadcrumbList json.loads 通、@context=schema.org×2）/ og:image / twitter 四卡 / desc 去标题复读 / 引号归一 / body 文本归一后逐字相等 / 两索引卡各 1 / articles.json 320 条 0 违例 + top6 全有页；线上：页面 200 10,202B h1=1 ld=2 og:image 有 stars=0 / 封面 200 / 两索引卡 HIT / live articles.json=320；sitemap 看门 exit 0（491 loc 不变）",
    "defects_found": "部分裸发布（h1=0 / ld=0 / 无 og:image / desc 复读标题 / 无 og:site_name / twitter card=summary / ASCII 直引号 + 裸 &gt; 前缀）；articles.json 48 条无页面条目复活",
    "notes": "content.db 近 3 日无 published 行（滞后，以 .published.json 为准）；今日新文两索引卡上游已同步（零补卡）；核心 6 页 6/6=200；合同六问 md 未发布不入站",
    "result": "PASS"
}

d = json.loads(raw)
last = d["deploys"][-1]
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

lines = []
for k, v in entry.items():
    lines.append('   ' + json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v, ensure_ascii=False))
block = ",\n  {\n" + ",\n".join(lines) + "\n  }"
new = raw[:-len(TAIL)] + "\n  }" + block + "\n]\n}"

json.loads(new)
if "--apply" in sys.argv:
    open(P, "w", encoding="utf-8").write(new)
    print("applied", len(new))
else:
    print("dry ok", len(new) - len(raw), "delta chars")
