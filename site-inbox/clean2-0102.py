import os
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
for f in ("probe-log-0102.py", "probe-log2-0102.py", "probe-log3-0102.py", "clean-0102.py"):
    p = os.path.join(SI, f)
    if os.path.exists(p):
        os.remove(p)
        print("removed", f)
