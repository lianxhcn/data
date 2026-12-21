import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from _style import setup, DEEP_BLUE, GOLD, LIGHT_BLUE, INK, check_fonts

setup()

dat = pd.read_csv("ndvi_40.csv")
x = dat["Tempchange"].values

# 五方法 5 类的上界断点（已核验，含最大值、不含最小值）
breaks = {
    "equal": [0.330, 1.053, 1.775, 2.498, 3.221],
    "natural": [0.402, 0.921, 1.421, 1.908, 3.221],
    "quantile": [0.472, 1.042, 1.363, 1.856, 3.221],
    "geometric": [0.334, 0.779, 1.373, 2.164, 3.221],
    "sd": [0.135, 0.837, 1.539, 2.240, 3.221],
}
methods = ["equal", "natural", "quantile", "geometric", "sd"]
names = {"equal": "等间距", "natural": "自然断点", "quantile": "分位数",
         "geometric": "几何间隔", "sd": "标准差"}

# 图 1：五方法断点对比（2×3，共享轴，末格说明）
fig, axes = plt.subplots(2, 3, figsize=(14, 8.5), sharex=True, sharey=True)
fig.subplots_adjust(left=0.06, right=0.97, bottom=0.14, top=0.9,
                    hspace=0.3, wspace=0.08)
axes = axes.ravel()
for i, m in enumerate(methods):
    ax = axes[i]
    ax.hist(x, bins=30, color=LIGHT_BLUE, edgecolor="white")
    for b in breaks[m]:
        ax.axvline(b, color=GOLD, lw=2)
    ax.set_title(f"{names[m]}（{m}）", fontsize=25, pad=10)
    ax.tick_params(labelsize=23)
axes[5].axis("off")
axes[5].text(0.08, 0.55, "金黄竖线为各方法的\n分类断点\n（变量 Tempchange，\n统一分为 5 类）",
             fontsize=23, va="center", linespacing=1.4, color=INK)
axes[4].set_xlabel("Tempchange", fontsize=23, labelpad=8)
axes[3].set_ylabel("频数", fontsize=23, labelpad=8)
out1 = r"D:\doubao_project\blog-lianxh\地理探测器系列\03-OPGD\code\p3_fig1_breakpoints.png"
fig.savefig(out1, dpi=150, facecolor="white")
plt.close(fig)

# 图 2：分类数 q 值曲线（natural，3—8）
ks = list(range(3, 9))
qv = [0.2921, 0.2950, 0.3148, 0.2983, 0.3216, 0.3275]
fig, ax = plt.subplots(figsize=(9, 6.2), dpi=150)
fig.subplots_adjust(left=0.13, right=0.96, bottom=0.17, top=0.9)
ax.plot(ks, qv, "o-", color=DEEP_BLUE, lw=2.6, markersize=11)
for k, q in zip(ks, qv):
    ax.annotate(f"{q:.4f}", (k, q), textcoords="offset points",
                xytext=(0, 11), ha="center", fontsize=20)
ax.set_xlabel("分类数量", fontsize=23)
ax.set_ylabel("q 值", fontsize=23)
ax.tick_params(labelsize=20)
ax.set_xticks(ks)
ax.grid(alpha=0.35, lw=1.2)
out2 = r"D:\doubao_project\blog-lianxh\地理探测器系列\03-OPGD\code\p3_fig2_discnum.png"
fig.savefig(out2, dpi=150, facecolor="white")
plt.close(fig)

# 图 3：OPGD 最优离散化（quantile，8 类）
opgd_bins = [0.3025, 0.6063, 0.9732, 1.2363, 1.4342, 1.7384, 2.0447, 3.2205]
fig, ax = plt.subplots(figsize=(11, 6.3), dpi=150)
fig.subplots_adjust(left=0.07, right=0.97, bottom=0.17, top=0.9)
ax.hist(x, bins=35, color=LIGHT_BLUE, edgecolor="white")
for b in opgd_bins:
    ax.axvline(b, color=GOLD, lw=2.2)
ax.set_xlabel("Tempchange", fontsize=23)
ax.set_ylabel("频数", fontsize=23)
ax.tick_params(labelsize=20)
out3 = r"D:\doubao_project\blog-lianxh\地理探测器系列\03-OPGD\code\p3_fig3_opgd.png"
fig.savefig(out3, dpi=150, facecolor="white")
plt.close(fig)

check_fonts(14, [25, 23, 23, 23])
check_fonts(9, [20, 23, 20])
check_fonts(11, [23, 20])
print("done")
