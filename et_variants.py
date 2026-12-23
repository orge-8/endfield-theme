"""endfield-theme 变体定义：六个维度的取值表。

accent / paper / density / cut / ground / motion，对齐 endfield-ui-skill
references/variation.md 的六维变体。0.5.0 起默认变体为
yellow/neutral/compact/standard/contours/full；已有显式配置保持原值。

数值来源：终末地风格设计语言（参考 endfield-ui-skill 的公开设计规则，
CSS 全部自行重写）。颜色为 sRGB hex；HSL 三元组供 dashboard 的
hsl(var(--color-*)) 消费管线使用。
"""

# 强调色：只做填充，上面的字用墨色（对比度均 >= 10:1）
# text：同色相压暗的「能写字 / 画线」版本，浅色纸面上 4.63~4.67:1（三种纸色 × 板面全部达标）。
#   0.6.1 登记时一处不用；**0.6.5 起按用户裁决只给 §18b 更新提示的浅色描边用**
#   （升级角标 / 市场丝带 / 详情徽章的 1px 边），不得当文字色：浅色下所有该带颜色的字
#   一律取墨（0.5.6 真机：插件页一页 1268 个黄字，与「强调色只做填充」直接冲突）。
ACCENTS = {
    "yellow": {"hex": "#FFFA00", "hsl": "59.6 100% 50%", "text": "#747100"},
    "lime": {"hex": "#B8FF3D", "hsl": "82.3 100% 62%", "text": "#4E7A00"},
    "ice": {"hex": "#7DE6FF", "hsl": "191.9 100% 74.5%", "text": "#007895"},
    "amber": {"hex": "#FFB31F", "hsl": "39.6 100% 56.1%", "text": "#966300"},
}

# 纸色：只动 paper/panel/rule/chip 四项，ink/ink2 不变
PAPERS = {
    "neutral": {
        "light": {"paper": "#F4F4F2", "panel": "#FFFFFF", "rule": "#D9D9D6", "chip": "#E4E4E0"},
        "dark": {"paper": "#191919", "panel": "#222222", "rule": "#353535", "chip": "#2E2E2E"},
    },
    "warm": {
        "light": {"paper": "#F3F1EA", "panel": "#FFFEFA", "rule": "#DCD8CC", "chip": "#E7E3D8"},
        "dark": {"paper": "#1B1A17", "panel": "#24221E", "rule": "#38352F", "chip": "#302D28"},
    },
    "cool": {
        "light": {"paper": "#F0F3F5", "panel": "#FFFFFF", "rule": "#D3DADF", "chip": "#E0E6EA"},
        "dark": {"paper": "#171A1C", "panel": "#1F2326", "rule": "#323A3F", "chip": "#2A3034"},
    },
}

# 六个维度的默认取值：配置模型（et_config）与 resolve 的非法值回退共用此表，
# 改默认值只改这里一处。
DEFAULTS = {
    "accent": "yellow",
    "paper": "neutral",
    "density": "compact",
    "cut": "standard",
    "ground": "contours",
    "motion": "full",
}

DENSITIES = {"compact": 0.9375, "standard": 1.0, "roomy": 1.0625}

# 切角幅度：所有切角一起缩放，含义不变（skill variation.md）
CUTS = {"tight": 0.6, "standard": 1.0, "wide": 1.6}

# 底纹：contours 等高线（默认）/ grid 网格 / hatch 斜线纹 / dots 点阵一角 / plain 无
# dots 只铺右下角一片椭圆，不铺满全屏（skill components.md：整屏点阵是反例）。
GROUNDS = ("contours", "grid", "hatch", "dots", "plain")

# 动效：full 全开（默认）/ calm 去掉开页入场，保留回应操作与进出
MOTIONS = ("full", "calm")

# 不随变体走的固定色
INK_LIGHT = "#161616"
INK2_LIGHT = "#5C5C5C"
INK_DARK = "#EDEDED"
INK2_DARK = "#A3A3A3"
DANGER_LIGHT = "#B3261E"
DANGER_DARK = "#FF8A7A"
COMMAND_BAR = "#161616"  # 命令栏两套主题恒深色

