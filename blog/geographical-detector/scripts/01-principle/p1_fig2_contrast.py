import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np
from _style import setup, DEEP_BLUE, GOLD, LIGHT_GOLD, LIGHT_BLUE, INK, report

setup()

# 四个离散层级的颜色，由浅到深
colors = [LIGHT_GOLD, GOLD, LIGHT_BLUE, DEEP_BLUE]
cmap = ListedColormap(colors)

rng = np.random.default_rng(7)
n = 12

# 左图：取值随机混杂
left = rng.integers(0, 4, size=(n, n))

# 右图：按区域成块，层内取值一致
right = np.zeros((n, n), dtype=int)
right[0:6, 0:6] = 3
right[0:6, 6:12] = 2
right[6:12, 0:6] = 1
right[6:12, 6:12] = 0

# 固定尺寸，原生 1800×1200
fig, axes = plt.subplots(1, 2, figsize=(12, 8), dpi=150)
fig.subplots_adjust(left=0.05, right=0.95, bottom=0.15, top=0.86, wspace=0.14)

for ax, data, title, sub in [
    (axes[0], left, "无清晰分层", "取值随机混杂，层内方差大"),
    (axes[1], right, "存在空间分层异质性", "层内取值趋同，层间差异明显"),
]:
    ax.imshow(data, cmap=cmap, vmin=0, vmax=3)
    ax.set_xticks(np.arange(-0.5, n, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.6)
    ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)
    ax.set_title(title, fontsize=26, color=DEEP_BLUE, pad=14)
    # 说明文字紧贴轴下方
    ax.text(0.5, -0.07, sub, ha="center", va="top",
            transform=ax.transAxes, fontsize=22, color=INK)

# 图例置于最底部，与说明文字分层
handles = [Patch(facecolor=colors[i], edgecolor="white", label=f"层级 {i+1}")
           for i in range(4)]
fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False,
           fontsize=22, bbox_to_anchor=(0.5, 0.02))

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\01-原理篇\code\p1_fig2_contrast.png"
plt.savefig(out, dpi=150, facecolor="white")
report(out)
