"""A 档：正文皮肤（.prose）与字段行 / 键值行 / 表头 / 搜索框 / 处理中
—— theme/parts/80-content.css（第 24、25 节）

宿主事实（真机 dist 核对过）：
- MarkdownRenderer 挂 `prose prose-sm dark:prose-invert max-w-none`，但全部 CSS 资产里
  **没有一条 prose 规则**（typography 插件没进构建），容器类等于没写；
- 元素上只有宿主工具类（code rounded + bg-muted、pre rounded-lg、th/td border、
  blockquote italic、a text-primary、ul/ol list-inside、p leading-relaxed）；
- Tailwind preflight 把标题字号字重退回继承、列表符号清零、段距清零。

所以本文件断言的是「皮肤真的把层级、符号、三线表、代码块上下线补回来了」，
而不是「某个类名存在」。每条都对应一处可退回的写法，便于反向验证。
"""

from __future__ import annotations

import re

from _util import *  # noqa: F401,F403
from test_flavor_light import _rules


def _screen():
    """屏幕规则：选择器里的换行压成一个空格，便于精确匹配。"""
    return [
        (re.sub(r"\s+", " ", h).strip(), b)
        for h, b, c in _rules(theme_css())
        if c == ""
    ]


def _ctx(prefix: str):
    return [
        (re.sub(r"\s+", " ", h).strip(), b)
        for h, b, c in _rules(theme_css())
        if c.startswith(prefix)
    ]


def _exact(head: str) -> str:
    """选择器全等 head 的唯一一条规则。"""
    hits = [b for h, b in _screen() if h == head]
    assert len(hits) == 1, f"{head} 应恰好一条规则，实得 {len(hits)}"
    return hits[0]


def _all_exact(head: str):
    """同一选择器的全部规则（宿主/主题里可能已有一条，本轮又补一条）。"""
    hits = [b for h, b in _screen() if h == head]
    assert hits, f"缺 {head}"
    return hits


def _where(needle: str) -> str:
    """选择器含 needle 的唯一一条规则。"""
    hits = [b for h, b in _screen() if needle in h]
    assert len(hits) == 1, f"{needle} 应恰好一条规则，实得 {len(hits)}：{[h for h, _ in hits]}"
    return hits[0]


# ---------------------------------------------------------------- 24 正文皮肤

def test_prose_base_takes_over_colour_and_rhythm():
    """容器接管字色与行高：preflight 之后正文没有任何层级。"""
    body = _exact(".prose")
    assert "color: var(--ef-ink)" in body
    assert "line-height: 1.85" in body
    assert "font-size: calc(1.0625rem * var(--ef-scale))" in body
    # 宿主的 leading-relaxed 会压掉容器行高，必须显式继承回来
    assert "line-height: inherit" in _exact(".prose p")


def test_prose_respects_host_layout_and_font():
    """不写栏宽、不写字体：宿主显式要 max-w-none，主题 preamble 已经换了正文字体。

    反向验证：给 .prose 加回 max-width / font-family，这条必须变红。
    """
    body = _exact(".prose")
    assert "max-width" not in body, "宿主显式 max-w-none，栏宽由面板决定"
    assert "font-family" not in body, "正文继承主题 preamble 的字体栈即可"


def test_prose_headings_use_size_weight_rule_only():
    """标题阶梯只靠字号 / 字重 / 线粗；正文里没有黄色装饰（skill content.md）。"""
    h2 = _exact(".prose h2")
    assert "border-top: 2px solid var(--ef-ink)" in h2
    square = _exact(".prose h2::before")
    assert "width: 7px" in square and "height: 7px" in square
    assert "border: 1px solid var(--ef-ink)" in square, "带描边，打印时填色丢了还是方块"
    assert "border-left: 3px solid var(--ef-ink)" in _exact(".prose h3")
    assert "border-left: 2px solid var(--ef-ink)" in _exact(".prose h4")
    # 更深一层是「更安静」：无条 + 次要墨色
    for sel in (".prose h5", ".prose h6"):
        body = _exact(sel)
        assert "border" not in body, f"{sel} 不该再加一条线"
        assert "var(--ef-ink2)" in body
    # Markdown 的 h1 不是页标题：收掉主题给页标题的 // 前缀与起始条
    assert "content: none !important" in _exact(".prose h1::before, .prose h1::after")
    # 标题里不得出现强调色
    for head, body in _screen():
        if head.startswith(".prose") and re.search(r"\bh[1-6]\b", head):
            assert "var(--ef-accent)" not in body, f"标题不得用黄色装饰：{head}"


def test_prose_links_are_ink_on_accent_block():
    """链接是墨字压黄下划块（深色是黄细线），不是宿主的蓝色。"""
    a = _exact(".prose a")
    assert "color: var(--ef-ink)" in a, "宿主的 text-primary 是蓝色"
    assert "text-decoration-color: var(--ef-accent)" in a
    assert "text-decoration-thickness: 0.4em" in a
    dark = _exact("html.dark .prose a")
    assert "text-decoration-thickness: 1.5px" in dark


