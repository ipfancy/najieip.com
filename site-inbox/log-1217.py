#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, subprocess, sys
P='/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json'
raw=open(P,encoding='utf-8').read()
TAIL="\n  }\n]\n}"
assert raw.endswith(TAIL), repr(raw[-20:])
d=json.loads(raw)
last=d['deploys'][-1]
keys=['date','time','agent','round','commit','action','files_changed','cards_added','attribution','verification','defects_found','notes','result']
assert list(last.keys())==keys, list(last.keys())
entry={
 "date":"2026-12-17","time":"22:05","agent":"SiteOps","round":"每日运营（12-17 夜班）","commit":"f9eb49f",
 "action":"补建「已发布但站点无页」的 20261217 mili 虚开增值税专用发票页（刑法第205条）：按 md 源整页重建套 12-16 mili 房屋（h1 + 3 h2 路标 + 1 表 + Article/BreadcrumbList JSON-LD 含 @context + og:image/twitter/keywords + 真摘要 179 字）",
 "files_changed":["mili/blog/20261217-mili-fake-invoice-ten-thousand.html","img/20261217-mili-fake-invoice-ten-thousand.png","mili/blog/index.html","blog/index.html","articles.json","sitemap.xml"],
 "cards_added":2,
 "attribution":"mili/blog 落地目录（md 落在 articles/published/，品牌 mili）；品牌索引 + 主索引上游均零卡，本次各补 1 张",
 "verification":"核心 6 页 6/6=200；页面 h1=1 h2=3 table=1 ld=2 og:image=1 desc 179 字非标题复读 **=0 裸表=0 canonical 指向落地目录；正文 md 全文包含=True（唯一差异为表格分隔符 |）；品牌卡 mili 229 / 主卡 396；articles.json 323 首位 + 首页 top6 六条全有页面；sitemap 497→498",
 "defects_found":"① 上游「已发布但站点无页」：.published.json 有 20261217T08:52 记录，但 mili/blog 无页面、双索引零卡、articles.json/sitemap 均无条目 ② content.db articles 表止于 12-06（滞后 11 天，未登记当日文）",
 "notes":"md 源在 articles/published/ 而非 articles/（新位置）；封面 cover-20261217-mili-fake-invoice-ten-thousand.png 同在 published/。guard-0918 articles.json 322/322 零违例（未再复活）。",
 "result":"PASS"}
lines=[]
for k in keys:
    lines.append('   ' + json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(entry[k], ensure_ascii=False))
insert = ",\n  {\n" + ",\n".join(lines) + "\n  }"
head = raw[:-len(TAIL)] + "\n  }"
out = head + insert + "\n]\n}"
json.loads(out)
open(P,'w',encoding='utf-8').write(out)
print('appended, deploys=',len(json.loads(out)['deploys']))
