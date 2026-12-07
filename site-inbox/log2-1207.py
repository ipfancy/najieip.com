import json, sys
P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.rstrip("\n").endswith(TAIL), repr(raw[-40:])
d = json.loads(raw)
last = d["deploys"][-1]
entry = {
    "date": "2026-12-07",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "a48efc4",
    "action": "夜班巡检：核心 6 页 6/6 = 200（零瞬断）；当日 2 篇新文（反垄断后继索赔、商标抢注10万罚）页面本体六项判据全达标（h1=1 / ld=3,2 / og:image 200 / 真摘要 / 星号0 / 裸表0），无需精修；补缺陷——反垄断文主索引缺卡（品牌索引已有 1 张）+ feed 缺该文条目：按 najie 卡模板重建主索引卡（绝对 href）插入首卡位、feed 按 RFC822 补 item，主索引 354→355 卡、div delta +2/+2、无 malformed、新链唯一；articles.json 守卫 302/302 零违例、首页 top6 六条全有页面；sitemap 看门 exit 0（472 loc 无 diff，两 slug 各 1 条）；线上主索引卡 HIT、feed HIT、两页 ld>=2 / h1=1 / og:image 200、核心页全 200",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))
if "--apply" in sys.argv:
    head = raw.rstrip("\n")[:-len(TAIL)] + "\n  }"
    lines = ",\n  {\n" + ",\n".join(
        '   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in entry.items()) + "\n  }"
    new = head + lines + "\n]\n}"
    d2 = json.loads(new)
    assert len(d2["deploys"]) == len(d["deploys"]) + 1
    assert list(d2["deploys"][-1].keys()) == list(last.keys())
    open(P, "w", encoding="utf-8").write(new)
    print("APPLIED count:", len(d2["deploys"]))
else:
    print("DRY OK", list(entry.keys()))
