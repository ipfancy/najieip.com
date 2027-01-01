import os
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
for f in ("dump-0102.py", "dump2-0102.py", "dump3-0102.py", "probe-0102.py"):
    p = os.path.join(SI, f)
    if os.path.exists(p):
        os.remove(p)
        print("removed", f)
