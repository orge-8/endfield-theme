"""浅色先行的一轮「去单调」：模块序号 / 标题后的斜线纹带 / 悬停黄底 / 空状态墨竖条。

0.6.3（用户裁决「统一浅色和深色」的 B 方案）起，编号块与斜线纹带这两件**结构件**
两套配色都生效（去掉 html:not(.dark)）；模型行编号与空状态竖条仍只写浅色，
留待后续裁决。每条断言都对应一处可退回的写法，便于反向验证：
把 CSS 改回旧写法，本文件必须变红。
"""

from __future__ import annotations

import re

from _util import *  # noqa: F401,F403

INK = "#161616"
PANEL = "#FFFFFF"
DARK_INK = "#EDEDED"
DARK_PANEL = "#222222"
SIGNAL = "#FFFA00"

# 仍只写浅色的可见选择器：必须限定浅色，且必须过门控。
# 0.6.6 起空态三条只锁「墨竖条」基础规则（选择器不带伪元素）；
# 句尾 /// 纹理小标记（::after）是两套配色都生效的结构件，
# 浓度走 --ef-contour 自动分档，守护见 test_textures.py。
NEW_VISIBLE = (
    "[data-observation-model-row]::before",
    "[data-observation-empty='true']",
    "[data-observation-board-empty='true']",
    "[data-observation-library-empty='true']",
)


def _is_positioning_only(body: str) -> bool:
    """只补定位上下文、不画任何底面的规则（T13 空态点阵的 relative）。

    这类规则是两套配色都要的结构件，不属于「浅色限定」清单的管辖范围。
    判定必须严格：只有 position 一条声明才算，掺了颜色/边框/背景就不豁免，
    否则底面规则会借这个口子绕过浅色限定守护（假绿）。
    """
    decls = [d.strip() for d in body.split(";") if d.strip()]
    return len(decls) == 1 and decls[0].startswith("position:")


def _is_light_only_rule(sel: str, head: str) -> bool:
    """NEW_VISIBLE 命中判定：空态三条排除带伪元素的纹理规则（0.6.6）。

    按逗号切到单个选择器再比：门控后的规则头是多选择器列表，
    只要列表里**任一支**是纹理伪元素，就不能拿它当「浅色限定」的证据。
    """
    for part in head.split(","):
        p = part.strip()
        if sel not in p:
            continue
        # 空态基础选择器（自身不带伪元素）排除纹理伪元素规则；
        # model-row::before 自身带伪元素，不受此排除影响
        if "::" not in sel and "::" in p:
            continue
        return True
    return False

# 0.6.3 起两套配色都生效的结构件（B 方案：编号块 + 斜线纹带补到深色）
BOTH_SCHEMES = (
    "[data-board-module-head='true']::before",
    "[data-board-module-label='true']::after",
)


def _rules(css: str, ctx: str = ""):
    """把样式表拆成 (选择器, 声明体, 所在 at-rule) 列表。

    条件 at-rule（@media/@supports/@container）递归进去并记下 ctx，
    其余 at-rule（@keyframes 等）跳过。注释先剥掉，避免注释里的花括号干扰。
    """
    text = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i, n = [], 0, len(text)
    while i < n:
        brace = text.find("{", i)
        if brace < 0:
            break
        head = text[i:brace].strip()
        depth, j = 1, brace + 1
        while j < n and depth:
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
            j += 1
        body = text[brace + 1:j - 1]
        if re.match(r"@(media|supports|container)\b", head, re.I):
            out.extend(_rules(body, head))
        elif head and not head.startswith("@"):
            out.append((head, body, ctx))
        i = j
    return out


def _hits(css: str, needle: str):
    """选择器里含 needle 的所有规则（不分 at-rule）。"""
    return [(h, b, c) for h, b, c in _rules(css) if needle in h]


