import json, os
P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
entry = {
    "date": "2026-12-02",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜间班）",
    "commit": "d199868",
    "action": "精修 najie 中医药条例裸发布畸形页（h1=0/ld=0/无og:image/description复读标题/**×6/裸表×12）+ 封面入库 + articles.json 隔离 2 条",
    "files_changed": [
        "najie/blog/20261202-mili-tcm-investigation-ban.html",
        "img/20261202-mili-tcm-investigation-ban.png",
        "articles.json",
        "articles-quarantine-20261202.json",
        "site-inbox/fix-1202-page.py",
        "site-inbox/verify-1202.py",
        "site-inbox/live-1202.py",
        "site-inbox/diag-1202.py",
    ],
    "cards_added": 0,
    "attribution": "落地目录 najie/blog/（canonical/双索引一致，文件名前缀 mili 不作为改判依据）",
    "verification": "核心 6 页 6/6=200（/blog/ 首轮 000 重试 200）；文章页 6,720→5,774 字符精修后线上 5,775B，h1=1/ld=2(Article+BreadcrumbList)/og:image/site_name/twitter 四卡/真摘要142字/**=0/table.data×2/h2×3/md 全文包含 1652=1652；封面 200；品牌卡与主卡各 1（无需补卡）；articles.json 294 条；sitemap 看门 exit 0（459 loc 无 diff）；Pages run d199868 success",
    "defects_found": [
        "20261202 文章为裸发布畸形页（h1=0 / ld=0 / 无 og:image / description 复读标题 29 字 / ** ×6 / 裸 markdown 表 ×12 行）",
        "articles.json 2 条路径不在品牌白名单（其中 1 条指向已废 /blog/zhongguo-zhuanli-jiang-shenbao-2026.html）",
    ],
    "notes": "三篇近 3 日文章（11-30 mili / 12-01 najie / 12-02 najie）页面与双索引卡全部齐备；12-02 文按落地目录归 najie，未改路径。新增行规：md 表格块首行为 thead、分隔行按 ^:?-{2,}:?$ 逐格判，与既有口径一致。",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), "SCHEMA MISMATCH"

TAIL = "\n  }\n ]\n}"
assert raw.rstrip("\n").endswith(TAIL), "tail mismatch: " + repr(raw[-20:])
head = raw.rstrip("\n")[:-len(TAIL)] + "\n  }"
lines = ['   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in entry.items()]
ins = ",\n  {\n" + ",\n".join(lines) + "\n  }"
new = head + ins + "\n ]\n}"
json.loads(new)
assert len(json.loads(new)["deploys"]) == len(d["deploys"]) + 1
open(P, "w", encoding="utf-8").write(new)
print("appended OK, entries:", len(json.loads(new)["deploys"]))
