"""篇四配图（真实数据硬编码，不依赖 geodetector/mapclassify）。

图 1 因子 q 条形；图 2 交互 q 热力；图 3 风险分层均值；图 4 生态检验。
所有文字字号满足 600 显示宽下 9 pt 下限（F >= 1.6 × 图宽）。
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Rectangle
from _style import (DEEP_BLUE, GOLD, LIGHT_GOLD, LIGHT_BLUE, GRAY, INK,
                    setup, check_fonts)

setup()

# ---------------------------------------------------------------- 图 1
# 因子 q（按 q 值升序）
fac_names = ["GDP", "Mining", "Popdensity", "Tempchange", "Climatezone",
             "Precipitation"]
fac_q = [0.1005, 0.1411, 0.1991, 0.3330, 0.8218, 0.8694]

fig, ax = plt.subplots(figsize=(8, 5))
fig.subplots_adjust(left=0.23, right=0.97, top=0.9, bottom=0.12)
bars = ax.barh(fac_names, fac_q, color=DEEP_BLUE, height=0.62)
ax.set_xlabel("q 值", fontsize=18)
ax.set_title("因子探测器：各因子的空间解释力", fontsize=20, pad=12)
ax.tick_params(labelsize=16)
ax.set_xlim(0, 1.0)
for b, v in zip(bars, fac_q):
    ax.text(v + 0.015, b.get_y() + b.get_height() / 2, f"{v:.3f}",
            va="center", fontsize=16, color=INK)
fig.savefig("p4_fig1_factor.png", dpi=200)
plt.close()
check_fonts(8, [20, 18, 16])

# ---------------------------------------------------------------- 图 2
factors = ["Tempchange", "Precipitation", "GDP", "Popdensity",
           "Climatezone", "Mining"]
iq = np.array([
    [0.333, 0.923, 0.451, 0.452, 0.865, 0.431],
    [0.923, 0.869, 0.901, 0.906, 0.902, 0.886],
    [0.451, 0.901, 0.100, 0.246, 0.860, 0.249],
    [0.452, 0.906, 0.246, 0.199, 0.860, 0.369],
    [0.865, 0.902, 0.860, 0.860, 0.822, 0.834],
    [0.431, 0.886, 0.249, 0.369, 0.834, 0.141],
])
gold_blue = LinearSegmentedColormap.from_list(
    "gold_blue", [LIGHT_GOLD, "#C9A24B", "#5E7FA0", DEEP_BLUE])

fig, ax = plt.subplots(figsize=(8, 6.5))
fig.subplots_adjust(left=0.14, right=0.96, top=0.9, bottom=0.2)
im = ax.imshow(iq, cmap=gold_blue, vmin=0, vmax=1)
ax.set_xticks(range(6)); ax.set_xticklabels(factors, rotation=45,
                                            ha="right", fontsize=15)
ax.set_yticks(range(6)); ax.set_yticklabels(factors, fontsize=15)
for i in range(6):
    ax.add_patch(Rectangle((i - 0.5, i - 0.5), 1, 1, color=GRAY, zorder=2))
for i in range(6):
    for j in range(6):
        v = iq[i, j]
        if i == j:
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    fontsize=15, color=INK, zorder=3)
        else:
            tc = "white" if v > 0.55 else INK
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    fontsize=15, color=tc)
ax.set_title("交互探测器：双因子交互 q 值", fontsize=19, pad=12)
cb = fig.colorbar(im, ax=ax, fraction=0.046)
cb.ax.tick_params(labelsize=14)
fig.savefig("p4_fig2_interaction.png", dpi=200)
plt.close()
check_fonts(8, [19, 15, 14])

# ---------------------------------------------------------------- 图 3
precip_mean = [-0.016, 0.025, 0.075, 0.225, 0.317, 0.451, 0.447]
temp_mean = [0.033, 0.062, 0.193, 0.323, 0.333, 0.278, 0.236, 0.176]

fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
fig.subplots_adjust(left=0.1, right=0.98, top=0.88, bottom=0.15, wspace=0.3)
# 每个数值标签的纵向偏移：相邻点接近时上下错位，首点下移避免压轴
panels = [
    (axes[0], "Precipitation", precip_mean, DEEP_BLUE,
     [-0.055, 0.022, 0.022, 0.022, 0.022, 0.022, -0.055]),
    (axes[1], "Tempchange", temp_mean, GOLD,
     [-0.055, 0.022, 0.022, 0.022, -0.055, 0.022, 0.022, 0.022]),
]
for ax, f, means, col, yoff in panels:
    x = range(len(means))
    ax.plot(x, means, "o-", color=col, lw=2, markersize=8, label=f)
    for i, v in enumerate(means):
        if i == 0:
            # 首点标签右对齐展开，避免越过纵轴与刻度重叠
            ax.text(i + 0.15, v + yoff[i], f"{v:.3f}", ha="left",
                    fontsize=16, color=INK)
        else:
            ax.text(i, v + yoff[i], f"{v:.3f}", ha="center",
                    fontsize=16, color=INK)
    ax.set_xlabel(f"{f} 分层", fontsize=18)
    ax.tick_params(labelsize=16)
    ax.set_ylim(-0.13, 0.56)
    ax.legend(frameon=False, fontsize=16, loc="upper left")
axes[0].set_ylabel("NDVIchange 均值", fontsize=18)
fig.suptitle("风险探测器：各分层被解释变量均值", fontsize=19, y=0.97)
fig.savefig("p4_fig3_risk.png", dpi=200)
plt.close()
check_fonts(10, [19, 18, 16])

# ---------------------------------------------------------------- 图 4
# 生态检验：2 对角线，1 显著，0 不显著
sig = np.full((6, 6), 2)
nonsig = {(2, 3), (2, 5), (3, 5)}
for a, b in nonsig:
    sig[a, b] = 0; sig[b, a] = 0
for i in range(6):
    for j in range(6):
        if i != j and sig[i, j] == 2:
            sig[i, j] = 1
cmap = ListedColormap([GOLD, DEEP_BLUE, GRAY])

fig, ax = plt.subplots(figsize=(8, 6.5))
fig.subplots_adjust(left=0.14, right=0.96, top=0.9, bottom=0.2)
ax.imshow(sig, cmap=cmap, vmin=0, vmax=2)
ax.set_xticks(range(6)); ax.set_xticklabels(factors, rotation=45,
                                            ha="right", fontsize=15)
ax.set_yticks(range(6)); ax.set_yticklabels(factors, fontsize=15)
# 白色细网格分隔相邻单元格，避免同色格文字粘连
ax.set_xticks(np.arange(-0.5, 6, 1), minor=True)
ax.set_yticks(np.arange(-0.5, 6, 1), minor=True)
ax.grid(which="minor", color="white", linewidth=2)
ax.tick_params(which="minor", length=0)
for i in range(6):
    for j in range(6):
        c = sig[i, j]
        if c == 2:
            ax.text(j, i, "-", ha="center", va="center",
                    fontsize=17, color="#9A9A9A")
        elif c == 1:
            ax.text(j, i, "显著", ha="center", va="center",
                    fontsize=17, color="white")
        else:
            ax.text(j, i, "不显著", ha="center", va="center",
                    fontsize=17, color=INK)
ax.set_title("生态探测器：两因子解释力差异是否显著", fontsize=19, pad=12)
fig.savefig("p4_fig4_ecological.png", dpi=200)
plt.close()
check_fonts(8, [19, 15, 17])

print("四张配图已生成")
