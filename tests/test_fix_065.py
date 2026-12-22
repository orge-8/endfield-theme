"""0.6.5 真机截图三项修复：错误提示条白字 / 深色按钮转圈 / 升级提示不显眼

三项都源自同一类根因：主题规则接管了底色或颜色的一半，另一半还留在宿主语义里。
- 报错 toast：背景刷成白板，文字仍是宿主 text-destructive-foreground（白）→ 白压白；
- 深色主按钮：底是浅墨 #EDEDED，通用深色转圈规则把 Loader2 染成黄 #FFFA00；
- 升级提示：宿主的 bg-yellow / bg-orange 角标被 §18(a) 状态色清零刷成 --ef-chip 灰块。
每条断言都配了反面对照（旧实现/旧颜色组合的对比度），改回旧实现即变红。
"""

from __future__ import annotations

import re

from _util import *  # noqa: F401,F403


# ---------------------------------------------------------------- 1. toast

def test_toast_text_is_ink_on_panel_both_modes():
    """提示条必须显式把字色压回墨：报错 toast 的 text-destructive-foreground 是白色。"""
    d = _decls()
    m = re.search(
        r"\[data-dashboard-toast='true'\], \.toast, \[role='status'\]\[data-state\]\s*\{([^}]*)\}", d
    )
    assert m, "缺提示条基础规则"
    assert "color: var(--ef-ink) !important" in m.group(1), "提示条未接管文字色（浅色报错态会白压白）"
    ratio, _ = _color_tools()
    # 反面对照：白字压白板完全不可读；修复后两套配色均 ≥ 4.5
    assert ratio("#FFFFFF", "#FFFFFF") < 1.2
    assert ratio("#161616", "#FFFFFF") >= 4.5
    assert ratio("#EDEDED", "#222222") >= 4.5


def test_toast_progress_bar_follows_flag_and_never_red():
    """toast 底部倒计时条与左竖旗同色：浅色墨 / 深色强调色，报错态不再剩红条。"""
    d = _decls()
    light = re.search(
        r"\[data-dashboard-toast='true'\] \[data-dashboard-toast-progress='true'\],\s*"
        r"\[role='status'\]\[data-state\] \[data-dashboard-toast-progress='true'\]\s*\{([^}]*)\}", d
    )
    assert light, "缺提示条进度条浅色规则"
    assert "background: var(--ef-ink) !important" in light.group(1)
    dark = re.search(
        r"html\.dark \[data-dashboard-toast='true'\] \[data-dashboard-toast-progress='true'\],\s*"
        r"html\.dark \[role='status'\]\[data-state\] \[data-dashboard-toast-progress='true'\]\s*\{([^}]*)\}",
        d,
    )
    assert dark, "缺提示条进度条深色规则"
    assert "background: var(--ef-accent) !important" in dark.group(1)
    assert "--ef-danger" not in light.group(1) and "--ef-danger" not in dark.group(1), (
        "报错提示条进度条不得再用红色"
    )
    ratio, _ = _color_tools()
    assert ratio("#161616", "#FFFFFF") >= 3
    assert ratio("#FFFA00", "#222222") >= 3


# ---------------------------------------------------------------- 2. 按钮转圈

def test_button_spinner_inherits_button_text_color():
    """按钮里的 svg.animate-spin 跟随按钮文字色，不再在深色下被染黄。"""
    d = _decls()
    m = re.search(
        r"\.dashboard-button svg\.animate-spin,\s*html\.dark \.dashboard-button svg\.animate-spin\s*\{([^}]*)\}",
        d,
    )
    assert m, "缺按钮内转圈继承规则"
    assert "color: inherit !important" in m.group(1)
    # 旧实现：深色通用规则把转圈染成黄，压浅墨主按钮 1.06:1、压禁用中灰 ~3.24:1
    ratio, mix = _color_tools()
    dim_bg = mix("#EDEDED", 0.5, "#222222")
    assert ratio("#FFFA00", "#EDEDED") < 1.2, "反面对照失效"
    assert ratio("#FFFA00", dim_bg) < 3.5, "反面对照失效"
    # 继承后：深色主按钮墨字压浅墨底 15:1 量级；禁用 50% 合成后仍 ≥ 3（图形门槛）
    assert ratio("#191919", "#EDEDED") >= 3
    dim_fg = mix("#191919", 0.5, "#222222")
    assert ratio(dim_fg, dim_bg) >= 3


