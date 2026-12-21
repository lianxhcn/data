import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from _style import setup, DEEP_BLUE, GOLD, LIGHT_GOLD, LIGHT_BLUE, INK, report

setup()

# 固定尺寸，原生 2025×1200
fig, ax = plt.subplots(figsize=(13.5, 8), dpi=150)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")


def box(x, y, w, h, fc, ec, lw=2.4, rounded=0.02):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounded*100}",
        linewidth=lw, edgecolor=ec, facecolor=fc, mutation_aspect=1,
    )
    ax.add_patch(p)
    return p


# 顶部主框
box(30, 82, 40, 11, DEEP_BLUE, DEEP_BLUE)
ax.text(50, 89.8, "地理探测器", ha="center", va="center",
        color="white", fontsize=38)
ax.text(50, 84.4, "Geographical Detector", ha="center", va="center",
        color=LIGHT_GOLD, fontsize=24)

# 主干与分支连线
ax.plot([50, 50], [70, 82], color=GOLD, lw=3)
xs = [12.5, 37.5, 62.5, 87.5]
ax.plot([xs[0], xs[-1]], [70, 70], color=GOLD, lw=3)
for x in xs:
    ax.plot([x, x], [60, 70], color=GOLD, lw=3)

# 四个探测器方框（精简文案，重新分配垂直坐标）
cards = [
    ("因子探测器", "Factor Detector",
     "因子 X 对 Y\n解释力大小", "输出 q 值"),
    ("交互探测器", "Interaction Detector",
     "两因子叠加\n解释力变化", "交互关系"),
    ("风险探测器", "Risk Detector",
     "分层均值\n是否有差异", "输出 t 检验"),
    ("生态探测器", "Ecological Detector",
     "两因子间\n解释力差异", "输出 F 检验"),
]
for x, (name, en, q, out) in zip(xs, cards):
    box(x - 11, 25, 22, 35, "white", DEEP_BLUE, lw=2.6)
    # 标题色条
    box(x - 11, 53, 22, 7, DEEP_BLUE, DEEP_BLUE)
    ax.text(x, 56.5, name, ha="center", va="center",
            color="white", fontsize=30)
    ax.text(x, 48.5, en, ha="center", va="center",
            color=GOLD, fontsize=22)
    ax.text(x, 40, q, ha="center", va="center",
            color=INK, fontsize=25, linespacing=1.5)
    ax.text(x, 29, out, ha="center", va="center",
            color=DEEP_BLUE, fontsize=24)

# 底部共同逻辑说明
box(10, 9, 80, 9, LIGHT_GOLD, GOLD, lw=2.2)
ax.text(50, 13.5, "共同逻辑：分层后比较层内与整体方差",
        ha="center", va="center", color=DEEP_BLUE, fontsize=27)

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\01-原理篇\code\p1_fig1_overview.png"
plt.savefig(out, dpi=150, facecolor="white")
report(out)
