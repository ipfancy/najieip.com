import json, os, subprocess

REPO = "/Users/ziganghe/wiki/najieip-verify"
P = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]

entry = {
    "date": "2026-12-09",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "d72315b",
    "action": (
        "夜班巡检：核心 6 页 6/6 = 200（零瞬断；/、/mili/、/najie/、/blog/、/sitemap.xml、/llms.txt）。"
        "五段巡检（近 3 日 7 个文章页）：六项全 OK（h1=1 / ld=2~3 / og:image / 描述非标题复读 / **=0 / 裸表=0）。"
        "site-index-sync 干跑报 6 处缺口 —— 12-09 两篇（mili 商标代理706核验、najie 上海数据产品登记）品牌栏目索引卡、/blog/ 聚合页卡、feed 条目全缺 → --apply --push 补齐（5 files, +142）。"
        "另抓第三档：mili「AI·Law 章程与招募」有品牌卡（12-09 首卡）+ sitemap + Article ld，而主索引零卡、articles.json 无条目 → 按同日同品牌卡模板补主索引卡（384→385，卡块外零改动断言 + div delta +2/+2 + 深度归零 + 卡数 385 全在 depth1/2）。"
        "articles.json 守卫 --check：308/308 合格、违例 0、首页 slice(0,6) 六条全部有页面。"
        "sitemap 看门 sitemap-auto.sh exit 0 且 loc 478 无变化（无回灌）。"
        "线上终验：主索引 235,998B / 385 卡与本地一致、charter 卡 HIT=1、两篇 12-09 卡各 HIT=1、两页 200 + 六项达标 + schema.org 齐备、两张封面 img/ 200、feed 两条 HIT、sitemap 478 loc 含两条 → FAILURES=NONE。"
        "观察：content.db articles 表近 2 天 0 条（12-07~12-09 三篇均未登记），判据改用 articles/.published.json（3 条，与站点一致）→ 上游入库链仍未回填 content.db。"
    ),
    "result": "PASS",
}

assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

s = raw.rstrip("\n")
TAIL = "\n]\n}"
assert s.endswith(TAIL), repr(s[-12:])
head = s[: -len(TAIL)]
lines = ",\n  {\n" + ",\n".join(
    '   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in entry.items()
) + "\n  }"
out = head + lines + "\n]\n}\n"
json.loads(out)
open(P, "w", encoding="utf-8").write(out)
print("OK entries:", len(json.loads(out)["deploys"]))
print(subprocess.run(["git", "-C", REPO, "diff", "--stat", "--", P], capture_output=True, text=True).stdout)
