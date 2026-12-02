#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scan bandwidths, grid conventions; locate where target values occur."""
import math

lamps = [(2.0, 2.0, 3.0), (6.0, 3.0, 1.0), (4.0, 6.0, 2.0)]
P = 1.1459
TA, TB = 0.2208, 1.2516
INV2PI = 1.0 / (2 * math.pi)

def raw(x, y, h):
    s = 0.0
    for lx, ly, w in lamps:
        d2 = (x - lx) ** 2 + (y - ly) ** 2
        s += w * math.exp(-d2 / (2 * h * h))
    return s

def kde(x, y, h):
    return INV2PI / (h * h) * raw(x, y, h)

# ---- 1. diagonal argmax for many bandwidths (continuous, no boundary) ----
print("== diagonal argmax of 3-lamp gaussian vs bandwidth ==")
for h in (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0):
    best = (-1, None)
    N = 800
    for i in range(N + 1):
        t = 8.0 * i / N
        v = raw(t, t, h)
        if v > best[0]:
            best = (v, t)
    print(f"h={h:4.2f} raw argmax t={best[1]:.4f} val={best[0]:.5f} | kde(p)={kde(P,P,h):.5f} raw(p)={raw(P,P,h):.5f}")

# ---- 2. bandwidth that reproduces each target value AT point p ----
print()
print("== solve h from value at p ==")
def bisect(f, target):
    lo, hi = 0.2, 6.0
    flo, fhi = f(lo) - target, f(hi) - target
    for _ in range(200):
        mid = (lo + hi) / 2
        fm = f(mid) - target
        if abs(fm) < 1e-12:
            return mid
        if (flo <= 0 <= fm) or (fm <= 0 <= flo):
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return (lo + hi) / 2

h_before = bisect(lambda h: raw(P, P, h), TB)
h_after = bisect(lambda h: kde(P, P, h), TA)
print(f"raw(p,h)=1.2516 -> h={h_before:.5f}")
print(f"kde(p,h)=0.2208 -> h={h_after:.5f}")
print(f"check raw(p,{h_before:.4f})={raw(P,P,h_before):.5f}")
print(f"check kde(p,{h_after:.4f})={kde(P,P,h_after):.5f}")
# single lamp A only raw
def rawA(x, y, h):
    d2 = (x - 2) ** 2 + (y - 2) ** 2
    return 3 * math.exp(-d2 / (2 * h * h))
h_A = bisect(lambda h: rawA(P, P, h), TB)
print(f"lampA-only raw(p,h)=1.2516 -> h={h_A:.5f} check={rawA(P,P,h_A):.5f}")

# ---- 3. full 8x8 cell matrices under common conventions ----
print()
def grid_values(centers, h, mode):
    vals = []
    for x in centers:
        row = []
        for y in centers:
            row.append(kde(x, y, h) if mode == 'kde' else raw(x, y, h))
        vals.append(row)
    return vals

for label, centers in [("nodes 0..7", list(range(8))),
                       ("half-centers .5..7.5", [i + 0.5 for i in range(8)])]:
    for mode in ('raw', 'kde'):
        vals = grid_values(centers, 1.0, mode)
        flat = [(vals[i][j], centers[i], centers[j]) for i in range(8) for j in range(8)]
        flat.sort(reverse=True)
        print(f"{label:18s} {mode:3s} brightest 3: " +
              ", ".join(f"({v:.4f}@{x},{y})" for v, x, y in flat[:3]))
        # does 1.2516 or 0.2208 appear?
        for tgt in (TB, TA):
            close = min(flat, key=lambda r: abs(r[0] - tgt))
            print(f"    nearest to {tgt}: {close[0]:.4f} at ({close[1]},{close[2]}) d={abs(close[0]-tgt):.5f}")
    print()

# ---- 4. search whole continuous plane for where raw ~ 1.2516 and kde ~ 0.2208 ----
print("== global min-distance locations to target values ==")
N = 500
best_raw = (9e9, None); best_kde = (9e9, None)
for i in range(N + 1):
    x = 8.0 * i / N
    for j in range(N + 1):
        y = 8.0 * j / N
        r = raw(x, y, 1.0); k = kde(x, y, 1.0)
        if abs(r - TB) < best_raw[0]:
            best_raw = (abs(r - TB), (x, y, r))
        if abs(k - TA) < best_kde[0]:
            best_kde = (abs(k - TA), (x, y, k))
print("nearest raw to 1.2516:", best_raw)
print("nearest kde to 0.2208:", best_kde)

# ---- 5. is 1.1459 perhaps a grid node for spacing s with integer k: 1.1459=k*s, table 8 ----
print()
print("== rational decompositions of 1.1459 ==")
for k in range(1, 20):
    s = P / k
    # how many cells of that size fit across 8
    n = 8 / s
    print(f"k={k:2d} spacing s={s:.5f}  cells across 8 = {n:.4f}")
