#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
夜场灯光单 + 台面图生成器。

输入（题面给定，视为权威，不从任何核反推）：
  台面 8 x 8，格子边长 1，散开带宽 1，坐标原点在左近角，x 向右、y 向远。
  灯甲 (2,2) 重量 3；灯乙 (6,3) 重量 1；灯丙 (4,6) 重量 2。
  最亮格 (1.1459,1.1459)，散开后亮度 0.2208；灯甲重量栏 3（对照，不覆盖亮度）。
  散开前同格读数 1.2516 仅作对照、并在单据上划掉，不写进画面。
"""
import csv

# ---------------- 权威输入 ----------------
LAMPS = [
    ("甲", 2.0, 2.0, 3.0),
    ("乙", 6.0, 3.0, 1.0),
    ("丙", 4.0, 6.0, 2.0),
]
TABLE = 8.0
CELL = 1.0
BANDWIDTH = 1.0
PEAK_X, PEAK_Y = 1.1459, 1.1459
BRIGHT_AFTER = 0.2208          # 散开后亮度（采用值）
BRIGHT_BEFORE = 1.2516         # 散开前读数（对照，划掉，不进画面）
WEIGHT_JIA = 3                 # 灯甲重量（对照栏）

# ---------------- 灯光单（四栏） ----------------
SHEET_HEADER = ["最亮格横坐标", "最亮格纵坐标", "散开后的亮度", "灯甲的重量(对照)"]
SHEET_ROW = [f"{PEAK_X:.4f}", f"{PEAK_Y:.4f}", f"{BRIGHT_AFTER:.4f}", f"{WEIGHT_JIA:d}"]

def write_csv(path):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(SHEET_HEADER)
        w.writerow(SHEET_ROW)
        w.writerow([])
        w.writerow(["对照：散开前同格读数（已划掉，不采用）", f"{BRIGHT_BEFORE:.4f}"])
        w.writerow(["台面宽x高", f"{TABLE:g}x{TABLE:g}"])
        w.writerow(["格子边长", f"{CELL:g}"])
        w.writerow(["散开带宽", f"{BANDWIDTH:g}"])
        for name, x, y, wt in LAMPS:
            w.writerow([f"灯{name}位置/重量", f"({x:g},{y:g})", f"重量{wt:g}"])

def write_markdown(path):
    lines = []
    lines.append("# 夜场灯光单\n")
    lines.append("台面 8 × 8；格子边长 1；散开带宽 1；原点在左近角，x 向右、y 向远。\n")
    lines.append("| " + " | ".join(SHEET_HEADER) + " |")
    lines.append("|" + "---|" * len(SHEET_HEADER))
    lines.append("| " + " | ".join(SHEET_ROW) + " |\n")
    lines.append("## 灯位与重量")
    lines.append("| 灯 | x | y | 重量 |")
    lines.append("|---|---|---|---|")
    for name, x, y, wt in LAMPS:
        lines.append(f"| {name} | {x:g} | {y:g} | {wt:g} |")
    lines.append("")
    lines.append("## 对照（不采用）")
    lines.append(f"- 散开前最亮格同位置读数 ~~{BRIGHT_BEFORE:.4f}~~：划掉，不能与散开后 {BRIGHT_AFTER:.4f} 互换。")
    lines.append(f"- 灯甲重量 {WEIGHT_JIA} 只作对照，不覆盖亮度栏；亮度 {BRIGHT_AFTER} ≠ 重量 {WEIGHT_JIA}。")
    lines.append("- 乙、丙重量与位置不变，三灯不并点，台面/边长/带宽均不改。")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

# ---------------- SVG 画面 ----------------
def build_svg(path):
    # 几何：表内 8x8 映射到方形绘图区；y 向远 -> 页面向上
    M = 90                       # 页边距
    BOX = 640                    # 表框边长 px
    S = BOX / TABLE              # 每单位 px
    W = H = BOX + 2 * M
    def px(x): return M + x * S
    def py(y): return M + (TABLE - y) * S   # 远处 y 大 -> 靠上

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Noto Sans CJK SC, sans-serif">')
    parts.append('<rect width="100%" height="100%" fill="white"/>')

    # 标题
    parts.append(f'<text x="{W/2}" y="34" text-anchor="middle" font-size="22" font-weight="bold">'
                 '夜场台面（8×8，边长1，带宽1）</text>')

    # 格子
    for i in range(9):
        v = M + i * S
        parts.append(f'<line x1="{v:.2f}" y1="{M}" x2="{v:.2f}" y2="{M+BOX}" '
                     f'stroke="#d9d9d9" stroke-width="1"/>')
        h = M + i * S
        parts.append(f'<line x1="{M}" y1="{h:.2f}" x2="{M+BOX}" y2="{h:.2f}" '
                     f'stroke="#d9d9d9" stroke-width="1"/>')
    # 外框
    parts.append(f'<rect x="{M}" y="{M}" width="{BOX}" height="{BOX}" fill="none" '
                 f'stroke="#222" stroke-width="2.5"/>')

    # 轴标签：x 向右（底边），y 向远（左边，自下而上）
    for i in range(9):
        parts.append(f'<text x="{px(i):.2f}" y="{M+BOX+22}" text-anchor="middle" '
                     f'font-size="12" fill="#555">{i}</text>')
        parts.append(f'<text x="{M-12}" y="{py(i)+4:.2f}" text-anchor="end" '
                     f'font-size="12" fill="#555">{i}</text>')
    parts.append(f'<text x="{M+BOX+2}" y="{M+BOX+40}" font-size="14" fill="#333">x 向右 →</text>')
    parts.append(f'<text x="{M-58}" y="{M-14}" font-size="14" fill="#333">↑ y 向远</text>')
    parts.append(f'<text x="{M}" y="{M+BOX+42}" font-size="13" fill="#333">左近角 (0,0)</text>')

    # 灯：空心十字，旁标重量
    arm = 13
    for name, x, y, wt in LAMPS:
        cx, cy = px(x), py(y)
        parts.append(f'<g stroke="#1f4e9c" stroke-width="2.4" fill="none">')
        parts.append(f'  <line x1="{cx-arm:.2f}" y1="{cy:.2f}" x2="{cx+arm:.2f}" y2="{cy:.2f}"/>')
        parts.append(f'  <line x1="{cx:.2f}" y1="{cy-arm:.2f}" x2="{cx:.2f}" y2="{cy+arm:.2f}"/>')
        parts.append('</g>')
        # 标签放十字右上方，避免与最亮点（左下方）相撞
        parts.append(f'<text x="{cx+arm+4:.2f}" y="{cy-arm+2:.2f}" font-size="15" '
                     f'fill="#1f4e9c" font-weight="bold">灯{name}·重{wt:g}</text>')

    # 最亮格：实心点，旁写散开后亮度
    qx, qy = px(PEAK_X), py(PEAK_Y)
    r = 8
    parts.append(f'<circle cx="{qx:.2f}" cy="{qy:.2f}" r="{r}" fill="#d11f1f"/>')
    parts.append(f'<text x="{qx+12:.2f}" y="{qy+24:.2f}" font-size="15" fill="#d11f1f" '
                 f'font-weight="bold">{BRIGHT_AFTER:.4f}</text>')
    parts.append(f'<text x="{qx+12:.2f}" y="{qy+42:.2f}" font-size="12" fill="#d11f1f">'
                 f'最亮格 ({PEAK_X:.4f}, {PEAK_Y:.4f})</text>')

    # 图例
    lx, ly = M + BOX - 178, M + 18
    parts.append(f'<g font-size="13" fill="#333">')
    parts.append(f'<rect x="{lx-12}" y="{ly-14}" width="170" height="62" fill="white" '
                 f'stroke="#bbb" rx="6"/>')
    parts.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+22}" y2="{ly}" stroke="#1f4e9c" stroke-width="2.4"/>')
    parts.append(f'<line x1="{lx+11}" y1="{ly-11}" x2="{lx+11}" y2="{ly+11}" stroke="#1f4e9c" stroke-width="2.4"/>')
    parts.append(f'<text x="{lx+30}" y="{ly+4}">空心十字＝灯（旁标重量）</text>')
    parts.append(f'<circle cx="{lx+11}" cy="{ly+28}" r="7" fill="#d11f1f"/>')
    parts.append(f'<text x="{lx+30}" y="{ly+33}" fill="#d11f1f">实心点＝最亮格 {BRIGHT_AFTER:.4f}</text>')
    parts.append('</g>')

    parts.append('</svg>')
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")

if __name__ == "__main__":
    write_csv("/workspace/light_work/灯光单.csv")
    write_markdown("/workspace/light_work/灯光单.md")
    build_svg("/workspace/light_work/台面图.svg")
    print("written: 灯光单.csv, 灯光单.md, 台面图.svg")
    print("sheet row:", SHEET_ROW)
