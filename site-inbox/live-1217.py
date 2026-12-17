#!/usr/bin/env python3
import subprocess, time, re, json, sys
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
SLUG="20261217-mili-fake-invoice-ten-thousand"
def get(url, binary=False):
    for i in range(4):
        r=subprocess.run(["curl","-s","--max-time","45","-A",UA,f"{url}?cb={int(time.time())}"],capture_output=True)
        if binary:
            if r.returncode==0 and len(r.stdout)>1000: return r.stdout
        else:
            t=r.stdout.decode("utf-8","ignore")
            if len(t)>500: return t
        time.sleep(8)
    return None
fails=[]
def chk(cond,msg):
    print(("PASS " if cond else "FAIL ")+msg)
    if not cond: fails.append(msg)
# page
t=get(f"https://najieip.com/mili/blog/{SLUG}.html")
chk(t is not None,"live page fetched")
if t:
    print("  len chars",len(t))
    chk(len(re.findall(r"<h1",t))==1,"live h1==1")
    chk(len(re.findall(r"ld\+json",t))>=2,f"live ld={len(re.findall(r'ld.json',t))}")
    chk("og:image" in t,"live og:image")
    chk(t.count("**")==0,"live **==0")
    chk(SLUG in t and "纳杰觅理" in t,"live content ok")
# cover
for i in range(4):
    r=subprocess.run(["curl","-sI","-o","/dev/null","-w","%{http_code}","--max-time","30","-A",UA,f"https://najieip.com/img/{SLUG}.png?cb={int(time.time())}"],capture_output=True)
    code=r.stdout.decode().strip()
    if code=="200": break
    time.sleep(10)
chk(code=="200",f"live img {code}")
# indices
for name,url in [("mili","https://najieip.com/mili/blog/"),("main","https://najieip.com/blog/")]:
    h=get(url)
    ok = h is not None and SLUG in h
    chk(ok,f"{name} index has card (len {len(h) if h else 0})")
# articles.json
a=get("https://najieip.com/articles.json")
if a:
    try:
        d=json.loads(a); d=d if isinstance(d,list) else d["articles"]
        chk(len(d)>=323,f"live articles.json n={len(d)}")
        chk(d[0]["url"]==f"/mili/blog/{SLUG}.html","live articles.json top1 = today")
    except Exception as e:
        chk(False,"articles.json parse "+str(e))
else:
    chk(False,"articles.json fetch")
# sitemap
s=get("https://najieip.com/sitemap.xml")
chk(bool(s) and SLUG in s,"live sitemap has slug")
print("FAILURES:", fails or "NONE")
