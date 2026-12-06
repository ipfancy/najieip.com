import json

P = "site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
entry = {
    "date": "2026-12-06",
    "time": "22:05",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "fa00bf6 + 3b4c8cb",
    "action": ("夜班巡检：核心 6 页 6/6 = 200（零瞬断）；补 17:07 晚报遗留缺陷——今日新文"
               "《商标被抢注…最高10万》缺 og:image/twitter 图，补站点默认 1200x630 og:image（线上 200）"
               "+ og:image 宽高 + twitter:card 升级 summary_large_image + twitter:title/description/image，"
               "4,459→4,944 字符，body 零改动、2 块 JSON-LD json.loads 全通；清理 site-inbox 已接管原始副本（文本严格为页面前身）；"
               "近 6 篇新文六项判据 6/6 全过（最近 5 篇原本全合格）；逐 slug 卡片核对 najie 索引 + 主索引各 1 张、无重复；"
               "articles.json 303/303 零违例（白名单补 /blog/：主博客 2026-07~08 存量文线上 200，此前 2 条属守卫误判）；"
               "sitemap 471 loc 与 feed 均含今日 slug；线上页面 9,172B 与本地字节完全一致"),
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

body = raw.rstrip("\n")
TAIL = "\n]\n}"
assert body.endswith(TAIL), repr(body[-30:])
core = body[: -len(TAIL)]
assert core.endswith("\n  }"), repr(core[-10:])

lines = "".join('   %s: %s,\n' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in entry.items())
lines = lines.rstrip(",\n")
new = core + ",\n  {\n" + lines + "\n  }" + TAIL + "\n"

chk = json.loads(new)
assert chk["deploys"][-1]["commit"] == entry["commit"]
open(P, "w", encoding="utf-8").write(new)
print("appended, entries:", len(chk["deploys"]))
