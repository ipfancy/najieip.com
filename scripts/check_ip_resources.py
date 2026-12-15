#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全球知识产权官方资源链接健康校验

读取 data/ip_resources.json -> 并发 HEAD/GET 探测 -> 写 data/ip_resources_status.json
状态: ok(200-399) / blocked(403,429,999) / bad(其它或超时)

用法: python3 scripts/check_ip_resources.py [--quiet]
"""
import json
import sys
import concurrent.futures as cf
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse

import requests
import urllib3
urllib3.disable_warnings()

ROOT = __file__.rsplit("/scripts/", 1)[0]
SRC = ROOT + "/data/ip_resources.json"
DST = ROOT + "/data/ip_resources_status.json"
CST = timezone(timedelta(hours=8))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
OK = set(range(200, 400))
BLOCK = {403, 412, 429, 999, 401, 406}
# 本机网络不可达（非链接问题）：不判坏，记 unverified
SKIP = {"patents.google.com"}


def probe(item):
    url = item["url"]
    out = {"url": url, "name": item["name"]}
    if urlparse(url).hostname in SKIP:
        out["code"] = None
        out["status"] = "unverified"
        return out
    try:
        r = requests.get(url, headers={"User-Agent": UA, "Accept": "*/*"},
                         timeout=20, allow_redirects=True, verify=False)
        code = r.status_code
        out["code"] = code
        out["status"] = "ok" if code in OK else ("blocked" if code in BLOCK else "bad")
    except requests.exceptions.SSLError:
        out["code"] = None
        out["status"] = "blocked"
        out["err"] = "SSLError"
    except Exception as e:
        out["code"] = None
        out["status"] = "bad"
        out["err"] = type(e).__name__
    return out


def main():
    items = json.load(open(SRC, encoding="utf-8"))
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        res = list(ex.map(probe, items))
    bad = [x for x in res if x["status"] == "bad"]
    doc = {
        "checked_at": datetime.now(CST).strftime("%Y-%m-%d %H:%M CST"),
        "total": len(res),
        "ok": sum(1 for x in res if x["status"] == "ok"),
        "blocked": sum(1 for x in res if x["status"] == "blocked"),
        "unverified": sum(1 for x in res if x["status"] == "unverified"),
        "bad": len(bad),
        "items": res,
    }
    json.dump(doc, open(DST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if "--quiet" not in sys.argv:
        print(f"checked {doc['total']} at {doc['checked_at']}: ok={doc['ok']} blocked={doc['blocked']} unverified={doc['unverified']} bad={doc['bad']}")
        for x in bad:
            print("  BAD", x.get("code"), x["name"], x["url"], x.get("err", ""))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
