import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from _style import setup, DEEP_BLUE, GOLD, LIGHT_GOLD, INK, check_fonts

setup()

FIG_W = 12.5
# 固定尺寸，原生 1875×2100
fig, ax = plt.subplots(figsize=(FIG_W, 14), dpi=150)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")


def rbox(x, y, w, h, fc, ec, lw=2, rs=1.2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rs}",
                       linewidth=lw, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    return p


# 起点（加宽框，避免文字裁切）
rbox(19, 88, 50, 7, DEEP_BLUE, DEEP_BLUE)
ax.text(44, 91.5, "计算 q1、q2，叠加得到 q∩", ha="center", va="center",
        color="white", fontsize=26)

# 判断条件（左）与结果（右）
conds = [
    (78, "q∩ < min(q1, q2) ?"),
    (63, "q∩ < max(q1, q2) ?"),
    (48, "q∩ < q1 + q2 ?"),
    (33, "q∩ = q1 + q2 ?"),
]
results = [
    (78, "非线性减弱", GOLD),
    (63, "单因子减弱", GOLD),
    (48, "双因子增强", DEEP_BLUE),
    (33, "相互独立", GOLD),
]

cw, ch = 38, 8
cx = 7
for (y, qtext) in conds:
    rbox(cx, y - ch / 2, cw, ch, "white", DEEP_BLUE)
    ax.text(cx + cw / 2, y, qtext, ha="center", va="center",
            color=DEEP_BLUE, fontsize=25)

# 结果框
rw, rh = 30, 7.5
rx = 66
for (y, name, c) in results:
    rbox(rx, y - rh / 2, rw, rh, c, c)
    ax.text(rx + rw / 2, y, name, ha="center", va="center",
            color="white", fontsize=25)

# 起点到判断1
ax.annotate("", xy=(cx + cw / 2, 82), xytext=(44, 88),
            arrowprops=dict(arrowstyle="-|>", color=GOLD, lw=2.2))

# 判断之间的「否」纵向连线
ys = [78, 63, 48, 33]
for i in range(3):
    ax.annotate("", xy=(cx + cw / 2, ys[i + 1] + ch / 2),
                xytext=(cx + cw / 2, ys[i] - ch / 2),
                arrowprops=dict(arrowstyle="-|>", color=DEEP_BLUE, lw=2))
    ax.text(cx + cw / 2 - 3, (ys[i] + ys[i + 1]) / 2, "否",
            color=DEEP_BLUE, fontsize=25, ha="right", va="center")

# 每个判断的「是」横向箭头到结果
for y in ys:
    ax.annotate("", xy=(rx, y), xytext=(cx + cw, y),
                arrowprops=dict(arrowstyle="-|>", color=GOLD, lw=2))
    ax.text((cx + cw + rx) / 2, y + 1.6, "是", color=GOLD,
            fontsize=25, ha="center")

# 判断4「否」→ 非线性增强（底部）
rbox(22, 9, 44, 8, DEEP_BLUE, DEEP_BLUE)
ax.text(44, 13, "非线性增强", ha="center", va="center",
        color="white", fontsize=26)
ax.annotate("", xy=(44, 17), xytext=(cx + cw / 2, 29),
            arrowprops=dict(arrowstyle="-|>", color=DEEP_BLUE, lw=2))
ax.text(cx + cw / 2 - 3, 23, "否", color=DEEP_BLUE,
        fontsize=25, ha="right", va="center")

# 左侧提示
ax.text(3, 98, "按 min、max、q1+q2 三个参照量逐级比较", fontsize=25,
        color="#555555", ha="left")

out = r"D:\doubao_project\blog-lianxh\地理探测器系列\02-四大探测器\code\p2_fig3_flow.png"
plt.savefig(out, dpi=150, facecolor="white")
check_fonts(FIG_W, [26, 25, 25, 25, 25])
