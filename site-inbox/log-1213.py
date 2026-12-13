#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-13 夜班：deploy-log 文本手术追加 + 日报落盘"""
import os, json, subprocess, datetime

REPO = '/Users/ziganghe/wiki/najieip-verify'
os.chdir(REPO)
p = 'site-inbox/deploy-log.json'
raw = open(p, encoding='utf-8').read()
had_nl = raw.endswith('\n')
r = raw.rstrip('\n')
idx = r.rfind('\n  }\n')
assert idx > 0, repr(r[-60:])
tail_after = r[idx + len('\n  }'):]      # 例 "\n]\n}"
print('tail_after:', repr(tail_after))
assert tail_after.strip().startswith(']'), repr(tail_after)
data = json.loads(r)
last = data['deploys'][-1]
print('last keys:', list(last.keys()), '| total deploys:', len(data['deploys']))

now = datetime.datetime.now()
entry = {
    'date': now.strftime('%Y-%m-%d'),
    'time': now.strftime('%H:%M'),
    'agent': 'SiteOps',
    'round': '每日运营（周日夜班）',
    'commit': subprocess.run('git rev-parse --short HEAD', shell=True, capture_output=True, text=True).stdout.strip(),
    'action': '补建已发布缺页 mili 四问文 + 12-13 双申页 head 精修 + 双索引补卡 + BlogPosting + articles.json 隔离',
    'files_changed': [
        'mili/blog/20261214-mili-heli-four-questions.html (新建 9,768B)',
        'mili/blog/20261213-mili-patent-double-filing.html (head 精修 8,259→10,537B)',
        'mili/blog/index.html (卡 224→225, blogPost 130→131)',
        'blog/index.html (卡 391→392)',
        'articles.json (375→367, 隔离 8 条 site-inbox 条目)',
        'img/20261214-mili-heli-four-questions.png (45KB 入库)',
        'sitemap.xml (490→491)',
    ],
    'cards_added': 2,
    'attribution': 'mili（觅理律所博客）+ 主索引',
    'verification': '本地 19/19 PASS（h1/ld=2/og:image/stars=0/desc 108字/canonical/两索引卡=1/div 476-476 与 786-786/未变体/sitemap）；线上 6/6 PASS（页面 200 9,768B 字节一致 + 12-13 ld=2 + 双索引新卡 HIT + 封面 200 + articles.json 367 含新文）；Pages run 0cdd006 success',
    'defects_found': '①已发布缺页：20261214-mili-heli-four-questions（.published.json 12-13 12:49 有记录，品牌目录/articles.json/sitemap 全无）②部分裸发布：12-13 双申页 ld=1/desc 复读标题/无 keywords/twitter 标题缺失 ③articles.json 8 条 /site-inbox/ 坏路径（含 1 条在首页第 5 位）',
    'notes': '四问页正文按 md 源转写并收口于「一句话记住」段（其后 A/B 选项与带货块属公众号专属，改用房屋标准落款）；12-13 页补 BreadcrumbList + 真摘要 144 字 + twitter 四卡 + keywords；articles.json 用 indent=2 重写（原档同口径）；content.db 近 2 日无 published 行（滞后，以 .published.json 为准）',
    'result': 'PASS',
}
assert list(entry.keys()) == list(last.keys()), (list(entry.keys()), list(last.keys()))

lines = [f'"{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in entry.items()]
block = ",\n  {\n   " + ",\n   ".join(lines) + "\n  }"
head = r[:idx] + "\n  }"
new = head + block + tail_after + ("\n" if had_nl else "")
json.loads(new)
open(p, 'w', encoding='utf-8').write(new)
print('appended. deploys now:', len(json.loads(new)['deploys']))
print(subprocess.run('git diff --stat -- ' + p, shell=True, capture_output=True, text=True).stdout)

# 日报
os.makedirs('/Users/ziganghe/wiki/digital-employees/reports', exist_ok=True)
rp = '/Users/ziganghe/wiki/digital-employees/reports/siteops-daily-%s.md' % now.strftime('%Y%m%d')
open(rp, 'w', encoding='utf-8').write(f"""# SiteOps 日报 — {now.strftime('%Y-%m-%d')}（周日夜班）

## 核心页面
6/6 全部 200（/ /mili/ /najie/ /blog/ /sitemap.xml /llms.txt，零瞬断）

## 内容同步（五段巡检）
- 页面存在：**1 篇已发布缺页** — 20261214-mili-heli-four-questions（.published.json 12-13 12:49 有记录，站点零页）→ 按 md 源套 12-12 mili 房屋补建 9,768B（h1=1 / h2=6 / 表 2 / ld=2 / og:image / stars=0）
- 页面六项：12-13 双申页**部分裸发布**（ld=1、desc 复读标题 23 字、无 keywords、twitter 标题缺失）→ 补 BreadcrumbList + 真摘要 144 字 + twitter 四卡，8,259→10,537B；12-12 复议期限页六项全合格
- 品牌卡：mili 224→225（head blogPost 130→131）
- 主卡：391→392
- articles.json：375→**367**（隔离 8 条 /site-inbox/ 坏路径，其中 1 条占首页第 5 曝光位）；top6 六条全有页面

## sitemap / 部署
- sitemap 490→491（heli 页），看门 exit 0
- push 0cdd006 → Pages success；线上 6/6 PASS：文章页 200 且与本地字节一致（9,768B）、双索引新卡 HIT、封面 200、articles.json 367 含新文

## 备注
- content.db articles 近 2 日无 published 行（登记滞后），本次以 .published.json 为判据
""")
print('report:', rp)
