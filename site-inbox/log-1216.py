#!/usr/bin/env python3
import json, os, subprocess

REPO = "/Users/ziganghe/wiki/najieip-verify"
p = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(p, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
print("last keys:", list(last.keys()))
print("last:", json.dumps(last, ensure_ascii=False)[:400])

entry = {
    "date": "2026-12-16",
    "time": "22:05",
    "agent": "SiteOps",
    "round": "每日运营（12-16 夜班）",
    "commit": "2b9177b",
    "action": "精修 12-16 mili 裸发布页（商业秘密保护规定第15条 劳动仲裁举证）：补 Article+BreadcrumbList JSON-LD（含 @context）+ og:image/og:site_name/og:locale/keywords + twitter 四卡 + 真摘要 209 字",
    "files_changed": ["mili/blog/20261216-mili-trade-secret-arbitration-evidence.html"],
    "cards_added": 0,
    "attribution": "mili/blog 落地目录（canonical/og:url 一致）；品牌索引与主索引上游已各 1 卡",
    "verification": "核心 6 页 6/6=200；页面 6312→10580B，h1=1 h2=3 ld=2 og:image=1 desc 209 字、**=0 裸表=0、正文与 md 全文包含=True；index 卡 mili 1 + main 1；articles.json 322/322 零违例（今日 top1）；sitemap 497 loc 看门 exit 0 无 diff；线上复验通过",
    "defects_found": ["部分裸发布：ld=0 / 无 og:image / 无 og:site_name / keywords 缺 / twitter:card=summary / description 复读标题 29 字"],
    "notes": "site-inbox 上游副本与已发布页全等，按已接管删除（20261216）",
    "result": "PASS",
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

TAIL = "\n  }\n]\n}"
s = raw.rstrip("\n")
assert s.endswith("\n  }\n]\n}"), repr(s[-12:])
head = s[:-len(TAIL)] + "\n  }"
lines = ",\n  {\n" + ",\n".join(
    f'   "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in entry.items()
) + "\n  }"
new = head + lines + "\n]\n}"
json.loads(new)
assert len(json.loads(new)["deploys"]) == len(d["deploys"]) + 1
open(p, "w", encoding="utf-8").write(new)
print("APPENDED, entries:", len(json.loads(new)["deploys"]))
