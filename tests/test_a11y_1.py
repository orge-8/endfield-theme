"""0.4.4 无障碍焦点环 / 提示条 / 报错去红 / 深色装饰面（第 1 部分）

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


def test_focus_visible_fallback_covers_bare_controls():
    """焦点环兜底必须覆盖裸 button 与各类 role 控件，不能只认 dashboard-button。

    宿主 205 处裸 <button> 零带 dashboard-button 类；宿主 @layer dashboard-focus
    全局 outline:none !important，不兜底就等于键盘用户完全没有焦点提示。
    反向验证：删掉兜底块，这条立刻红。
    """
    import re
    d = _decls()
    m = re.search(r"(?<![\w.-])button:focus-visible\s*,(.*?)\{([^}]*)\}", d, re.S)
    assert m, "缺 button:focus-visible 兜底规则"
    sels, body = m.group(1), m.group(2)
    for need in (
        "a:focus-visible",
        "select:focus-visible",
        "input:focus-visible",
        "textarea:focus-visible",
        "[role='switch']:focus-visible",
        "[role='checkbox']:focus-visible",
        "[role='radio']:focus-visible",
        "[role='tab']:focus-visible",
        "[tabindex]",
    ):
        assert need in sels, f"兜底选择器缺 {need}"
    # 2px 实线 + !important（要压过宿主 @layer 里的 outline:none !important）
    assert re.search(r"outline:\s*2px solid var\(--ef-ink\)\s*!important", body)
    # 宿主同时关了 ring，兜底要一并压掉，避免残留半截光圈
    assert "--tw-ring-shadow" in body


def test_focus_fallback_dark_and_command_bar_use_accent():
    """深色主题与恒深色命令栏里，焦点环用强调色而非墨（墨压深底看不见）。"""
    import re
    d = _decls()
    m = re.search(r"html\.dark button:focus-visible\s*,(.*?)\{([^}]*)\}", d, re.S)
    assert m, "缺深色焦点环兜底"
    assert "outline-color: var(--ef-accent) !important" in m.group(2)
    for need in ("a:focus-visible", "[role='switch']:focus-visible", "[tabindex]"):
        assert need in m.group(1), f"深色兜底缺 {need}"
    # 命令栏恒深色，浅色主题下也要用强调色
    m2 = re.search(
        r"\[data-observation-sidebar='true'\] button:focus-visible\s*,(.*?)\{([^}]*)\}",
        d, re.S,
    )
    assert m2, "缺命令栏焦点环规则"
    assert "outline-color: var(--ef-accent) !important" in m2.group(2)


def test_focus_fallback_precedes_specialized_rules():
    """兜底必须在专用焦点规则之前，否则会冲掉各自的 outline-offset。

    按钮 +2px / 周期拨杆 -2px / 输入框 -1px 三种观感依赖层叠顺序。
    反向验证：把兜底块挪到文件末尾，这条立刻红。
    """
    d = _decls()
    fallback = d.index("button:focus-visible")
    for specialized in (
        ".dashboard-button:focus-visible",
        "[data-observation-period='true'] > button:focus-visible",
        "input:focus-visible, textarea:focus-visible",
    ):
        assert specialized in d, f"缺专用规则 {specialized}"
        assert fallback < d.index(specialized), (
            f"兜底出现在 {specialized} 之后，会覆盖其 outline-offset"
        )
    # 专用 offset 仍在
    assert "outline-offset: -2px" in d
    assert "outline-offset: -1px" in d


def test_toast_flag_readable_both_modes():
    """提示条竖旗是纯线不是填充：浅色用墨、深色用强调色，均需 ≥3:1。

    反向验证：把 border-left 改回 var(--ef-accent)，浅色断言立刻红。
    """
    import re
    d = _decls()
    m = re.search(
        r"\[data-dashboard-toast='true'\], \.toast, \[role='status'\]\[data-state\]\s*\{([^}]*)\}", d
    )
    assert m, "缺提示条基础规则"
    body = m.group(1)
    assert "border-left: 4px solid var(--ef-ink) !important" in body, (
        "浅色竖旗必须用墨：强调色压白板仅 1.11~1.79:1"
    )
    assert "background: var(--ef-panel) !important" in body
    m2 = re.search(
        r"html\.dark \[data-dashboard-toast='true'\], html\.dark \.toast,\s*"
        r"html\.dark \[role='status'\]\[data-state\]\s*\{([^}]*)\}", d
    )
    assert m2, "缺深色提示条竖旗规则"
    assert "border-left-color: var(--ef-accent) !important" in m2.group(1)

    ratio, _ = _color_tools()
    # 修复后：墨压三纸色 panel 全部达标
    for panel in ("#FFFFFF", "#FFFEFA"):
        assert ratio("#161616", panel) >= 3
    # 深色：四强调色压深板达标
    for accent in ("#FFFA00", "#B8FF3D", "#7DE6FF", "#FFB31F"):
        assert ratio(accent, "#222222") >= 3
    # 反面对照：旧实现荧光色压白板，四色 × 三纸色 12 组全部不达标
    for accent in ("#FFFA00", "#B8FF3D", "#7DE6FF", "#FFB31F"):
        for panel in ("#FFFFFF", "#FFFEFA"):
            assert ratio(accent, panel) < 3, "反面对照失效：旧竖旗本应不达标"


def test_error_toast_has_no_red():
    """报错提示条不再着红：宿主删除失败与保存失败共用 .destructive，CSS 分不开。

    严格执行「红色只给删除」，错误靠标题文字表达。
    反向验证：把 .destructive 红边规则加回来，这条立刻红。
    """
    import re
    d = _decls()
    assert not re.search(r"\.destructive[^{]*\{[^}]*border-left-color:\s*var\(--ef-danger\)", d), (
        "报错提示条不得用红色竖旗"
    )
    # 红色只保留给真正的删除控件
    uses = re.findall(r"([^{}]+)\{[^}]*var\(--ef-danger\)[^}]*\}", d)
    assert uses, "红色应仍用于删除控件"
    for sel in uses:
        s = sel.strip()
        assert ("destructive" in s and "button" in s) or "card-remove" in s, (
            f"红色出现在非删除语义选择器上：{s[:90]}"
        )


def test_host_status_colors_flattened():
    """宿主的多色状态（绿/红/橙/蓝）统一回浅填充 + 墨字，红色只留删除。

    2026-12-13 真机：「请求成功」徽标看不清——旧的「绿块 → 强调色」规则按类名子串
    命中 `bg-emerald-500/10` 这类半透明底，把状态 chip 刷成黄底；文字又走
    `text-emerald-*` 的 `color: var(--ef-ink)`，深色下就是浅墨压黄底（1.3:1）。
    那条规则已删：chip 一律回浅填充 + 墨字，彩色边框回细线色。
    反向验证：把 emerald 底重新刷成强调色，这条必须变红。
    """
    import re
    d = _decls()
    assert "[class*='bg-emerald-']" in d and "background-color: var(--ef-chip) !important" in d
    for m in re.finditer(r"([^{}]+)\{([^}]*)\}", d):
        head, body = m.group(1), m.group(2)
        if "bg-emerald" in head:
            assert "var(--ef-accent)" not in body, f"emerald 底不得刷成强调色：{head.strip()[:80]}"
    assert "[class*='bg-red-']:not(.dashboard-button--destructive)" in d, "红色只给删除"
    assert "[class*='text-red-']:not(.dashboard-button--destructive)" in d
    assert "[class*='text-emerald-']" in d and "color: var(--ef-ink) !important" in d
    # 状态 chip 的彩色边框（border-emerald-500/30 等）同样回细线色
    assert "[class*='bg-emerald-'][class*='border-emerald-']" in d
    assert "[class*='bg-destructive'][class*='border-destructive']" in d


def test_no_edge_regressions_from_real_device():
    """真机四连问的守护：页签图标、计量条外框、徽章不受描边、黄穿不盖字。

    反向验证（每条都实测过会红）：
    - 去掉页签图标 `color: inherit` → 当前段图标与墨底同色，图标消失；
    - 去掉计量条 ::after 外框 → 黄段右端压在白底上，1.1:1 没有边；
    - 把 [data-dashboard-badge] 加回描边清单 → 插件的橙色「兼容模式」标记被套黑框；
    - 把 ::before 的 z-index 从 -1 改回 0 → 裸文本节点被黄层盖住，悬停后整块黄无字。
    """
    import re
    d = _decls()

    # 1) 页签当前段的图标跟文字同色（宿主的 hsl(var(--primary)) 在墨底上等于隐形）
    icon = re.search(
        r"\[data-dashboard-folder-tabs\] \[data-state='active'\] \[data-dashboard-folder-tab-icon\]"
        r"[^{]*\{([^}]*)\}",
        d,
    )
    assert icon, "缺页签当前段图标的取色规则"
    assert "color: inherit !important" in icon.group(1)
    assert "[data-dashboard-folder-tab-icon] svg" in d, "图标 svg 也要跟文字同色"

    # 2) 计量条整条有一圈外框，且画在伪元素上（inset shadow 会被满宽子元素盖住）。
    #    框用细线色而不是墨：四段是墨 / 墨45% / 墨72% / 强调色，墨框只在黄段露出来，
    #    读起来就是「黄块被黑框框住」（真机截图，用户："黑框不好看"）。
    meter = re.search(r"\[data-dashboard-segmented-meter='true'\]::after\s*\{([^}]*)\}", d)
    assert meter, "缺计量条外框"
    assert "box-shadow: inset 0 0 0 1px var(--ef-rule)" in meter.group(1), \
        "计量条外框应为细线色；墨框会只在黄段露出来"
    assert "var(--ef-ink)" not in meter.group(1), "外框不得用墨色"
    assert "position: absolute" in meter.group(1), "框必须绝对定位，否则被子元素盖住"
    assert "pointer-events: none" in meter.group(1)

    # 2b) 图例色块的描边规则必须排除提示框行：recharts 把系列色写成行内 color，
    #     于是「总请求数：292」那一行会被套上一圈黑框（真机截图）。
    swatch = re.search(
        r"html:not\(\.dark\) \[style\*='--stats-series-'\][^{]*\{([^}]*)\}", d
    )
    assert swatch, "缺图例色块描边规则"
    assert "[class*='tooltip']" in swatch.group(0), "图例色块描边必须排除提示框行"
    assert "[style*='width']" in swatch.group(0), "仍要排除带行内 width 的占比条分段"

    # 3) 计量条只有一处规则集：旧映射（emerald→accent、amber→斜线纹）必须已经删干净
    assert "[data-dashboard-segmented-meter='true'] > span.bg-emerald-500 {" not in d, \
        "旧的「emerald→强调色」映射还在，会和语义分段抢同一个段"

    # 4) 徽章不在一律描边的名单里（outline 变体自带细线，彩色变体是插件内容色）
    ring = re.search(
        r"html:not\(\.dark\)\s*:is\([\s\S]*?\)\s*:not\(\[data-observation-sidebar='true'\] \*\)\s*\{([^}]*)\}",
        d,
    )
    assert ring, "缺浅色描边规则"
    assert "[data-dashboard-badge='true']" not in ring.group(0), "徽章不该被一律套描边"

    # 5) 主按钮的黄穿层必须在文字之下
    btn = re.search(r"(?<![\w.-])\.dashboard-button--default\s*\{([^}]*)\}", d)
    assert btn and "isolation: isolate" in btn.group(1), "主按钮要建立层叠上下文"
    before = re.findall(r"\.dashboard-button--default::before\s*\{([^}]*)\}", d)
    assert before, "缺主按钮黄穿层"
    assert any("z-index: -1" in b for b in before), \
        "黄穿层必须 z-index:-1，否则会盖住裸文本节点（悬停后看不见字）"


def test_accent_fills_have_edge_in_light():
    """浅色下强调色填充必须有 1px 墨线，否则形状糊在白底上（1.1:1）。

    反向验证：删掉这段 rule，浅色下勾选框/开关/选中行/徽章/磁盘条/状态灯
    全部回到「一块黄、没有边」（真机实测边界对比度 1.01–1.15）。
    """
    import re
    d = _decls()
    rule = re.search(
        r"html:not\(\.dark\)\s*:is\([\s\S]*?\)\s*:not\(\[data-observation-sidebar='true'\] \*\)\s*\{([^}]*)\}",
        d,
    )
    assert rule, "缺浅色强调色填充的描边规则"
    assert "box-shadow: inset 0 0 0 1px var(--ef-ink) !important" in rule.group(1)
    block = rule.group(0)
    # 无边框的填充块：内描边覆盖（有边框的控件走下面的「染墨」规则，见后）
    for sel in ("[data-observation-news-row='true'] > span[data-unread='true']",
                "[data-conversation-avatar='true'][data-bot='true'] > span",
                "[data-mobile-tab='true'][data-active='true']"):
        assert sel in block, f"描边规则漏了 {sel}"
    # 整行/整条选择态不描边：会变成带框卡片，违背细线分区
    assert "[data-dashboard-list-item='true'][data-selected='true']" not in block
    assert "[data-dashboard-nav-item='true'][data-active='true']" not in block
    # 但它们要有非颜色的备份：选中行左侧墨条
    sel_row = re.search(r"\[data-dashboard-list-item='true'\]\[data-selected='true'\]\s*\{([^}]*)\}", d)
    assert sel_row and "inset 3px 0 0 var(--ef-on-accent)" in sel_row.group(1), "选中行要有左墨条备份"
    # 自带边框的控件：把边框染墨，不叠内描边（否则黄会溢到黑线外侧）
    border_rule = re.search(
        r"html:not\(\.dark\)\s*:is\([\s\S]*?\[role='switch'\]\[data-state='checked'\][\s\S]*?\)"
        r"\s*:not\(\[data-observation-sidebar='true'\] \*\)\s*\{([^}]*)\}",
        d,
    )
    assert border_rule, "缺自带边框控件的染墨规则"
    assert "border-color: var(--ef-ink) !important" in border_rule.group(1)
    for sel in ("[data-dashboard-checkbox='true'][data-state='checked']",
                "[data-dashboard-radio-item='true'][data-state='checked']",
                "[data-option-part='indicator'][data-selected='true']"):
        assert sel in border_rule.group(0), f"染墨规则漏了 {sel}"
    assert "box-shadow: inset" not in border_rule.group(1), "有边框的控件不能再叠内描边"
    assert "[data-dashboard-switch='true'][data-state='checked']" not in block, \
        "开关不能同时在描边清单里"
    narrow = re.search(r"border-width: 1px !important;\s*\n?\s*/\*[\s\S]{0,80}?\*/\s*\n?\s*border-color: var\(--ef-ink\)", d)
    assert narrow or "border-width: 1px !important;" in d, "开关边框应收到 1px（2px 会让黑框和黑拇指糊在一起）"
    # 比例条/计量条/滑块轨道：浅色改墨填充（trace），不再靠描边
    bars = re.search(
        r"html:not\(\.dark\) :is\(\s*\[role='progressbar'\] > \*[\s\S]{0,220}?\)\s*\{([^}]*)\}",
        d,
    )
    assert bars, "缺比例条浅色墨填充规则"
    assert "background: var(--ef-ink) !important" in bars.group(1)
    assert "box-shadow: none !important" in bars.group(1)
    for sel in ("[role='progressbar'] > *", "[data-dashboard-progress-indicator='true']",
                "[data-dashboard-slider-range='true']"):
        assert sel in bars.group(0), f"墨填充规则漏了 {sel}"
    # 状态灯「运行中」恢复亮色（2026-12-16 用户授权）：40-inputs-overlay.css 的原设计
    # 被本节的墨方块规则压死（两份 !important 抢同一元素，AGENTS.md 坑 #10）。
    # 现在 on 取亮色 + 墨边；功能状态灯与实心绿点仍取墨。
    # 反向验证：把 on 改回 `background: var(--ef-ink) !important`，本用例立刻红。
    on_state = re.search(
        r"html:not\(\.dark\) \[data-status-light='true'\]\[data-status='on'\][^{]*\{([^}]*)\}",
        d,
    )
    assert on_state, "缺状态灯 on 的浅色规则"
    assert "background: var(--ef-accent) !important" in on_state.group(1), \
        "浅色状态灯 on 应取亮色"
    assert "border-color: var(--ef-ink) !important" in on_state.group(1), \
        "浅色亮色填充必须有边：黄压白纸 1.1:1；状态灯自带 border，染墨而不叠内描边"
    # 实心绿（bg-emerald-500，不带 / 透明度）仍取墨；带透明度的（/10、/15、/5）
    # 是 chip / 面板 / 图标圆底，回浅填充 + 墨字（2026-12-13 真机：徽标看不清）
    assert "[class*='bg-emerald-500']:not([class*='bg-emerald-500/'])" in d, \
        "状态点规则必须收窄到实心绿，否则 chip / 面板会被刷成墨底墨字"
    ink_dot = re.search(
        r"html:not\(\.dark\) \[class\*='bg-emerald-500'\]:not\(\[class\*='bg-emerald-500/'\]\)"
        r"[^{]*\{([^}]*)\}",
        d,
    )
    assert ink_dot and "background: var(--ef-ink) !important" in ink_dot.group(1), \
        "实心绿点仍应取墨块"
    # 统计页系列：强调色 + 墨阶（2026-12-13 用户选的方向）
    series = re.search(r"html:not\(\.dark\) \[data-statistics-page='true'\]\s*\{([^}]*)\}", d)
    assert series and "--stats-series-0: var(--ef-accent) !important" in series.group(1), \
        "浅色统计系列 0 应取强调色，其余墨阶"
    # 「浅色图表一律刷墨」的整条规则已删：统计页系列色要靠自己的 fill 属性生效
    assert not re.search(
        r"html:not\(\.dark\)\s*\.recharts-rectangle,\s*"
        r"html:not\(\.dark\)\s*\.recharts-bar-rectangle path\s*\{", d), \
        "一律刷墨的规则会让统计页多系列全变成同一种黑"
    # 0.6.3（柱图统一成墨阶）：首页柱图那三条浅色刷色规则（墨 46% / 末柱黄 /
    # 悬停加深）整段删除。真机实测它们的 `.recharts-bar-rectangles > .recharts-bar-rectangle`
    # 选择器命中 0 条（recharts 中间还套一层 g.recharts-layer），从未生效；
    # 现在颜色由 preamble 的 --board-chart-1 合法 hex 墨色自己给出。
    assert not re.search(r"\[data-observation-chart='true'\]\s+\.recharts-bar-rectangle", d), \
        "首页柱图不得再按类名单独刷色（选择器命中 0，且与「柱图统一成墨阶」冲突）"
    # 分段计量条必须按语义分段，不能整条刷一个色
    assert "[data-dashboard-segmented-meter='true'] > span.bg-red-500" in d, "计量条失败段应单独配色"
    # 深色命令栏（两套配色恒深）里的黄块不能被套黑线
    assert ":not([data-observation-sidebar='true'] *)" in block

    # 次级按钮悬停：底色变黄时边框不能再是黄的（等于没边）
    hover_bodies = re.findall(
        r"\.dashboard-button--secondary:hover,\s*\n?\.dashboard-button--outline:hover\s*\{([^}]*)\}",
        d,
    )
    assert hover_bodies, "缺次级按钮悬停规则"
    assert any("border-color: var(--ef-ink) !important" in b for b in hover_bodies), \
        "次级按钮悬停的黄底必须带墨色边框（覆盖前面那条 border-color: accent）"

    # 主按钮的黄穿画在 ::before 上，墨线也得画在那一层，否则被盖住
    before_bodies = re.findall(r"\.dashboard-button--default::before\s*\{([^}]*)\}", d)
    assert any("box-shadow: inset 0 0 0 1px var(--ef-ink)" in b for b in before_bodies), \
        "主按钮黄穿的墨线要画在 ::before 上"

    # 统计页微趋势柱：浅色改次要墨，不描边（9px 柱描边会像梯子）
    spark = re.search(r"html:not\(\.dark\) \[data-stats-spark\] > span\s*\{([^}]*)\}", d)
    assert spark and "background-color: var(--ef-ink2) !important" in spark.group(1)


