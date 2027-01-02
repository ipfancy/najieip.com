import json
P="/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw=open(P,encoding="utf-8").read()
TAIL="\n  }\n]\n}"
r=raw.rstrip("\n")
assert r.endswith(TAIL), repr(r[-30:])
d=json.loads(raw); last=d["deploys"][-1]
entry={
 "date": "2027-01-02",
 "time": "22:05",
 "agent": "SiteOps",
 "round": "每日运营（周六夜班）",
 "commit": "9a6bd9c",
 "action": "每日巡检：核心 6 页 200；近 3 日 6 个文章页（mili 4 篇中文 + EN/FR 各 1）六项判据全过、md 正文段落 0 缺失；品牌/主索引卡各 1 张、en/fr 索引各 1 张；articles.json 346/346 零违例、首页 top6 全有页面；sitemap 看门 exit 0（531 loc 无 diff）——零缺陷，无改动",
 "files_changed": 2,
 "cards_added": 0,
 "attribution": "无（零缺口）；新增自检脚本 site-inbox/diag-0102.py（六项判据）、site-inbox/diag6-0102.py（md 段落包含判据）",
 "verification": "HTTP：/、/mili/、/najie/、/blog/、/sitemap.xml、/llms.txt 6/6=200（零重试）；页面：6 页均 h1=1 / ld+json=2 / og:image / 有样式 / **=0 / 裸表=0；md 段落（≥25 字）缺失项全为落款与免责声明行（房屋预期差异），正文 0 截断；索引：4 篇当日-3 日文品牌卡 1 + 主索引卡 1，EN/FR 页各 1 张卡、h2=5、零 CJK；articles.json 守卫 --check 346/346 违例 0，top6 六条页面全部存在；sitemap-auto.sh exit 0 且 git diff 为空（531 loc 未变，非回灌）",
 "defects_found": "0（近 3 日 6 页六项全过；3 篇 T4/T3/T6 风格文 h2=0 与 12-29/12-30 同批一致，属上游风格选择非缺陷）",
 "notes": "content.db articles 表近 3 天仍无登记（已知滞后，以 .published.json 为发布真源，最新 2027-01-02 新东家替员工扛竞业违约金）；sitemap 531 loc 与 0980162 自动纳入一致；本轮 0 改动故 commit 指向当前 HEAD 9a6bd9c，仅提交两份自检脚本",
 "result": "PASS"
}
assert list(entry.keys())==list(last.keys()), (list(entry.keys()), list(last.keys()))
lines=[f'    {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k,v in entry.items()]
ins=",\n  {\n" + ",\n".join(lines) + "\n  }"
newraw=r[:-len(TAIL)] + "\n  }" + ins + "\n]\n}"
chk=json.loads(newraw)
assert len(chk["deploys"])==196, len(chk["deploys"])
open(P,"w",encoding="utf-8").write(newraw)
print("ok entries",len(chk["deploys"]),"keystail",repr(newraw[-12:]))
