import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from _style import setup, DEEP_BLUE, GOLD, LIGHT_GOLD, INK, check_fonts

setup()

FIG_W = 14
# 固定尺寸，原生 2100×1125
fig, ax = plt.subplots(figsize=(FIG_W, 7.5), dpi=150)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

nodes = [
    ("1", "因子探测器", "谁在起作用", "输出 q 值"),
    ("2", "交互探测器", "如何共同作用", "输出交互关系"),
    ("3", "风险探测器", "哪里风险更高", "输出 t 检验"),
    ("4", "生态探测器", "解释力差别", "输出 F 检验"),
]

w, gap = 20, 4
x = 4
centers = []
for num, name, q, out in nodes:
    # 卡片
    p = FancyBboxPatch((x, 30), w, 46, boxstyle="round,pad=0,rounding_size=1.5",
                       linewidth=2.2, edgecolor=DEEP_BLUE, facecolor="white")
    ax.add_patch(p)
    # 顶部序号圆（突出在卡片上方，不遮挡标题）
    circ = plt.Circle((x + 3.6, 78.5), 3.3, color=GOLD, zorder=5)
    ax.add_patch(circ)
    ax.text(x + 3.6, 78.5, num, ha="center", va="center", color="white",
            fontsize=28, zorder=6)
    # 标题条
    head = FancyBboxPatch((x, 65), w, 8,
                          boxstyle="round,pad=0,rounding_size=1.5",
                          linewidth=0, facecolor=DEEP_BLUE)
    ax.add_patch(head)
    ax.text(x + w / 2 + 1.5, 69, name, ha="center", va="center",
            color="white", fontsize=28)
    # 内容
    ax.text(x + w / 2, 55, q, ha="center", va="center", fontsize=28,
            color=INK)
    ax.text(x + w / 2, 39, out, ha="center", va="center", fontsize=28,
            color=DEEP_BLUE)
    centers.append(x + w)
    x += w + gap

# 箭头
for i in range(3):
    a = FancyArrowPatch((centers[i] + 0.5, 55),
                        (centers[i] + gap - 0.5, 55),
                        arrowstyle="-|>", mutation_scale=26,
                        color=GOLD, lw=2.6)
    ax.add_patch(a)

# 底部说明
ax.text(50, 20, "标准分析顺序：从整体格局到因子组合，再到具体区域与因子横向比较",
        ha="center", va="center", fontsize=26, color=DEEP_BLUE)
ax.text(50, 11, "四个探测器共享同一空间分层与方差比较逻辑，配合使用而非彼此替代",
        ha="center", va="center", fontsize=28, color=INK)

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\02-四大探测器\code\p2_fig1_chain.png"
plt.savefig(out, dpi=150, facecolor="white")
check_fonts(FIG_W, [28, 28, 28, 28, 28, 28])
