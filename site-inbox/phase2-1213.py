#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-13 夜班 phase2：索引补卡（mili + 主）+ articles.json 补条目/隔离 + 结构终验"""
import os, re, sys, json, shutil

REPO = '/Users/ziganghe/wiki/najieip-verify'
APPLY = '--apply' in sys.argv
SLUG = '20261214-mili-heli-four-questions'
TITLE = '问了 AI 三个商标问题，全问错了'
DESC = ('把问题丢给 AI，它答得头头是道——但真正贵的不是答错，是问错。'
        '本文把人和 AI 之间的四种信息状态拆成「何律四问」：这事的前提成立吗、我的判断标准是什么、'
        '事实我交干净了吗、我让它反问我了吗，并附发问前九条自检清单。')
DATE = '2026-12-13'
EXC = DESC[:88] + '…'


def find_card(text, slug):
    m = re.search(r'<h2><a href="[^"]*' + re.escape(slug) + r'[^"]*"', text)
    if not m:
        return None
    s = text.rfind('<div class="article-card">', 0, m.start())
    if s < 0:
        return None
    depth = 0
    i = s
    while i < len(text):
        mo = re.compile(r'<div\b|</div>').search(text, i)
        if not mo:
            return None
        if mo.group(0) == '</div>':
            depth -= 1
            if depth == 0:
                return (s, mo.end())
        else:
            depth += 1
        i = mo.end()
    return None


def build_card(tplcard, href, title, excerpt):
    c = re.sub(r'(<h2><a href=")[^"]*(")', lambda m: m.group(1) + href + m.group(2), tplcard, count=1)
    c = re.sub(r'(<h2><a href="[^"]*">).*?(</a></h2>)', lambda m: m.group(1) + title + m.group(2), c, count=1, flags=re.S)
    c = re.sub(r'<p>.*?</p>', lambda m: '<p>' + excerpt + '</p>', c, count=1, flags=re.S)
    return c


for idx, href in (('mili/blog/index.html', f'./{SLUG}.html'), ('blog/index.html', f'/mili/blog/{SLUG}.html')):
    fp = os.path.join(REPO, idx)
    t = open(fp, encoding='utf-8').read()
    n_before = len(re.findall(r'<div class="article-card">', t))
    if re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(SLUG), t):
        print(f'[skip] {idx} 已有卡 (cards={n_before})')
        continue
    rng = find_card(t, '20261213-mili-patent-double-filing')
    assert rng, f'{idx} 无模板卡'
    card = build_card(t[rng[0]:rng[1]], href, TITLE, EXC)
    pos = None
    for mm in re.finditer(r'<div class="meta">[^<]*?(?:<span[^>]*>[^<]*</span>\s*)?(\d{4}-\d{2}-\d{2})', t):
        if mm.group(1) < DATE:
            pos = t.rfind('<div class="article-card">', 0, mm.start())
            break
    if pos is None:
        pos = t.find('<div class="article-card">')
    print(f'{idx}: insert at {pos} (before: {t[pos:pos+120]!r})')
    t2 = t[:pos] + card + '\n  ' + t[pos:]
    assert t2.replace(card + '\n  ', '', 1) == t, '块外被改动'
    n_after = len(re.findall(r'<div class="article-card">', t2))
    print(f'   cards {n_before}->{n_after} | div {t.count("<div")}/{t.count("</div>")} -> {t2.count("<div")}/{t2.count("</div>")}')
    if APPLY:
        if not os.path.exists(fp + '.bak-1213'):
            shutil.copy(fp, fp + '.bak-1213')
        open(fp, 'w', encoding='utf-8').write(t2)

# ---------- articles.json ----------
ajp = os.path.join(REPO, 'articles.json')
aj = json.load(open(ajp, encoding='utf-8'))
arts = aj if isinstance(aj, list) else aj['articles']
print('\narticles.json total before:', len(arts))
dirty = False
if not [a for a in arts if a.get('url') == f'/mili/blog/{SLUG}.html']:
    arts.insert(0, {'url': f'/mili/blog/{SLUG}.html', 'title': TITLE, 'date': DATE, 'site': 'mili'})
    dirty = True
    print(' + 新增 heli 条目')
bad = [a for a in arts if str(a.get('url', '')).startswith('/site-inbox/')]
print(' site-inbox 坏条目:', [b['url'] for b in bad])
if APPLY and (dirty or bad):
    if not os.path.exists(ajp + '.bak-1213'):
        shutil.copy(ajp, ajp + '.bak-1213')
    if bad:
        quarp = os.path.join(REPO, 'articles-quarantine-20261213.json')
        qd = json.load(open(quarp, encoding='utf-8')) if os.path.exists(quarp) else []
        for b in bad:
            b2 = dict(b); b2['_quarantine_reason'] = 'site-inbox 路径线上 404'
            qd.append(b2)
        json.dump(qd, open(quarp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        arts = [a for a in arts if not str(a.get('url', '')).startswith('/site-inbox/')]
    json.dump(aj if isinstance(aj, list) else aj, open(ajp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(' written. total now:', len(arts))
print(' top6:', [a.get('url') for a in arts[:6]])
for a in arts[:6]:
    p = os.path.join(REPO, a['url'].lstrip('/'))
    if not os.path.exists(p):
        print('  !! top6 无页面:', a['url'])
