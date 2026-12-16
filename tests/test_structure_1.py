"""0.5.0 全站结构强化：标题 / 细线 / 记录行 / 大数字（第 1 部分）

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


def test_structural_page_titles_use_real_content():
    """主工作区标题有 // 与墨色起始条，但不伪造英文眉标或编号。"""
    import re
    d = _decls()
    base = "[data-dashboard-main='true'] h1:not(.sr-only)"
    plain = base + ":not([class*='150px'])"
    assert plain + "::before" in d
    assert plain + "::after" in d
    assert "content: '//'" in d
    # 2026-12-16：用户要回三色条（skill 的标志性部件），但**只作用在有页标题的页面**
    # —— 首页没有 h1，所以首页不出现。三段硬色标：品红 / 亮色 / 薄荷，取 skill 的
    # --ef-tri-a/b/c（#ff00f0 / 亮色 / #00ffa2），不自己发明；硬色标不是渐变过渡。
    # 反向验证：改回 `background: var(--ef-ink)`，本用例立刻红。
    m = re.search(re.escape(plain) + r"::after\s*\{([^}]*)\}", d)
    assert m, "缺页面起始条规则"
    bar = m.group(1)
    assert "linear-gradient" in bar, "起始条应是三色条（硬色标三等分）"
    assert "#ff00f0" in bar and "#00ffa2" in bar, "三色条缺品红 / 薄荷两端"
    assert "var(--ef-accent)" in bar, "三色条中段应是亮色"
    assert "background: var(--ef-ink)" not in bar, "起始条还在用单色墨"
    # 保留 404 的 150px 状态码与移动端既有大标题，不被通用字号/装饰压坏。
    assert ":not([class*='150px'])" in d
    assert base + "::before" not in d, "404 状态码也会被误加 // 前缀"
    assert ":not([data-mobile-large-title='true'])" in d
    # 日期/数值字段来自宿主真实 DOM。
    assert "[data-dashboard-main='true'] time" in d
    assert "[data-dashboard-main='true'] [data-numeric='true']" in d


def test_frames_hairline_and_selection_rows():
    """页框/数据屏 1px 直角；记录行也是直角，可点靠悬停左色条与当前态表达。"""
    import re
    d = _decls()
    frame = re.search(
        r"\[data-dashboard-page-frame='true'\],\s*"
        r"\[data-dashboard-data-panel='true'\]\s*\{([^}]*)\}", d
    )
    assert frame, "缺页框/数据屏规则"
    assert "border: 1px solid var(--ef-rule) !important" in frame.group(1)
    assert "clip-path" not in frame.group(1), "只读面板不得切角"

    enabled = re.search(
        r"\[data-dashboard-list-item='true'\]:not\(:disabled\):not\(\[aria-disabled='true'\]\)"
        r"\s*\{([^}]*)\}", d
    )
    assert enabled, "缺可点列表行规则"
    assert "clip-path" not in enabled.group(1), "记录行是直角，切角只给小控件"
    assert "var(--dashboard-scrollbar-size" in enabled.group(1), "滚动条预留不能丢"

    hover = re.search(
        r"\[data-dashboard-list-item='true'\]:not\(:disabled\)"
        r":not\(\[data-selected='true'\]\):hover\s*\{([^}]*)\}", d
    )
    assert hover, "缺记录行悬停规则"
    assert "inset 2px 0 0 var(--ef-accent)" in hover.group(1), "可点行悬停要落左色条"

    selected = re.search(
        r"\[data-dashboard-list-item='true'\]\[data-selected='true'\]\s*\{([^}]*)\}", d
    )
    assert selected, "缺记录行当前态"
    assert "background: var(--ef-accent) !important" in selected.group(1)
    assert "color: #161616 !important" in selected.group(1)
    assert "font-weight: 700" in selected.group(1), "当前项不能只靠颜色区分"


def test_market_card_square_with_hover_border():
    """插件市场整卡直角：可点靠悬停/聚焦描边表达，26px 大切角与三角遮罩全部移除。

    反向验证：把 ::after 三角遮罩或 clip-path 加回整卡，这条立刻红。
    """
    import re
    d = _decls()
    card = re.search(r"(?<![\w.-])\[data-plugin-market-card='true'\]\s*\{([^}]*)\}", d)
    assert card, "缺插件市场整卡规则"
    body = card.group(1)
    assert "clip-path" not in body, "整卡不得再切角"
    assert "--ef-cut-panel" not in body, "切角留白应一并移除"
    assert not re.search(r"\[data-plugin-market-card='true'\]::after\s*\{", d), "切角遮罩应已删除"
    hover = re.search(
        r"\[data-plugin-market-card='true'\]:hover,\s*"
        r"\[data-plugin-market-card='true'\]:focus-within\s*\{([^}]*)\}", d
    )
    assert hover and "border-color: var(--ef-ink)" in hover.group(1), "整卡可点要靠悬停描边表达"
    board = re.search(r"(?<![\w.-])\[data-board-module='true'\]\s*\{([^}]*)\}", d)
    assert board and "clip-path" not in board.group(1), "只读看板不得误用大切角"


