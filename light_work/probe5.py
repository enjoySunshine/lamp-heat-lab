#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cell-integrated (area-averaged) gaussian and drift/anisotropic kernels."""
import math

lamps = [(2.0, 2.0, 3.0), (6.0, 3.0, 1.0), (4.0, 6.0, 2.0)]
P, TA, TB = 1.1459, 0.2208, 1.2516
SQ2 = math.sqrt(2.0)

def erf(x): return math.erf(x)

# 1D gaussian mass in interval [a,b] for unit-variance factor, mean c, bandwidth h
def m1(a, b, c, h):
    return 0.5 * (erf((b - c) / (SQ2 * h)) - erf((a - c) / (SQ2 * h)))

def cell_integrated(cx0, cy0, cell, h, renorm=False):
    """average density over cell [cx0,cx0+cell] x [cy0,cy0+cell]."""
    x0, x1, y0, y1 = cx0, cx0 + cell, cy0, cy0 + cell
    s = 0.0
    for lx, ly, w in lamps:
        mx = m1(x0, x1, lx, h)
        my = m1(y0, y1, ly, h)
        # raw cell mass: integral of exp(-..)/(2pi h^2) = mx*my
        k = w * mx * my
        if renorm:
            Mx = m1(0, 8, lx, h); My = m1(0, 8, ly, h)
            k /= (Mx * My)
        s += k / (cell * cell)   # area average (density)
    return s

print("== 8x8 cell-integrated gaussian density, brightest cells ==")
for h in (0.5, 0.75, 1.0, 1.25, 1.5):
    for renorm in (False, True):
        best = (-1, None)
        for i in range(8):
            for j in range(8):
                v = cell_integrated(float(i), float(j), 1.0, h, renorm)
                if v > best[0]:
                    best = (v, (i + 0.5, j + 0.5, i, j))
        print(f"h={h:4.2f} renorm={int(renorm)} brightest center=({best[1][0]},{best[1][1]}) cell[{best[1][2]},{best[1][3]}] val={best[0]:.5f}")
    print()

# finer cell grids (n x n), cell size 8/n
print("== cell-integrated, finer grids (h=1, no renorm), brightest cell center ==")
for n in (8, 16, 32, 64, 128):
    cell = 8.0 / n
    best = (-1, None)
    for i in range(n):
        for j in range(n):
            v = cell_integrated(i * cell, j * cell, cell, 1.0)
            if v > best[0]:
                best = (v, ((i + 0.5) * cell, (j + 0.5) * cell))
    print(f"n={n:4d} center=({best[1][0]:.4f},{best[1][1]:.4f}) val={best[0]:.5f}")
print()

# anisotropic / drift kernel: gaussian whose center is pulled toward origin by drift d per lamp
def drift_field(x, y, h, d, norm=True):
    s = 0.0
    for lx, ly, w in lamps:
        # effective mean shifted toward origin: (1-d)*lamp
        ex, ey = lx * (1 - d), ly * (1 - d)
        k = math.exp(-((x - ex) ** 2 + (y - ey) ** 2) / (2 * h * h))
        if norm:
            k /= (2 * math.pi * h * h)
        s += w * k
    return s

def diag_argmax(f, h, d):
    best = (-1, None)
    N = 1600
    for i in range(N + 1):
        t = 8.0 * i / N
        v = f(t, t, h, d)
        if v > best[0]:
            best = (v, t)
    return best

print("== drift-kernel diagonal argmax (h=1): find d giving t≈1.1459 ==")
for d in (0.0, 0.1, 0.2, 0.3, 0.4, 0.427, 0.45, 0.5):
    v, t = diag_argmax(drift_field, 1.0, d)
    fp = drift_field(P, P, 1.0, d)
    print(f"d={d:5.3f} argmax t={t:.4f} val={v:.5f} f(p)={fp:.5f}")
print()

# anisotropic scaling: kernel exp(-(a dx^2 + a dy^2)/2) with origin-centered? Try position-dependent
# Also: gaussian evaluated with distance measured from origin-scaled lamp (radial multiplicative pull)
def pull_field(x, y, h, q, norm=True):
    s = 0.0
    for lx, ly, w in lamps:
        # shift lamp toward origin by fraction q of its coordinate
        ex, ey = lx - q * lx, ly - q * ly
        k = math.exp(-((x - ex) ** 2 + (y - ey) ** 2) / (2 * h * h))
        if norm:
            k /= (2 * math.pi * h * h)
        s += w * k
    return s

# value-ratio check: is TA/TB explained by 1/(2pi) under h≈0.992 already seen.
# Test whether a SINGLE h reproduces BOTH with raw and kde if peak at p.
print("== summary at p for reference ==")
h = 1.0
raw = sum(w * math.exp(-((P-lx)**2+(P-ly)**2)/2) for lx,ly,w in lamps)
print(f"raw(p,h=1)={raw:.5f}  kde(p,h=1)={raw/(2*math.pi):.5f}  targets: before={TB} after={TA}")
print(f"ratio TA/TB={TA/TB:.6f}  1/(2pi)={1/(2*math.pi):.6f}")
print(f"raw-to-target-before scale {TB/raw:.6f}, kde-to-target-after scale {TA/(raw/(2*math.pi)):.6f}")
