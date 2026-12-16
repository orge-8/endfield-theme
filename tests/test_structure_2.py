"""0.5.0 全站结构强化：标题 / 细线 / 记录行 / 大数字（第 2 部分）

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


def test_loading_dots_are_stepped_leds():
    """路由加载三点：摘掉 toast 外框、方形、720ms 一档一档硬亮、浅墨深黄。

    真机现象（0.5.2）：`ThinkingIllustration` 也是 role=status，
    被提示条规则套成「51px 深底 + 4px 黄竖旗」，加上 animate-bounce 被全局停表，
    最终是「三个静止方块 + 一条黑框」，完全看不出在加载。
    """
    import re
    d = _decls()
    sel = "[role='status']:has(> .animate-bounce)"
    assert sel in d, "缺加载指示的选择器分流"
    box = d[d.index(sel):]
    box = box[: box.index("}")]
    assert "border: 0 !important" in box, "未摘掉提示条外框"
    assert "background: transparent !important" in box
    assert "color: var(--ef-ink) !important" in box, "浅色应用墨（黄方块压白纸 1.1:1）"
    assert "html.dark [role='status']:has(> .animate-bounce)" in d, "深色应换强调色"

    dot = re.search(
        r"\[role='status'\]:has\(> \.animate-bounce\) > \.animate-bounce\s*\{([^}]*)\}", d
    )
    assert dot, "缺方块指示灯规则"
    body = dot.group(1)
    assert "animation-name: ef-load-step !important" in body
    assert "steps(1, end)" in body, "必须硬切，不做弹跳/缩放"
    assert "animation: ef-load-step" not in body, "简写会把宿主内联 delay 归零"
    assert "border-radius: 0 !important" in body

    # 错峰延迟靠位置补回（内联 delay 被 animation:none !important 的简写清零）
    assert "nth-child(2)" in d and "animation-delay: 120ms !important" in d
    assert "nth-child(3)" in d and "animation-delay: 240ms !important" in d
    # 减少动效与 calm 档要停表
    assert "@keyframes ef-load-step" in d
    assert "html[data-ef-motion='calm'] [role='status']:has(> .animate-bounce)" in d
    assert "@media (prefers-reduced-motion: reduce)" in d


def test_market_badge_sits_inside_card():
    """插件市场徽章收回卡片内：clip-path 会把跨边框的那一半裁掉。

    真机现象（0.5.2/0.5.3）：徽章仍是 `top-0 -translate-y-1/2`，
    一半在卡片外被 clip-path 切掉，只剩半截文字。
    另外 Tailwind v4 的 `-translate-y-1/2` 走独立 `translate` 属性，
    只写 `transform: none` 压不住，两个都要清。
    """
    import re
    d = _decls()
    badge = re.search(
        r"\[data-plugin-market-card='true'\] \[data-plugin-growth-badge\],\s*"
        r"\[data-plugin-market-card='true'\] \[data-plugin-installed-badge='true'\]\s*\{([^}]*)\}",
        d,
    )
    assert badge, "缺市场徽章收拢规则"
    body = badge.group(1)
    assert "top: 0 !important" in body
    assert "translate: none !important" in body, "Tailwind v4 的 translate 属性必须清零"
    assert "transform: none !important" in body

    # 「已安装」的位移在父容器上（absolute left-4 top-0 -translate-y-1/2），
    # 只清 span 自己的 translate 压不住，父级仍把它顶出卡片。
    holder = re.search(
        r"\[data-plugin-market-card='true'\] div:has\(> \[data-plugin-installed-badge='true'\]\)\s*\{([^}]*)\}",
        d,
    )
    assert holder, "缺「已安装」父级位移修正"
    assert "translate: none !important" in holder.group(1)
    assert "top: 0 !important" in holder.group(1)

    card = re.search(r"(?<![\w-])\[data-plugin-market-card='true'\]\s*\{([^}]*)\}", d)
    assert card, "缺插件卡规则"
    cbody = card.group(1)
    assert "padding-top: 2.25rem !important" in cbody, "徽章内嵌后要给标题留出顶部空间"
    assert "clip-path" not in cbody, "整卡直角，不得用 clip-path（会连徽章一起裁）"
    assert "padding-bottom: var(--ef-cut-panel)" not in cbody, "切角已移除，底部留白一并去掉"

    assert not re.search(r"\[data-plugin-market-card='true'\]::after\s*\{", d), \
        "整卡已改直角，右下切角遮罩应删除"


def test_chart_hover_cursor_stays_a_tint():
    """悬停光标带不能被柱图的刷色规则染成实心块。

    真机现象（0.5.6）：鼠标移到柱子上，整列浮起一根更粗的黑柱，柱子本身
    看不见了。原因是 recharts 悬停画的
    `<rect class="recharts-rectangle recharts-tooltip-cursor">`
    和柱子同属 `.recharts-rectangle`，被「按类名一律刷墨」的规则一起刷实。
    现在柱图规则只作用于柱子本身（`.recharts-bar-rectangles > .recharts-bar-rectangle`），
    光标带另有一条 12% 淡墨。
    反向验证：把柱图规则的选择器放宽回 `.recharts-rectangle`，或删掉 cursor 规则，本用例立刻红。
    """
    import re
    d = _decls()
    cur = re.search(
        r"\.recharts-rectangle\.recharts-tooltip-cursor\s*\{([^}]*)\}", d)
    assert cur, "缺悬停光标带的排除规则"
    body = cur.group(1)
    assert "color-mix(in srgb, var(--ef-ink) 12%, transparent)" in body, (
        "光标带必须是淡色，不能是实心墨")
    # 任何改 fill 的规则都不得按 `.recharts-rectangle` 整类刷色（会把光标带一起刷实）
    for m in re.finditer(r"([^{}]+)\{([^}]*)\}", d):
        head, decl = m.group(1), m.group(2)
        if "recharts-rectangle" in head and "tooltip-cursor" not in head and "fill" in decl:
            assert ".recharts-bar-rectangles > .recharts-bar-rectangle" in head, (
                f"按 recharts-rectangle 整类刷 fill 会把光标带一起刷实：{head.strip()[:80]}")


def test_legend_swatches_have_edge_in_light():
    """图例色块（10px，行内 background: var(--stats-series-N)）浅色下自带一条墨边。

    第 4 个以后的模型会落到 26% / 12% 的浅阶，10px 方块压白纸只有 1.2:1，
    形状糊掉。这是「靠填充表达边界」的元素，与颜色无关，一律描边。

    两个必须排掉的同变量消费者：
    - 占比条分段：每段带行内 width，否则 100% 占比条会被切成一段段黑框；
    - 提示框行：recharts 把系列色写成行内 color，「总请求数：292」那行会被套黑框
      （真机截图，用户："黑框不好看"）。
    """
    import re
    d = _decls()
    m = re.search(
        r"html:not\(\.dark\)\s*\[style\*='--stats-series-'\][^{]*,\s*"
        r"html:not\(\.dark\)\s*\[style\*='--board-chart-'\][^{]*\{([^}]*)\}", d)
    assert m, "缺图例色块描边规则"
    body = m.group(1)
    assert "box-shadow: inset 0 0 0 1px var(--ef-ink) !important" in body
    assert "border-radius: 0 !important" in body
    assert ":not([style*='width'])" in m.group(0), "必须排掉占比条分段"
    assert ":not([class*='tooltip'])" in m.group(0), "必须排掉提示框行"


def test_on_accent_ink_is_scheme_independent(module):
    """黄底上的字/图标/状态灯必须用 --ef-on-accent（恒 #161616），不能用 --ef-ink。

    真机（0.5.6 深色，三张截图）：
    - 当前导航项「模型」的立方体图标是白的，压在黄底上几乎看不见；
    - 选中会话行的标题 <strong> 和右侧设置齿轮同样是白的；
    - 学习页选中项里「学习 / 使用」两个 8px 状态灯本身就是黄色，等于消失。
    根因只有一个：这几条规则写的是 var(--ef-ink)，而深色下 --ef-ink = #EDEDED。
    反向验证：把第 20 节任意一条改回 var(--ef-ink)，本用例立刻红。
    """
    import re
    pre = module.build_preamble(module.resolve("yellow", "neutral", "standard"))
    # 只在 shared 里定义一次，且恒为浅色墨；深色块若另给一个值，下面计数立刻不等于 1
    assert pre.count("--ef-on-accent:") == 1, "强调色上的墨不能按配色分两套"
    assert "--ef-on-accent:#161616" in pre

    d = _decls()
    assert "var(--ef-on-accent)" in d
    # 旧的「黄底取墨」写法必须彻底消失：它用的是配色墨，深色下是白
    assert not re.search(r":is\(button, svg, \[role='button'\]\)\s*\{[^}]*var\(--ef-ink\)", d), (
        "旧的 :is(button, svg) + var(--ef-ink) 还在"
    )
    rules = [(m.group(1), m.group(2)) for m in re.finditer(r"([^{}]+)\{([^}]*)\}", d)]
    # 新规则都以移动标签栏当前项这条选择器收尾，用它把「第 20 节这一族」圈出来
    marker = "[data-mobile-tab='true'][data-active='true']"
    ours = [(h, b) for h, b in rules if marker in h]
    assert len(ours) >= 4, f"黄底取墨这一族规则数量不对：{len(ours)}"
    for head, body in ours:
        # 描边色可以用配色墨（浅色下给黄块加边），文字色和填充色不行
        no_shadow = re.sub(r"box-shadow\s*:[^;]*;", "", body)
        assert "var(--ef-ink)" not in no_shadow, (
            f"这条的文字/填充色还在用 var(--ef-ink)（深色下是 #EDEDED，白字压黄底）："
            f"{head.strip()[:60]}"
        )
    # 容器取墨 / 后代取墨 / 亮灯取墨 / 灭灯取墨，四类各有
    assert any("color: var(--ef-on-accent)" in b for _, b in ours), "缺容器/后代取墨"
    assert any("background: var(--ef-on-accent)" in b for _, b in ours), "缺亮灯取墨"
    assert any("40%" in b and "background:" in b for _, b in ours), "缺灭灯取墨"
    # 三件事都要在：容器取墨、后代逐个压、状态灯填充取墨
    assert any("*:not([data-conversation-avatar='true'] *)" in h for h, _ in ours), (
        "缺后代逐个压（宿主给 strong / 齿轮按钮各写了 color）"
    )
    assert any("[data-status-light='true']" in h for h, _ in ours), "缺黄块上的状态灯取墨"
    # 选中行的左墨条压在黄底上，同样不能用配色墨（深色下是 3px 白条夹在黄底左边）
    m = re.search(
        r"\[data-dashboard-list-item='true'\]\[data-selected='true'\]\s*\{([^}]*)\}", d)
    assert m, "缺选中记录行的左墨条规则"
    assert "inset 3px 0 0 var(--ef-on-accent)" in m.group(1), (
        "左墨条还在用 var(--ef-ink)：深色下是白条，读作「左边缺了一块」"
    )


def test_command_bar_uses_fixed_dark_surfaces(module):
    """深色命令栏里的悬停底色与品牌标记，颜色必须固定，不跟主题走。

    真机（0.5.6 浅色主题）：
    - 会话行右侧的设置齿轮，悬停后是「浅灰方块 + 浅色图标」，对比度 1.06:1。
      根因：`.dashboard-button--ghost:hover { background: var(--ef-chip) }`，
      浅色主题的 chip 是 #E4E4E0，而侧栏这条命令栏两套配色都是深色。
    - 品牌标记是品红/黄/薄荷 + 2px 纸色外框，压在深色命令栏上像印刷套准色标。
    反向验证：悬停底色改回 var(--ef-chip)，或标记改回三色，本用例红。
    """
    import re
    d = _decls()
    ghost = re.search(
        r"\[data-observation-sidebar='true'\]\s*\.dashboard-button--ghost:hover\s*\{([^}]*)\}", d)
    assert ghost, "缺侧栏 ghost 按钮的悬停规则"
    body = ghost.group(1)
    assert "#3A3A3A" in body, "侧栏 ghost 悬停底色必须固定为深灰"
    assert "var(--ef-chip)" not in body, "又用了随主题变的 chip 色"
    assert "#EDEDED" in body

    mark = re.search(r"\[data-observation-logo-mark='true'\]\s*\{([^}]*)\}", d)
    assert mark, "缺品牌标记规则"
    assert "border: 0" in mark.group(1), "2px 纸色外框要去掉"
    seg = re.search(r"\[data-observation-logo-mark='true'\]\s*>\s*span\s*\{([^}]*)\}", d)
    assert seg, "缺品牌标记的三格竖条规则"
    assert "background: #EDEDED" in seg.group(1), "竖条应统一取墨白"
    # 三色 token 已无消费者，不该再被发射
    pre = module.build_preamble(module.resolve("yellow", "neutral", "standard"))
    assert "--ef-tri-" not in pre and "--ef-tri-" not in d, "三色 token 还在"


def test_base_button_does_not_claim_position():
    """基础按钮不得声明 position，否则会抢掉宿主的 `absolute` 图标按钮。

    真机（0.5.6）：「聊天流 ID」输入框填了值之后，清空 ✕ 掉到输入框下沿、
    搜索图标也被顶下去。根因是 `.dashboard-button { position: relative }`
    与宿主的 `.absolute` 同特异性、本表更靠后，把 ✕ 变回了文档流：
    它撑高包裹层（36 → 65px），搜索图标按 50% 定位就跟着下沉。
    只有主按钮需要定位（黄穿层 ::before）。
    反向验证：把 `position: relative` 加回 `.dashboard-button`，本用例立刻红。
    """
    import re
    d = _decls()
    base = re.search(r"(?<![\w-])\.dashboard-button\s*\{([^}]*)\}", d)
    assert base, "缺 .dashboard-button 基础规则"
    assert "position" not in base.group(1), "基础按钮又声明了 position，会抢掉宿主的 absolute"
    dflt = re.search(r"\.dashboard-button--default\s*\{([^}]*)\}", d)
    assert dflt, "缺主按钮规则"
    assert "position: relative" in dflt.group(1), "主按钮必须保留 relative（黄穿层要它）"


