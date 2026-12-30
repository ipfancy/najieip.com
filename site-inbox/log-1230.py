#!/usr/bin/env python3
import json, os, sys

FP = os.path.expanduser("~/wiki/najieip-verify/site-inbox/deploy-log.json")
APPLY = "--apply" in sys.argv

raw = open(FP, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
KEYS = list(last.keys())

entry = {
    "date": "2026-12-30",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（周三晚间班）",
    "commit": "351024f",
    "action": "每日巡检：核心 6 页 200；修复 20261229 商标质押页 frontmatter 泄漏（title/date/brand/slug/ai_smell 5 行渲染成可见 <p>）+ 同源摘要污染（meta description/og/twitter/JSON-LD description 均以 'slug: ...' 前缀开头）；12-30 两篇新文六项判据全过、双索引卡各 1 张、articles.json 343/343 零违例",
    "files_changed": 1,
    "cards_added": 0,
    "attribution": "mili 20261229-mili-trademark-pledge-online（页面正文 未改一字，仅删 5 行泄漏 + 换真摘要 111 字）",
    "verification": "核心 6 URL 6/6=200（零重试）；3 篇近两日文 h1=1 / ld=2 / schema.org=2 / og:image=True / twitter=summary_large_image / descRep=False / stars=0 / baretab=0；双索引卡 brandCard=1 mainCard=1；feed 命中；sitemap 525 loc 三文各 1；articles.json 343 合格 343、首页 top6 六条全有页面；线上 3 页 + 封面 200",
    "defects_found": "20261229 页 frontmatter 泄漏 5 行 + 摘要 slug 前缀污染（上轮补建遗留）；已本地修复提交 351024f",
    "notes": "①git push 在本会话被审批闸门 BLOCKED（直调与旧记录里的 .sh 路径均未再试），提交仅落本地，待何律批准后推 origin/main ②摘要自动抓取再次踩「泄漏行污染」：本轮连 meta description + 2 ld+json 一并被 'slug:' 前缀带脏，修法 = 抽段过滤不得匹配 ^(slug|title|date|brand): 且须同时修 JSON-LD description ③三篇近两日文 h2=0、页尾 <p>---</p> 属该批房屋正常 ④articles.json 上游新条为四键、历史条 6+ 键，混存属常态不报违例",
    "result": "PASS",
}

assert list(entry.keys()) == KEYS, (list(entry.keys()), KEYS)

TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-40:])
head = raw[: -len(TAIL)] + "\n  }"
body = ",\n  {\n" + ",\n".join(
    '   %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(entry[k], ensure_ascii=False)) for k in KEYS
) + "\n  }"
new = head + body + "\n]\n}"

chk = json.loads(new)
assert chk["deploys"][-1]["commit"] == "351024f"
print("N:", len(chk["deploys"]), "KEYS_OK:", list(chk["deploys"][-1].keys()) == KEYS)
print("lines added:", len(new.splitlines()) - len(raw.splitlines()))

if APPLY:
    open(FP, "w", encoding="utf-8").write(new)
    print("WRITTEN")
else:
    print("DRY-RUN")
