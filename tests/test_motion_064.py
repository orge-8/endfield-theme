"""0.6.4 动效清单补全（endfield-ui `references/motion.md` 剩余 7 项，全纯 CSS）。

① 主按钮悬停亮边扫过（仅主按钮）
② 全按钮按压缩放（100ms）
③ 标题三色条扫过（600ms ease，原点左）
④ 看板模块通电错峰（520ms mech，初始 120ms、每块 100ms，封顶 ≤ sequenceMax 1000ms）
⑤ 列表逐行亮起（320ms snap，行间 38ms，仅前 8 行错峰）
⑥ 未知进度条黄格横走（1200ms steps(24) infinite）
⑦ 「活动」半高荧光笔从左划出（420ms mech，晚 420ms）

calm 档：压掉挂载即播的入场（③④⑤⑦），保留操作回应（①②）与加载类（⑥）。
每条断言都对应一处可退回的写法，改回去本文件必须变红。
"""

from __future__ import annotations

import re

from _util import *  # noqa: F401,F403


# ---------------------------------------------------------------- ① 亮边扫过

def test_primary_button_edge_sweep_only_primary():
    """主按钮 ::after 是一条 3px 竖线；悬停才播 ef-edge 300ms mech。

    层级必须 z-index:-1（与 ::before 同级、树序在后 → 黄层之上、裸文字之下）；
    写 0 会重复 0.5.6 事故（定位伪元素盖住文本节点）。
    """
    d = _decls()
    rule = re.search(r"\.dashboard-button--default::after\s*\{([^}]*)\}", d)
    assert rule, "缺主按钮 ::after 亮边层"
    body = rule.group(1)
    assert "left / 3px 100% no-repeat" in body, "亮边应是 3px 竖线"
    assert "var(--ef-on-accent)" in body, "黄底上的亮边取 --ef-on-accent"
    assert "z-index: -1" in body, "::after 必须 z-index:-1，否则扫过时线会穿字"
    assert "opacity: 0" in body, "平时不可见"
    hover = re.search(
        r"@media \(hover: hover\)\s*\{\s*"
        r"\.dashboard-button--default:not\(:disabled\):not\(\[aria-disabled='true'\]\):hover::after"
        r"\s*\{([^}]*)\}", d)
    assert hover, "缺悬停播 ef-edge 的规则（且只在有悬停设备播）"
    assert "animation: ef-edge 300ms var(--ef-mech)" in hover.group(1)
    kf = re.search(r"@keyframes ef-edge\s*\{([\s\S]*?)\n\}", d)
    assert kf, "缺 ef-edge 关键帧"
    assert "translateX(100%)" in kf.group(1) and "opacity: 0" in kf.group(1)
    # 只主按钮：次/轮廓/幽灵按钮不得有 ::after 亮边
    for other in ("--secondary", "--outline", "--ghost"):
        assert f".dashboard-button{other}::after" not in d, f"{other} 不该有亮边扫过"


# ---------------------------------------------------------------- ② 按下

def test_press_sinks_all_buttons_but_absolute_icons():
    """全按钮按下：下沉 1px + 缩 1.5%，100ms 无曲线；排除宿主 absolute 图标键。"""
    d = _decls()
    base = re.search(r"(?<![\w-])\.dashboard-button\s*\{([^}]*)\}", d)
    assert base, "缺 .dashboard-button 基础规则"
    assert "transition: color 100ms var(--ef-ease), transform 100ms" in base.group(1), (
        "基础按钮的 transform 过渡应为 100ms（无曲线）"
    )
    press = re.search(
        r"\.dashboard-button:not\(\.absolute\):not\(:disabled\):not\(\[aria-disabled='true'\]\):active"
        r"\s*\{([^}]*)\}", d)
    assert press, "缺按钮按下规则"
    assert "transform: translateY(1px) scale(0.985) !important" in press.group(1), (
        "按下应是 skill 的 1px / .985"
    )
    # 排除宿主 absolute 图标键（否则按下瞬间另起包含块，输入框里的 ✕ 会跳位）
    assert ":not(.absolute)" in d


