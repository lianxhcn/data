import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from _style import setup, DEEP_BLUE, GOLD, LIGHT_GOLD, INK, check_fonts

setup()

# 金 -> 深蓝 渐变
cmap = LinearSegmentedColormap.from_list(
    "inter", [LIGHT_GOLD, "#C9A24B", "#5E7FA0", DEEP_BLUE], N=256)

M = np.array([
    [0.10, 0.28, 0.36, 0.52, 0.66],
    [0.28, 0.20, 0.44, 0.58, 0.72],
    [0.36, 0.44, 0.30, 0.66, 0.80],
    [0.52, 0.58, 0.66, 0.45, 0.88],
    [0.66, 0.72, 0.80, 0.88, 0.60],
])
labels = ["X1", "X2", "X3", "X4", "X5"]
n = len(labels)

FIG_W = 9.8
# 固定尺寸，原生 1470×1320
fig, ax = plt.subplots(figsize=(FIG_W, 8.8), dpi=150)
fig.subplots_adjust(left=0.07, right=0.94, bottom=0.08, top=0.9)
im = ax.imshow(M, cmap=cmap, vmin=0.05, vmax=0.9)

# 对角线覆盖中性浅灰
for i in range(n):
    ax.add_patch(plt.Rectangle((i - 0.5, i - 0.5), 1, 1,
                               facecolor="#E6E6E6", edgecolor="white", lw=1.2))

# 数字
for i in range(n):
    for j in range(n):
        if i == j:
            tc = INK
        else:
            tc = "white" if M[i, j] > 0.55 else INK
        ax.text(j, i, f"{M[i,j]:.2f}", ha="center", va="center",
                color=tc, fontsize=20)

ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels(labels, fontsize=21); ax.set_yticklabels(labels, fontsize=21)
ax.set_title("对角线为单因子 q 值，非对角线为交互 q 值",
             fontsize=22, color=DEEP_BLUE, pad=14)

# 网格线
for i in range(n + 1):
    ax.axhline(i - 0.5, color="white", lw=1.4)
    ax.axvline(i - 0.5, color="white", lw=1.4)

cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.set_label("q 值", fontsize=21)
cbar.ax.tick_params(labelsize=20)

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\02-四大探测器\code\p2_fig4_interaction_heat.png"
plt.savefig(out, dpi=150, facecolor="white")
check_fonts(FIG_W, [20, 21, 22, 21, 20])