def test_cut_only_on_small_controls():
    """切角只留在「按下立刻有结果的小控件」：按钮与卡片图标键。

    反向验证：列表行 / 统计行 / 徽章 / 当前导航项 / 首页键位 / 标签栏 / 整卡
    任一处把 clip-path 加回来，这条立刻红。
    """
    import re
    d = _decls()

    must_cut = {
        r"\[data-observation-card-action='true'\]\s*": "--ef-cut-action",
    }
    for pat, token in must_cut.items():
        m = re.search(pat + r"\{([^}]*)\}", d)
        assert m, f"找不到规则：{pat}"
        assert "clip-path: polygon" in m.group(1), f"{pat} 应带切角"
        assert token in m.group(1), f"{pat} 切角应使用 {token}"

    must_square = (
        r"\[data-board-badge='true'\]",
        r"\[data-dashboard-list-item='true'\]",
        r"\[data-stats-row='true'\]",
        r"\[data-plugin-market-card='true'\]",
        r"\[data-observation-key='true'\]",
        r"\[data-observation-icon-key='true'\]",
        r"\[data-dashboard-nav-item='true'\]",
        r"\[data-mobile-tab='true'\]",
    )
    # 按钮是直角：填充 + 悬停黄穿表达可点，切角只留卡片图标键
    btn = re.search(r"(?<![\w.-])\.dashboard-button\s*\{([^}]*)\}", d)
    assert btn, "缺 .dashboard-button 规则"
    assert "clip-path: none" in btn.group(1), "按钮必须是直角（切角会让边框看起来被啃掉一块）"

    for sel in must_square:
        for m in re.finditer(sel + r"[^{}]*\{([^}]*)\}", d):
            assert "clip-path: polygon" not in m.group(1), \
                f"{sel} 不应再切角：{m.group(0)[:80]}"


def test_primary_numbers_have_display_hierarchy():
    """只放大首屏主读数；统计页四列 KPI 维持宿主字号，避免被 ellipsis 截断。

    真机实测：统计页 `[data-stats-kpis]` 是四列网格，宿主对该元素写了
    overflow:hidden + text-overflow:ellipsis，放大到 2.75rem 后 `¥0.65`
    被截成 `¥0....`、`58.76万` 被截成 `58....`。
    """
    import re
    d = _decls()
    for sel in (
        "[data-observation-usage-big='true'] > [data-board-number='true']",
        "[data-stats-kpi='true'] > [data-board-number='true']",
    ):
        assert sel in d, f"缺主读数选择器 {sel}"
    # 放大限定在宽容器查询内，窄容器交给宿主两列布局
    assert "@container board (min-width: 56rem)" in d
    wide = d.split("@container board (min-width: 56rem)")[1][:400]
    assert "[data-observation-usage-big='true'] > [data-board-number='true']" in wide
    assert "clamp(2rem, 1.6rem + 1vw, 2.75rem) !important" in wide
    # 统计 KPI 用宿主字号，且不再叠加 font-stretch 加宽
    kpi = [
        m.group(1)
        for m in re.finditer(
            r"(?<![\w.-])\[data-stats-kpi='true'\] > \[data-board-number='true'\]\s*\{([^}]*)\}",
            d,
        )
    ]
    assert kpi, "缺统计 KPI 字号规则"
    assert any("font-size: 1.75rem !important" in body for body in kpi), "统计 KPI 未回到宿主字号"
    assert all("clamp" not in body for body in kpi), "统计 KPI 不得再放大"
    assert any("font-stretch: 100%" in body for body in kpi)
    assert "button[data-stats-row='true']" in d, "统计按钮行未纳入记录行语法"
    assert "button[data-stats-row='true']:hover" in d
    assert "[data-dashboard-list-item='true']:not(:disabled):hover" in d


def test_stats_kv_labels_ellipsize_instead_of_splitting():
    """四列里的小字键值行：标签过长收省略号，数值不折行。"""
    import re
    d = _decls()
    label = re.search(
        r"\[data-stats-kv='true'\] > span:first-child\s*\{([^}]*)\}", d
    )
    assert label, "缺键值行标签规则"
    assert "text-overflow: ellipsis" in label.group(1)
    assert "white-space: nowrap" in label.group(1)
    value = re.search(r"\[data-stats-kv='true'\] > span:last-child\s*\{([^}]*)\}", d)
    assert value and "flex-shrink: 0" in value.group(1)
    assert "white-space: nowrap" in value.group(1)


