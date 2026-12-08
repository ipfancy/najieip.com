#!/usr/bin/env python3
# 2026-12-08 夜班 deploy-log 追加（文本手术，禁止整档 json.dump 重写）
import json, os, sys
P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
APPLY = "--apply" in sys.argv

entry = {
    "date": "2026-12-08",
    "time": "22:15",
    "agent": "SiteOps",
    "round": "每日运营（夜班）",
    "commit": "7493290",
    "action": ("夜班巡检：核心 6 页 6/6 = 200（零瞬断）。抓到「已发布但站点无页」一档——12-07 16:15 发布的《专利法第77条：能免赔，不能接着卖》"
               "在 .published.json 有记录，而页面/品牌卡/主卡/articles.json/feed/sitemap 全无 → 按 md 源（published/ 目录）整页重建，套同日同品牌 mili 房屋"
               "（12-08 公司法23条文，外链 /style.css + Article/BreadcrumbList ld 两块 deepcopy 覆写），6 个 h2 路标、1 张对照表转 table.data、"
               "法条引文转 blockquote、真摘要 118 字、封面 48KB 入库 img/；正文归一后 md 全文严格相等（2535=2535 字一字未改）。同时补 3 张索引卡："
               "mili 品牌索引 216→217（1207 文）、主索引 363→365（1207 文 + 1208 公司法23条文本日缺主卡），卡片 meta 整段重建（tag/日期/主体），"
               "div delta 对称 +2/+2、+4/+4，新链各唯一。articles.json 插入 1207 条于 1208 之后（首页 slice(0,6) 位次正确，n=304），feed 按 RFC822 补 item（41 条），"
               "sitemap-auto 新增 1 条（474 loc，看门 exit 0）。线上终验：文章页 200/12,946B 与本地字节一致（ld=2 / h1=1 / og:image / 星号0）、封面 200、"
               "双索引各 1 卡 HIT、articles.json top2 顺序正确、sitemap/feed 均含新 slug，FAILS=NONE"),
    "result": "PASS",
}

raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
last = d["deploys"][-1]
assert list(entry.keys()) == list(last.keys()), "schema mismatch: %s vs %s" % (list(entry.keys()), list(last.keys()))

MARK = "\n  }\n]\n}"
body = raw.rstrip("\n")
assert body.endswith(MARK), repr(body[-20:])
head = body[:-len(MARK)] + "\n  }"          # 补回上一条 entry 的闭括号
lines = ",\n".join('   %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in entry.items())
new = head + ",\n  {\n" + lines + "\n  }" + "\n]\n}\n"
json.loads(new)
print("entries", len(json.loads(new)["deploys"]))
print("delta lines", new.count("\n") - raw.count("\n"))
if APPLY:
    open(P, "w", encoding="utf-8").write(new)
    print("WROTE")
else:
    print("DRY")
