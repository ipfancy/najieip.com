#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""deploy-log 追加（文本手术，保持 +15/0 形状）"""
import json, os

P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]

entry = {
    "date": "2026-11-29",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "be2cf7d",
    "action": "每日运营巡检：核心 6 页 200 + 五段巡检（页面六项/双索引卡/articles.json）零页面缺陷；11-29 纳杰翻新包文 og:image 由通用 assets/og-najie.png 升级为自托管专属封面 + 补 twitter title/desc/image；articles.json 守卫隔离 2 条根路径死链",
    "files_changed": "najie/blog/20261129-najie-refurbished-bag-trademark-exhaustion.html(og:image+twitter 卡), img/20261129-najie-refurbished-bag-trademark-exhaustion.png(331KB), articles.json(291->289), articles-quarantine-20261129.json(51->53)",
    "cards_added": 0,
    "attribution": "najie 纳杰(翻新包/权利用尽)，按落地目录 najie/blog/",
    "verification": "核心 6/6=200；线上文章页 8311B 与本地字节一致、h1=1/ld=2/og:image/schema=2/stars=0；封面 200；线上 articles.json=289；najie 索引卡 1 + 主索引卡 1；ld 两块 json.loads 全通 FAILURES=NONE",
    "defects_found": "①11-29 文 og:image 指向通用品牌图（不阻断，已升级专属封面）②twitter 仅有 card 无 title/desc/image（已补）③articles.json 2 条 /blog/ 根路径死链（已隔离）",
    "notes": "近 5 篇（11-27~11-29）品牌卡与主索引卡均已齐备，上游本次未漏卡；11-29 mili 评价报告 md 尚未发布（.published.json 无记录），不属缺页缺陷",
    "result": "PASS",
}

assert list(entry.keys()) == list(last.keys()), f"KEYMISMATCH {list(entry.keys())}"

TAIL = "\n  }\n ]\n}"
assert raw.endswith(TAIL) or raw.rstrip("\n").endswith(TAIL), repr(raw[-20:])
trail_nl = raw.endswith("\n")
head = raw.rstrip("\n")
head = head[: -len(TAIL)] + "\n  }"
body = ",\n  {\n" + ",\n".join(
    "   " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False) for k, v in entry.items()
) + "\n  }"
new = head + body + "\n ]\n}" + ("\n" if trail_nl else "")
open(P, "w", encoding="utf-8").write(new)
chk = json.loads(open(P, encoding="utf-8").read())
print("OK entries", len(chk["deploys"]), "last keys match", list(chk["deploys"][-1].keys()) == list(last.keys()))
