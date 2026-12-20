#!/usr/bin/env python3
"""deploy-log.json 文本手术追加（12-20 夜班）。用法: python3 log-1220-evening.py [--apply]"""
import os, re, sys, json, subprocess, datetime

REPO = os.path.expanduser("~/wiki/najieip-verify")
P = os.path.join(REPO, "site-inbox/deploy-log.json")
APPLY = "--apply" in sys.argv
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
print("LAST_KEYS", list(last.keys()))
print("LAST_ROUND", last.get("round"), "|", last.get("date"), "|", last.get("result"))

sha = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()

entry = {
    "date": "2026-12-20",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（周日夜班）",
    "commit": sha,
    "action": "数字分身页补 og:image+twitter 全卡并入库封面；主索引补 3 张 najie 缺卡",
    "files_changed": ["najie/blog/20261220-najie-shuzi-fenshen-jizhu.html",
                      "blog/index.html",
                      "img/20261220-najie-shuzi-fenshen-jizhu.png"],
    "cards_added": 3,
    "attribution": "najie 12-20 数字分身文缺 og:image（补 + 封面 62KB 入库）；3 篇 najie 文（12-20 数字分身 / 12-16 SEP 指南 / 12-16 商标书式）品牌卡已有、主索引零卡",
    "verification": "核心 6 页 200；主索引 402 卡（div 806/806 配平、malformed 0、stars 0）；articles.json 329/329 零违例、首页 top6 全有页面；sitemap 看门 exit 0（506 loc 不变）",
    "defects_found": ["najie 12-20 页缺 og:image/twitter 卡", "主索引漏 3 张 najie 卡"],
    "notes": "head 补丁用原始 </head> 偏移切 body，body 逐字未变；卡位按日期降序插（12-20 在 mili 12-20 之后，12-16 两张在 12-15 之前）",
    "result": "PASS",
}
keys = list(last.keys())
# 键序对齐：按上一条键序重排，缺键即中止
missing = [k for k in keys if k not in entry]
extra = [k for k in entry if k not in keys]
if missing or extra:
    print("KEYS_MISMATCH missing=", missing, "extra=", extra)
    sys.exit(1)
entry = {k: entry[k] for k in keys}
assert list(entry.keys()) == keys

r = raw
body = r.rstrip("\n")
m = re.search(r"\n  \}\n\s*\]\n\}$", body)
if not m:
    print("TAIL_MISMATCH", repr(r[-30:]))
    sys.exit(1)
head = body[:m.start()] + "\n  }"
lines = [f'   {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in entry.items()]
ins = ",\n  {\n" + ",\n".join(lines) + "\n  }"
tail_rest = m.group(0)[len("\n  }"):]  # 原档 ']' 与 '}' 的原始缩进
new = head + ins + tail_rest
if raw.endswith("\n"):
    new += "\n"
try:
    dd = json.loads(new)
    print("JSON_OK entries", len(dd["deploys"]), "last", dd["deploys"][-1]["date"], dd["deploys"][-1]["result"])
except Exception as e:
    print("JSON_FAIL", e)
    sys.exit(1)
if APPLY:
    open(P, "w", encoding="utf-8").write(new)
    print("WROTE")
