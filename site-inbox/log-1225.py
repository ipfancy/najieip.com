#!/usr/bin/env python3
import json, os
P = os.path.expanduser("~/wiki/najieip-verify/site-inbox/deploy-log.json")
raw = open(P).read()
d = json.loads(raw)
last = d["deploys"][-1]
keys = list(last.keys())
print("KEYS:", keys)

entry = {
    "date": "2026-12-25",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "",
    "action": "每日巡检：核心6页HTTP + 今日新文页面六项 + 三索引卡逐slug核对 + articles.json守卫 + 索引/feed对账 + sitemap看门 + 线上字节终验",
    "files_changed": ["site-inbox/diag-1225.py", "site-inbox/check-1225-six.py", "site-inbox/live-1225.py", "site-inbox/log-1225.py", "site-inbox/deploy-log.json"],
    "cards_added": 0,
    "attribution": "n/a",
    "verification": "核心6页 6/6=200（零瞬断）；今日文 najie 12-25 706号公告清理：11743B / h1=1 / ld=2 / og:image 有 / desc 149 字非标题复读 / ** 0 / 裸表 0；近3日三篇文（mili 12-23 商标新规待定稿、mili 12-24 员工贷款5000万、najie 12-25 706号公告）主索引卡与品牌索引卡各 1 张（逐 slug h[23] href 计数，零缺口零补卡）；articles.json 守卫 337/337 零违例、首页 slice(0,6) 六条全有页面；site-index-sync 干跑 333 篇缺口 0（索引与 feed 已对齐）；sitemap-auto 看门 exit 0 静默（514 loc 无 diff）；线上：文章页 200 且字节与本地严格一致 11743B、主索引卡 HIT=1、najie 索引 172063B 含卡、og:image PNG 200、live articles.json 337 条 —— FAILURES=NONE",
    "defects_found": 0,
    "notes": "零缺陷日：上游发布链（publish+双索引+articles.json+sitemap+feed）本轮全部到位，未出现裸发布/漏卡/首页404。新增三脚本入库（diag-1225.py / check-1225-six.py / live-1225.py）供后续复用。",
    "result": "PASS",
}
assert list(entry.keys()) == keys, (list(entry.keys()), keys)

TAIL = "\n  }\n]\n}"
r = raw.rstrip("\n")
assert r.endswith(TAIL), repr(r[-30:])
head = r[:-len(TAIL)] + "\n  }"
lines = [f'   {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in entry.items()]
new = head + ",\n  {\n" + ",\n".join(lines) + "\n  }" + "\n]\n}"
json.loads(new)
open(P, "w").write(new)
print("appended, total:", len(json.loads(new)["deploys"]))