# 进度蓝：固定功能色，不随变体换色，只表示「进行中」的大数字 / 进度分数 / 瞄准图形。
# **本插件一处都不用**（0.6.1 核宿主 1.10.8 源码后登记）：dashboard 是运维控制台，
# 13 处 data-board-number 全是累计值或静态读数（运行时长、请求数、花费、磁盘占用、
# 缓存命中率、机器人总数），没有一个是「进行中」；「运行中 2」是状态计数而非进度，
# 用蓝染它等于把进度色当状态色。构建/上传进度在 dashboard 里是进度条（保持强调色）。
# 登记是为了宿主将来加进度分数时不必自己发明——浅色小字用压深档 INFO_INK（4.55:1）。
INFO = "#0092DC"
INFO_INK = "#0075B3"

# 浅色下图表系列用的墨阶（--color-chart-1..5 只接受 HSL 三元组，不能带透明度，
# 所以这里写定值；对应墨 100% / 72% / 46% / 26% / 12%）。
# 宿主把 --stats-series-N 定义成 hsl(var(--color-chart-N))，series-5..7 还是
# color-chart-1/2/3 的 50% 透明版——只改页面上的 --stats-series-* 会漏掉
# 第 5 个以后的模型，真机「mimo-v2.5 前面那个小黄方」就是 series-5 漏网。
CHART_LIGHT = ("#161616", "#4E4E4E", "#8A8A8A", "#B9B9B9", "#D9D9D9")
# 深色下图表系列用的墨阶（0.6.3 用户裁决「柱图统一成墨阶」）：与浅色同一套
# 100 / 72 / 46 / 26 / 12 思路，只是换成浅墨 #EDEDED 在深纸上的阶梯。
# 深色默认图是强调色黄柱（上一版 chart-1 = 强调色），和浅色的墨阶柱读起来
# 不像同一套设计；改成墨阶后两套主题只差亮度，黄只留给填充类强调块。
CHART_DARK = ("#EDEDED", "#C2C2C2", "#969696", "#6E6E6E", "#4D4D4D")


def hex_to_hsl(hex_color: str) -> str:
    """#RRGGBB -> 'H S% L%'（dashboard 色彩管线的 HSL 三元组格式）。"""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        hue = sat = 0.0
    else:
        d = mx - mn
        sat = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
        if mx == r:
            hue = (g - b) / d + (6 if g < b else 0)
        elif mx == g:
            hue = (b - r) / d + 2
        else:
            hue = (r - g) / d + 4
        hue /= 6
    return f"{hue * 360:.1f} {sat * 100:.1f}% {l * 100:.1f}%"


def resolve(accent: str, paper: str, density: str,
            cut: str = DEFAULTS["cut"], ground: str = DEFAULTS["ground"],
            motion: str = DEFAULTS["motion"]) -> dict:
    """把六个开关解析成完整变体字典；非法值回退 DEFAULTS。"""
    accent = accent if accent in ACCENTS else DEFAULTS["accent"]
    paper = paper if paper in PAPERS else DEFAULTS["paper"]
    density = density if density in DENSITIES else DEFAULTS["density"]
    cut = cut if cut in CUTS else DEFAULTS["cut"]
    ground = ground if ground in GROUNDS else DEFAULTS["ground"]
    motion = motion if motion in MOTIONS else DEFAULTS["motion"]
    return {
        "accent": accent,
        "paper": paper,
        "density": density,
        "cut": cut,
        "ground": ground,
        "motion": motion,
        "accentHex": ACCENTS[accent]["hex"],
        "accentHsl": ACCENTS[accent]["hsl"],
        "accentText": ACCENTS[accent]["text"],
        "scale": DENSITIES[density],
        "cutK": CUTS[cut],
        "light": dict(PAPERS[paper]["light"]),
        "dark": dict(PAPERS[paper]["dark"]),
    }


def variant_attrs(variant: dict) -> str:
    """html 标签上的变体属性（ground/motion 由 CSS 按属性选择器消费）。

    由 plugin.py 注入时写到 <html> 上；让位层不影响这两个属性本身。
    """
    return (
        f' data-ef-ground="{variant["ground"]}"'
        f' data-ef-motion="{variant["motion"]}"'
    )


# build_preamble 搬到 et_preamble.py（0.6.3 文件体积整改，避免超 20 KB 门禁）。
# 这里用模块级 __getattr__ 懒加载再导出，保持调用方（plugin.py / 测试）的
# `from et_variants import build_preamble` 不变，同时避免与 et_preamble 循环导入
# （et_preamble 顶部要 import 本模块的常量）。
def __getattr__(name: str):
    if name == "build_preamble":
        try:
            from .et_preamble import build_preamble as _bp
        except ImportError:  # 平铺加载兜底
            from et_preamble import build_preamble as _bp
        return _bp
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
