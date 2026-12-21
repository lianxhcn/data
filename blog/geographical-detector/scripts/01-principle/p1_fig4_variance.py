import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from _style import (setup, DEEP_BLUE, GOLD, LIGHT_GOLD, LIGHT_BLUE, INK,
                    check_fonts)

setup()

rng = np.random.default_rng(11)
means = [3, 8, 13]
n_each = 16
groups = []
for m in means:
    groups.append(rng.normal(m, 0.75, size=n_each))
allv = np.concatenate(groups)
grand = allv.mean()

FIG_W = 12.5
# 固定尺寸，原生 1875×1200
fig = plt.figure(figsize=(FIG_W, 8), dpi=150)
fig.subplots_adjust(left=0.06, right=0.97, bottom=0.09, top=0.9)
gs = fig.add_gridspec(1, 2, width_ratios=[1.7, 1], wspace=0.18)
ax = fig.add_subplot(gs[0, 0])
axb = fig.add_subplot(gs[0, 1])

# 左：分层散点与层均值
for i, (m, g) in enumerate(zip(means, groups), start=1):
    xj = rng.uniform(-0.22, 0.22, size=len(g)) + i
    ax.scatter(xj, g, s=60, color=LIGHT_BLUE, edgecolor=DEEP_BLUE,
               linewidth=1, zorder=3)
    ax.hlines(m, i - 0.38, i + 0.38, color=DEEP_BLUE, lw=3.5, zorder=4)
    ax.text(i + 0.42, m, f"层均值 {m}", va="center", fontsize=25,
            color=DEEP_BLUE)

ax.axhline(grand, color=GOLD, ls="--", lw=2.5, zorder=2)
ax.text(3.45, grand + 0.28, f"总均值 {grand:.1f}", color=GOLD,
        fontsize=25)

# 层间差异标注
for i in range(2):
    xb = i + 1.5
    ax.annotate("", xy=(xb, means[i + 1] - 0.6),
                xytext=(xb, means[i] + 0.6),
                arrowprops=dict(arrowstyle="<->", color=GOLD, lw=2.2))
    ax.text(xb, (means[i] + means[i + 1]) / 2, "层间\n差异", color=GOLD,
            fontsize=25, ha="center", va="center")

ax.set_xlim(0.5, 4.2)
ax.set_ylim(0, 16)
ax.set_xticks([1, 2, 3])
ax.set_xticklabels(["层 1", "层 2", "层 3"], fontsize=25)
ax.tick_params(axis="y", labelsize=25)
ax.set_ylabel("被解释变量 Y", fontsize=26)
ax.set_title("层内点围绕层均值，层均值之间明显分开",
             fontsize=27, color=DEEP_BLUE, pad=12)
ax.grid(axis="y", color="#E6E6E6", lw=1.2)
ax.set_axisbelow(True)

# 右：平方和堆叠（精简文案）
ssw = sum(((g - g.mean()) ** 2).sum() for g in groups)
sst = ((allv - grand) ** 2).sum()
ssb = sst - ssw
q = ssb / sst

axb.bar([1], [ssw], color=LIGHT_BLUE, edgecolor=DEEP_BLUE, width=0.55)
axb.bar([1], [ssb], bottom=[ssw], color=GOLD, edgecolor=GOLD, width=0.55)
axb.text(1, ssw + ssb / 2, "SSB\n765", ha="center", va="center",
         fontsize=25, color="white")
# SSW 柱很薄，标签移到柱顶上方
axb.text(1, ssw + 14, "SSW = 18", ha="center", va="bottom",
         fontsize=25, color=DEEP_BLUE)
axb.text(1, sst + 18, "SST = 783", ha="center", va="bottom",
         fontsize=25, color=INK)
axb.text(1, -30, "q = 0.98", ha="center", va="top",
         fontsize=26, color=DEEP_BLUE)
axb.set_xlim(0.35, 1.65)
axb.set_ylim(-48, sst + 52)
axb.axis("off")

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\01-原理篇\code\p1_fig4_variance.png"
plt.savefig(out, dpi=150, facecolor="white")
# 收集本图全部字号核对
all_fonts = [25, 25, 25, 25, 25, 26, 27, 25, 25, 25, 25, 26]
check_fonts(FIG_W, all_fonts)
print("q=", round(q, 3))
