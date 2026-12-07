import json, sys, subprocess
REPO = "/Users/ziganghe/wiki/najieip-verify"
P = REPO + "/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
TAIL = "\n  }\n ]\n}"
print("tail match:", raw.rstrip("\n").endswith(TAIL))
d = json.loads(raw)
last = d["deploys"][-1]
print("count:", len(d["deploys"]))
print("last keys:", list(last.keys()))
print("last:", json.dumps(last, ensure_ascii=False)[:400])

entry = {
    "date": "2026-12-07",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "a48efc4",
    "action": "核心 6 页 HTTP 巡检；当日 2 篇新文六项+正文校验；补 20261207 反垄断后继索赔文主索引卡与 feed 条目；articles.json 守卫与 sitemap 看门",
    "files_changed": ["blog/index.html", "feed.xml"],
    "cards_added": 1,
    "attribution": "najie/blog（两篇均落在 najie 目录，文件名前缀 mili 不改路径）",
    "verification": "核心 6 页 6/6=200；线上主索引卡 HIT、feed HIT、2 页 ld>=2/h1=1/og:image 200；articles.json 302/302 零违例、首页 top6 全有页面；sitemap 472 loc 无 diff；FAILS=NONE",
    "defects_found": "主索引缺当日反垄断文卡（品牌索引已有）；feed 缺该文条目；两篇页面本体六项全达标（上游已精修）",
    "notes": "主索引历史遗留重复 href 21 对（同一 URL 两卡）未处理，backlog；品牌索引 mili_card=0 属正常（落地 najie）",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))
if "--apply" in sys.argv:
    head = raw.rstrip("\n")[:-len(TAIL)] + "\n  }"
    lines = ",\n  {\n" + ",\n".join(
        '   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in entry.items()) + "\n  }"
    new = head + lines + "\n ]\n}"
    d2 = json.loads(new)
    assert len(d2["deploys"]) == len(d["deploys"]) + 1
    assert list(d2["deploys"][-1].keys()) == list(last.keys())
    open(P, "w", encoding="utf-8").write(new)
    print("APPLIED count:", len(d2["deploys"]))
else:
    print("DRY OK")
