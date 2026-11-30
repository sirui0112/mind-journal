#!/usr/bin/env python3
"""生成 PWA 图标，不依赖第三方库：靛紫底上一个白色对话气泡，右上角一颗琥珀色小圆点（心情）。

    python3 tools/make-icons.py
"""
import math, os, struct, zlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BG     = (0x4B, 0x3F, 0x9E)   # --accent 靛紫
BUBBLE = (0xF7, 0xF6, 0xF3)   # --ground 近白
DOT    = (0xF0, 0xB4, 0x3C)   # --m5 琥珀
LINE   = (0xC9, 0xC2, 0xE8)   # 气泡里的两行字


def rrect(px, py, cx, cy, hw, hh, r):
    """圆角矩形覆盖率 0..1，边缘一个像素内线性过渡。"""
    dx = abs(px - cx) - (hw - r)
    dy = abs(py - cy) - (hh - r)
    d = math.hypot(max(dx, 0.0), max(dy, 0.0)) - r + min(max(dx, dy), 0.0)
    return min(max(0.5 - d, 0.0), 1.0)


def circle(px, py, cx, cy, r):
    return min(max(0.5 - (math.hypot(px - cx, py - cy) - r), 0.0), 1.0)


def tail(px, py, s):
    """气泡左下角的小尾巴：一个三角形，用半平面近似。"""
    ax, ay = 0.30 * s, 0.62 * s
    bx, by = 0.46 * s, 0.62 * s
    cx, cy = 0.26 * s, 0.78 * s
    def side(x1, y1, x2, y2):
        return (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
    d1, d2, d3 = side(ax, ay, bx, by), side(bx, by, cx, cy), side(cx, cy, ax, ay)
    inside = (d1 >= 0 and d2 >= 0 and d3 >= 0) or (d1 <= 0 and d2 <= 0 and d3 <= 0)
    return 1.0 if inside else 0.0


def mix(c, col, a):
    return tuple(int(c[i] + (col[i] - c[i]) * a) for i in range(3))


def render(s):
    rows = []
    for y in range(s):
        py = y + 0.5
        row = bytearray()
        for x in range(s):
            px = x + 0.5
            c = BG
            a = max(rrect(px, py, 0.48 * s, 0.45 * s, 0.27 * s, 0.19 * s, 0.09 * s), tail(px, py, s))
            if a: c = mix(c, BUBBLE, a)
            for ly, lw in ((0.40, 0.17), (0.50, 0.11)):
                a = rrect(px, py, 0.36 * s + lw * s, ly * s, lw * s, 0.022 * s, 0.022 * s)
                if a: c = mix(c, LINE, a)
            a = circle(px, py, 0.72 * s, 0.30 * s, 0.075 * s)
            if a: c = mix(c, DOT, a)
            row += bytes(c)
        rows.append(row)
    return rows


def write_png(path, s, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", s, s, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


for s in (180, 192, 512):
    write_png(os.path.join(HERE, "icon-%d.png" % s), s, render(s))
    print("icon-%d.png" % s)
