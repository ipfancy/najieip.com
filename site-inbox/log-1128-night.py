import os, json, subprocess, sys
REPO = os.path.expanduser("~/wiki/najieip-verify")
p = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(p, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
print("LAST KEYS:", list(last.keys()))
print("LAST DATE:", last.get("date"), "count=", len(d["deploys"]))
print("TAIL REPR:", repr(raw[-40:]))

entry = {
    "date": "2026-11-28",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "3092295",
    "action": "第N例裸发布精修：mili 祖传药方页重建（h1/JSON-LD×2/og:image/真摘要/引号归一）+ 当日 3 篇新文索引卡补齐 + articles.json 守卫隔离",
    "files_changed": "mili/blog/20261128-mili-tcm-folk-prescription.html(3095->8521B), mili/blog/index.html(205->206), najie/blog/index.html(146->147), blog/index.html(339->341), articles.json(290->288), articles-quarantine-20261128.json, img/20261128-tcm-folk-prescription.png",
    "cards_added": 4,
    "attribution": "mili 觅理(祖传药方/资产证券化) + najie 纳杰(跨境数据登记)，均按落地目录",
    "verification": "页面六项 PASS（h1=1/ld=2/og:image/stars=0/无裸---/md全文包含=True 1515=1515）；三索引 div 配平（najie 历史 295/294 基线 delta +2/+2）；sitemap 453 loc 看门 exit 0 无 diff；Pages run success；线上 tcm 8521B 与本地字节 IDENTICAL、封面 200、8 URL 200、live articles.json=288",
    "defects_found": "1) 祖传药方页裸发布档：h1=0/ld=0/无og:image/description复读标题/8处**未转/裸<p>---</p>，且处 articles.json 首页第3曝光位；2) 当日 3 篇新文（资产证券化/跨境登记）品牌索引与主索引全零卡（4 张）；3) articles.json 2 条路径不在品牌白名单",
    "notes": "上游只写页面+articles.json+sitemap，索引卡需人工补；legacy 页（20260817/0825 等 8 篇 no-style/h1=2/stars）属历史遗留 backlog，不批量改；11-26 专业委员会招募页缺 og:image 记入 backlog。行规：md frontmatter 剥离不可用 [4:] 硬切（会吃掉正文首字符 **），改剥前导空行；md 侧归一须整行丢 h2 标题行。",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), "KEY MISMATCH %s" % list(entry.keys())

if "--apply" in sys.argv:
    TAIL = "\n  }\n ]\n}"
    assert raw.rstrip("\n").endswith(TAIL), "TAIL mismatch: %r" % raw[-30:]
    r = raw.rstrip("\n")
    head = r[:-len(TAIL)] + "\n  }"
    rows = ",\n  {\n" + ",\n".join(
        '   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in entry.items()) + "\n  }"
    new = head + rows + "\n ]\n}"
    json.loads(new)
    open(p, "w", encoding="utf-8").write(new)
    print("APPENDED entries=%d" % len(json.loads(new)["deploys"]))
else:
    print("DRY RUN")
