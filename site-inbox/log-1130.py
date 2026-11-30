#!/usr/bin/env python3
"""11-30 夜班 deploy-log 追加（文本手术，+15 行 / 0 删除）"""
import json, os, subprocess, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
P = os.path.join(REPO, "site-inbox/deploy-log.json")
applied = "--apply" in sys.argv

raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
KEYS = list(last.keys())

entry = {
    "date": "2026-11-30",
    "time": "22:00",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "4d4ea91",
    "action": "每日运营巡检：核心 6 页 6/6=200；11-30 觅理录音证据文裸发布畸形页精修（h1=0/h2=0/ld=0/无 og:image/description 复读标题/8 处 ** 未转）6,109B→8,937B，按 md 源整页重建套 11-28 觅理房屋（h1+4 个 h2 路标+Article/BreadcrumbList ld+og:image 自托管封面 316KB 入库+真摘要 87 字+直引号转中文引号），正文 md 归一后 1421=1421 逐字包含；11-28 中医药文 description/og:description 跨文复制（服务贸易十五五规划内容）+ 属性内直引号截断（27 字）→ 按本文字事实重写 95 字、直引号归零",
    "files_changed": [
        "mili/blog/20261130-mili-layoff-recording-evidence.html",
        "mili/blog/20261128-mili-tcm-folk-prescription.html",
        "img/20261130-mili-layoff-recording-evidence.png",
        "site-inbox/diag-1130.py",
        "site-inbox/fix-1130-page.py",
        "site-inbox/verify-1130.py",
        "site-inbox/live-1130.py",
        "site-inbox/idx-1130.py",
        "site-inbox/log-1130.py",
    ],
    "cards_added": 0,
    "attribution": {"mili": 1, "najie": 0, "main": 0},
    "verification": "本地：h1=1 h2=4 ld=2 og:image/twitter:image/og:site_name/keywords/canonical 齐备 stars=0 md 包含 True(1421=1421)；articles.json 290/290 零违例、首页 top6 全有页面；sitemap 看门 exit 0（455 loc 不变，树干净）；线上：文章页 8,937B 与本地字节一致、六项达标、封面 200、core 6/6=200、/blog/ 与 /mili/blog/ 各 1 张卡、feed 收录 slug",
    "defects_found": [
        "裸发布畸形页 1 例（11-30 mili 录音证据文：h1=0/h2=0/ld=0/无 og:image/desc 复读标题/8 处 ** 未转，且处 articles.json 首页第 1 曝光位）",
        "摘要跨文复制 + 属性内直引号截断 1 例（11-28 中医药文 description 写成另一篇 15plan 证券化内容，ascii 引号致属性只剩 27 字）",
        "11-30 idle-trademark 仅有封面 PNG、无 md 页面与 articles.json 记录 = 未发布草稿，不计缺陷",
    ],
    "notes": "上游同日已同步双索引卡与 feed（b76a643 对账补卡、0123958 feed 重建），本轮零补卡；新行规：description 属性内 ASCII 引号会让正则 [^\"]* 匹配失败 → 修属性须用 [\\s\\S]*?(\"\\s*>) 惰性匹配到属性真尾",
    "result": "PASS",
}
print("KEYS_MATCH", list(entry.keys()) == KEYS)

if applied:
    TAIL = "\n  }\n ]\n}"
    r = raw.rstrip("\n")
    assert r.endswith(TAIL), "TAIL mismatch"
    head = r[: -len(TAIL)] + "\n  }"
    body_lines = []
    for k, v in entry.items():
        body_lines.append('   "%s": %s' % (k, json.dumps(v, ensure_ascii=False)))
    ins = ",\n  {\n" + ",\n".join(body_lines) + "\n  }"
    out = head + ins + "\n ]\n}"
    d2 = json.loads(out)
    assert list(d2["deploys"][-1].keys()) == KEYS
    assert len(d2["deploys"]) == len(d["deploys"]) + 1
    open(P, "w", encoding="utf-8").write(out)
    print("appended. total:", len(d2["deploys"]))
