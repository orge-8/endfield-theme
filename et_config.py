"""endfield-theme 配置模型（独立模块，避免 plugin.py 过长）。

六个外观开关：accent / paper / density / cut / ground / motion，
全部是 Literal 枚举，WebUI 配置页按枚举渲染下拉框。
0.5.0 起默认变体为 yellow/neutral/compact/standard/contours/full，取值统一
来自 et_variants.DEFAULTS（与 resolve 的非法值回退共用一处）；
已有 config.toml 中显式保存的 accent 值仍优先，不会被默认值覆盖。

WebUI 中文化约定（对照 SDK config.py 与 dashboard plugin-config.tsx 源码核实）：
- 字段标签：json_schema_extra 的 "label"（未声明时前端回退英文字段名）；
- 下拉选项显示名：json_schema_extra 的 "i18n"，键 "choice:<枚举值>"；
- 字段说明文字：前端只渲染 hint，不渲染 description，故说明放 "hint"；
- i18n locale 用 zh-CN / en-US（前端 getLocaleCandidates 对 zh/en 均兼容）。
配置值本身保持英文枚举（yellow/lime/...），与 et_variants.resolve 的键一致。
"""

from typing import Literal

from maibot_sdk import Field, PluginConfigBase

try:
    from .et_variants import DEFAULTS
except ImportError:  # 平铺加载兜底（真机 Runner 是包式加载）
    from et_variants import DEFAULTS

SUPPORTED_CONFIG_VERSION = "0.6.6"  # 与 _manifest.json 的 version 保持同步


class PluginSectionConfig(PluginConfigBase):
    """插件启用状态与配置版本。"""

    __ui_label__ = "插件"
    __ui_icon__ = "package"
    __ui_order__ = 0
    __ui_i18n__ = {
        "zh-CN": {"title": "插件", "description": "插件启用状态与配置版本。"},
        "en-US": {"title": "Plugin", "description": "Plugin enable state and config version."},
    }

    enabled: bool = Field(
        default=True,
        description="是否启用主题（关闭后移除注入，恢复官方外观）",
        json_schema_extra={
            "label": "启用主题",
            "hint": "关闭后移除注入，恢复官方外观",
            "i18n": {
                "zh-CN": {"label": "启用主题", "hint": "关闭后移除注入，恢复官方外观"},
                "en-US": {
                    "label": "Enable theme",
                    "hint": "Removes the injection and restores the official look when off",
                },
            },
        },
    )
    config_version: str = Field(
        default=SUPPORTED_CONFIG_VERSION,
        description="配置版本（与插件版本同步）",
        json_schema_extra={"hidden": True, "disabled": True},
    )