def _body(css: str, head: str, ctx: str = ""):
    """恰好一条规则：选择器全等 head，且不在任何 at-rule 里。"""
    hits = [(h, b) for h, b, c in _rules(css) if h.strip() == head and c == ctx]
    assert len(hits) == 1, f"{head} 应恰好一条规则，实得 {len(hits)}"
    return hits[0][1]


def _body_where(css: str, needle: str):
    """恰好一条规则的选择器里含 needle，返回声明体。"""
    hits = _hits(css, needle)
    assert len(hits) == 1, f"{needle} 应恰好一条规则，实得 {len(hits)}：{[h for h, _, _ in hits]}"
    return hits[0][1]


def _all_bodies(css: str, head: str, ctx: str = ""):
    """选择器全等 head 的所有规则声明拼起来（同一选择器分多处写时用）。"""
    hits = [b for h, b, c in _rules(css) if h.strip() == head and c == ctx]
    assert hits, f"找不到 {head}"
    return "\n".join(hits)


# ---------------------------------------------------------------- 模块序号

def test_module_number_is_real_dom_order():
    """序号来自 DOM 真实顺序（counter），不编数据；面板级 reset，跨 BoardGrid 连续。

    0.6.3 起两套配色都生效（结构件补到深色），故选择器不带 html:not(.dark)。
    反向验证：删掉 counter-reset / counter-increment，序号会全部变成 No.00 或不显示。
    """
    css = theme_css()
    assert "counter-reset: ef-mod" in _all_bodies(css, "[data-board='true']")
    assert "counter-increment: ef-mod" in _all_bodies(css, "[data-board-module='true']")
    body = _body(css, "[data-board-module-head='true']::before")
    assert "counter(ef-mod, decimal-leading-zero)" in body, "编号必须补零"
    assert "'No.'" in body, "编号写法：No.01（rules.md）"
    # 墨底反白：浅色墨底白字；深色由同一套变量自动反成浅墨底深字
    assert "background: var(--ef-ink)" in body
    assert "color: var(--ef-panel)" in body
    # 字段字号 13px / 宽度 112% / 等宽数字
    assert "font-size: 0.8125rem" in body
    assert "font-stretch: 112%" in body
    assert "font-variant-numeric: tabular-nums" in body


def test_module_number_has_no_cut_corner():
    """模块不可点 → 编号块是直角，不切角（切角 = 可点击）。

    反向验证：给编号块加 clip-path，这条必须变红。
    """
    hits = _hits(theme_css(), "[data-board-module-head='true']::before")
    assert hits, "缺编号块规则"
    for _, body, _ in hits:
        assert "clip-path" not in body, "不可点的编号块不得切角"


def test_module_number_hidden_while_editing():
    """编辑态（拖动 / 加卡片）隐藏序号：顺序随时会变，序号只会干扰排版。"""
    css = theme_css()
    body = _body_where(css, "data-editing='true'] [data-board-module-head='true']::before")
    assert "content: none" in body
    # 首页根节点也带 data-editing，两处都要覆盖
    assert "[data-observation-home='true'][data-editing='true']" in css


# ---------------------------------------------------------------- 标题后的斜线纹带

def test_title_band_follows_kit_recipe():
    """带子：label 吃掉剩余宽度，只留纹理带。

    **不带左端墨块**：套件 .ef-bar-title 的墨块是配粗体大标题的，落在 13px 的模块标题
    后面读起来像一颗多余的项目符号（真机截图）。
    0.6.3 起两套配色都生效：浅色 18% 墨；深色降到 16%（与 --ef-contour 同档，
    18% 浅墨压深板 1.67~1.71 超装饰面上限 1.60）。
    反向验证：给带子加回 border-inline-start 墨块，这条必须变红。
    """
    css = theme_css()
    assert "flex: 1 1 auto" in _all_bodies(css, "[data-board-module-label='true']")
    body = _body(css, "[data-board-module-label='true']::after")
    assert "repeating-linear-gradient" in body
    assert "18%" in body, "浓度 18%（浅色，见对比度用例）"
    assert "flex: 1 1 0" in body and "min-width: 0" in body, "窄标题条里带子要能缩没"
    assert "border-inline-start" not in body, "带子左端不要墨块（13px 标题后面像项目符号）"
    dark = _body(css, "html.dark [data-board-module-label='true']::after")
    assert "repeating-linear-gradient" in dark
    assert "16%" in dark, "深色浓度 16%（合规区间内最浓一档）"


