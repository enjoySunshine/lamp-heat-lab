#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final check: discrete-grid argmax candidates near 1.1459, and 7-grid."""
import math

lamps = [(2.0, 2.0, 3.0), (6.0, 3.0, 1.0), (4.0, 6.0, 2.0)]
P, TA, TB = 1.1459, 0.2208, 1.2516
INV2PI = 1.0 / (2 * math.pi)

def kde(x, y, h=1.0):
    s = 0.0
    for lx, ly, w in lamps:
        s += w * math.exp(-((x-lx)**2 + (y-ly)**2) / (2*h*h))
    return INV2PI * s

def raw(x, y, h=1.0):
    return sum(w * math.exp(-((x-lx)**2+(y-ly)**2)/(2*h*h)) for lx,ly,w in lamps)

# grid argmax for node grids spacing s = 8/k
print("== node-grid argmax (kde) near target ==")
for k in (7, 8, 25, 50, 100, 175, 185, 200, 250, 370, 377):
    s = 8.0 / k
    pts = [i * s for i in range(k + 1)]
    best = (-1, None)
    for x in pts:
        for y in pts:
            v = kde(x, y)
            if v > best[0]:
                best = (v, (x, y))
    # distance of best to target
    bx, by = best[1]
    print(f"k={k:4d} spacing={s:.5f} argmax=({bx:.4f},{by:.4f}) val={best[0]:.5f} dist-to-P={math.hypot(bx-P,by-P):.4f}")

print()
print("== 7-node (0..8 step 8/6) grid values ==")
pts7 = [8.0*i/6 for i in range(7)]
vals = sorted(((kde(x,y), x, y) for x in pts7 for y in pts7), reverse=True)
for v, x, y in vals[:4]:
    print(f"  kde=({v:.4f} @ {x:.4f},{y:.4f})")
valsr = sorted(((raw(x,y), x, y) for x in pts7 for y in pts7), reverse=True)
for v, x, y in valsr[:4]:
    print(f"  raw=({v:.4f} @ {x:.4f},{y:.4f})")

print()
print("== values exactly at target under both models ==")
print(f"kde(P,P)={kde(P,P):.6f} (target after 0.2208, rel diff {(kde(P,P)-TA)/TA:+.3%})")
print(f"raw(P,P)={raw(P,P):.6f} (target before 1.2516, rel diff {(raw(P,P)-TB)/TB:+.3%})")
print(f"raw/kde at P = {raw(P,P)/kde(P,P):.5f} (always 2pi since same h)")
print(f"target before/after = {TB/TA:.5f}")
