#!/usr/bin/env python3
import json, os

P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
TAIL = "\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-20:])

entry = {
    "date": "2026-12-15",
    "time": "22:20",
    "agent": "SiteOps",
    "round": "每日运营（周二夜班）",
    "commit": "41c6903",
    "action": "精修 mili 驰名商标第21条裸发布页（head 补件）+ 清理 site-inbox 重复副本",
    "files_changed": [
        "mili/blog/20261215-mili-wellknown-crossclass.html (5,261→9,236B)",
        "img/20261215-mili-wellknown-crossclass.png (286KB 入库)",
        "site-inbox/20261215-mili-wellknown-crossclass.html (与已发布页字节相同 → 按已接管删除)",
        "site-inbox/fix-1215-page.py / fix-1215-bold.py / diag-1215-evening.py / verify-1215-evening.py / live-1215-evening.py (新增脚本)"
    ],
    "cards_added": 0,
    "attribution": "mili（觅理律所博客）",
    "verification": "核心 6 页 6/6=200；页面六项 h1=1 / ld=2（Article+BreadcrumbList json.loads 通、@context×2）/ og:image+og:site_name+og:locale+keywords+twitter 四卡 / desc 194 字去标题复读 / stars=0 / 裸表 0；body 逐字未改 + md 全文包含=True（1044=1044，两处 ** 恢复为 <strong>）；双索引卡各 1 + feed 2；articles.json 321 条 0 违例、首页 top6 全有页面；sitemap 看门 exit 0（492 loc 不变）；Pages run 41c6903 completed/success，线上 11 项 FAILURES=NONE",
    "defects_found": "上游裸发布（head 缺 JSON-LD×2 / og:image / keywords / twitter 标题图像 / 真摘要，twitter:card 停在 summary）；正文加粗标记被上游剥成纯文本（2 处）；site-inbox 遗留重复副本",
    "notes": "上游 4707fd1 已同步两索引卡 + feed + articles.json 单条，本轮零补卡；content.db articles 表近 3 日零记录（滞后，巡检改以 .published.json + 落盘页为准）；git log --since=3.days 会把像素批量提交触及的 355 个旧页拉进窗口，新文六项扫描改用文件名日期前缀过滤（20261213-20261215 共 4 页全 OK）",
    "result": "PASS",
}

last = json.loads(raw[:-len(TAIL)] + "\n  }\n]\n}")["deploys"][-1]
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

lines = []
for k, v in entry.items():
    lines.append('   "' + k + '": ' + json.dumps(v, ensure_ascii=False))
insert = ",\n  {\n" + ",\n".join(lines) + "\n  }"
new = raw[:-len(TAIL)] + "\n  }" + insert + "\n]\n}"
d = json.loads(new)
assert len(d["deploys"]) == 174 + 1
open(P, "w", encoding="utf-8").write(new)
print("OK entries", len(d["deploys"]))