def test_title_band_does_not_use_kit_hatch_variable():
    """带子不用现成的 --ef-hatch（22%）：压模块白板会超装饰面上限。

    反向验证：把 18% 换回 var(--ef-hatch)，这条与对比度用例都要变红。
    """
    hits = _hits(theme_css(), "[data-board-module-label='true']::after")
    assert hits, "缺带子规则"
    for _, body, _ in hits:
        assert "--ef-hatch" not in body


def test_band_contrast_within_decorative_range(module):
    """装饰面 1.06~1.60：两套配色各一档都落区间；套件 22% 落区间外（反面对照）。"""
    ratio, mix = _color_tools()
    band = ratio(mix(INK, 0.18, PANEL), PANEL)
    assert 1.06 <= band <= 1.60, f"浅色 18% 带子装饰面对比度 {band:.3f} 超出 1.06~1.60"
    kit = ratio(mix(INK, 0.22, PANEL), PANEL)
    assert kit > 1.60, f"反面对照失效：22% 应超上限，实得 {kit:.3f}"
    # 深色 16% 浅墨压深板（三种纸色 × paper/panel 六个组合）全部落区间
    for name in ("neutral", "warm", "cool"):
        d = module.resolve("yellow", name, "standard")["dark"]
        for key in ("paper", "panel"):
            r = ratio(mix(DARK_INK, 0.16, d[key]), d[key])
            assert 1.06 <= r <= 1.60, f"深色 16% 带子在 {name}/{key} 上 {r:.3f} 超出区间"
    d22 = ratio(mix(DARK_INK, 0.22, DARK_PANEL), DARK_PANEL)
    assert d22 > 1.60, f"反面对照失效：深色 22% 应超上限，实得 {d22:.3f}"


# ---------------------------------------------------------------- 悬停：只有编号块变黄

def test_hover_turns_only_the_number_tag_yellow():
    """悬停 / 聚焦：只有编号块变黄；描边只给浅色（深色黄对深底已有边）。

    整条标题条铺黄被真机否掉（像横幅、黄底上的斜线纹像划痕、编号块像黑砖），
    所以黄只落在编号块上。
    反向验证：把黄底改回标题条（去掉 ::before），这条必须变红。
    """
    css = theme_css()
    rules = [(h, b) for h, b, _ in _rules(css) if "var(--ef-accent)" in b and "module-head" in h]
    assert len(rules) == 1, f"标题条相关的黄底规则应恰好一条，实得 {len(rules)}"
    head, body = rules[0]
    assert "::before" in head, "黄只给编号块，不给整条标题条"
    assert ":hover" in head and ":focus-within" in head, "悬停与聚焦两个状态都要覆盖"
    assert "html:not(.dark)" not in head, "0.6.3 起黄块两套配色都生效"
    assert "background: var(--ef-accent)" in body
    assert "color: var(--ef-on-accent)" in body, "黄底上的字用 --ef-on-accent，不用 --ef-ink"
    # 描边只给浅色：深色再套 #EDEDED 内描边是「白框围黄块」
    edge = _body(
        css,
        "html:not(.dark) [data-board-module='true']:hover [data-board-module-head='true']::before,\n"
        "html:not(.dark) [data-board-module='true']:focus-within [data-board-module-head='true']::before",
    )
    assert "box-shadow: inset 0 0 0 1px var(--ef-ink)" in edge, "浅色下黄块必须有边"
    assert "background" not in edge, "浅色那条只补描边，不重复写底色"


