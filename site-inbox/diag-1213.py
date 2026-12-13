#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-13 夜班诊断：六联判据 + md 源 + articles.json 细节"""
import os, re, json

REPO = '/Users/ziganghe/wiki/najieip-verify'
MDDIR = '/Users/ziganghe/wiki/digital-employees/articles'

pages = [
    'mili/blog/20261212-mili-administrative-review-time-limit.html',
    'mili/blog/20261213-mili-patent-double-filing.html',
]

def six(t):
    ld = len(re.findall(r'application/ld\+json', t))
    h1 = len(re.findall(r'<h1', t))
    ogimg = 'og:image' in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ''
    title = ''
    mt = re.search(r'<title>(.*?)</title>', t, re.S)
    if mt: title = mt.group(1).strip()
    stars = len(re.findall(r'(?<![0-9*])\*\*', t))
    rawtbl = len(re.findall(r'<p[^>]*>\s*\|', t))
    return dict(ld=ld, h1=h1, ogimg=ogimg, desc_len=len(desc),
                desc_dup=(desc.strip()[:20] == title[:20] and len(desc) < 40),
                stars=stars, rawtbl=rawtbl,
                types=re.findall(r'"@type":\s*"([^"]+)"', t))

for p in pages:
    fp = os.path.join(REPO, p)
    t = open(fp, encoding='utf-8').read()
    print('===', p, os.path.getsize(fp), 'B')
    print('   ', six(t))
    print('    canonical:', (re.search(r'rel="canonical" href="([^"]*)"', t) or [None,'-'])[1])
    print('    style:', '<style>' in t, '| /style.css:', '/style.css' in t)

# articles.json 重复检查
aj = json.load(open(os.path.join(REPO, 'articles.json'), encoding='utf-8'))
arts = aj if isinstance(aj, list) else aj['articles']
print('\n=== articles.json total:', len(arts))
for s in ['20261212-mili-administrative-review-time-limit', '20261213-mili-patent-double-filing']:
    hits = [a for a in arts if s in json.dumps(a, ensure_ascii=False)]
    print(' ', s, '->', len(hits), [h.get('url') for h in hits])
print(' top6:', [a.get('url') for a in arts[:6]])

# 目标 md 源
md = open(os.path.join(MDDIR, '20261214-mili-heli-four-questions.md'), encoding='utf-8').read()
print('\n=== md 20261214-mili-heli-four-questions ===', len(md), 'chars')
print(md[:900])
print('...')
print(md[-500:])
print('h2count(md):', len(re.findall(r'^## ', md, re.M)), '| tables:', len(re.findall(r'^\|', md, re.M)))
