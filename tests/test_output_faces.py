"""其他输出面：强制色（forced-colors）与打印（print）降级 —— theme/parts/75-output-faces.css

skill outputs.md 的核心立场：**颜色是唯一的区别时，换个输出面就没有区别了。**
补法不是加颜色，是给一个非颜色的备份（描边、字重、形状、文字）。

两条最容易漏的：
1. 强制色会去掉 background，但**不会去掉 color** → 「墨底浅字」的块会变成浅字落白底；
2. 打印默认不勾「背景图形」→ background 一律不印、color 照印 → 墨底白字印成白底白字。

反向验证：把任一处降级删掉，本文件对应用例必须变红。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403
from test_flavor_light import _rules  # 复用同一套规则解析（选择器 / 声明体 / 所在 at-rule）


def _ctx(css: str, prefix: str):
    """取某个 at-rule 里的全部规则。"""
    return [(h, b) for h, b, c in _rules(css) if c.startswith(prefix)]


def _body_of(rules, needle: str) -> str:
    """该输出面里、选择器含 needle 的**全部**规则的声明体拼起来。

    同一个选择器会在同一个输出面里出现多次（补边 / 改字色 / 加重描边各一条），
    只取第一条会断言到别的组上，所以这里拼起来再查。
    """
    hits = [b for h, b in rules if needle in h]
    assert hits, f"该输出面里找不到 {needle}"
    return "\n".join(hits)


# ---------------------------------------------------------------- 强制色

def test_forced_colors_turns_textures_off():
    """质感全关：等高线、斜线纹、骨架底纹在强制色下只剩一片灰泥。"""
    rules = _ctx(theme_css(), "@media (forced-colors")
    assert rules, "缺 forced-colors 段"
    body = _body_of(rules, "[data-observation-shell='true']::before")
    assert "background-image: none !important" in body
    # 斜线纹带子与骨架也要关
    assert "background-image: none !important" in _body_of(rules, "[data-board-module-label='true']::after")


def test_forced_colors_gives_fill_blocks_an_edge():
    """靠填充成块的件：底色被系统接管，补一条内描边（outline 不占布局）。"""
    rules = _ctx(theme_css(), "@media (forced-colors")
    body = _body_of(rules, "[data-board-badge='true']")
    assert "outline: 1px solid CanvasText" in body
    assert "outline-offset: -1px" in body, "内描边不能占布局"
    # 当前位置件也在补边名单里
    assert "outline: 1px solid CanvasText" in _body_of(
        rules, "[data-observation-key='true'][data-active='true']")


def test_forced_colors_fixes_ink_on_light_text():
    """墨底浅字：字色保留而底消失 → 必须显式改成 CanvasText，否则整块看不见。"""
    rules = _ctx(theme_css(), "@media (forced-colors")
    body = _body_of(rules, ".dashboard-button--default")
    assert "color: CanvasText !important" in body
    assert "background-color: Canvas !important" in body
    # 恒深色命令栏同理：里面的浅字在强制色下会落白底
    assert "color: CanvasText !important" in _body_of(rules, "[data-observation-sidebar='true']")


def test_forced_colors_current_uses_highlight():
    """当前位置 / 选中 / 开启不再靠黄块：系统高亮描边 + 字重 800。"""
    rules = _ctx(theme_css(), "@media (forced-colors")
    body = _body_of(rules, "[data-dashboard-list-item='true'][data-selected='true']")
    assert "outline: 2px solid Highlight !important" in body
    assert "font-weight: 800 !important" in body


def test_forced_colors_checked_controls_use_highlight_fill():
    """开关 / 勾选 / 单选的开态靠填充区分，底色被接管后两态会一模一样 → 开态用系统高亮填充。"""
    rules = _ctx(theme_css(), "@media (forced-colors")
    body = _body_of(rules, "[role='switch'][data-state='checked']")
    assert "background-color: Highlight !important" in body


def test_forced_colors_delete_is_heaviest_edge():
    """删除用最重的一档描边（3px），不和「当前」混淆。"""
    rules = _ctx(theme_css(), "@media (forced-colors")
    assert "outline: 3px solid CanvasText !important" in _body_of(rules, ".dashboard-button--destructive")


def test_forced_colors_skeleton_and_bars_get_geometry():
    """骨架屏变虚线框；柱图的 fill 被接管后补描边，柱高本身就是读数。"""
    rules = _ctx(theme_css(), "@media (forced-colors")
    assert "outline: 1px dashed CanvasText" in _body_of(rules, ".animate-pulse.bg-muted")
    bars = _body_of(rules, ".recharts-bar-rectangle path")
    assert "stroke: CanvasText !important" in bars
    assert "stroke-width: 1px !important" in bars
    # 悬停光标带必须排除，否则整列会被描成实心框
    assert ":not(.recharts-tooltip-cursor)" in " ".join(h for h, _ in rules)


# ---------------------------------------------------------------- 打印

def test_print_switches_paper_and_ink():
    """换纸：深色主题不能直接打（纸 #191919 + 墨 #EDEDED = 黑页）。统一改变量。"""
    rules = _ctx(theme_css(), "@media print")
    assert rules, "缺 print 段"
    body = _body_of(rules, "html.dark")
    for token in (
        "--ef-paper: #fff !important",
        "--ef-panel: #fff !important",
        "--ef-ink: #000 !important",
        "--ef-accent: #fff !important",
        "--ef-danger: #8A1C14 !important",
        "--color-foreground: 0 0% 0% !important",
        "--color-background: 0 0% 100% !important",
    ):
        assert token in body, f"打印换纸缺 {token}"


