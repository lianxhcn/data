import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from _style import setup, DEEP_BLUE, GOLD, LIGHT_BLUE, INK, check_fonts

setup()

FIG_W = 10.5
means = np.array([2.5, 4.8, 5.3, 7.6])
se = np.array([0.35, 0.40, 0.38, 0.42])
x = np.arange(1, 5)

# 固定尺寸，原生 1575×1125
fig, ax = plt.subplots(figsize=(FIG_W, 7.5), dpi=150)
fig.subplots_adjust(left=0.09, right=0.97, bottom=0.1, top=0.9)

# 误差棒与均值点
ax.errorbar(x, means, yerr=se, fmt="o", color=DEEP_BLUE, ecolor=LIGHT_BLUE,
            elinewidth=2.8, capsize=10, markersize=15,
            markerfacecolor=DEEP_BLUE, markeredgecolor="white",
            markeredgewidth=1.6, zorder=4)
for xi, m in zip(x, means):
    ax.text(xi, m - 0.9, f"{m:.1f}", ha="center", va="top",
            fontsize=21, color=DEEP_BLUE)

# 相邻层对显著性括号
pairs = [(1, 2, "显著", DEEP_BLUE), (2, 3, "不显著", GOLD),
         (3, 4, "显著", DEEP_BLUE)]
top = means.max() + se.max()
for i, (a, b, label, c) in enumerate(pairs):
    yb = top + 0.5 + i * 0.95
    ax.plot([a, a, b, b], [yb - 0.25, yb, yb, yb - 0.25], color=c, lw=2)
    ax.text((a + b) / 2, yb + 0.18, label, ha="center", va="bottom",
            fontsize=21, color=c)

ax.set_xticks(x)
ax.set_xticklabels(["层 1", "层 2", "层 3", "层 4"], fontsize=22)
ax.tick_params(axis="y", labelsize=21)
ax.set_ylabel("被解释变量分层均值", fontsize=22)
ax.set_ylim(0, top + 4)
ax.set_title("均值高低需经 t 检验确认，接近的分层可能差异不显著",
             fontsize=22, color=DEEP_BLUE, pad=14)
ax.grid(axis="y", color="#E6E6E6", lw=1.2)
ax.set_axisbelow(True)

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\02-四大探测器\code\p2_fig5_risk.png"
plt.savefig(out, dpi=150, facecolor="white")
check_fonts(FIG_W, [21, 21, 22, 21, 22, 22])
