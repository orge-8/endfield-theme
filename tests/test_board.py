"""麦麦观察首页覆盖与 0.4.0 六维变体

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


# ---------------------------------------------------------------- 麦麦观察首页覆盖

def test_preamble_board_tokens(module):
    """首页看板层 token 必须补齐：--board-*/--surface-*/--chat-* 全部 !important。

    反向验证：首页（ObservationHome）走独立 --board-* 层，此前只覆盖
    --color-* 导致「麦麦观察页没动」。删掉任一组覆盖即失败。
    """
    v = module.resolve("lime", "neutral", "compact")
    pre = module.build_preamble(v)
    for token in (
        "--board-module-radius:0px !important",
        "--board-module-shadow:none !important",
        "--board-number-font:",
        "--surface-radius:0px !important",
        "--surface-data-texture:none !important",
        "--list-selected-bg:var(--ef-accent) !important",
        "--chat-bubble-radius:0px !important",
        "--obs-heading-font:",
    ):
        assert token in pre, f"缺首页 token 覆盖 {token}"
    # 图表色：0.6.3（用户裁决「柱图统一成墨阶」）起深浅都取主题墨的合法颜色值。
    # 宿主把 --board-chart-1 直接当 fill/background 用，必须是完整颜色值（hex），
    # 不能是裸 HSL 三元组：0.6.2 前浅色写的 `0.0 0.0% 8.6%` 不合法，柱子回退成纯黑。
    light_block, dark_block = pre.split("html.dark{")
    assert "--board-chart-1:#161616 !important" in light_block, "浅色柱图取浅墨（合法 hex）"
    assert "--board-chart-1:#EDEDED !important" in dark_block, "深色柱图取浅墨 #EDEDED，不再用强调色黄"
    assert f"--board-chart-1:{v['accentHex']} !important" not in pre, \
        "柱图不得再取强调色"
    assert "--board-accent:var(--ef-ink) !important" in light_block, "浅色看板强调=墨"
    assert "--board-accent:var(--ef-accent) !important" in dark_block, "深色看板强调=强调色"


def test_css_board_home_parts():
    """首页部件皮肤：看板页签/代号/周期拨杆/输入条/桌宠/会话列表。"""
    css = theme_css()
    # 看板模块：直角细线 + 顶边粗墨页签（scaleX 0.14 → hover 伸开）
    assert "[data-board-module='true']::before" in css
    assert "scaleX(0.14)" in css
    # 英文代号：三风格统一显示 + // 前缀 + 宽体
    assert "[data-board-module-code='true']" in css
    assert "display: inline !important" in css or "display:inline!important" in css
    assert "content: '// '" in css or "content:'// '" in css
    # 周期拨杆 / 输入条 / 桌宠 / 会话列表（真机属性名，源码核对）
    for sel in (
        "[data-observation-period='true']",
        "[data-observation-period-thumb='true']",
        "[data-observation-composer='true']",
        "[data-desktop-pet-bubble='true']",
        "[data-conversation-item='true']",
    ):
        assert sel in css, f"缺首页部件选择器 {sel}"


def test_css_no_red_green_status():
    """状态色不用红绿：原生绿（hsl(152…)/#22c55e/--m-ok）不得残留为状态色。

    反向验证：ask 模式灯/发送键、图标轨描边、功能状态灯曾是绿色。
    """
    import re

    css = theme_css()
    # 只查声明区（注释里引用原生值作说明是允许的）
    decls = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    assert "hsl(152" not in decls, "ask 模式绿残留"
    assert "#22c55e" not in decls, "图标轨绿描边残留"
    assert "var(--m-ok)" not in decls, "不得引用移动端绿点变量"
    # 覆盖规则本身必须存在（方形 + 强调色）
    assert "[data-dashboard-shell='true'] [data-dashboard-feature-status-light='true']" in css
    assert "[data-observation-mode-lamp='true']" in css


def test_css_real_selectors_only():
    """选择器必须与 dashboard 1.10.8 真实属性一致，失效选择器不得残留。"""
    css = theme_css()
    for dead in (
        "data-sonner-toast",
        "data-radix-slider",
        "data-mobile-tab-bar",
        "data-slot='card'",
        "data-slot='input'",
        "data-radix-select-trigger",
    ):
        assert dead not in css, f"失效选择器残留：{dead}"
    for real in (
        "data-dashboard-toast='true'",
        "data-dashboard-slider-thumb='true'",
        "data-mobile-tabbar='true'",
        "data-dashboard-input='true'",
        "data-dashboard-select-trigger='true'",
    ):
        assert real in css, f"缺真实选择器：{real}"
    # 玻璃/循环装饰动画必须被压掉
    assert "backdrop-filter: none !important" in css
    assert ".animate-ping" in css and ".animate-bounce" in css
    assert ".m-glass" in css


def test_css_assets_exist_and_nonempty():
    css = theme_css()
    assert "clip-path" in css, "切角语法缺失"
    assert "prefers-reduced-motion" in css, "缺减少动态效果保护"
    assert "--ef-accent" in css
    fonts = (PLUGIN_DIR / "theme" / "fonts.css").read_text(encoding="utf-8")
    assert "font-stretch: 50% 125%" in fonts, "Saira 可变宽度轴声明缺失"


# ---------------------------------------------------------------- 0.4.0 六维变体

def test_resolve_six_dims_defaults(module):
    """新三维默认值=现状：0.3.0 用户升级后外观零变化。"""
    v = module.resolve("lime", "neutral", "compact")
    assert v["cut"] == "standard" and v["cutK"] == 1.0
    assert v["ground"] == "contours"
    assert v["motion"] == "full"
    # 默认切角数值：只剩卡片图标键 4px 一档（按钮 0.5.6 起直角）
    pre = module.build_preamble(v)
    assert "--ef-cut-action:4px" in pre
    assert "--ef-cut-btn" not in pre
    assert "--ef-cut-k" not in pre


def test_resolve_cut_scaling(module):
    """cut 三档缩放切角：tight ×0.6 / standard ×1 / wide ×1.6。"""
    tight = module.build_preamble(module.resolve("lime", "neutral", "compact", cut="tight"))
    wide = module.build_preamble(module.resolve("lime", "neutral", "compact", cut="wide"))
    assert "--ef-cut-action:2.4px" in tight
    assert "--ef-cut-action:6.4px" in wide


def test_resolve_invalid_new_dims_fall_back(module):
    # ground 用真正非法的值（0.6.1 起 dots 已是合法底纹，不能再当非法样本）
    v = module.resolve("lime", "neutral", "compact", cut="huge", ground="dotted", motion="wild")
    assert v["cut"] == "standard"
    assert v["ground"] == "contours"
    assert v["motion"] == "full"


def test_resolve_dots_ground_accepted(module):
    """0.6.1：dots 是合法底纹，解析后原样保留并写进 html 属性。"""
    v = module.resolve("lime", "neutral", "compact", ground="dots")
    assert v["ground"] == "dots"
    assert 'data-ef-ground="dots"' in module.variant_attrs(v)


def test_variant_attrs(module):
    """html 属性只带 ground/motion（cut 走 CSS 变量，不需要属性）。"""
    v = module.resolve("lime", "neutral", "compact", ground="grid", motion="calm")
    attrs = module.variant_attrs(v)
    assert 'data-ef-ground="grid"' in attrs
    assert 'data-ef-motion="calm"' in attrs
    assert "data-ef-cut" not in attrs


def test_css_ground_variants():
    """ground 五态：contours 默认 / grid 网格 / hatch 斜线纹 / dots 点阵一角 / plain 无。"""
    css = theme_css()
    assert "html[data-ef-ground='grid'] [data-observation-shell='true']::before" in css
    assert "html[data-ef-ground='hatch'] [data-observation-shell='true']::before" in css
    assert "html[data-ef-ground='dots'] [data-observation-shell='true']::before" in css
    assert "html[data-ef-ground='plain'] [data-observation-shell='true']::before" in css
    assert "3rem 3rem" in css, "grid 网格间距"
    assert "var(--ef-hatch)" in css, "hatch 斜线纹变量"
    # dots：只铺右下角一片（椭圆遮罩收口），不许铺满全屏
    dots = css.split("html[data-ef-ground='dots']")[1][:600]
    assert "radial-gradient" in dots and "13px 13px" in dots, "dots 应为 13px 点阵"
    assert "mask" in dots and "at 94% 82%" in dots, "dots 应收在右下角，不铺满全屏"
    assert "display: none" in css.split("data-ef-ground='plain'")[1][:200], "plain 应隐藏底纹"
    # hatch 变量由 preamble 提供
    from importlib import import_module
    ev = import_module("endfield_theme.et_variants")
    pre = ev.build_preamble(ev.resolve("lime", "neutral", "compact"))
    assert "--ef-hatch:repeating-linear-gradient(-45deg" in pre


def test_css_motion_calm():
    """motion=calm：压掉入场动画，保留退出与回应。"""
    css = theme_css()
    assert "html[data-ef-motion='calm'] [role='dialog'][data-state='open']" in css
    assert "html[data-ef-motion='calm'] [data-dashboard-toast='true'][data-state='open']" in css
    assert "html[data-ef-motion='calm'] [role='tabpanel'][data-state='active']" in css
    # calm 块只压 open/active（入场），不压 closed（退出）
    calm_block = css.split("html[data-ef-motion='calm']")[1].split("@media (prefers-reduced-motion: reduce)")[0]
    assert "data-state='closed'" not in calm_block, "calm 不应压退出动画"


def test_config_schema_six_dims(module):
    """配置页六开关中文化齐全（含新三维的 label/hint/choice 双语）。"""
    from maibot_sdk.config import generate_plugin_config_schema

    schema = generate_plugin_config_schema(module.EndfieldThemeConfig)
    fields = schema["sections"]["appearance"]["fields"]
    expected = {
        "cut": ("切角幅度", {"tight": "收紧（×0.6）", "standard": "标准（×1）", "wide": "放宽（×1.6）"}),
        "ground": ("背景纹理", {"contours": "曲线纹理", "grid": "网格", "hatch": "斜线底纹",
                                "dots": "点阵（右下角一片）", "plain": "无"}),
        "motion": ("动效", {"full": "全开", "calm": "平静"}),
    }
    for name, (label, choices) in expected.items():
        field = fields[name]
        assert field["label"] == label, f"{name} 标签未中文化"
        zh = field["i18n"]["zh-CN"]
        assert zh["label"] == label
        assert zh.get("hint"), f"{name} 缺 hint"
        for choice, text in choices.items():
            assert zh[f"choice:{choice}"] == text, f"{name}/{choice} 中文显示名不符"
            assert field["i18n"]["en-US"][f"choice:{choice}"], f"{name}/{choice} 缺英文对照"




def test_running_hero_is_half_height_marker_in_light():
    """「活动」运行状态大字在浅色下是**半高荧光笔**（0.6.2 用户裁决）。

    旧版（0.6.1 及以前）是整块垫黄 + 1px 墨内描边，用户真机反馈「不好看」：
    黄块撑满字高、那圈黑线让它像贴上去的标签，还压过同行的运行时长读数。
    0.6.2 改为黄只垫文字下半部（`left bottom / 100% 55%`），去掉描边。

    三条硬约束：
      1) 黄底上的字用 --ef-on-accent（恒 #161616），不能用 --ef-ink
         —— --ef-ink 在深色是 #EDEDED，拿它写「黄底取墨」就是白字压黄底（坑 #15）；
      2) 必须是**半高**（bottom 定位 + 55% 高度），不是整块填充；
      3) 不得有 1px 墨描边——字是墨色、黄只在字的下半部，形状靠字本身成立。

    反向验证：把 background 改回 `var(--ef-accent)`、或加回 box-shadow，本用例立刻红。
    """
    import re
    d = _decls()
    m = re.search(
        r"html:not\(\.dark\) \[data-observation-hero='running'\]\s*\{([^}]*)\}", d)
    assert m, "缺「活动」荧光笔的浅色规则"
    body = m.group(1)
    assert "var(--ef-accent)" in body, "「活动」应垫亮色"
    assert "left bottom / 100% 55%" in body, \
        "必须是半高荧光笔（bottom 定位 + 55% 高度），不是整块填充"
    assert "color: var(--ef-on-accent) !important" in body, \
        "黄底上的字必须用 --ef-on-accent（恒 #161616）"
    assert "color: var(--ef-ink)" not in body, \
        "黄底上的字不能用 --ef-ink：深色下是 #EDEDED，写在黄底上就是白字压黄底"
    assert "box-shadow" not in body, \
        "0.6.2 起去掉 1px 墨描边（用户：整块黄 + 黑线像贴纸）"
    # 深色不得垫黄：running 在深色是强调色文字，压黄底会变成黄字压黄底
    dark = re.search(r"html\.dark \[data-observation-hero='running'\]\s*\{([^}]*)\}", d)
    assert dark, "缺深色 running 规则"
    assert "background" not in dark.group(1), "深色不得垫黄底（会变成黄字压黄底）"
