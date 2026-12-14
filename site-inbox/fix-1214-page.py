#!/usr/bin/env python3
# SiteOps 2026-12-14 夜班：精修 mili「展会新颖性」部分裸发布页
import re, os, json, shutil, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261214-mili-exhibition-novelty"
TARGET = f"{REPO}/mili/blog/{SLUG}.html"
HOUSE = f"{REPO}/mili/blog/20261214-mili-heli-four-questions.html"
URL = f"https://najieip.com/mili/blog/{SLUG}.html"
TITLE = "展会摆了三天，这件专利的新颖性没了"
DESC = ("《专利法》第二十四条的六个月宽限期只认四种情形，展会只占一种，且必须是国际展览局注册或认可的国际展览会；"
        "还要在申请时声明、自申请日起两个月内提交展出证明。展会先公开、申请日后递，审查员引的对比文件往往就是那本会刊。"
        "本文把这条通道的门槛、时间起算点与倒序不能倒的道理讲清。")
KEYWORDS = "专利新颖性,宽限期,展会公开,专利法第二十四条,专利法实施细则第三十三条,展出证明"
DATE = "2026-12-14"
APPLY = "--apply" in sys.argv

t = open(TARGET, encoding="utf-8").read()
h = open(HOUSE, encoding="utf-8").read()

head_end = t.find("</head>") + 7
old_head, body = t[:head_end], t[head_end:]

hhead = h[:h.find("</head>") + 7]
new_head = hhead
# title / og:title / twitter:title
new_head = new_head.replace("问了 AI 三个商标问题，全问错了 — 纳杰觅理", TITLE + " — 纳杰觅理")
new_head = new_head.replace("问了 AI 三个商标问题，全问错了", TITLE)
# description (meta/og/twitter + JSON-LD 里同句)
house_desc = "把问题丢给 AI，它答得头头是道——但真正贵的不是答错，是问错。本文把人和 AI 之间的四种信息状态拆成「何律四问」：这事的前提成立吗、我的判断标准是什么、事实我交干净了吗、我让它反问我了吗，并附发问前九条自检清单。"
new_head = new_head.replace(house_desc, DESC)
# keywords
new_head = new_head.replace("AI提问,何律四问,商标注册,问题前提,AI使用流程,商标类别", KEYWORDS)
# slug + dates
new_head = new_head.replace("20261214-mili-heli-four-questions", SLUG)
new_head = new_head.replace("2026-12-13", DATE)

# --- 校验 head ---
lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', new_head, re.S)
assert len(lds) == 2, f"ld blocks {len(lds)}"
objs = [json.loads(x) for x in lds]
types = [o.get("@type") for o in objs]
assert types == ["Article", "BreadcrumbList"], types
assert all(o.get("@context") == "https://schema.org" for o in objs)
assert new_head.count("https://***") == 0
for k in ["og:image", "og:site_name", "og:locale", "twitter:title", "twitter:description", "twitter:image", "keywords"]:
    assert k in new_head, k
assert f'content="{DESC}"' in new_head
assert "summary_large_image" in new_head
# 原页 title / h1 一致性
assert TITLE in new_head

# --- body：补 h1 + 引号归一 + 去裸 blockquote 前缀 ---
def zh_quotes(s):
    # 只在文本节点上做引号转换（先按标签切分）
    parts = re.split(r'(<[^>]+>)', s)
    out = []
    for p in parts:
        if p.startswith('<'):
            out.append(p)
        else:
            # 成对 ASCII 双引号 → 中文双引号
            def rep(m):
                return "“" + m.group(1) + "”"
            p2 = re.sub(r'"([^"\n]{1,80})"', rep, p)
            out.append(p2)
    return "".join(out)

def textify(s):
    s = re.sub(r'<h1>.*?</h1>', ' ', s, flags=re.S)
    s = re.sub(r'<script.*?</script>', ' ', s, flags=re.S)
    s = re.sub(r'<style.*?</style>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('&gt;', '>').replace('&amp;', '&').replace('&quot;', '"').replace('&#x27;', "'")
    s = re.sub(r'["“”\'’「」『』()（）·、，。：；！？—…\-\s|*>]', '', s)
    return s

before_txt = textify(body)

body2 = body
body2 = body2.replace("<article>\n", f"<article>\n  <h1>{TITLE}</h1>\n", 1)
body2 = zh_quotes(body2)
# 裸 blockquote 前缀（&gt; 开头段落）去标记，不动文字
body2 = body2.replace("<p>&gt; ", "<p>")

after_txt = textify(body2)
assert before_txt == after_txt, f"body text changed: {len(before_txt)} vs {len(after_txt)}"
assert body2.count("<h1>") == 1, body2.count("<h1>")
assert body2.count("**") == 0

newpage = new_head + body2

# --- 检查 md 变体里全部段落是否都在页面里 ---
mdp = "/Users/ziganghe/wiki/digital-employees/articles/20261214-mili-exhibition-novelty_163.md"
missing = []
if os.path.exists(mdp):
    md = open(mdp, encoding="utf-8").read()
    lines = [l.strip() for l in md.split("\n")]
    page_flat = after_txt
    for l in lines:
        if not l or l.startswith("#") or l.startswith(">") or l.startswith("完整版"):
            continue
        norm = re.sub(r'["“”\'’「」『』()（）·、，。：；！？—…\-\s|*>]', '', l)
        if len(norm) >= 12 and norm not in page_flat:
            missing.append(l[:40])
print("md_missing:", len(missing), missing[:5])

if APPLY:
    open(TARGET, "w", encoding="utf-8").write(newpage)
    src = "/Users/ziganghe/wiki/digital-employees/articles/cover-20261214-mili-exhibition-novelty-wide.png"
    dst = f"{REPO}/img/{SLUG}.png"
    if os.path.exists(src):
        shutil.copyfile(src, dst)
        print("cover copied", os.path.getsize(dst))
    print("APPLIED", len(newpage), "chars", len(newpage.encode()), "bytes")
else:
    print("DRY-RUN new len", len(newpage.encode()), "bytes; old", len(t.encode()))
    print("old ld", t.count("application/ld+json"), "h1", t.count("<h1>"))
