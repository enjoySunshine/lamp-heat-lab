#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe which spreading recipe reproduces (1.1459, 1.1459), 0.2208, pre 1.2516."""
import math

lamps = [(2.0, 2.0, 3.0), (6.0, 3.0, 1.0), (4.0, 6.0, 2.0)]
SQRT2PI = math.sqrt(2.0 * math.pi)
INV_SQRT_2PI = 1.0 / SQRT2PI
INV_2PI = 1.0 / (2.0 * math.pi)
h = 1.0

def g_raw(d2):  # unnormalized 2D gaussian
    return math.exp(-d2 / (2.0 * h * h))

def g_2d(d2):   # normalized 2D gaussian 1/(2pi h^2)
    return INV_2PI * math.exp(-d2 / (2.0 * h * h))

def g_prod(dx, dy):  # product of two 1D gaussians 1/(sqrt(2pi)h) each
    return INV_SQRT_2PI * math.exp(-dx * dx / 2.0) * INV_SQRT_2PI * math.exp(-dy * dy / 2.0)

def sums(x, y, kern):
    s = 0.0
    for lx, ly, w in lamps:
        dx, dy = x - lx, y - ly
        if kern == 'raw':
            s += w * g_raw(dx * dx + dy * dy)
        elif kern == '2d':
            s += w * g_2d(dx * dx + dy * dy)
        elif kern == 'prod':
            s += w * g_prod(dx, dy)
    return s

# boundary normalization: integral of kernel over [0,8]^2
def edge_corr(x):
    return 1.0 / math.erf(x / math.sqrt(2.0))  # half-line correction factor

def field(x, y, mode):
    if mode == 'raw':
        return sums(x, y, 'raw')
    if mode == '2d':
        return sums(x, y, '2d')
    if mode == 'prod':
        return sums(x, y, 'prod')
    if mode == '2d_bc':  # boundary corrected normalized 2D
        num = sums(x, y, 'raw')
        den = (math.erf(x / math.sqrt(2.0)) * math.erf(y / math.sqrt(2.0)))
        return INV_2PI * num / (den + 1e-300)
    if mode == 'prod_bc':
        num = sums(x, y, 'raw')
        # product correction: 1D edge factors on each axis (same den as 2d_bc for gaussian)
        den = (math.erf(x / math.sqrt(2.0)) * math.erf(y / math.sqrt(2.0)))
        return (INV_SQRT_2PI ** 2) * num / (den + 1e-300)
    raise ValueError(mode)

def argmax_grid(mode, n):
    # grid of cell centers over 8x8 with n cells per side
    step = 8.0 / n
    best = (-1e18, None)
    for i in range(n):
        x = (i + 0.5) * step
        for j in range(n):
            y = (j + 0.5) * step
            v = field(x, y, mode)
            if v > best[0]:
                best = (v, (x, y))
    return best

def argmax_nodes(mode, n):
    # linspace-like n x n nodes spanning [0, 8]
    pts = [8.0 * i / (n - 1) for i in range(n)]
    best = (-1e18, None)
    for x in pts:
        for y in pts:
            v = field(x, y, mode)
            if v > best[0]:
                best = (v, (x, y))
    return best

def argmax_continuous(mode):
    # brute force fine grid then local hill climbing
    best = (-1e18, None)
    N = 400
    for i in range(N + 1):
        x = 8.0 * i / N
        for j in range(N + 1):
            y = 8.0 * j / N
            v = field(x, y, mode)
            if v > best[0]:
                best = (v, (x, y))
    v, (x, y) = best
    step = 8.0 / N
    for _ in range(60):
        improved = False
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                nx, ny = x + dx, y + dy
                if 0 <= nx <= 8 and 0 <= ny <= 8:
                    nv = field(nx, ny, mode)
                    if nv > best[0]:
                        best = (nv, (nx, ny)); improved = True
        v, (x, y) = best
        step *= 0.5
        if not improved and step < 1e-9:
            break
    return best

print("== continuous argmax ==")
for mode in ('raw', '2d', 'prod', '2d_bc', 'prod_bc'):
    v, (x, y) = argmax_continuous(mode)
    print(f"{mode:8s} max={v:.6f} at ({x:.4f},{y:.4f})")

print()
print("== cell-center grids, modes without boundary correction ==")
for mode in ('raw', '2d', 'prod'):
    for n in (8, 16, 32, 64, 100, 128, 200, 256):
        v, (x, y) = argmax_grid(mode, n)
        print(f"{mode:5s} n={n:4d} max={v:.6f} at ({x:.4f},{y:.4f})  step={8.0/n:.5f}")
    print()

print("== boundary corrected, grids ==")
for mode in ('2d_bc', 'prod_bc'):
    for n in (8, 16, 32, 64, 100, 128, 200):
        v, (x, y) = argmax_grid(mode, n)
        print(f"{mode:8s} n={n:4d} max={v:.6f} at ({x:.4f},{y:.4f})")
    v, (x, y) = argmax_continuous(mode)
    print(f"{mode:8s} cont  max={v:.6f} at ({x:.4f},{y:.4f})")
    print()

print("== node grids linspace ==")
for mode in ('2d', 'raw'):
    for n in (9, 17, 33, 65, 101, 129, 201):
        v, (x, y) = argmax_nodes(mode, n)
        print(f"{mode:5s} nodes={n:4d} max={v:.6f} at ({x:.4f},{y:.4f})")
    print()

print("== values at stated point (1.1459,1.1459) ==")
p = 1.1459
for mode in ('raw', '2d', 'prod', '2d_bc', 'prod_bc'):
    print(f"{mode:8s} f(p)={field(p, p, mode):.6f}")