# ---------------------------------------------------------------- ③ 三色条扫过

def test_title_tricolor_sweep():
    """标题下三色条从原点左展开：ef-sweep 600ms ease（挂载即播，calm 压掉）。"""
    d = _decls()
    kf = re.search(r"@keyframes ef-sweep\s*\{([\s\S]*?)\n\}", d)
    assert kf, "缺 ef-sweep 关键帧"
    assert "scaleX(0)" in kf.group(1) and "scaleX(1)" in kf.group(1)
    rule = re.search(
        r"\[data-dashboard-main='true'\] h1:not\(\.sr-only\):not\(\[class\*='150px'\]\)::after"
        r"\s*\{\s*transform-origin: left;\s*animation: ef-sweep 600ms var\(--ef-ease\) both;\s*\}", d)
    assert rule, "缺三色条扫过规则（原点左、600ms ease，排除 404 的 150px）"


# ---------------------------------------------------------------- ④ 看板通电

def test_board_modules_power_on_with_stagger():
    """看板模块挂载通电：520ms mech backwards，初始 120ms、每块 100ms（封顶 ≤ 1000ms）。"""
    d = _decls()
    rule = re.search(
        r"\[data-board-grid='true'\] > \[data-board-module='true'\]"
        r":not\(\[data-editing='true'\]\):not\(\[data-dragging='true'\]\)\s*\{([^}]*)\}", d)
    assert rule, "缺看板模块通电规则（排除编辑/拖动态）"
    body = rule.group(1)
    assert "animation: ef-power-on 520ms var(--ef-mech) backwards" in body
    assert "animation-delay: calc(var(--i, 0) * 100ms + 120ms)" in body
    assert re.search(
        r"\[data-board-grid='true'\] > \[data-board-module='true'\]:nth-child\(2\)\s*\{\s*--i: 1;\s*\}", d)
    assert re.search(
        r"\[data-board-grid='true'\] > \[data-board-module='true'\]:nth-child\(3\)\s*\{\s*--i: 2;\s*\}", d)
    assert re.search(
        r"\[data-board-grid='true'\] > \[data-board-module='true'\]:nth-child\(n\+4\)\s*\{\s*--i: 3;\s*\}", d)
    # sequenceMax 1000ms：最后一块开始 120+3*100=420，结束 420+520=940
    assert 120 + 3 * 100 + 520 <= 1000


# ---------------------------------------------------------------- ⑤ 列表逐行

def test_list_rows_come_in_only_for_visible_rows():
    """列表/表格行挂载逐行亮起：320ms snap backwards，行间 38ms。

    只给「挂载时在视口内」的行播（endfield-fx.js 量 rect 后打 data-ef-come + --i）；
    视口外的行直接显示。CSS 只认标记，不再用 :nth-child(-n+8) 近似前 8 行。
    """
    d = _decls()
    rule = re.search(
        r"tbody tr\[data-ef-come='true'\],\s*\[data-dashboard-list-item='true'\]\[data-ef-come='true'\]"
        r"\s*\{([^}]*)\}", d)
    assert rule, "缺列表逐行亮起规则（按 data-ef-come 标记）"
    body = rule.group(1)
    assert "animation: ef-come 320ms var(--ef-snap) backwards" in body
    assert "animation-delay: calc(var(--i, 0) * 38ms)" in body
    assert "nth-child(-n+8)" not in d, "不应再用前 8 行近似（长列表只有前 8 条有动效）"
    # 日历行不是记录行：既有规则里必须压掉 animation
    cal = re.search(
        r"table\[role='grid'\] tbody tr,\s*table\[role='grid'\] tbody tr:hover\s*\{([^}]*)\}", d)
    assert cal and "animation: none !important" in cal.group(1), "日历行不得逐行亮起"

    fx = (PLUGIN_DIR / "theme" / "endfield-fx.js").read_text(encoding="utf-8")
    assert "data-ef-come" in fx or "efCome" in fx, "fx.js 未给可见行打标记"
    assert "getBoundingClientRect" in fx, "fx.js 未量视口几何"
    assert "innerHeight" in fx and "innerWidth" in fx, "fx.js 应按视口判定可见"
    assert "table" in fx and "'grid'" in fx, "fx.js 应排除日历 table[role='grid'] 行"
    assert "still()" in fx, "静止条件需跳过标记"


