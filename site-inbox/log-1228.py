import json, os
REPO = os.path.expanduser("~/wiki/najieip-verify")
p = os.path.join(REPO, "site-inbox", "deploy-log.json")
raw = open(p, encoding="utf-8").read()
assert raw.endswith("\n  }\n]\n}"), repr(raw[-30:])
d = json.loads(raw)
last = d["deploys"][-1]
keys = list(last.keys())

entry = {
    "date": "2026-12-28",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（周一晚间班）",
    "commit": "",
    "action": "每日巡检：核心6页HTTP + 当日新文页面六项/JSON-LD解析 + 双索引卡逐slug + articles.json守卫 + sitemap/feed线上复验 + site-inbox上游副本清理",
    "files_changed": [
        "site-inbox/diag-1228.py",
        "site-inbox/live-1228.py",
        "site-inbox/close-1228.py",
        "site-inbox/deploy-log.json",
        "site-inbox/20261228-mili-expired-patent-marking.html(删除副本)"
    ],
    "cards_added": 0,
    "attribution": "mili/blog/20261228-mili-expired-patent-marking.html",
    "verification": "核心6页 6/6=200（首轮即通，零瞬断）；当日文 11,996B：h1=1/ld=2 两块 json.loads 全通（Article+BreadcrumbList）/og:image 自托管且 curl 200/description 230 字非标题复读/** 0/裸表 0；最近三日 3 篇（12-26/12-27/12-28）双索引卡各 1 张（mili 索引 239 卡、主索引 413 卡）；articles.json 340/340 零违例、首页 top6 六条全有页面且当日文居第 1 位；sitemap 520 loc 含当日 slug、feed.xml 2 处；线上文章页字节与本地 IDENTICAL（11,996B）、live 双索引 slug_hit=True、封面 200；sitemap-auto.sh 看门 exit 0 静默（loc 不变）；site-inbox 副本与已发布页字节全等 → 按行规删除",
    "defects_found": "无站点缺陷（上游当日发布已含页面+双索引卡+BlogPosting+封面+articles.json；零补卡零修复）。另记：content.db articles 表最新记录停在 2026-12-06（近三周未入库），不影响站点，属上游登记滞后。",
    "notes": "当日 md 基源缺失（articles/ 仅有 _163/_zhihu/_bilibili/_toutiao/_weibo 渠道副本），md 全文包含判据本轮未复验；<p>---</p> 位于落款前，为房屋分隔惯例（12-26/12-27 同类页一致），非 frontmatter 泄漏。",
    "result": "PASS",
}
assert list(entry.keys()) == keys, (list(entry.keys()), keys)

lines = []
for k, v in entry.items():
    lines.append("   " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False))
ins = ",\n  {\n" + ",\n".join(lines) + "\n  }"
head = raw[:-len("\n  }\n]\n}")] + "\n  }"
new = head + ins + "\n]\n}"
json.loads(new)
open(p, "w", encoding="utf-8").write(new)
print("appended; total", len(json.loads(new)["deploys"]))
