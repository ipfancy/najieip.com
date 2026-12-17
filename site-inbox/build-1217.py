#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-17 夜班：补建「已发布但站点无页」的 20261217-mili-fake-invoice-ten-thousand
房屋 = 12-16 mili 精修页；md 源 = articles/published/；封面 = published/cover-*.png
双索引补卡 + articles.json 补条目。用法：python3 site-inbox/build-1217.py [--apply]
"""
import os, re, sys, json, shutil

REPO = '/Users/ziganghe/wiki/najieip-verify'
PUB = '/Users/ziganghe/wiki/digital-employees/articles/published'
APPLY = '--apply' in sys.argv

SLUG = '20261217-mili-fake-invoice-ten-thousand'
PAGE = f'mili/blog/{SLUG}.html'
TITLE = '刑法第205条：有真实业务，票多开了，算不算虚开'
DESC = ('虚开增值税专用发票罪的头号误区，是以为「有真实业务就没事」。法释〔2024〕4号第十条第一款第（二）项写得清楚：'
        '有实际应抵扣业务、但开票超过对应税款的，照样是虚开。凉山木业案虚开320份判十年，内丘中药材案虚开10,267份反而只判二年；'
        '真正决定档位的是「提起公诉前无法追回的税款」——30万、300万两个数。附约谈当天的操作卡：合同、付款、货物三张纸对上。')
KEYWORDS = '虚开增值税专用发票,刑法第205条,有真实业务,法释2024,4号,立案标准,追回税款,三流一致'
DATE = '2026-12-17'

def zh_quotes(s):
    out, in_q = [], False
    for ch in s:
        if ch == '"':
            out.append('“' if not in_q else '”'); in_q = not in_q
        else:
            out.append(ch)
    return ''.join(out)

def inline(s):
    s = zh_quotes(s)
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    return s

def md_blocks(md):
    lines = md.split('\n')
    blocks, i = [], 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1; continue
        if ln.startswith('# '):
            i += 1; continue
        if ln.startswith('## '):
            blocks.append(('h2', ln[3:].strip())); i += 1; continue
        if ln.strip() == '---':
            i += 1; continue
        if ln.strip().startswith('何自刚 | '):
            i += 1; continue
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
        buf = [ln.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#{1,2} |\||\d+\.\s|---$)', lines[i].strip()):
            buf.append(lines[i].strip()); i += 1
        blocks.append(('p', ' '.join(buf)))
    return blocks

md = open(os.path.join(PUB, SLUG + '.md'), encoding='utf-8').read()
md = md.split('\n---', 1)[1]
md = re.sub(r'^\n+', '', md)
blocks = md_blocks(md)

body_parts = [f'\n<h1>{TITLE}</h1>', '<br>']
for kind, val in blocks:
    if kind == 'h2':
        body_parts += [f'<h2>{inline(val)}</h2>', '<br>']
    elif kind == 'p':
        v = val
        if v.startswith('*') and v.endswith('*') and not v.startswith('**'):
            v = v.strip('*')
        body_parts += [f'<p>{inline(v)}</p>', '<br>']
    elif kind == 'table':
        head = val[0]; rows = val[1:]
        th = ''.join(f'<th>{inline(c)}</th>' for c in head)
        tb = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows)
        body_parts += [f'<table class="data"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>', '<br>']

# ---------- 套房屋 ----------
tpl = open(os.path.join(REPO, 'mili/blog/20261216-mili-trade-secret-arbitration-evidence.html'), encoding='utf-8').read()
TPL_SLUG = '20261216-mili-trade-secret-arbitration-evidence'
TPL_TITLE = '商业秘密保护规定第15条：劳动仲裁里交公司文件，算不算泄密'
tpl_url = f'https://najieip.com/mili/blog/{TPL_SLUG}.html'
new_url = f'https://najieip.com/{PAGE}'
new_img = f'https://najieip.com/img/{SLUG}.png'

head = tpl[:tpl.find('</head>') + 7]
head = head.replace(TPL_TITLE, TITLE)
head = re.sub(r'(<meta name="description" content=")[^"]*(")',
              lambda m: m.group(1) + DESC + m.group(2), head, count=1)
head = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
              lambda m: m.group(1) + DESC + m.group(2), head)
head = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',
              lambda m: m.group(1) + DESC + m.group(2), head)
head = head.replace(tpl_url, new_url)
head = re.sub(r'(<meta name="keywords" content=")[^"]*(")',
              lambda m: m.group(1) + KEYWORDS + m.group(2), head)
head = head.replace(f'/img/{TPL_SLUG}.png', f'/img/{SLUG}.png')
if 'og:image' not in head:
    head = head.replace('</head>', f'<meta property="og:image" content="{new_img}">\n</head>')
if 'twitter:title' not in head:
    head = head.replace('</head>', f'<meta name="twitter:title" content="{TITLE} — 纳杰觅理">\n</head>')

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

nav = tpl[tpl.find('<nav'):tpl.find('</nav>') + 6]
tail = tpl[tpl.find('</article>'):]
new_page = head + '\n<body>\n' + nav + '\n<article>' + '\n'.join(body_parts) + '\n<br>\n' + tail

print('len', len(new_page.encode()), 'h1', len(re.findall(r'<h1', new_page)),
      'h2', len(re.findall(r'<h2', new_page)), 'table', len(re.findall(r'<table', new_page)),
      'ld', len(re.findall(r'ld\+json', new_page)), 'og:image', 'og:image' in new_page,
      'stars', new_page.count('**'), 'schema', new_page.count('https://schema.org'))
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', new_page, re.S):
    json.loads(blk)
print('ld json ok')

if not APPLY:
    print('[dry-run]'); sys.exit(0)

shutil.copy(os.path.join(PUB, f'cover-{SLUG}.png'), os.path.join(REPO, f'img/{SLUG}.png'))
open(os.path.join(REPO, PAGE), 'w', encoding='utf-8').write(new_page)
print('[write]', PAGE, os.path.getsize(os.path.join(REPO, PAGE)))

# ---------- 索引补卡 ----------
def find_card(text, slug):
    m = re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', text)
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
        print(f'[skip] {idx} has card'); continue
    rng = find_card(t, TPL_SLUG)
    assert rng, f'{idx} no tpl card'
    card = build_card(t[rng[0]:rng[1]], href, TITLE, EXC)
    occ = list(re.finditer(r'<div class="meta">[^<]*?(?:<span[^>]*>[^<]*</span>\s*)?(\d{4}-\d{2}-\d{2})', t))
    pos = None
    for mm in occ:
        if mm.group(1) < DATE:
            pos = t.rfind('<div class="article-card">', 0, mm.start()); break
    if pos is None:
        pos = t.find('<div class="article-card">')
    t2 = t[:pos] + card + '\n  ' + t[pos:]
    assert t2.replace(card + '\n  ', '', 1) == t
    open(fp, 'w', encoding='utf-8').write(t2)
    print(f'[card] {idx} cards={len(re.findall(r"<div class=\"article-card\">", t2))} divs {t.count("<div")}->{t2.count("<div")} / {t.count("</div>")}->{t2.count("</div>")}')

# ---------- articles.json ----------
ajp = os.path.join(REPO, 'articles.json')
aj = json.load(open(ajp, encoding='utf-8'))
arts = aj if isinstance(aj, list) else aj['articles']
if not any(a.get('url') == f'/mili/blog/{SLUG}.html' for a in arts):
    arts.insert(0, {'url': f'/mili/blog/{SLUG}.html', 'title': TITLE, 'date': DATE, 'site': 'mili'})
    json.dump(aj, open(ajp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('[articles.json] inserted, total', len(arts))
else:
    print('[articles.json] exists')
print('[top6]', [a.get('url') for a in arts[:6]])
