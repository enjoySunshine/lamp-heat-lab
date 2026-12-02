#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Broad search for the recipe that yields (1.1459,1.1459), 0.2208 and pre 1.2516."""
import math

lamps = [(2.0, 2.0, 3.0), (6.0, 3.0, 1.0), (4.0, 6.0, 2.0)]
P = 1.1459
TARGET_AFTER = 0.2208
TARGET_BEFORE = 1.2516
TOL = 5e-5

# ---------- part 1: which uniform grids contain a point at 1.1459? ----------
print("== uniform grids having a node/center within 5e-5 of 1.1459 ==")
hits = []
for n in range(2, 601):
    # node grid k * 8/(n-1)
    s = 8.0 / (n - 1)
    k = round(P / s)
    if 0 <= k < n and abs(k * s - P) < TOL:
        hits.append(("node", n, k * s))
    # center grid (i+0.5)*8/n
    s2 = 8.0 / n
    i = round(P / s2 - 0.5)
    if 0 <= i < n and abs((i + 0.5) * s2 - P) < TOL:
        hits.append(("center", n, (i + 0.5) * s2))
for h_ in hits[:40]:
    print(h_)
print("total hits:", len(hits))
print()

# ---------- part 2: kernel zoo ----------
def kernels(dx, dy, h):
    d2 = dx * dx + dy * dy
    d = math.sqrt(d2)
    out = {}
    out['gauss_half'] = math.exp(-d2 / (2 * h * h))                 # exp(-d^2/2)
    out['gauss_one'] = math.exp(-d2 / (h * h))                       # exp(-d^2)
    out['laplace_rad'] = math.exp(-d / h)                            # exp(-d)
    out['laplace_prod'] = math.exp(-(abs(dx) + abs(dy)) / h)         # product 1D laplace
    out['uniform_disc'] = 1.0 if d <= h else 0.0
    out['epan'] = max(0.0, 1.0 - (d / h) ** 2)
    out['biweight'] = max(0.0, 1.0 - (d / h) ** 2) ** 2
    out['tri'] = max(0.0, 1.0 - d / h)
    out['cos'] = (math.cos(math.pi * d / (2 * h)) + 1) / 2 if d <= h else 0.0
    return out

KERNELS = ['gauss_half', 'gauss_one', 'laplace_rad', 'laplace_prod',
           'uniform_disc', 'epan', 'biweight', 'tri', 'cos']
NORMS = {  # multipliers
    'none': 1.0,
    '1/2pi': 1.0 / (2 * math.pi),
}

def field(x, y, kname, norm, h, refl=False):
    pts = list(lamps)
    if refl:  # mirror images across x=0,8 and y=0,8 (one bounce each axis)
        extra = []
        for lx, ly, w in lamps:
            extra += [(-lx, ly, w), (16 - lx, ly, w),
                      (lx, -ly, w), (lx, 16 - ly, w),
                      (-lx, -ly, w), (16 - lx, 16 - ly, w),
                      (-lx, 16 - ly, w), (16 - lx, -ly, w)]
        pts = pts + extra
    s = 0.0
    for lx, ly, w in pts:
        s += w * kernels(x - lx, y - ly, h)[kname]
    return s * NORMS[norm]

def cont_argmax(kname, norm, h, refl=False):
    best = (-1e18, 0, 0)
    N = 320
    for i in range(N + 1):
        x = 8.0 * i / N
        for j in range(N + 1):
            y = 8.0 * j / N
            v = field(x, y, kname, norm, h, refl)
            if v > best[0]:
                best = (v, x, y)
    # hill climb
    v, x, y = best
    step = 8.0 / N
    for _ in range(50):
        moved = False
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                nx, ny = x + dx, y + dy
                if 0 <= nx <= 8 and 0 <= ny <= 8:
                    nv = field(nx, ny, kname, norm, h, refl)
                    if nv > v:
                        v, x, y, moved = nv, nx, ny, True
        step *= 0.5
        if not moved and step < 1e-10:
            break
    return v, x, y

print("== continuous argmax over kernel zoo (h=1) ==")
for kname in KERNELS:
    for norm in ('none', '1/2pi'):
        for refl in (False, True):
            try:
                v, x, y = cont_argmax(kname, norm, 1.0, refl)
                tag = " <== location near target" if abs(x - P) < 0.02 and abs(y - P) < 0.02 else ""
                print(f"{kname:13s} norm={norm:6s} refl={int(refl)} max={v:.6f} at ({x:.4f},{y:.4f}){tag}")
            except Exception as e:
                print(kname, norm, refl, "ERR", e)
    print()

print("== values of every kernel at target point p (h=1, no refl) ==")
for kname in KERNELS:
    for norm in ('none', '1/2pi'):
        v = field(P, P, kname, norm, 1.0)
        mark = ""
        if abs(v - TARGET_AFTER) < 0.005 or abs(v - TARGET_BEFORE) < 0.005:
            mark = "  <== close to a target"
        print(f"{kname:13s} {norm:6s} f(p)={v:.6f}{mark}")
    print()