def test_narrow_screen_drops_code_labels():
    """窄屏（<=640px）收起英文代号眉标，并把主读数降到 1.5rem。

    原版 390px 下同样把「活动」排两行、磁盘数值省略，属宿主既有表现；
    这里只负责别把字撑宽、别让代号挤掉中文标题。
    """
    import re
    d = _decls()
    assert "@media (max-width: 640px)" in d
    narrow = d.split("@media (max-width: 640px)")[1][:700]
    assert "[data-board-module-code='true']" in narrow
    assert "[data-board-rule-code='true']" in narrow
    assert "display: none !important" in narrow
    assert "font-size: 1.5rem !important" in narrow
    # 不改宿主两列布局：窄屏块里不得出现 grid-template-columns
    assert "grid-template-columns" not in narrow
    # hero 只收字宽，不强制 nowrap（nowrap 会把右侧运行时长挤成逐字竖排）
    hero = re.search(r"\[data-observation-hero\]\s*\{([^}]*)\}", narrow)
    assert hero and "font-stretch: 100% !important" in hero.group(1)
    assert "nowrap" not in hero.group(1)


def test_stylegate_keeps_conditional_atrule_after_comment(module):
    """注释紧邻 @media/@container 时，门控不能拼到选择器位置。

    回归背景：0.5.0 的 gate_css 把「注释 + @media」整段当成选择器，
    拼出 `html:not(...) @media{...}` 这种非法 CSS，浏览器整块丢弃——
    网页端 6 处自适应/动效规则（含移动端适配）因此静默失效。
    """
    from importlib import import_module
    sg = import_module("endfield_theme.et_stylegate")
    css = (
        "/* 块说明 */\n"
        "@media (max-width: 640px) {\n"
        "  [data-x='true'] { display: none !important; }\n"
        "}\n"
        "/* 容器说明 */\n"
        "@container board (min-width: 56rem) {\n"
        "  [data-y='true'] { font-size: 2rem; }\n"
        "}\n"
    )
    gated = sg.gate_css(css)
    for at in ("@media (max-width: 640px)", "@container board (min-width: 56rem)"):
        assert at in gated, f"{at} 未保留在 at-rule 位置"
        before = gated[: gated.index(at)].rstrip()
        assert not before.endswith(sg.GATE), f"{at} 前面被拼了门控前缀（非法 CSS）"
        assert not before.endswith(")"), f"{at} 前面残留伪选择器（非法 CSS）"
    # 内部规则仍然逐条门控
    assert f"html{sg.GATE} [data-x='true']" in gated
    assert f"html{sg.GATE} [data-y='true']" in gated
    # 注释保留
    assert "/* 块说明 */" in gated and "/* 容器说明 */" in gated


def test_structural_rules_survive_injection_and_stylegate(env):
    """读最终注入产物：0.5.0 关键规则逐分支带官方风格让位门控。"""
    plugin, dist = env
    _apply(plugin)
    html = (dist / "index.html").read_text(encoding="utf-8")
    style = html.split('id="endfield-theme-style"')[1].split("</style>")[0]
    gate = _gate()
    for key in (
        "[data-dashboard-main='true'] h1:not(.sr-only):not([class*='150px'])::before",
        "[data-dashboard-list-item='true'][data-selected='true']",
        "[data-plugin-market-card='true']",
        "button[data-stats-row='true']",
    ):
        assert key in style, f"注入产物缺 {key}"
        idx = style.index(key)
        start = max(style.rfind("}", 0, idx), style.rfind("{", 0, idx)) + 1
        end = style.index("{", idx)
        for branch in style[start:end].split(","):
            assert gate in branch, f"{key} 分支未门控：{branch.strip()[:90]}"


def test_dropdown_row_keeps_single_background():
    """配置页「钉固标签」下拉：外层行承担悬停底色，内层 menuitem 必须透明。

    真机现象：外层 `.dashboard-button--outline:hover` 铺强调色，
    内层 Radix menuitem 的 focus 深底再叠一层，变成「黄底 + 黑块 + 白字」。
    """
    import re
    d = _decls()
    assert "[data-config-section-menu-row='true'] [role='menuitem']" in d
    seg = d[d.index("[data-config-section-menu-row='true'] [role='menuitem']"):]
    body = seg[seg.index("{") + 1: seg.index("}")]
    assert "background: transparent !important" in body
    assert "color: inherit !important" in body
    # 覆盖 highlighted / focus-visible 两个 Radix 状态
    assert "[data-highlighted]" in d
    assert "[role='menuitem']:focus-visible" in d


def test_plugin_badges_follow_single_accent():
    """插件市场榜单/已安装徽章不用宿主橙色，跟随单一强调色语法。"""
    import re
    d = _decls()
    growth = re.search(r"\[data-plugin-growth-badge\]\s*\{([^}]*)\}", d)
    assert growth, "缺榜单徽章规则"
    assert "var(--ef-accent) !important" in growth.group(1)
    assert "border-radius: 0 !important" in growth.group(1)
    installed = re.search(
        r"(?<!\[data-plugin-market-card='true'\] )"
        r"\[data-plugin-installed-badge='true'\]\s*\{([^}]*)\}",
        d,
    )
    assert installed, "缺已安装徽章规则"
    assert "var(--ef-ink) !important" in installed.group(1)
    assert "var(--ef-paper) !important" in installed.group(1)
    for body in (growth.group(1), installed.group(1)):
        assert "orange" not in body.lower()


