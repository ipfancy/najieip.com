#!/usr/bin/env python3
import os, re, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
DATE = "2026-12-12"
TAG = "纳杰"
ORG = "北京纳杰知识产权代理有限公司"

ITEMS = [  # newest first
    ("najie/blog/20261212-najie-priority-claim-by-claim.html", "20261212-najie-priority-claim-by-claim"),
    ("najie/blog/20261212-najie-pre-review-vs-priority-review.html", "20261212-najie-pre-review-vs-priority-review"),
]


def cards(t):
    out = []
    for m in re.finditer(r'<div class="article-card">', t):
        i = m.start(); depth = 0; j = i
        while j < len(t):
            no = t.find("<div", j + 1); nc = t.find("</div>", j + 1)
            if nc == -1: break
            if no != -1 and no < nc:
                depth += 1; j = no
            else:
                if depth == 0:
                    j = nc + 6; break
                depth -= 1; j = nc
        blk = t[i:j]
        dt = re.search(r"(\d{4}-\d{2}-\d{2})", blk)
        out.append((i, j, dt.group(1) if dt else None))
    return out


def meta(rel):
    p = os.path.join(REPO, rel)
    t = open(p, encoding="utf-8").read()
    title = re.search(r"<title>(.*?)</title>", t, re.S).group(1).replace(" — 纳杰觅理", "").strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', t).group(1).strip()
    return title, desc


def build(slug, href, title, desc):
    return (f'<div class="article-card">\n'
            f'      <h2><a href="{href}">{title}</a></h2>\n'
            f'      <div class="meta"><span class="tag">{TAG}</span> {DATE} · {ORG}</div>\n'
            f'      <p>{desc}</p>\n'
            f'    </div>')


apply = "--apply" in sys.argv
for path in ("najie/blog/index.html", "blog/index.html"):
    fp = os.path.join(REPO, path)
    t = open(fp, encoding="utf-8").read()
    is_main = os.path.dirname(os.path.abspath(fp)) == os.path.join(REPO, "blog")
    print(f"=== {path} main={is_main} cards0={len(cards(t))}")
    for rel, slug in ITEMS:
        if re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t):
            print("  skip exists", slug); continue
        title, desc = meta(rel)
        href = f"/najie/blog/{slug}.html" if is_main else f"./{slug}.html"
        card = build(slug, href, title, desc)
        cs = cards(t)
        target = next((c for c in cs if c[2] and c[2] < DATE), None)
        if target is None:
            print("  no anchor, append at end"); pos = None
        else:
            pos = target[0]
        t2 = t[:pos] + card + "\n  " + t[pos:] if pos is not None else t
        assert t2.replace(card + "\n  ", "", 1) == t, "block-outside change!"
        # structural checks
        op = t2.count("<div"); cl = t2.count("</div>")
        o0 = t.count("<div"); c0 = t.count("</div>")
        assert (op - o0) == (cl - c0) == 2, f"div delta {op-o0}/{cl-c0}"
        assert len(cards(t2)) == len(cs) + 1
        t = t2
        print("  +card", slug, "at", pos if pos is not None else "END")
    if apply:
        open(fp, "w", encoding="utf-8").write(t)
        print("  WROTE", len(t.encode()), "bytes")
    else:
        print("  (dry-run)")
