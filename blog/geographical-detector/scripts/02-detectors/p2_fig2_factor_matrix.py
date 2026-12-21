import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from _style import setup, DEEP_BLUE, GOLD, LIGHT_BLUE, INK, check_fonts

setup()

FIG_W = 10.5
rows = [
    ("X1", "0.62", "0.000", "***"),
    ("X2", "0.48", "0.002", "**"),
    ("X3", "0.31", "0.018", "*"),
    ("X4", "0.12", "0.094", "ns"),
    ("X5", "0.05", "0.312", "ns"),
]
headers = ["因子", "q 值", "p 值", "显著性"]

# 固定尺寸，原生 1575×1050
fig, ax = plt.subplots(figsize=(FIG_W, 7), dpi=150)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")

col_x = [0.6, 3.1, 5.3, 7.5]
top = 8.7
head_h = 1.0
row_h = 1.1

# 表头
ax.add_patch(Rectangle((0.6, top - head_h), 8.8, head_h,
                       facecolor=DEEP_BLUE, edgecolor=DEEP_BLUE))
for cx, htext in zip(col_x, headers):
    ax.text(cx, top - head_h / 2, htext, ha="left", va="center",
            color="white", fontsize=23)

# 数据行
for i, r in enumerate(rows):
    y = top - head_h - (i + 1) * row_h
    fc = "white" if i % 2 == 0 else "#EAF1F7"
    ax.add_patch(Rectangle((0.6, y), 8.8, row_h, facecolor=fc,
                           edgecolor=LIGHT_BLUE, linewidth=0.8))
    sig_color = DEEP_BLUE if r[3] != "ns" else GOLD
    for cx, v, j in zip(col_x, r, range(4)):
        color = sig_color if j == 3 else INK
        ax.text(cx, y + row_h / 2, v, ha="left", va="center",
                fontsize=21, color=color)

# 注释
ax.text(0.6, 1.5, "注：*、**、*** 对应 10%、5%、1% 显著；ns 不显著",
        ha="left", va="center", fontsize=21, color="#555555")
ax.text(0.6, 0.6, "q 值与 p 值需同时报告，不能只给其中一个",
        ha="left", va="center", fontsize=21, color=DEEP_BLUE)

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\02-四大探测器\code\p2_fig2_factor_matrix.png"
plt.savefig(out, dpi=150, facecolor="white")
check_fonts(FIG_W, [23, 21, 21, 21])
