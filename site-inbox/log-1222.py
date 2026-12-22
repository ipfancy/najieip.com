#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""append deploy-log entry for 2026-12-22 evening (zero-defect daily run)"""
import os, json, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
P = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(P, encoding="utf-8").read()
old = json.loads(raw)
last = old["deploys"][-1]
keys = list(last.keys())
print("LASTKEYS", keys)

vals = {
    "date": "2026-12-22",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "",
    "action": "每日巡检：核心6页HTTP + 近3日4篇文章页六项/正文探针 + 品牌索引卡 + 主索引卡 + articles.json守卫 + sitemap看门 + 线上字节终验",
    "files_changed": ["site-inbox/diag-1222.py", "site-inbox/live-1222.py"],
    "cards_added": 0,
    "attribution": "n/a",
    "verification": "核心6页 6/6=200；4篇文章页(h1=1/ld=2/og:image/desc非复读/stars=0/裸表=0) 4/4 PASS；三索引卡 main=1 brand=1 每篇；articles.json 331/331 合格 0 违例、top6 全有页面；sitemap 看门 exit 0 无 diff（508 loc）；线上 20261222 文章页 11224B 字节 IDENTICAL、封面 200、main/mili 索引卡 HIT、live articles.json 331 且含今日",
    "defects_found": [],
    "notes": "零缺陷轮次；上游 71ad780 发布 12-22 电商法43条文，已自带页面(mili/blog)+双索引卡+BlogPosting/Article+BreadcrumbList+og:image+articles.json+feed；ba781b1 site-index-sync 补 feed 条目；content.db articles 表近3日零登记（已知滞后，用 .published.json 为准，非缺陷）；本文 md 源无 ## 小标题（五渠道变体均 0），故页面 h2=0 属源文风格非截断，正文探针 5/5 命中收口段；site-inbox 上游副本与已发布页字节相同已按「已接管」删除",
    "result": "PASS",
}
new = {}
for k in keys:
    new[k] = vals.get(k, "")

TAIL = "\n  }\n]\n}"
r = raw.rstrip("\n")
assert r.endswith(TAIL), "TAIL mismatch: %r" % r[-30:]
head = r[:-len(TAIL)] + "\n  }"
lines = []
for k, v in new.items():
    lines.append('   %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)))
ins = ",\n  {\n" + ",\n".join(lines) + "\n  }"
out = head + ins + "\n]\n}" + ("\n" if raw.endswith("\n") else "")
try:
    chk = json.loads(out)
    assert list(chk["deploys"][-1].keys()) == keys, "key order mismatch"
    open(P, "w", encoding="utf-8").write(out)
    print("APPENDED entries=", len(chk["deploys"]))
except Exception as e:
    print("FAIL", e)
    subprocess.run(["git", "-C", REPO, "checkout", "--", "site-inbox/deploy-log.json"])
    raise

d = subprocess.run(["git", "-C", REPO, "diff", "--stat"], capture_output=True, text=True)
print(d.stdout)

# 清理与已发布页字节相同的 site-inbox 上游副本（零信息损失）
for slug in ("20261222-mili-platform-takedown-15days", "20261221-mili-ip-enforcement-supervision-three-cards"):
    cand = os.path.join(REPO, "site-inbox", slug + ".html")
    for brand in ("mili", "najie", "aipunajie"):
        pub = os.path.join(REPO, brand, "blog", slug + ".html")
        if os.path.exists(cand) and os.path.exists(pub):
            if open(cand, "rb").read() == open(pub, "rb").read():
                os.remove(cand)
                print("REMOVED dup copy:", cand)
