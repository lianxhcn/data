import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
import numpy as np
from scipy.ndimage import gaussian_filter
from _style import setup, DEEP_BLUE, GOLD, LIGHT_GOLD, LIGHT_BLUE, INK, report

setup()

# 干旱(浅金) -> 金 -> 浅蓝 -> 湿润(深蓝)
cmap = LinearSegmentedColormap.from_list(
    "precip", [LIGHT_GOLD, GOLD, LIGHT_BLUE, DEEP_BLUE], N=256)

rng = np.random.default_rng(3)
rows, cols = 14, 16
ii, jj = np.meshgrid(np.arange(rows), np.arange(cols), indexing="ij")
grad = 1 - (0.45 * (ii / (rows - 1)) + 0.55 * (1 - jj / (cols - 1)))
noise = gaussian_filter(rng.normal(0, 1, size=(rows, cols)), sigma=1.4)
precip = 120 + grad * 1500 + noise * 70
precip = np.clip(precip, 80, 1650)

# 固定尺寸，原生 1800×1200
fig, ax = plt.subplots(figsize=(12, 8), dpi=150)
fig.subplots_adjust(left=0.05, right=0.93, bottom=0.16, top=0.92)
im = ax.imshow(precip, cmap=cmap, vmin=100, vmax=1600)

# 等降水量线 200/400/800
cs = ax.contour(precip, levels=[200, 400, 800], colors="white",
                linewidths=2.8, alpha=0.95)
ax.clabel(cs, fmt=lambda v: f"{int(v)} mm", fontsize=22, inline=True)

# 方位标注（收进图内，按背景深浅选字色）
ax.text(1.2, 1.0, "西北内陆\n(少雨)", fontsize=23, color=INK,
        ha="left", va="top")
ax.text(cols - 1.2, rows - 1.0, "东南沿海\n(多雨)", fontsize=23,
        color="white", ha="right", va="bottom")

ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)

# 分区图例（缩短文案，单位 mm 见 colorbar）
handles = [
    Patch(facecolor=LIGHT_GOLD, edgecolor="white", label="干旱 <200"),
    Patch(facecolor=GOLD, edgecolor="white", label="半干旱 200—400"),
    Patch(facecolor=LIGHT_BLUE, edgecolor="white", label="半湿润 400—800"),
    Patch(facecolor=DEEP_BLUE, edgecolor="white", label="湿润 >800"),
]
fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False,
           fontsize=20, bbox_to_anchor=(0.49, 0.02))

# colorbar
cbar = fig.colorbar(im, ax=ax, fraction=0.038, pad=0.025)
cbar.set_label("年降水量 (mm)", fontsize=22)
cbar.ax.tick_params(labelsize=20)

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\01-原理篇\code\p1_fig3_precip.png"
plt.savefig(out, dpi=150, facecolor="white")
report(out)
