"""浅色去单调·浅色限定 / stylegate 门控 / 输出面降级（0.6.3 B 方案起，0.6.6 T13 补充）。

从 test_flavor_light.py 拆出（体积门禁：单文件 ≤ 5000 token）。本文件只管
「哪些规则必须限定浅色、哪些必须两套配色都生效、门控后是否整体让位、
强制色与打印下填充块如何退档」。编号块/纹带/空态各自的画法在
test_flavor_light.py，规则解析器仍在那里的 _rules。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403
from test_flavor_light import (
    BOTH_SCHEMES,
    NEW_VISIBLE,
    _all_bodies,
    _is_light_only_rule,
    _is_positioning_only,
    _rules,
)


def test_new_visible_rules_are_light_only():
    """仍只写给浅色的那几条**屏幕**规则必须限定 html:not(.dark)。

    0.6.3 起编号块与斜线纹带已放开到两套配色（见 BOTH_SCHEMES），不在本清单里。
    输出面降级（@media forced-colors / print）故意两套配色都覆盖：强制色与打印
    下深色主题同样会丢边界，不能只管浅色。所以这里只查不在 at-rule 里的规则。
    """
    css = theme_css()
    for sel in NEW_VISIBLE:
        hits = [(h, b) for h, b, c in _rules(css)
                if _is_light_only_rule(sel, h) and c == ""]
        assert hits, f"缺 {sel} 的屏幕规则"
        for head, body in hits:
            # T13：空态点阵的 position:relative 是两套配色都要的定位上下文
            # （不画任何底面），与句尾 ::after 纹理同属结构件，走 test_textures.py
            if _is_positioning_only(body):
                continue
            assert "html:not(.dark)" in head, f"{sel} 未限定浅色：{head}"


def test_structure_parts_apply_to_both_schemes():
    """0.6.3（B 方案）：编号块与斜线纹带是结构件，深浅两套都必须生效。

    反向验证：给任一选择器加回 html:not(.dark)，本用例立刻红（深色下编号/纹带缺席）。
    浅色专用的「补描边」那条允许带门控（它不生成内容，只补边界）；深色档另有
    16% 的覆盖规则（只写浅色 18% 会让深色超装饰面上限）。
    """
    css = theme_css()
    for sel in BOTH_SCHEMES:
        screen = [(h, b) for h, b, c in _rules(css) if sel in h and c == ""]
        assert screen, f"缺 {sel} 的屏幕规则"
        base = [(h, b) for h, b in screen if "html:not(.dark)" not in h]
        assert base, f"{sel} 没有任何两套配色都生效的规则（全被 html:not(.dark) 门控）：{screen}"
        # 带门控的同名规则只能是浅色补充（例如 hover 描边），不能是生成内容的静止态
        for head, body in screen:
            if "html:not(.dark)" in head:
                assert "box-shadow" in body and "content:" not in body, (
                    f"{sel} 的浅色限定规则只能是描边补充：{head}")
                assert ":hover" in head or ":focus-within" in head, (
                    f"{sel} 的浅色限定规则只允许落在悬停态：{head}")
    assert "html.dark [data-board-module-label='true']::after" in css, "深色档必须单独写 16%"
    assert "counter-reset: ef-mod" in _all_bodies(css, "[data-board='true']")
    assert "counter-increment: ef-mod" in _all_bodies(css, "[data-board-module='true']")


def test_new_rules_avoid_is_with_comma():
    """门控按逗号切选择器列表，括号内的逗号会被拆坏 → 新增规则不用 :is(...)。"""
    keys = ("module-head", "module-label", "model-row",
            "observation-empty", "board-empty", "library-empty")
    for head, _, _ in _rules(theme_css()):
        if any(k in head for k in keys):
            assert ":is(" not in head, f"括号内逗号会被门控拆坏：{head}"


def test_new_rules_survive_stylegate(module):
    """门控把 GATE 拼在 html:not(.dark) 之后：新增规则在千禧/复古下必须整体让位。

    逐条断言（不是「能找到一条」）：同一选择器在 print/forced-colors 里也出现，
    只查「存在一条带 GATE 的」会被别的规则救回来，断言就自证了。
    """
    from importlib import import_module

    sg = import_module("endfield_theme.et_stylegate")
    gated = sg.gate_css(theme_css())
    for sel in NEW_VISIBLE:
        # 只查屏幕规则：输出面降级两套配色都覆盖，不带 html:not(.dark)；
        # 空态句尾 ::after 纹理（0.6.6）是两套配色结构件，走 test_textures.py
        hits = [(h, p.strip(), b) for h, b, c in _rules(gated) if c == ""
                for p in h.split(",") if _is_light_only_rule(sel, p)]
        assert hits, f"门控后找不到 {sel} 的屏幕规则"
        for head, part, body in hits:
            assert sg.GATE in part, f"{sel} 门控后没带上 GATE：{part}"
            # 纯定位上下文（T13 点阵的 relative）是两套配色结构件，不要求浅色限定
            if _is_positioning_only(body):
                assert "html:not(.dark)" not in part, (
                    f"{sel} 的定位上下文不该被浅色门控（深色下点阵会飞）：{part}")
                continue
            assert "html:not(.dark)" in part, f"{sel} 门控后丢了浅色限定：{part}"
    # 0.6.3 起结构件两套配色都生效：门控后仍不得带 html:not(.dark)，且必须带 GATE
    for sel in BOTH_SCHEMES:
        heads = [h for h, b, c in _rules(gated)
                 if sel in h and c == "" and "box-shadow" not in b]
        assert heads, f"门控后找不到 {sel} 的屏幕规则"
        for head in heads:
            assert sg.GATE in head, f"{sel} 门控后没带上 GATE：{head}"
    # 输出面降级也必须过门控（否则千禧/复古下会漏出一套描边）
    for head, _, ctx in _rules(gated):
        if ctx.startswith("@media (forced-colors") or ctx.startswith("@media print"):
            for part in head.split(","):
                assert sg.GATE in part, f"输出面规则漏门控：{part.strip()[:70]}"


def test_fill_blocks_have_forced_color_edge():
    """强制色下填充块退成系统色：编号块与黄色标题条各补一条内描边保住边界。"""
    rules = [(h, b) for h, b, c in _rules(theme_css()) if c.startswith("@media (forced-colors")]
    assert rules, "缺 forced-colors 降级"
    joined = " ".join(h + b for h, b in rules)
    assert "outline: 1px solid CanvasText" in joined
    assert "outline-offset: -1px" in joined, "内描边不占布局"
    assert "[data-board-module-head='true']::before" in joined


def test_print_degrades_fill_blocks():
    """打印按「背景被丢掉」写：墨底白字成对翻转，斜线纹带退成一条细线。"""
    rules = [(h, b) for h, b, c in _rules(theme_css()) if c.startswith("@media print")]
    assert rules, "缺 print 降级"
    joined = " ".join(h + b for h, b in rules)
    assert "[data-board-module-head='true']::before" in joined
    assert "background: none" in joined
    assert "color: #000" in joined, "墨底白字不翻转会印成白底白字"
    assert "border-top: 1px solid #000" in joined, "斜线纹不印，带子退成细线"