def test_print_hides_navigation_and_overlays():
    """屏幕上的导航与浮层不上纸：纸上没有「当前在哪一页」这回事。"""
    rules = _ctx(theme_css(), "@media print")
    body = _body_of(rules, "[data-observation-sidebar='true']")
    assert "display: none !important" in body
    for sel in ("[data-dashboard-toast='true']", "[role='dialog']"):
        assert "display: none !important" in _body_of(rules, sel), f"{sel} 应在打印时隐藏"


def test_print_flips_ink_on_white_text():
    """墨底白字成对翻转：底不印、字照印，不翻就是白底白字整块消失。"""
    rules = _ctx(theme_css(), "@media print")
    body = _body_of(rules, ".dashboard-button--default")
    assert "background: none !important" in body
    assert "color: #000 !important" in body


def test_print_current_and_delete_three_levels():
    """纸上同样是三级阶梯：普通 1px、当前位置 2px + 800、删除 3px + 深一档红字。"""
    rules = _ctx(theme_css(), "@media print")
    current = _body_of(rules, "[data-dashboard-list-item='true'][data-selected='true']")
    assert "outline: 2px solid #000 !important" in current
    assert "font-weight: 800 !important" in current
    delete = _body_of(rules, ".dashboard-button--destructive")
    assert "outline: 3px solid #000 !important" in delete
    assert "color: #8A1C14 !important" in delete, "彩色打印还是红，黑白打印是一块深色"
    # 普通块是 1px
    assert "outline: 1px solid #000" in _body_of(rules, "[data-board-badge='true']")


def test_print_keeps_readouts_with_geometry_backup():
    """靠填充的读数：先请求保留颜色（print-color-adjust），再给几何备份。"""
    rules = _ctx(theme_css(), "@media print")
    body = _body_of(rules, "[data-dashboard-progress-indicator='true']")
    assert "print-color-adjust: exact" in body
    assert "-webkit-print-color-adjust: exact" in body
    bars = _body_of(rules, ".recharts-bar-rectangle path")
    assert "stroke: #000 !important" in bars, "颜色全丢时柱高本身就是读数"


def test_print_page_breaks():
    """断页：标题不落页底，记录行 / 看板不从中间断开。"""
    rules = _ctx(theme_css(), "@media print")
    assert "break-after: avoid" in _body_of(rules, "h1")
    assert "break-inside: avoid" in _body_of(rules, "[data-board-module='true']")


def test_print_textures_are_off():
    """等高线整块去掉，斜线纹退成几何（背景图不印）。"""
    rules = _ctx(theme_css(), "@media print")
    assert "display: none !important" in _body_of(rules, "[data-observation-shell='true']::before")
    assert "background-image: none !important" in _body_of(
        rules, "[data-board-module-label='true']::after")
