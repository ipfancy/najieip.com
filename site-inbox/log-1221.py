#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""append deploy-log entry for 2026-12-21 evening (zero-defect daily run)"""
import os, re, json, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
P = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(P, encoding="utf-8").read()
old = json.loads(raw)
last = old["deploys"][-1]
keys = list(last.keys())
print("LASTKEYS", keys)

vals = {
 "date": "2026-12-21",
 "time": "22:00",
 "agent": "SiteOps",
 "round": "每日运营（夜班）",
 "commit": "",
 "action": "每日巡检：核心6页HTTP + 近3日4篇文章页六项/正文 + 品牌索引卡 + 主索引卡 + articles.json top6 + sitemap看门",
 "files_changed": ["site-inbox/diag-1221.py", "site-inbox/pagecheck-1221.py"],
 "cards_added": 0,
 "attribution": "n/a",
 "verification": "核心6页 6/6=200；4篇文章页(h1=1/ld=2/og:image/desc非复读/stars=0/裸表=0) 4/4 PASS；三索引卡 main=1 brand=1 每篇；articles.json 330 全合格 0 违例、top6 全有页面；sitemap 看门 exit 0 无 diff；线上 20261221 文章页字节 delta=0、mili索引 live HIT、sitemap HIT",
 "defects_found": [],
 "notes": "零缺陷轮次；上游 86e6240 发布 12-21 最高检涉知产三类监督文已自带页面+双索引卡+BlogPosting+articles.json；content.db articles 表近2天零登记（已知滞后，非缺陷）；md 源不在 ~/wiki/digital-employees/articles/ 故 md 包含断言 N/A",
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
out = head + ins + "\n ]\n}" + ("\n" if raw.endswith("\n") else "")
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
