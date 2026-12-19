#!/usr/bin/env python3
# deploy-log.json 文本手术追加（12-19 夜班每日运营）
import json, os, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
os.chdir(REPO)
P = "site-inbox/deploy-log.json"

raw = subprocess.run(["git", "show", "origin/main:" + P], capture_output=True, text=True).stdout
data = json.loads(raw)
last = data["deploys"][-1]
print("LAST KEYS:", list(last.keys()))
print("LAST:", {k: last[k] for k in ("date", "agent", "round", "result")})

ref = subprocess.run(["git", "rev-parse", "--short", "origin/main"], capture_output=True, text=True).stdout.strip()

entry = {
    "date": "2026-12-19",
    "time": "22:20",
    "agent": "siteops",
    "round": "每日运营（周六夜班）",
    "commit": ref,
    "action": "每日巡检：核心6页+llms.txt 全200；当日新文（mili 编造专利申请人罚）页面六项达标，清理两类泄漏标记（<p>---</p>→<hr>、<p>&gt; 前缀）并删字节相同 site-inbox 副本；品牌卡/主卡/articles.json 首位/feed/sitemap 全命中（零补卡）",
    "files_changed": ["mili/blog/20261219-mili-fabricated-patent-applicant-penalty.html", "site-inbox/deploy-log.json"],
    "cards_added": 0,
    "attribution": {"brand": "mili", "note": "上游 527b2ed 已落页面+品牌卡+主卡+articles.json，SiteOps 仅做泄漏清理"},
    "verification": {"http_200": "8/8", "six_checks": "PASS", "md_contained": "PASS", "live_bytes_match": "PASS", "articles_json_violations": 0},
    "defects_found": ["frontmatter/hy 泄漏：<p>---</p> 裸 hr 残渣 + <p>&gt; 转义 blockquote 前缀（md 源 57/70 行 hr 与 35 行引用块）"],
    "notes": "articles.json 325 条 0 违例（首页 top6 全有页面）；sitemap 502 loc（efd5391 自动纳入 1 条）；hreflang 缺席属未译文章的常态（12-17/12-18 同样 0）",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), "KEY ORDER MISMATCH"

import re
r = raw.rstrip("\n")
m = re.search(r"\n  \}\n(\s*)\]\n\}\s*$", r)
assert m, repr(r[-30:])
head = r[:m.start()] + "\n  }"
close_indent = m.group(1) or ""
END = "\n  }" + "\n" + close_indent + "]\n}"

def fmt(v, indent=3):
    s = json.dumps(v, ensure_ascii=False)
    return s

lines = []
for k, v in entry.items():
    lines.append("   " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False))
new = head + ",\n  {\n" + ",\n".join(lines) + END
json.loads(new)  # 自检
old = open(P, encoding="utf-8").read()
if old.rstrip("\n") == raw.rstrip("\n"):
    open(P, "w", encoding="utf-8").write(new)
    print("APPENDED entries:", len(json.loads(new)["deploys"]))
else:
    print("LOCAL DIFFERS FROM ORIGIN — abort, re-pull needed")