def test_dark_destructive_foreground_and_button_use_ink(module):
    """深色删除红 #FF8A7A 是浅底：token 与按钮前景都改墨（7.9:1），浅色保持白字。"""
    pre = module.build_preamble(module.resolve("yellow", "neutral", "compact"))
    light_block, dark_block = pre.split("html.dark{", 1)
    assert "--color-destructive-foreground:0 0% 100% !important" in light_block
    assert "--color-destructive-foreground:0.0 0.0% 8.6% !important" in dark_block, (
        "深色 token 未改墨：Badge destructive（不兼容/已禁用）会继续白压鲑红"
    )
    d = _decls()
    dark_btn = re.search(r"html\.dark \.dashboard-button--destructive\s*\{([^}]*)\}", d)
    assert dark_btn and "color: var(--ef-on-accent) !important" in dark_btn.group(1)
    base_btn = re.search(r"(?<!dark )\.dashboard-button--destructive\s*\{([^}]*)\}", d)
    assert base_btn and "color: #FFFFFF !important" in base_btn.group(1)
    ratio, _ = _color_tools()
    assert ratio("#161616", "#FF8A7A") >= 4.5
    assert ratio("#FFFFFF", "#FF8A7A") < 3, "反面对照失效：旧深色白字本应不达标"
    assert ratio("#FFFFFF", "#B3261E") >= 4.5


# ---------------------------------------------------------------- 3. 升级提示

def test_plugin_update_badge_restored_to_accent():
    """插件管理页升级键右上角的小方块：强调色填充 + 浅色 1px 墨边，保留宿主挖孔光圈。"""
    d = _decls()
    blanket_pos = d.index("[class*='bg-yellow-']")
    m = re.search(
        r"\[data-plugin-update-button='true'\] > span\[class\*='bg-yellow-'\]\s*\{([^}]*)\}", d
    )
    assert m, "缺升级角标恢复规则"
    assert "background-color: var(--ef-accent) !important" in m.group(1)
    assert "color: var(--ef-on-accent) !important" in m.group(1)
    assert d.index("[data-plugin-update-button='true'] > span[class*='bg-yellow-']") > blanket_pos, (
        "恢复规则必须写在 §18(a) 状态色清零之后"
    )
    light = re.search(
        r"html:not\(\.dark\) \[data-plugin-update-button='true'\] > span\[class\*='bg-yellow-'\]\s*\{([^}]*)\}",
        d,
    )
    assert light and "border: 1px solid var(--ef-ink)" in light.group(1), "浅色下角标缺墨边"
    assert not re.search(r"html\.dark \[data-plugin-update-button='true'\]", d), "深色黄块已有边，不描墨"
    ratio, _ = _color_tools()
    assert ratio("#FFFA00", "#E4E4E0") < 1.5, "反面对照失效：无边框的黄角标压浅灰按钮本应没边"
    assert ratio("#161616", "#FFFA00") >= 4.5
    assert ratio("#FFFA00", "#2E2E2E") >= 3


def test_market_ribbon_and_detail_badge_unified():
    """插件市场卡「可更新」丝带 + 详情页「可更新」徽章：与角标同一套黄底墨字。"""
    d = _decls()
    ribbon = re.search(r"span\[data-plugin-update-ribbon='true'\]\s*\{([^}]*)\}", d)
    assert ribbon, "缺市场卡可更新丝带规则"
    assert "background-color: var(--ef-accent) !important" in ribbon.group(1)
    assert "color: var(--ef-on-accent) !important" in ribbon.group(1)
    ribbon_edge = re.search(r"html:not\(\.dark\) span\[data-plugin-update-ribbon='true'\]\s*\{([^}]*)\}", d)
    assert ribbon_edge and "inset 0 0 0 1px var(--ef-ink)" in ribbon_edge.group(1)

    badge = re.search(
        r"\[data-dashboard-badge='true'\]\[class\*='border-orange-500'\]\[class\*='text-orange-500'\]\s*\{([^}]*)\}",
        d,
    )
    assert badge, "缺详情页可更新徽章规则"
    assert "background-color: var(--ef-accent) !important" in badge.group(1)
    assert "color: var(--ef-on-accent) !important" in badge.group(1)
    assert "border-color: var(--ef-accent) !important" in badge.group(1)
    badge_edge = re.search(
        r"html:not\(\.dark\) \[data-dashboard-badge='true'\]\[class\*='border-orange-500'\]"
        r"\[class\*='text-orange-500'\]\s*\{([^}]*)\}",
        d,
    )
    assert badge_edge and "border-color: var(--ef-ink) !important" in badge_edge.group(1)


def test_sidebar_self_update_dot_restored():
    """侧栏「本体可更新」提示点：同一 bg-yellow 根因，恢复强调色 + 墨圈。"""
    d = _decls()
    m = re.search(
        r"\[data-observation-sidebar='true'\] button > span\[aria-hidden='true'\]\[class\*='bg-yellow-'\]\s*\{([^}]*)\}",
        d,
    )
    assert m, "缺侧栏本体更新点规则"
    assert "background-color: var(--ef-accent) !important" in m.group(1)
    assert "border-color: var(--ef-ink) !important" in m.group(1)