def test_prose_lists_restore_markers_and_hanging_indent():
    """preflight 清零了列表符号，宿主又挂 list-inside：符号与悬挂缩进都要补回来。"""
    body = _exact(".prose ul, .prose ol")
    assert "list-style-position: outside" in body, "宿主的 list-inside 会把符号挤进正文"
    assert "padding-left: 1.5em" in body
    for sel, glyph in (
        (".prose ul > li::marker", "●"),
        (".prose ul ul > li::marker", "○"),
        (".prose ul ul ul > li::marker", "■"),
    ):
        assert glyph in _exact(sel), f"{sel} 缺符号 {glyph}"
    # 有序列表保留浏览器编号，只改字重与等宽数字
    ol = _exact(".prose ol > li::marker")
    assert "font-variant-numeric: tabular-nums" in ol
    assert "content:" not in ol, "有序列表不该被换成符号"
    # 任务列表：方框 + 图形对勾
    assert "list-style: none" in _exact(".prose li:has(> input[type='checkbox'])")
    checked = _exact(".prose input[type='checkbox']:checked")
    assert "background-color: var(--ef-accent)" in checked
    assert "data:image/svg+xml" in checked, "对勾必须是图形，不依赖字体"


def test_prose_table_is_three_line_without_zebra():
    """三线表：顶 2px、表头下 1px、底 1px；不加斑马纹、不加竖线。"""
    table = _exact(".prose table")
    assert "border-top: 2px solid var(--ef-ink)" in table
    assert "border-bottom: 1px solid var(--ef-ink)" in table
    assert "border-left: 0" in table and "border-right: 0" in table
    cells = _exact(".prose th, .prose td")
    assert "border: 0" in cells, "宿主的 th/td 带 border，要退成三线"
    assert "border-bottom: 1px solid var(--ef-rule)" in cells
    assert "background: transparent" in cells
    assert "1px solid var(--ef-ink)" in _exact(".prose thead th, .prose thead td")
    # 末行去底线，否则和表底线叠成双线
    assert "border-bottom: 0" in _exact(
        ".prose tbody tr:last-child th, .prose tbody tr:last-child td")
    for head, _ in _screen():
        if head.startswith(".prose"):
            assert ":nth-child" not in head, f"斑马纹用 nth-child：{head}"


def test_prose_code_block_is_top_rule_not_rounded_card():
    """代码块：顶 2px 墨线 + 底细线，直角；行内代码在块里退掉边框底色。"""
    pre = _exact(".prose pre")
    assert "border-top: 2px solid var(--ef-ink)" in pre
    assert "border-bottom: 1px solid var(--ef-rule)" in pre
    assert "border-radius: 0" in pre, "宿主 pre 带 rounded-lg"
    assert "overflow-x: auto" in pre, "长行横向滚动，不换行"
    inner = _exact(".prose pre code")
    assert "border: 0" in inner and "background: none" in inner
    # 语言标签只来自真实属性，不猜、不写死
    label = _exact(".prose pre[data-lang]::before")
    assert "content: attr(data-lang)" in label
    assert "CODE" not in label.upper(), "语言标签不得写死"


def test_prose_inline_code_and_quote_beat_host_utilities():
    """行内代码直角细边；引用是左墨条 + 上下细线，不斜体。"""
    code = _exact(".prose code")
    assert "border-radius: 0" in code, "宿主 code 带 rounded"
    assert "background: var(--ef-panel)" in code
    assert "border: 1px solid var(--ef-rule)" in code
    quote = _exact(".prose blockquote")
    assert "border-left: 3px solid var(--ef-ink)" in quote
    assert "border-block: 1px solid var(--ef-rule)" in quote
    assert "font-style: normal" in quote, "宿主 blockquote 带 italic"
    assert "var(--ef-ink2)" in quote


def test_prose_skin_is_not_light_only():
    """正文皮肤两套配色都成立：正文不是「浅色才有的装饰」，深色同样要能读。

    判断前先把 :not(...) 整段摘掉——25c 的 `th:not(.prose *)` 只是**排除**正文表，
    它的浅色限定不算正文皮肤。
    """
    for head, _ in _screen():
        if ".prose" in re.sub(r":not\([^)]*\)", "", head):
            assert "html:not(.dark)" not in head, f"正文皮肤不得限定浅色：{head}"


