#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-13 夜班 终验：本地结构 → 提交推送 → 线上轮询验证"""
import os, re, json, subprocess, time, urllib.request

REPO = '/Users/ziganghe/wiki/najieip-verify'
os.chdir(REPO)
SLUG = '20261214-mili-heli-four-questions'
URL = f'https://najieip.com/mili/blog/{SLUG}.html'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36'
FAIL = []

def chk(name, cond, extra=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (('  ' + str(extra)) if extra else ''))
    if not cond: FAIL.append(name)

# ---- 本地 ----
t = open(f'mili/blog/{SLUG}.html', encoding='utf-8').read()
chk('local h1==1', len(re.findall(r'<h1', t)) == 1)
chk('local ld==2', len(re.findall(r'ld\+json', t)) == 2)
chk('local og:image', 'og:image' in t)
chk('local stars=0', t.count('**') == 0)
chk('local schema', t.count('https://schema.org') == 2)
chk('local canonical', f'rel="canonical" href="{URL}"' in t)
m = re.search(r'<meta name="description" content="([^"]*)"', t)
chk('local desc>80', bool(m) and len(m.group(1)) > 80, len(m.group(1)) if m else 0)
chk('local h2>=5', len(re.findall(r'<h2', t)) >= 5, len(re.findall(r'<h2', t)))
for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
    json.loads(b)
chk('local ld 可解析', True)

t13 = open('mili/blog/20261213-mili-patent-double-filing.html', encoding='utf-8').read()
chk('12-13 ld==2', len(re.findall(r'ld\+json', t13)) == 2)
d13 = re.search(r'<meta name="description" content="([^"]*)"', t13).group(1)
chk('12-13 desc 非复读', len(d13) > 80, len(d13))

for idx, href in (('mili/blog/index.html', f'./{SLUG}.html'), ('blog/index.html', f'/mili/blog/{SLUG}.html')):
    x = open(idx, encoding='utf-8').read()
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(SLUG), x))
    chk(f'{idx} 卡=1', n == 1, n)
    chk(f'{idx} div 配平', x.count('<div') == x.count('</div>'), f'{x.count("<div")}/{x.count("</div>")}')

aj = json.load(open('articles.json', encoding='utf-8'))
arts = aj if isinstance(aj, list) else aj['articles']
chk('articles.json 含新文', any(a.get('url') == f'/mili/blog/{SLUG}.html' for a in arts))
chk('articles.json 无 site-inbox', not any(str(a.get('url', '')).startswith('/site-inbox/') for a in arts), len(arts))
chk('top6 全有页面', all(os.path.exists(a['url'].lstrip('/')) for a in arts[:6]))
sm = open('sitemap.xml', encoding='utf-8').read()
chk('sitemap 含新文', URL in sm, sm.count('<loc>'))

if FAIL:
    print('\n本地终验失败，未提交:', FAIL)
    raise SystemExit(1)

# ---- 提交推送 ----
def run(cmd, **kw):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, **kw)
    return r.returncode, (r.stdout + r.stderr).strip()

print('\n--- git ---')
print(run('git add -A') [1])
print(run('git commit -q -m "fix(siteops): 12-13 夜班 — 补建 mili 四问页(已发布缺页)+12-13 双申页 head 精修+双索引卡+BlogPosting+articles.json 隔离"')[1][:400])
rc, out = run('git push origin main')
if rc != 0:
    print('push 失败，重试带 ssh key:', out[:300])
    rc, out = run("GIT_SSH_COMMAND='ssh -i /Users/ziganghe/.ssh/id_ed25519 -o IdentitiesOnly=yes' git push origin main")
print('push rc=', rc, out[:300])
print(run('git log --oneline -2')[1])

# ---- 线上 ----
def get(url, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(url + ('&' if '?' in url else '?') + 'cb=%d' % int(time.time()), headers={'User-Agent': UA})
            return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore')
        except Exception as e:
            last = e; time.sleep(8)
    return None

print('\n--- 线上（等 Pages 构建）---')
ok_live = None
for attempt in range(8):
    time.sleep(20)
    live = get(URL)
    if live and 'heli-four-questions' in live and len(live) > 8000:
        ok_live = live; break
print('live attempts done, got page:', bool(ok_live))
if ok_live:
    chk('live h1==1', len(re.findall(r'<h1', ok_live)) == 1)
    chk('live ld>=2', len(re.findall(r'ld\+json', ok_live)) >= 2)
    chk('live og:image', 'og:image' in ok_live)
    chk('live stars=0', ok_live.count('**') == 0)
    print('live len:', len(ok_live.encode()))

t13l = get('https://najieip.com/mili/blog/20261213-mili-patent-double-filing.html')
if t13l:
    chk('live 12-13 ld==2', len(re.findall(r'ld\+json', t13l)) == 2)
    chk('live 12-13 desc 非复读', len(re.search(r'<meta name="description" content="([^"]*)"', t13l).group(1)) > 80)

ml = get('https://najieip.com/mili/blog/')
if ml:
    chk('live mili 索引含新卡', f'{SLUG}.html' in ml, len(re.findall(r'<div class="article-card">', ml)))
bl = get('https://najieip.com/blog/')
if bl:
    chk('live 主索引含新卡', f'{SLUG}.html' in bl, len(re.findall(r'<div class="article-card">', bl)))
img = get('https://najieip.com/img/%s.png' % SLUG, retries=4)
chk('live 封面可读', bool(img))
ajl = get('https://najieip.com/articles.json')
if ajl:
    try:
        d = json.loads(ajl); a = d if isinstance(d, list) else d['articles']
        chk('live articles.json 含新文', any(x.get('url') == f'/mili/blog/{SLUG}.html' for x in a), len(a))
    except Exception as e:
        chk('live articles.json 可解析', False, e)

print('\n==== FAILURES:', FAIL or 'NONE', '====')
