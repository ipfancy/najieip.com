import json, subprocess, os
R = "/Users/ziganghe/wiki/najieip-verify"
path = os.path.join(R, "site-inbox/deploy-log.json")
raw = subprocess.run(["git","-C",R,"show","origin/main:site-inbox/deploy-log.json"],capture_output=True,text=True).stdout
d = json.loads(raw)
keys_ref = list(d["deploys"][-1].keys())
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-40:])

entry = {
    "date": "2026-12-24",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "",
    "action": "每日巡检：核心6页HTTP + 今日新文页面六项/正文探针 + 三索引卡 + articles.json守卫 + FAQ新页补og:image/twitter + 线上字节终验 + 清理 site-inbox 重复副本",
    "files_changed": ["najie/blog/faq-trademark-renewal.html", "najie/blog/faq-annual-fee-overdue.html", "najie/blog/faq-overseas-search.html", "img/faq-trademark-renewal.png", "img/faq-annual-fee-overdue.png", "img/faq-overseas-search.png", "site-inbox/diag-1224.py", "site-inbox/diag2-1224.py", "site-inbox/fix-1224.py", "site-inbox/log-1224.py", "site-inbox/deploy-log.json"],
    "cards_added": 0,
    "attribution": "n/a",
    "verification": "核心6页 6/6=200（首页首轮 000，重试第 1 次即 200）；今日文 20261224-mili-employee-loan-5000w：11833B / h1=1 / ld=2(Article+BreadcrumbList) / og:image 有 / desc 226 字非复读 / ** = 0 / 裸表 = 0 / md 源 21 段全文探针 21 命中（_163 版）；mili 索引 1 卡 + 主索引 1 卡（上游 be6b375 已落齐，零补卡）；3 个 FAQ 新页（faq-trademark-renewal / faq-annual-fee-overdue / faq-overseas-search）原缺 og:image 与 twitter 卡 → 生成 1200x630 自托管封面入库 img/（48.7KB / 41.1KB / 45.6KB）+ 补 og:image/og:image:width/height + twitter summary_large_image 三属性，6 块 ld+json json.loads 全通；articles.json 336/336 零违例、首页 slice(0,6) 六条全有页面；sitemap 看门 exit 0、513 loc 无 diff；site-inbox 重复副本（与已发布页字节全等）已删",
    "defects_found": ["FAQ 三个新页缺 og:image + twitter card（上游 04b724a 只写了 canonical/og:title/desc/site_name）", "site-inbox/20261224-mili-employee-loan-5000w.html 与已发布 mili/blog 页字节全等（上游副本残留）"],
    "notes": "今日新文页面质量合格（上游 7505825/be6b375 一次落齐页面+双索引卡+articles.json+封面），零补卡。唯一修复面是 04b724a 新增的 3 个 FAQ 页的社交卡片缺失：自托管封面已生成入库（img/faq-*.png），meta 补在 canonical 之前一行插入，正文未改一字。FAQ 页不入博客索引卡（FAQ 资源页口径，与 cnptes 架构图页同类）。articles.json 守卫本轮 0 违例（上游近期未再复活隔离条目），首页 top6 第 2-4 位为 3 个 FAQ 页均已上线。",
    "result": "PASS",
}
assert list(entry.keys()) == keys_ref, (list(entry.keys()), keys_ref)

body = []
for k, v in entry.items():
    body.append('   %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)))
insert = ",\n  {\n" + ",\n".join(body) + "\n  }"
out = raw[:-len(TAIL)] + "\n  }" + insert + "\n]\n}"
d2 = json.loads(out)
last = d2["deploys"][-1]
assert list(last.keys()) == keys_ref and last["date"] == "2026-12-24" and last["result"] == "PASS"
open(path, "w", encoding="utf-8").write(out)
print("entries:", len(d2["deploys"]))
print(subprocess.run(["git","-C",R,"diff","--stat","--","site-inbox/deploy-log.json"],capture_output=True,text=True).stdout)