def test_prose_degrades_on_other_output_faces():
    """强制色与打印：靠颜色区分的件（mark 黄底、链接黄下划块、对勾背景图）要有非颜色备份。"""
    forced = _ctx("@media (forced-colors")
    mark = [b for h, b in forced if h == ".prose mark"]
    assert mark and "outline: 1px solid CanvasText" in mark[0]
    box = [b for h, b in forced if h == ".prose input[type='checkbox']:checked"]
    assert box and "outline: 2px solid Highlight" in box[0]

    printed = _ctx("@media print")
    link = [b for h, b in printed if h == ".prose a"]
    assert link and "text-decoration-color: #000 !important" in link[0]
    mark_p = [b for h, b in printed if h == ".prose mark"]
    assert mark_p and "background: none !important" in mark_p[0]
    assert "text-decoration: underline" in mark_p[0]
    pre_p = [b for h, b in printed if h == ".prose pre"]
    assert pre_p and "white-space: pre-wrap" in pre_p[0]
    thead = [b for h, b in printed if h == ".prose thead"]
    assert thead and "display: table-header-group" in thead[0]
    joined = "\n".join(b for _, b in printed)
    assert "break-after: avoid" in joined, "标题不许落在页底"
    assert "break-inside: avoid" in joined


# ---------------------------------------------------------------- 25 字段行等

def test_version_field_row_uses_vertical_bar():
    """版本块是竖排的两个按钮，竖线落在**每个按钮内部**的标签与数值之间。"""
    head = "html:not(.dark) [data-observation-versions='true'] button > span:first-child::after"
    body = _exact(head)
    assert "content: '│'" in body
    assert "var(--ef-ink2)" in body, "竖线用次要墨色，细线色在 11px 上看不见"
    assert "margin-left: 0.5rem" in body, "按钮自身 gap 是 0.5rem，两侧要对称"


def test_kv_row_only_adds_wide_numerals():
    """键值行只补宽体数字；竖线不做——space-between 的行里它会像一根浮着的刻度。"""
    for head, body in _screen():
        if "data-stats-kv='true'" in head:
            assert "content:" not in body, f"键值行不加竖线：{head}"
    bodies = _all_exact("[data-stats-kv='true'] > span:last-child")
    assert any("font-stretch: 112%" in b for b in bodies), "缺宽体数字"
    # 宿主已经给了标签 --board-dim（主题映射成 --ef-ink2），主题里只留省略号那条，别再声明取色
    label = _all_exact("[data-stats-kv='true'] > span:first-child")
    assert not any("color:" in b for b in label), "标签取色宿主已给，别重复"


def test_dashboard_table_header_excludes_prose():
    """后台表头是眉标样式 + 墨线，但必须排除正文表（否则三线表的表头线被染墨）。"""
    head = "html:not(.dark) [data-dashboard-main='true'] th:not(.prose *)"
    body = _exact(head)
    assert "border-bottom: 1px solid var(--ef-ink)" in body
    assert "letter-spacing: 0.14em" in body, "中文眉标靠字距变宽（skill i18n）"
    assert "background: transparent" in body


def test_search_focus_uses_bottom_trace():
    """搜索框聚焦：下边 2px trace 线代替整圈 outline（inset 不动布局）。"""
    body = _where("input[type='search']")
    head = [h for h, _ in _screen() if "input[type='search']" in h][0]
    assert ":focus-visible" in head, "只在聚焦态动"
    assert head.count("html:not(.dark)") == 2, "两个分支都限定浅色"
    assert "outline: none !important" in body
    assert "box-shadow: inset 0 -2px 0 var(--ef-ink) !important" in body


def test_busy_buttons_are_not_textured():
    """图标 busy 不铺纹（skill rules.md：斜线纹只给足够大的空占位）。

    反向验证：给 button[aria-busy] 加回斜线纹，这条必须变红。
    """
    for head, body in _screen():
        if "aria-busy" in head and "button" in head:
            assert "repeating-linear-gradient" not in body, f"图标键 busy 不动背景：{head}"
            assert "--ef-hatch" not in body, f"图标键 busy 不动背景：{head}"
    # 有内容的卡片 busy：左侧 3px 墨条，不动几何
    body = _exact("html:not(.dark) article[aria-busy='true']")
    assert "box-shadow: inset 3px 0 0 var(--ef-ink) !important" in body


def test_content_rules_avoid_is_with_comma():
    """门控按逗号切选择器列表，括号内的逗号会被拆坏 → 本轮新增规则不用 :is(...)。"""
    for head, _, _ in _rules(theme_css()):
        if ".prose" in head or "aria-busy" in head or "data-stats-kv" in head:
            assert ":is(" not in head, f"括号内逗号会被门控拆坏：{head}"


def test_content_rules_survive_stylegate(module):
    """门控后正文规则逐条仍带官方风格让位前缀。"""
    from importlib import import_module

    sg = import_module("endfield_theme.et_stylegate")
    gated = sg.gate_css(theme_css())
    heads = [h for h, _, c in _rules(gated) if ".prose" in h and c == ""]
    assert len(heads) > 30, f"门控后正文规则只剩 {len(heads)} 条，扫描器可能失效"
    for head in heads:
        for part in head.split(","):
            assert sg.GATE in part, f"漏门控：{part.strip()[:70]}"