# ---------------------------------------------------------------- ⑥ 未知进度

def test_unknown_progress_bar_runs():
    """「不知进度」的黄格真正横走：ef-indeterminate 1200ms steps(24) infinite。"""
    d = _decls()
    rule = re.search(
        r"\[data-dashboard-progress-indicator='true'\]:not\(\[style\*='translateX'\]\)"
        r"\s*\{([^}]*)\}", d)
    assert rule, "缺未知进度指示规则"
    hits = re.findall(
        r"\[data-dashboard-progress-indicator='true'\]:not\(\[style\*='translateX'\]\)"
        r"\s*\{([^}]*)\}", d)
    assert any("animation: ef-indeterminate 1200ms steps(24) infinite !important" in h for h in hits), (
        "未知进度黄格未动（或没压过宿主的 1.4s 呼吸）"
    )
    kf = re.search(r"@keyframes ef-indeterminate\s*\{([\s\S]*?)\n\}", d)
    assert kf and "translateX(-100%)" in kf.group(1) and "translateX(400%)" in kf.group(1)


# ---------------------------------------------------------------- ⑦ 荧光笔划出

def test_hero_marker_brushes_in_from_left():
    """「活动」半高荧光笔从左划出：ef-stroke 420ms mech 晚 420ms，高 55% 不变。"""
    d = _decls()
    kf = re.search(r"@keyframes ef-stroke\s*\{([\s\S]*?)\n\}", d)
    assert kf, "缺 ef-stroke 关键帧"
    assert "background-size: 0% 55%" in kf.group(1), "起始应保留 55% 半高"
    assert "background-size: 100% 55%" in kf.group(1)
    rule = re.search(
        r"html:not\(\.dark\) \[data-observation-hero='running'\]\s*\{\s*"
        r"animation: ef-stroke 420ms var\(--ef-mech\) 420ms both;\s*\}", d)
    assert rule, "缺荧光笔划出规则"


# ---------------------------------------------------------------- calm / 门控

def test_calm_suppresses_new_entrances_but_keeps_response_and_loading():
    """calm 压挂载入场（③④⑤⑦）；悬停亮边/按下/加载条不在 calm 名单里。"""
    css = theme_css()
    calm = css.split("html[data-ef-motion='calm']")[1].split("@media (prefers-reduced-motion: reduce)")[0]
    for sel in (
        "[data-dashboard-main='true'] h1:not(.sr-only):not([class*='150px'])::after",
        "[data-board-grid='true'] > [data-board-module='true']",
        "tbody tr",
        "[data-dashboard-list-item='true']",
        "[data-observation-hero='running']",
    ):
        assert f"html[data-ef-motion='calm'] {sel}" in css, f"calm 未压掉入场：{sel}"
    assert ".dashboard-button" not in calm, "calm 不应压悬停亮边/按下"
    assert "progress-indicator" not in calm, "calm 保留加载类动效"
    assert "data-state='closed'" not in calm, "calm 不压退出动画"


def test_new_motion_rules_survive_stylegate(module):
    """新动效规则全部过门控：千禧/复古下让位，声明体不变。"""
    from importlib import import_module

    sg = import_module("endfield_theme.et_stylegate")
    gated = sg.gate_css(theme_css())
    for needle in (
        "[data-board-grid='true'] > [data-board-module='true']",
        "[data-dashboard-progress-indicator='true']",
        "[data-observation-hero='running']",
    ):
        idx = gated.index(needle)
        start = max(gated.rfind("}", 0, idx), gated.rfind("{", 0, idx), gated.rfind(";", 0, idx)) + 1
        end = gated.index("{", idx)
        head = gated[start:end]
        assert sg.GATE in head, f"漏门控：{head.strip()[:80]}"
