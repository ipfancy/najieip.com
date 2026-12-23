#!/usr/bin/env python3
import json

P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]

entry = {
    "date": "2026-12-23",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "",
    "action": "每日巡检：核心6页HTTP + 新文页面六项/正文探针 + 三索引卡 + articles.json守卫 + 线上字节终验 + 清理 site-inbox 重复副本",
    "files_changed": ["site-inbox/diag-1223.py", "site-inbox/log-1223.py", "site-inbox/deploy-log.json"],
    "cards_added": 0,
    "attribution": "n/a",
    "verification": "核心6页 6/6=200（零瞬断）；今日文 20261223-mili-trademark-rules-pending：页面 9340B / h1=1 / ld=2(Article+BreadcrumbList, 均含 schema.org) / og:image 自托管 / desc 198 字非标题复读 / stars=0 / 裸表=0 / 无 frontmatter 泄漏 / canonical 与落地区一致；三索引卡 main=1 brand(mili)=1 najie=0；sitemap loc=1、feed 含；articles.json 332/332 合格 0 违例、top6 全有页面（1 位即今日文）；线上文章页 9340B 与本地字节 IDENTICAL、封面 img PNG 200、/mili/blog/ 249627B 卡 HIT；sitemap 看门 exit 0 无 diff",
    "defects_found": [],
    "notes": "零缺陷轮次。上游 7505825 一次落齐：mili/blog 页 + mili 索引卡 + 主索引卡 + articles.json + 封面 img/<slug>.png；11b3827 site-index-sync 补 feed；fd49c89 sitemap 自动纳入 1 条。本文 md 源 ~/wiki/digital-employees/articles/<slug>.md 不存在（上游未落 md），改用页面正文探针核完整：24 段、首段「距新《商标法》施行，还剩9天。」、收口段 + 两条免责声明齐全、article 文本 1273 字，非截断；源文无 ## 小标题故 h2=0 属源文风格。site-inbox 上游副本与已发布页字节相同（9340B）已按「已接管」删除。content.db articles 表 max(publish_date)=2026-12-06（17 天零登记），已是最新已知上游滞后，以 .published.json 为准，非站点缺陷。",
    "result": "PASS",
}

assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-20:])
head = raw[: -len(TAIL)] + "\n  }"
lines = ['   %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in entry.items()]
ins = ",\n\n  {\n" + ",\n".join(lines) + "\n  }"
new = head + ins + "\n]\n}"   # TAIL 开头的 "\n  }" 是上一条闭括号，已在 head 补回；此处只用 "]\n}"
try:
    json.loads(new)
except Exception as e:
    print("ERR", e)
    print(repr(new[207200:207420]))
    print("--- ins head ---")
    print(repr(ins[:220]))
    raise SystemExit(1)
open(P, "w", encoding="utf-8").write(new)
print("appended, entries", len(json.loads(new)["deploys"]))
