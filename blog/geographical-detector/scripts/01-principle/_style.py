import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# 统一配色：深海蓝 + 深金黄
DEEP_BLUE = "#0F3D5C"
GOLD = "#C99A2E"
LIGHT_GOLD = "#F0E0B0"
LIGHT_BLUE = "#B8CCDC"
GRAY = "#E6E6E6"
INK = "#1A1A1A"


def setup():
    """统一衬线字体：中文宋体，英文数字同为衬线。"""
    plt.rcParams["font.family"] = "serif"
    plt.rcParams["font.serif"] = ["SimSun"]
    plt.rcParams["axes.unicode_minus"] = False


def required_size(fig_width, disp=600):
    """达到 9 pt 显示字高所需的最小字号。

    汉字墨迹高度约为 em 的 0.9。显示墨迹 = 0.0125 × F × 显示宽 / 图宽，
    令其 ≥12 px，得 F >= 960 × 图宽 / 显示宽；600 档即 F >= 1.6 × 图宽。
    """
    return 960 * fig_width / disp


def check_fonts(fig_width, fontsizes, disp=600):
    """核对图中所有文字字号是否达到 9 pt 下限。"""
    need = required_size(fig_width, disp)
    mn = min(fontsizes)
    ok = mn >= need
    print(f"图宽 {fig_width} 英寸、显示宽 {disp}：需 ≥{need:.1f}pt，"
          f"实际最小 {mn}pt，达标: {ok}")
    return ok


def report(path):
    """报告图片已生成。"""
    print(f"已生成 {path}")
