#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-13 夜班 phase3：mili 索引 head blogPost JSON-LD 补条目（幂等）"""
import os, re, json, shutil, copy, sys
REPO = '/Users/ziganghe/wiki/najieip-verify'
APPLY = '--apply' in sys.argv
SLUG = '20261214-mili-heli-four-questions'
URL = f'https://najieip.com/mili/blog/{SLUG}.html'
TITLE = '问了 AI 三个商标问题，全问错了'
DESC = ('把问题丢给 AI，它答得头头是道——但真正贵的不是答错，是问错。'
        '本文把人和 AI 之间的四种信息状态拆成「何律四问」：这事的前提成立吗、我的判断标准是什么、'
        '事实我交干净了吗、我让它反问我了吗，并附发问前九条自检清单。')
KW = 'AI提问,何律四问,商标注册,问题前提,AI使用流程,商标类别'

fp = os.path.join(REPO, 'mili/blog/index.html')
t = open(fp, encoding='utf-8').read()
if URL in t:
    print('[skip] blogPost 已有条目')
    sys.exit(0)

blocks = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)]
target = None
for s, e, body in blocks:
    if '"blogPost"' in body:
        target = (s, e, body); break
assert target, '未找到 blogPost 块'
s, e, body = target
obj = json.loads(body)
lst = obj['blogPost']
print('blogPost entries:', len(lst), '| first headline:', lst[0].get('headline', '')[:30])

new = copy.deepcopy(lst[0])
new['headline'] = TITLE
new['description'] = DESC
if 'datePublished' in new: new['datePublished'] = '2026-12-13'
if 'dateModified' in new: new['dateModified'] = '2026-12-13'
for k in ('url', '@id', 'mainEntityOfPage'):
    if k in new:
        if isinstance(new[k], dict): new[k]['@id'] = URL
        else: new[k] = URL
if 'image' in new: new['image'] = f'https://najieip.com/img/{SLUG}.png'
if 'keywords' in new: new['keywords'] = KW
lst.insert(0, new)
newbody = json.dumps(obj, ensure_ascii=False)
blk = '<script type="application/ld+json">' + newbody + '</script>'
t2 = t[:s] + blk + t[e:]
json.loads(newbody)  # 自检
print('new entries:', len(lst), '| url ok:', URL in t2)
assert t2.count('https://schema.org') >= 2
if APPLY:
    shutil.copy(fp, fp + '.bak2-1213') if not os.path.exists(fp + '.bak2-1213') else None
    open(fp, 'w', encoding='utf-8').write(t2)
    print('[write] mili/blog/index.html', len(t2.encode()), 'B')
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t2, re.S):
        json.loads(b)
    print('[ok] 全部 ld+json json.loads 通过')
