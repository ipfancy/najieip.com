import json, sys, subprocess, os

REPO = os.path.expanduser("~/wiki/najieip-verify")
P = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = subprocess.run(["git", "show", "origin/main:site-inbox/deploy-log.json"], cwd=REPO,
                     capture_output=True, text=True).stdout
data = json.loads(raw)
last = data["deploys"][-1]
print("KEYS:", list(last.keys()))
print("LAST:", json.dumps(last, ensure_ascii=False, indent=1)[:1500])
print("N:", len(data["deploys"]))
print("RAW_END:", repr(raw[-40:]))

if "--apply" not in sys.argv:
    sys.exit(0)

entry = {}
for k in last.keys():
    entry[k] = last[k]
# now overwrite every field explicitly
entry["date"] = "2026-12-05"
entry["time"] = "22:00"
entry["agent"] = "SiteOps"
entry["round"] = "每日运营"
entry["commit"] = "d10e586"
entry["action"] = "每日巡检：核心 6 页全 200；当日 4 篇新文六项全过；补 2 篇缺卡（najie 索引 + 主索引各 2 张）；articles.json 守卫隔离 2 条遗留 /blog/ 根路径条目 302→300；sitemap 看门 exit 0（470 loc 无 diff）"
entry["files_changed"] = ["najie/blog/index.html", "blog/index.html", "articles.json", "articles-quarantine-20261205.json"]
entry["cards_added"] = 4
entry["attribution"] = "按落地目录归属：3 篇 mili- 前缀文落地 najie/blog/，canonical/og:url/双索引一致，未改路径"
entry["verification"] = "Pages run 47528222717 completed/success；线上 2 卡双索引 HIT + 2 页 200 + live articles.json=300，FAILS=NONE"
entry["defects_found"] = "① 2 篇 12-05 新文（腿式机器人出口管制、SEP 416 反向禁令）品牌索引与主索引全零卡，已由 site-index-sync 补齐；② articles.json 2 条遗留 /blog/ 根路径条目（页面存在，仅路径不合品牌白名单），已隔离 302→300；③ 3 篇 mili- 前缀文落地 najie/blog/，canonical/og:url/双索引一致，按落地目录归属不改路径"
entry["notes"] = "六项判据 4/4 页全过（h1=1/ld>=2/og:image/desc 非标题复读/表格已渲染/无**）；sitemap 470 loc 无回灌"
entry["result"] = "PASS"

assert list(entry.keys()) == list(last.keys()), "KEY ORDER MISMATCH"

TAIL = "\n  }\n ]\n}"
r = raw.rstrip("\n")
assert r.endswith(TAIL), "TAIL MISMATCH: " + repr(r[-30:])
head = r[:-len(TAIL)] + "\n  }"
lines = ",\n  {\n" + ",\n".join(
    '   ' + json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)
    for k, v in entry.items()) + "\n  }"
new = head + lines + "\n ]\n}" + ("\n" if raw.endswith("\n") else "")
chk = json.loads(new)
assert len(chk["deploys"]) == len(data["deploys"]) + 1
open(P, "w", encoding="utf-8").write(new)
print("APPENDED ok, total:", len(chk["deploys"]))
print(subprocess.run(["git", "diff", "--stat", "site-inbox/deploy-log.json"], cwd=REPO,
                     capture_output=True, text=True).stdout)
