#!/usr/bin/env python3
import os, re, difflib
REPO='/Users/ziganghe/wiki/najieip-verify'
PUB='/Users/ziganghe/wiki/digital-employees/articles/published'
slug='20261217-mili-fake-invoice-ten-thousand'
t=open(os.path.join(REPO,'mili/blog',slug+'.html'),encoding='utf-8').read()
md=open(os.path.join(PUB,slug+'.md'),encoding='utf-8').read().split('\n---',1)[1]
md=re.sub(r'^\n+','',md)
def textify(h):
    h=re.sub(r'<script.*?</script>',' ',h,flags=re.S)
    h=re.sub(r'<style.*?</style>',' ',h,flags=re.S)
    h=re.sub(r'<[^>]+>',' ',h)
    h=h.replace('&nbsp;',' ').replace('&amp;','&').replace('&gt;','>').replace('&lt;','<').replace('&quot;','"').replace('&#x27;',"'")
    h=re.sub(r'[“”"「」『』【】]','',h)
    h=re.sub(r'[*]','',h)
    h=re.sub(r'-{3,}','',h)
    h=re.sub(r'[：:]','',h)
    return re.sub(r'\s+','',h)
mlines=[]
for line in md.split('\n'):
    s=line.strip()
    if not s: continue
    if s.startswith('<!--'): continue
    if re.match(r'^#{1,6}\s+',s): continue
    if re.match(r'^\*\*([^*\n]{1,40})\*\*$',s) and len(s)<=40 and not s.endswith(('。','！','？')): continue
    mlines.append(re.sub(r'^\d+\.\s+','',s))
mdn=textify(' '.join(mlines))
art=re.search(r'<article.*?</article>',t,re.S).group(0)
pg=re.sub(r'<h[1-6].*?</h[1-6]>',' ',art,flags=re.S)
pgn=textify(pg)
for BY in ['何自刚|知识产权律师|爱普纳杰·觅理·纳杰']:
    mdn=mdn.replace(BY,''); pgn=pgn.replace(BY,'')
print(len(mdn),len(pgn),mdn in pgn)
sm=difflib.SequenceMatcher(None,mdn,pgn)
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag!='equal':
        print(tag, repr(mdn[i1:i2])[:300], '||', repr(pgn[j1:j2])[:300])
