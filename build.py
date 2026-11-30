#!/usr/bin/env python3
"""把 index.html 的内容哈希写进 sw.js 的缓存名。改完 index.html 后、提交前跑一次。

手工维护版本号迟早会忘，忘了的话 Service Worker 会让主屏应用一直停在旧版本。
"""
import hashlib, io, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
html = io.open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
digest = hashlib.sha256(html.encode("utf-8")).hexdigest()[:12]

sw_path = os.path.join(HERE, "sw.js")
sw = io.open(sw_path, encoding="utf-8").read()
sw2, n = re.subn(r'const BUILD = "[^"]*";', 'const BUILD = "%s";' % digest, sw, count=1)
assert n == 1, "sw.js 里没找到 BUILD 常量"
if sw2 != sw:
    io.open(sw_path, "w", encoding="utf-8").write(sw2)
    print("sw.js 缓存版本 -> %s" % digest)
else:
    print("sw.js 缓存版本未变（%s）" % digest)
