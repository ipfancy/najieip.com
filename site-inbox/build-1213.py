#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-13 夜班：① 建 20261214-mili-heli-four-questions 页面（房屋=12-12 mili 精修页）
② 修 12-13 专利同日双申页 head（真摘要 + BreadcrumbList + keywords + twitter 标题描述）
③ mili 索引 + 主索引补卡  ④ articles.json 补条目 + 隔离 /site-inbox/ 坏条目
用法：python3 site-inbox/build-1213.py [--apply]
"""
import os, re, sys, json, shutil, copy

REPO = '/Users/ziganghe/wiki/najieip-verify'
MDDIR = '/Users/ziganghe/wiki/digital-employees/articles'
APPLY = '--apply' in sys.argv

SLUG = '20261214-mili-heli-four-questions'
PAGE = f'mili/blog/{SLUG}.html'
TITLE = '问了 AI 三个商标问题，全问错了'
DESC = ('把问题丢给 AI，它答得头头是道——但真正贵的不是答错，是问错。'
        '本文把人和 AI 之间的四种信息状态拆成「何律四问」：这事的前提成立吗、我的判断标准是什么、'
        '事实我交干净了吗、我让它反问我了吗，并附发问前九条自检清单。')
KEYWORDS = 'AI提问,何律四问,商标注册,问题前提,AI使用流程,商标类别'
DATE = '2026-12-13'
TYPE = 'mili'

def zh_quotes(s):
    out, in_q = [], False
    for ch in s:
        if ch == '"':
            out.append('“' if not in_q else '”'); in_q = not in_q
        else:
            out.append(ch)
    return ''.join(out)

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def inline(s):
    s = zh_quotes(s)
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    return s

# ---------- md -> html blocks ----------
def md_blocks(md):
    lines = md.split('\n')
    blocks, i = [], 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1; continue
        if ln.startswith('# '):
            i += 1; continue  # h1 单独处理
        if ln.startswith('## '):
            blocks.append(('h2', ln[3:].strip())); i += 1; continue
        if ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip()); i += 1
            cells = []
            for r in rows:
                parts = [c.strip() for c in r.strip('|').split('|')]
                if all(re.fullmatch(r':?-{2,}:?', c) for c in parts if c):
                    continue
                cells.append(parts)
            blocks.append(('table', cells)); continue
        m = re.match(r'^(\d+)\.\s+(.*)$', ln)
        if m:
            items = []
            while i < len(lines):
                mm = re.match(r'^\d+\.\s+(.*)$', lines[i].strip())
                if not mm: break
                items.append(mm.group(1)); i += 1
            blocks.append(('ol', items)); continue
        if ln.startswith('· '):
            items = []
            while i < len(lines) and lines[i].strip().startswith('· '):
                items.append(lines[i].strip()[2:]); i += 1
            blocks.append(('ul', items)); continue
        # paragraph: 收集到空行
        buf = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#{1,2} |\||\d+\.\s|· )', lines[i].strip()):
            buf.append(lines[i].rstrip()); i += 1
        blocks.append(('p', ' '.join(buf)))
    return blocks

md = open(os.path.join(MDDIR, SLUG + '.md'), encoding='utf-8').read()
# 截断到「一句话记住」段（其后是公众号专属 A/B 选项 + 带货块，站点页按房屋口径收口）
cut = md.find('A：')
core = md[:cut] if cut > 0 else md
blocks = md_blocks(core)

body_parts = [f'  <h1>{TITLE}</h1>']
for kind, val in blocks:
    if kind == 'h2':
        body_parts.append(f'<h2>{inline(val)}</h2>')
        body_parts.append('<br>')
    elif kind == 'p':
        body_parts.append(f'<p>{inline(val)}</p>')
        body_parts.append('<br>')
    elif kind == 'table':
        head = val[0]; rows = val[1:]
        th = ''.join(f'<th>{inline(c)}</th>' for c in head)
        tb = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows)
        body_parts.append(f'<table class="data"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>')
        body_parts.append('<br>')
    elif kind in ('ol', 'ul'):
        tag = kind
        body_parts.append(f'<{tag}>' + ''.join(f'<li>{inline(x)}</li>' for x in val) + f'</{tag}>')
        body_parts.append('<br>')

# ---------- 套房屋 ----------
tpl_path = os.path.join(REPO, 'mili/blog/20261212-mili-administrative-review-time-limit.html')
tpl = open(tpl_path, encoding='utf-8').read()
tpl_url = 'https://najieip.com/mili/blog/20261212-mili-administrative-review-time-limit.html'
new_url = f'https://najieip.com/{PAGE}'
new_img = f'https://najieip.com/img/{SLUG}.png'

head = tpl[:tpl.find('</head>') + 7]
# 逐字段覆写 head
head = head.replace('被罚不服别急着告：60日、6个月、15日，错过一个就翻不了案', TITLE)
head = re.sub(r'(<meta name="description" content=")[^"]*(")',
              lambda m: m.group(1) + DESC + m.group(2), head, count=1)
head = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
              lambda m: m.group(1) + DESC + m.group(2), head)
head = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',
              lambda m: m.group(1) + DESC + m.group(2), head)
head = head.replace(tpl_url, new_url)
head = re.sub(r'(<meta name="keywords" content=")[^"]*(")',
              lambda m: m.group(1) + KEYWORDS + m.group(2), head)
head = head.replace('/img/20261212-mili-administrative-review-time-limit.png', f'/img/{SLUG}.png')

# JSON-LD：解析模板两块，深拷贝覆写
def fix_ld(m):
    obj = json.loads(m.group(1))
    if obj.get('@type') == 'Article':
        obj['headline'] = TITLE
        obj['description'] = DESC
        obj['datePublished'] = DATE
        obj['dateModified'] = DATE
        obj['mainEntityOfPage']['@id'] = new_url
        obj['url'] = new_url
        obj['image'] = new_img
        obj['keywords'] = KEYWORDS
    elif obj.get('@type') == 'BreadcrumbList':
        items = obj['itemListElement']
        items[2]['name'] = TITLE
        items[2]['item'] = new_url
        items[1]['item'] = 'https://najieip.com/mili/blog/'
        items[1]['name'] = '觅理博客'
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'

head = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, head, flags=re.S)

# body
footer_start = tpl.find('</article>')
tail = tpl[footer_start:]  # </article> + footer + </body></html>
nav = tpl[tpl.find('<nav'):tpl.find('</nav>') + 6]

end_block = ('<p>关注公众号「纳杰觅理」。</p>\n<br>\n'
             '<p>何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰</p>\n<br>\n'
             '<p>本文由 AI 辅助生成与整理，观点与判断由作者审定。</p>\n<br>\n'
             '<p>本文仅代表作者个人观点，不构成法律意见。如需具体案件分析，欢迎联系我们。</p>\n<br>\n<br>\n')
new_page = head + '\n<body>\n' + nav + '\n<article>\n' + '\n'.join(body_parts) + '\n' + end_block + tail.rsplit('</article>', 1)[0].lstrip() if False else (head + '\n<body>\n' + nav + '\n<article>\n' + '\n'.join(body_parts) + '\n' + end_block + '</article>\n' + tpl[tpl.find('<footer>'):])

print('=== 新页预览 ===')
print('len:', len(new_page), 'B(utf8):', len(new_page.encode()))
print('h1:', len(re.findall(r'<h1', new_page)), 'h2:', len(re.findall(r'<h2', new_page)),
      'table:', len(re.findall(r'<table', new_page)), 'ld:', len(re.findall(r'ld\+json', new_page)),
      'stars:', new_page.count('**'), 'schema:', new_page.count('https://schema.org'))
print(new_page[new_page.find('<article'):new_page.find('<article') + 900])

if not APPLY:
    print('\n[dry-run] 未写入')
    sys.exit(0)

# ---------- 写入页面 ----------
shutil.copy(os.path.join(MDDIR, f'cover-{SLUG}.png'), os.path.join(REPO, f'img/{SLUG}.png'))
open(os.path.join(REPO, PAGE), 'w', encoding='utf-8').write(new_page)
print('\n[write]', PAGE, os.path.getsize(os.path.join(REPO, PAGE)), 'B')

# ---------- 修 12-13 head ----------
p13 = os.path.join(REPO, 'mili/blog/20261213-mili-patent-double-filing.html')
t13 = open(p13, encoding='utf-8').read()
shutil.copy(p13, p13 + '.bak-1213')
D13 = ('《专利法》第九条只有一件能拿：同一申请人同日就同样的发明创造既申请实用新型又申请发明，'
       '须实用新型尚未终止且申请人声明放弃，才授予发明专利权。实施细则第四十七条写明通知、声明、公告三步，'
       '第七十八条第三款规定这条路换来的发明不适用期限补偿——双申的票价，是那段补偿加一件被主动终止的实用新型。')
u13 = 'https://najieip.com/mili/blog/20261213-mili-patent-double-filing.html'
t13 = t13.replace('<meta name="description" content="专利法第9条：两件专利同日申请，最后只能留一件">',
                  f'<meta name="description" content="{D13}">')
t13 = t13.replace('<meta property="og:description" content="专利法第9条：两件专利同日申请，最后只能留一件">',
                  f'<meta property="og:description" content="{D13}">')
t13 = t13.replace('{"@context": "https://schema.org", "@type": "Article", "headline": "专利法第9条：两件专利同日申请，最后只能留一件", "description": "专利法第9条：两件专利同日申请，最后只能留一件"',
                  '{"@context": "https://schema.org", "@type": "Article", "headline": "专利法第9条：两件专利同日申请，最后只能留一件", "description": "' + D13 + '"')
# 去重复 twitter:card（保留 summary_large_image），补 twitter 标题/描述/keywords + BreadcrumbList
t13 = t13.replace('<meta name="twitter:card" content="summary">\n', '')
add = (f'<meta name="twitter:title" content="专利法第9条：两件专利同日申请，最后只能留一件 — 纳杰觅理">\n'
       f'<meta name="twitter:description" content="{D13}">\n'
       f'<meta name="keywords" content="专利法第9条,同日申请,实用新型转发明,声明放弃,期限补偿">\n'
       f'<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": ['
       f'{{"@type": "ListItem", "position": 1, "name": "首页", "item": "https://najieip.com/"}}, '
       f'{{"@type": "ListItem", "position": 2, "name": "觅理博客", "item": "https://najieip.com/mili/blog/"}}, '
       f'{{"@type": "ListItem", "position": 3, "name": "专利法第9条：两件专利同日申请，最后只能留一件", "item": "{u13}"}}]}}</script>\n')
t13 = t13.replace('</head>', add + '</head>')
open(p13, 'w', encoding='utf-8').write(t13)
print('[fix] 12-13 head ->', len(t13.encode()), 'B, ld:', len(re.findall(r'ld\+json', t13)),
      'schema:', t13.count('https://schema.org'))
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t13, re.S):
    json.loads(blk)
print('[ok] 12-13 JSON-LD 全部 json.loads 通过')

# ---------- 索引补卡 ----------
def find_card(text, slug):
    m = re.search(r'<h2><a href="[^"]*' + re.escape(slug) + r'[^"]*"', text)
    if not m: return None
    s = text.rfind('<div class="article-card">', 0, m.start())
    if s < 0: return None
    depth = 0; i = s
    while i < len(text):
        mo = re.compile(r'<div\b|</div>').search(text, i)
        if not mo: return None
        if mo.group(0) == '</div>':
            depth -= 1
            if depth == 0: return (s, mo.end())
        else:
            depth += 1
        i = mo.end()
    return None

def build_card(tplcard, href, title, excerpt):
    c = re.sub(r'(<h2><a href=")[^"]*(")', lambda m: m.group(1) + href + m.group(2), tplcard, count=1)
    c = re.sub(r'(<h2><a href="[^"]*">).*?(</a></h2>)', lambda m: m.group(1) + title + m.group(2), c, count=1, flags=re.S)
    c = re.sub(r'<p>.*?</p>', lambda m: '<p>' + excerpt + '</p>', c, count=1, flags=re.S)
    return c

EXC = DESC[:88] + '…'
for idx, href in (('mili/blog/index.html', f'./{SLUG}.html'), ('blog/index.html', f'/mili/blog/{SLUG}.html')):
    fp = os.path.join(REPO, idx)
    t = open(fp, encoding='utf-8').read()
    if re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(SLUG), t):
        print(f'[skip] {idx} 已有卡'); continue
    rng = find_card(t, '20261213-mili-patent-double-filing')
    assert rng, f'{idx} 无模板卡'
    tplcard = t[rng[0]:rng[1]]
    card = build_card(tplcard, href, TITLE, EXC)
    # 插到首张 2026-12-13 卡之前（日期降序）；
    m = re.search(r'<div class="article-card">', t)
    occ = [mm.start() for mm in re.finditer(r'<div class="meta">[^<]*?(?:<span[^>]*>[^<]*</span>\s*)?(\d{4}-\d{2}-\d{2})', t)]
    pos = None
    for mm in occ:
        if mm.group(1) < DATE:
            pos = t.rfind('<div class="article-card">', 0, mm.start()); break
    if pos is None:
        pos = t.find('<div class="article-card">')
    shutil.copy(fp, fp + '.bak-1213')
    t2 = t[:pos] + card + '\n  ' + t[pos:]
    assert t2.replace(card + '\n  ', '', 1) == t
    open(fp, 'w', encoding='utf-8').write(t2)
    print(f'[card] {idx} +1 (cards={len(re.findall(chr(60)+chr(34), t2)) if False else len(re.findall(r"<div class=.article-card.>", t2))}) divs {t.count("<div")}->{t2.count("<div")} / {t.count("</div>")}->{t2.count("</div>")}')

# ---------- articles.json ----------
ajp = os.path.join(REPO, 'articles.json')
aj = json.load(open(ajp, encoding='utf-8'))
arts = aj if isinstance(aj, list) else aj['articles']
q = [a for a in arts if a.get('url') == f'/mili/blog/{SLUG}.html']
if not q:
    arts.insert(0, {'url': f'/mili/blog/{SLUG}.html', 'title': TITLE, 'date': DATE, 'site': 'mili'})
bad = [a for a in arts if str(a.get('url', '')).startswith('/site-inbox/')]
if bad:
    shutil.copy(ajp, ajp + '.bak-1213')
    quarp = os.path.join(REPO, 'articles-quarantine-20261213.json')
    qd = json.load(open(quarp, encoding='utf-8')) if os.path.exists(quarp) else []
    for b in bad:
        b2 = dict(b); b2['_quarantine_reason'] = 'site-inbox 路径线上 404'
        qd.append(b2)
    json.dump(qd, open(quarp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    arts = [a for a in arts if not str(a.get('url', '')).startswith('/site-inbox/')]
    json.dump(aj if isinstance(aj, list) else aj, open(ajp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'[articles.json] 隔离 {len(bad)} 条 site-inbox 条目，总 {len(arts)}')
print('[articles.json] top6:', [a.get('url') for a in arts[:6]])
