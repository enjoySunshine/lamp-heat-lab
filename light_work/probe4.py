#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-lamp truncated (edge-renormalized) gaussian KDE variants."""
import math

lamps = [(2.0, 2.0, 3.0), (6.0, 3.0, 1.0), (4.0, 6.0, 2.0)]
P = 1.1459
TA, TB = 0.2208, 1.2516
SQ2 = math.sqrt(2.0)

def erf(x):
    return math.erf(x)

def g(x, y, lx, ly, h):
    return math.exp(-((x - lx) ** 2 + (y - ly) ** 2) / (2 * h * h))

# 2D truncated mass of one lamp's gaussian over the table
def mass2d(lx, ly, h):
    fx = 0.5 * (erf((8 - lx) / (SQ2 * h)) + erf(lx / (SQ2 * h)))
    fy = 0.5 * (erf((8 - ly) / (SQ2 * h)) + erf(ly / (SQ2 * h)))
    return fx * fy

# 1D mass along one axis
def mass1d(c, h):
    return 0.5 * (erf((8 - c) / (SQ2 * h)) + erf(c / (SQ2 * h)))

def field_2dtrunc(x, y, h, renorm=True):
    s = 0.0
    for lx, ly, w in lamps:
        k = g(x, y, lx, ly, h) / (2 * math.pi * h * h)
        if renorm:
            k /= mass2d(lx, ly, h)
        s += w * k
    return s

def field_1dtrunc(x, y, h, renorm=True):
    s = 0.0
    c = 1.0 / (SQ2 * h * math.sqrt(math.pi))  # 1D gaussian normalization 1/(sqrt(2pi)h)
    for lx, ly, w in lamps:
        kx = c * math.exp(-(x - lx) ** 2 / (2 * h * h))
        ky = c * math.exp(-(y - ly) ** 2 / (2 * h * h))
        if renorm:
            kx /= mass1d(lx, h)
            ky /= mass1d(ly, h)
        s += w * kx * ky
    return s

def cont_argmax(f, h):
    best = (-1e18, 0, 0)
    N = 400
    for i in range(N + 1):
        x = 8.0 * i / N
        for j in range(N + 1):
            y = 8.0 * j / N
            v = f(x, y, h)
            if v > best[0]:
                best = (v, x, y)
    v, x, y = best
    step = 8.0 / N
    for _ in range(60):
        moved = False
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                nx, ny = x + dx, y + dy
                if 0 <= nx <= 8 and 0 <= ny <= 8:
                    nv = f(nx, ny, h)
                    if nv > v:
                        v, x, y, moved = nv, nx, ny, True
        step *= 0.5
        if not moved and step < 1e-11:
            break
    return v, x, y

for name, f in [("2D trunc renorm", field_2dtrunc),
                ("1D prod trunc renorm", field_1dtrunc),
                ("2D trunc no-renorm(absorb)", lambda x, y, h: field_2dtrunc(x, y, h, False)),
                ("1D prod no-renorm", lambda x, y, h: field_1dtrunc(x, y, h, False))]:
    print(f"== {name} ==")
    for h in (0.5, 0.75, 0.9135, 1.0, 1.25, 1.5):
        v, x, y = cont_argmax(f, h)
        fp = f(P, P, h)
        print(f"  h={h:6.4f} argmax=({x:.4f},{y:.4f}) val={v:.5f} | f(p)={fp:.5f}")
    print()

# per-lamp truncation masses at h=1 for insight
print("per-lamp 2D truncated masses at h=1:")
for lx, ly, w in lamps:
    print(f"  lamp({lx},{ly}) w={w} mass2d={mass2d(lx,ly,1.0):.5f} mass1d_x={mass1d(lx,1.0):.5f} mass1d_y={mass1d(ly,1.0):.5f}")
