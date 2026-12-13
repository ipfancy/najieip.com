#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查看房屋模板结构 + 封面图候选"""
import os, re, glob

REPO = '/Users/ziganghe/wiki/najieip-verify'
TPL = os.path.join(REPO, 'mili/blog/20261212-mili-administrative-review-time-limit.html')
t = open(TPL, encoding='utf-8').read()

print('=== TEMPLATE head (0..%d) ===' % (t.find('</head>') + 7))
print(t[:t.find('</head>') + 7][:4000])
print('\n=== body skeleton (tags only, first 40 lines) ===')
body = t[t.find('<body'):]
skel = re.sub(r'>\s*[^<\s][^<]*<', '><', body)
for line in skel.split('\n')[:60]:
    if line.strip():
        print(line.strip()[:200])

print('\n=== cover candidates ===')
for pat in ['cover-20261214*', 'cover-*heli*', 'cover-*four-questions*', 'cover-20261213*']:
    for f in glob.glob('/Users/ziganghe/wiki/digital-employees/articles/' + pat):
        print(' ', os.path.basename(f), os.path.getsize(f))
print('\n=== 12-13 page head ===')
t2 = open(os.path.join(REPO, 'mili/blog/20261213-mili-patent-double-filing.html'), encoding='utf-8').read()
print(t2[:t2.find('</head>') + 7][:3500])