class AppearanceConfig(PluginConfigBase):
    """外观：六个开关决定主题变体。明暗两套跟随 WebUI 自身的深浅色设置。

    官方界面风格选「千禧 / 未来复古」时主题整体让位（界面回到官方原样），
    切回「现代」自动恢复，无需重启。
    """

    __ui_label__ = "外观"
    __ui_icon__ = "palette"
    __ui_order__ = 1
    __ui_i18n__ = {
        "zh-CN": {
            "title": "外观",
            "description": "六个开关决定外观。明暗跟随 WebUI 设置；官方风格选千禧/未来复古时本插件让位。",
        },
        "en-US": {
            "title": "Appearance",
            "description": "Six switches select the look. Light/dark follows the WebUI; this plugin yields under Millennium/Future-Retro styles.",
        },
    }

    accent: Literal["yellow", "lime", "ice", "amber"] = Field(
        default=DEFAULTS["accent"],
        description=(
            "亮色：yellow(标准黄 #FFFA00) / lime(青柠 #B8FF3D) / "
            "ice(冰蓝 #7DE6FF) / amber(琥珀 #FFB31F)。"
            "只用于当前位置、可点击内容与醒目提醒的填充"
        ),
        json_schema_extra={
            "label": "亮色",
            "hint": "只用于当前位置、可点击内容与醒目提醒的填充",
            "i18n": {
                "zh-CN": {
                    "label": "亮色",
                    "hint": "只用于当前位置、可点击内容与醒目提醒的填充",
                    "choice:yellow": "标准黄（#FFFA00）",
                    "choice:lime": "青柠（#B8FF3D）",
                    "choice:ice": "冰蓝（#7DE6FF）",
                    "choice:amber": "琥珀（#FFB31F）",
                },
                "en-US": {
                    "label": "Highlight",
                    "hint": "Fills only the current location, clickable items and alerts",
                    "choice:yellow": "Standard yellow (#FFFA00)",
                    "choice:lime": "Lime (#B8FF3D)",
                    "choice:ice": "Ice blue (#7DE6FF)",
                    "choice:amber": "Amber (#FFB31F)",
                },
            },
        },
    )
    paper: Literal["neutral", "warm", "cool"] = Field(
        default=DEFAULTS["paper"],
        description=(
            "底色：neutral(中性灰白) / warm(暖米色) / cool(冷青灰)。"
            "只影响背景、卡片底色、细线与浅灰填充，文字颜色不变"
        ),
        json_schema_extra={
            "label": "底色",
            "hint": "只影响背景、卡片底色、细线与浅灰填充，文字颜色不变",
            "i18n": {
                "zh-CN": {
                    "label": "底色",
                    "hint": "只影响背景、卡片底色、细线与浅灰填充，文字颜色不变",
                    "choice:neutral": "中性灰白",
                    "choice:warm": "暖米色",
                    "choice:cool": "冷青灰",
                },
                "en-US": {
                    "label": "Background",
                    "hint": "Affects backgrounds, card fills, hairlines and light fills only; text colour stays",
                    "choice:neutral": "Neutral gray-white",
                    "choice:warm": "Warm beige",
                    "choice:cool": "Cool gray-blue",
                },
            },
        },
    )
    density: Literal["compact", "standard", "roomy"] = Field(
        default=DEFAULTS["density"],
        description=(
            "密度：compact(紧凑 0.9375) / standard(标准 1) / roomy(宽松 1.0625)。"
            "同时缩放字号与间距，点击区域不小于 44px"
        ),
        json_schema_extra={
            "label": "密度",
            "hint": "同时缩放字号与间距，点击区域不小于 44px",
            "i18n": {
                "zh-CN": {
                    "label": "密度",
                    "hint": "同时缩放字号与间距，点击区域不小于 44px",
                    "choice:compact": "紧凑（0.9375）",
                    "choice:standard": "标准（1）",
                    "choice:roomy": "宽松（1.0625）",
                },
                "en-US": {
                    "label": "Density",
                    "hint": "Scales font sizes and spacing; hit targets stay >= 44px",
                    "choice:compact": "Compact (0.9375)",
                    "choice:standard": "Standard (1)",
                    "choice:roomy": "Roomy (1.0625)",
                },
            },
        },
    )


    cut: Literal["tight", "standard", "wide"] = Field(
        default=DEFAULTS["cut"],
        description=(
            "切角幅度：tight(收紧 ×0.6) / standard(标准 ×1) / wide(放宽 ×1.6)。"
            "只缩放带切角的小控件（按钮、卡片图标键），整行与整卡始终是直角"
        ),
        json_schema_extra={
            "label": "切角幅度",
            "hint": "只影响卡片标题条上的图标键；按钮与整行整卡一律直角",
            "i18n": {
                "zh-CN": {
                    "label": "切角幅度",
                    "hint": "只影响卡片标题条上的图标键；按钮与整行整卡一律直角",
                    "choice:tight": "收紧（×0.6）",
                    "choice:standard": "标准（×1）",
                    "choice:wide": "放宽（×1.6）",
                },
                "en-US": {
                    "label": "Corner cut",
                    "hint": "Only the card icon-key corner scales; buttons, rows and cards stay square",
                    "choice:tight": "Tight (×0.6)",
                    "choice:standard": "Standard (×1)",
                    "choice:wide": "Wide (×1.6)",
                },
            },
        },
    )
    ground: Literal["contours", "grid", "hatch", "dots", "plain"] = Field(
        default=DEFAULTS["ground"],
        description=(
            "背景纹理：contours(曲线纹理) / grid(网格) / hatch(斜线底纹) / "
            "dots(点阵，只铺右下角一片) / plain(无)。"
            "只铺在主区留白处，极淡，随明暗自动适配"
        ),
        json_schema_extra={
            "label": "背景纹理",
            "hint": "只铺在主区留白处，极淡，随明暗自动适配",
            "i18n": {
                "zh-CN": {
                    "label": "背景纹理",
                    "hint": "只铺在主区留白处，极淡，随明暗自动适配",
                    "choice:contours": "曲线纹理",
                    "choice:grid": "网格",
                    "choice:hatch": "斜线底纹",
                    "choice:dots": "点阵（右下角一片）",
                    "choice:plain": "无",
                },
                "en-US": {
                    "label": "Background texture",
                    "hint": "Faint texture in the main area margins only; follows light/dark",
                    "choice:contours": "Curved lines",
                    "choice:grid": "Grid",
                    "choice:hatch": "Diagonal hatch",
                    "choice:dots": "Dot matrix (one corner patch)",
                    "choice:plain": "None",
                },
            },
        },
    )
    motion: Literal["full", "calm"] = Field(
        default=DEFAULTS["motion"],
        description=(
            "动效：full(全开) / calm(平静：去掉打开页面/浮层的入场，"
            "保留回应操作与退出)。系统「减少动态效果」开启时两者都全静止"
        ),
        json_schema_extra={
            "label": "动效",
            "hint": "平静档去掉开页入场，保留回应操作与退出",
            "i18n": {
                "zh-CN": {
                    "label": "动效",
                    "hint": "平静档去掉开页入场，保留回应操作与退出",
                    "choice:full": "全开",
                    "choice:calm": "平静",
                },
                "en-US": {
                    "label": "Motion",
                    "hint": "Calm drops open-page entrances; responses and exits stay",
                    "choice:full": "Full",
                    "choice:calm": "Calm",
                },
            },
        },
    )


class EndfieldThemeConfig(PluginConfigBase):
    plugin: PluginSectionConfig = Field(default_factory=PluginSectionConfig)
    appearance: AppearanceConfig = Field(default_factory=AppearanceConfig)