def test_head_itself_is_never_filled_with_accent():
    """标题条本身不得铺黄（skill 明令不做黄底横幅；真机截图里像一条警示带）。"""
    for head, body, _ in _rules(theme_css()):
        if "module-head" in head and "::before" not in head and "::after" not in head:
            assert "var(--ef-accent)" not in body, f"标题条不得铺黄：{head}"


def test_number_tag_is_ink_at_rest():
    """静止时编号块是墨底反白，只有 hover / focus-within 才变黄。

    反向验证：把静止态的 background 改成 var(--ef-accent)，这条必须变红。
    """
    body = _body(theme_css(), "[data-board-module-head='true']::before")
    assert "background: var(--ef-ink)" in body
    assert "color: var(--ef-panel)" in body
    assert "--ef-accent" not in body, "静止态不得是黄底"


def test_ink_on_signal_clears_fill_requirement():
    """强调色填充上墨字 ≥ 7:1（variation.md 的 fill 档要求）。"""
    ratio, _ = _color_tools()
    v = ratio(INK, SIGNAL)
    assert v >= 7.0, f"墨字压黄 {v:.2f}:1 低于 7:1"


# ---------------------------------------------------------------- 模型行编号

def test_model_row_numbering():
    """模型占比行：编号 / 色点 / 名称 / 读数。计数作用域挂在占比条上（后续兄弟可见）。"""
    css = theme_css()
    assert "counter-reset: ef-model-row" in _body(
        css, "html:not(.dark) [data-observation-model-bar='true']")
    assert "counter-increment: ef-model-row" in _body(
        css, "html:not(.dark) [data-observation-model-row]")
    body = _body(css, "html:not(.dark) [data-observation-model-row]::before")
    assert "counter(ef-model-row, decimal-leading-zero)" in body
    assert "color: var(--ef-ink2)" in body, "行内编号用字段样式（次要墨色）"
    assert "background:" not in body, "四行都做墨块会压过读数"


# ---------------------------------------------------------------- 空状态

def test_empty_state_ink_bar_not_hatch():
    """空状态左侧 3px 墨竖条，**不铺斜线纹**。

    skill verification.md：斜线纹只适用于足够大的空占位；套件 .ef-empty 也不铺纹。
    反向验证：给空状态加 repeating-linear-gradient，这条必须变红。
    """
    css = theme_css()
    # 0.6.6 起同名选择器还有 ::after 纹理 / plain 隐藏 / 输出面隐藏多处，
    # 这里只锁「句子底面」那条基础规则（不带伪元素、不在 at-rule / plain 名单里）
    # T13 又补了一条纯 position:relative（点阵的定位上下文，不画底面）→ 排除
    base = [b for h, b, c in _rules(css)
            if "data-observation-board-empty='true'" in h and "::" not in h
            and c == "" and "data-ef-ground" not in h
            and not _is_positioning_only(b)]
    assert len(base) == 1, f"空态底面规则应恰好一条，实得 {len(base)}"
    body = base[0]
    assert "border-inline-start: 3px solid var(--ef-ink)" in body
    assert "padding-inline-start" in body
    for sel in (
        "[data-observation-empty='true']",
        "[data-observation-board-empty='true']",
        "[data-observation-library-empty='true']",
    ):
        assert sel in css, f"缺空状态选择器 {sel}"
        hits = _hits(css, sel)
        assert hits
        for h, b, _ in hits:
            # 0.6.6：句尾 ::after 纹理小标记是独立结构件（test_textures.py 守护），
            # 本用例锁的是空态句子的**底面**不铺纹
            if "::after" in h:
                continue
            assert "repeating-linear-gradient" not in b, f"{sel} 不得铺斜线纹"
            assert "--ef-hatch" not in b


