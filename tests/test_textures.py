"""装饰纹理·契约与浓度（0.6.6，theme/parts/85-textures.css §26）。

决策记录 docs/decisions-textures.md（T1–T14）；skill 收录裁决 D1–D13。
本文件只管「所有纹理共同遵守的契约」：单色 token、对比度带、静态惰性、
不插 DOM/不编数据、plain 整组隐藏、撤销锚点不得回潮。
锚点各自的几何在 test_textures_anchors.py，skill 大件与门控/输出面在
test_textures_skill.py。共享常量见 _tex_common.py。
"""

from __future__ import annotations

from importlib import import_module

from _tex_common import *  # noqa: F401,F403

# ---------------------------------------------------------------- 浓度与对比度

def test_textures_use_contour_token_only():
    """单色走 --ef-contour：不新增颜色、不用字面色值、不用 22% 的 --ef-hatch。

    唯一例外（T12）：侧栏散热缝在**恒深命令栏**上，--ef-contour 是「墨压纸」
    方向（浅色墨 #161616 压 #161616 = 1.000:1，整块隐形）→ 允许用侧栏既有
    字色 #EDEDED 混色。例外必须钉死只此一处、只此一个色值、浓度 16%。

    反向验证：把任一 var(--ef-contour) 换成 #999 或 var(--ef-hatch)，本条红；
    把散热缝改回 var(--ef-contour)，或把例外扩散到第二个锚点，本条也红。
    """
    import re

    rules = _tex_rules(theme_css())
    assert rules, "缺纹理规则"
    literal_users = []
    for h, b, _ in rules:
        assert "--ef-hatch" not in b, f"纹理不得用 22% 套件纹：{h[:60]}"
        literals = set(re.findall(r"#[0-9A-Fa-f]{3,8}\b", b))
        if literals - {"#000"}:
            literal_users.append((h, literals))
            assert literals <= {"#000", VENT_INK}, (
                f"除 mask #000 与散热缝 {VENT_INK} 外不得引入字面颜色：{h[:60]} → {literals}")
    assert len(literal_users) == 1 and VENT_SELECTOR in literal_users[0][0], (
        f"字面色例外只允许散热缝一处：{[h[:60] for h, _ in literal_users]}")
    gen = [(h, b) for h, b, c in _tex_rules(theme_css())
           if "content: ''" in b and c == ""]
    assert gen, "缺纹理生成规则"
    for h, b in gen:
        if VENT_SELECTOR in h:
            assert f"{VENT_INK} 16%" in b, (
                "散热缝必须用侧栏字色 #EDEDED 16%（恒深底上 --ef-contour 隐形）")
            assert "var(--ef-contour)" not in b, (
                "散热缝不得改回 --ef-contour：浅色主题下 1.000:1 整块看不见")
        else:
            assert "var(--ef-contour)" in b, f"纹理未走 --ef-contour：{h[:60]}"


def test_texture_contrast_within_decorative_band(module):
    """12 组（三纸色 × 深浅 × paper/panel）+ 命令栏 1 组全落 1.06~1.60。

    浓度读产物真值。反面对照三组：深色 18% 必超上限（所以降到 16%）；
    16% 在 neutral/warm chip 底 ≥1.60（所以纹理不落 chip 面，T10）；
    命令栏上 18% 超上限、浅色墨压命令栏 = 1.000（所以散热缝用 #EDEDED 16%）。
    """
    import re

    V = import_module("endfield_theme.et_variants")
    ratio, mix = _color_tools()
    pre = module.build_preamble(module.resolve("yellow", "neutral", "standard"))
    light_block, dark_block = pre.split("html.dark{")
    pat = r"--ef-contour:color-mix\(in srgb, var\(--ef-ink\) (\d+)%"
    lp = int(re.search(pat, light_block).group(1))
    dp = int(re.search(pat, dark_block).group(1))
    assert (lp, dp) == (18, 16), f"浓度基线变了：浅 {lp}% / 深 {dp}%"

    for pname, pv in V.PAPERS.items():
        for mode, ink, pct in (("light", V.INK_LIGHT, lp / 100),
                               ("dark", V.INK_DARK, dp / 100)):
            for bn in ("paper", "panel"):
                bg = pv[mode][bn]
                v = ratio(mix(ink, pct, bg), bg)
                assert 1.06 <= v <= 1.60, (
                    f"{pname}/{mode}/{bn} 纹理对比度 {v:.3f} 超出 1.06~1.60")
    for pname, pv in V.PAPERS.items():
        for bn in ("paper", "panel"):
            bg = pv["dark"][bn]
            assert ratio(mix(V.INK_DARK, 0.18, bg), bg) > 1.60, (
                f"反面对照失效：{pname}/{bn} 深色 18% 本应超上限")
    for pname in ("neutral", "warm"):
        bg = V.PAPERS[pname]["dark"]["chip"]
        assert ratio(mix(V.INK_DARK, 0.16, bg), bg) >= 1.60, (
            f"反面对照失效：{pname} 深色 chip 底 16% 本应触上限")

    # T12 散热缝：命令栏两套主题恒深（et_variants.COMMAND_BAR），只有一组底面
    bar = V.COMMAND_BAR
    v = ratio(mix(VENT_INK, 0.16, bar), bar)
    assert 1.06 <= v <= 1.60, f"散热缝对比度 {v:.3f} 超出 1.06~1.60"
    assert ratio(mix(VENT_INK, 0.18, bar), bar) > 1.60, (
        "反面对照失效：命令栏 18% 本应超上限（所以取 16%）")
    assert ratio(mix(V.INK_LIGHT, 0.18, bar), bar) < 1.06, (
        "反面对照失效：浅色墨压恒深命令栏本应几乎无对比（所以不能走 --ef-contour）")


# ---------------------------------------------------------------- 纯装饰契约

def test_textures_are_static_and_inert():
    """静态无动画、不拦指针：生成态不得有 animation/transition，必须 pointer-events:none。

    反向验证：给任一纹理加 animation 或删 pointer-events，本条红。
    """
    for h, b, _ in _tex_rules(theme_css()):
        if "content: ''" not in b:
            continue
        assert "pointer-events: none" in b, f"纹理会拦点击：{h[:60]}"
        assert "animation" not in b and "transition" not in b, (
            f"装饰纹理必须静态：{h[:60]}")


def test_no_new_rounded_corners_or_clip():
    """不新增圆角例外、不切角（切角=可点击语义，装饰不得暗示可点）。"""
    for h, b, _ in _tex_rules(theme_css()):
        assert "border-radius" not in b, f"纹理不得新增圆角：{h[:60]}"
        assert "clip-path" not in b, f"装饰不得切角：{h[:60]}"


def test_no_dom_insertion_or_counters():
    """纯 CSS 贴花：不编数据（无 counter()/attr() 生成内容），content 只能是空串或 none。"""
    for h, b, _ in _tex_rules(theme_css()):
        assert "counter(" not in b and "attr(" not in b, f"装饰不编数据：{h[:60]}"
        for line in b.splitlines():
            line = line.strip()
            if line.startswith("content:"):
                val = line[len("content:"):].strip().rstrip(";").strip()
                val = val.replace("!important", "").strip()
                assert val in ("''", '""', "none"), f"content 只能是空串/none：{line}"

# ---------------------------------------------------------------- plain 隐藏（T5）

def test_plain_ground_hides_every_texture():
    """ground=plain：12 个锚点一个不漏全部 content:none（T5，不新增配置维度）。

    反向验证：从 26i 名单删掉任一锚点，本条红。
    """
    rules = [(h, b) for h, b, c in _rules(theme_css())
             if "data-ef-ground='plain'" in h and c == ""]
    assert rules, "缺 plain 隐藏规则"
    joined_heads = "\n".join(h for h, _ in rules)
    for t in TEX_PSEUDOS:
        assert t in joined_heads, f"plain 名单漏了 {t}"
    for h, b in rules:
        if any(t in h for t in TEX_PSEUDOS):
            assert "content: none" in b, f"plain 隐藏不是 content:none：{h[:60]}"


# ---------------------------------------------------------------- T11/T12 撤销死锚点

def test_retired_anchors_are_gone():
    """四个锚点已撤销，纹理文件与输出面名单都不得再出现。

    T11（源码证明无落点或无留白）：
    - stats-ticker：StatisticsPage 全站唯一调用点 logs.tsx:1301 恒传 embedded，
      statistics/index.tsx:119 的非嵌入 <header data-stats-ticker> 真机永不渲染；
    - board-rule-line：BoardRule 6 处（ObservationHome:849、statistics/index:145、
      TrendSection:68、ReliabilitySection:49、DistributionSection:84、
      DetailSection:157）line 之后全部紧跟控件/长文本 label，右端无空白；
    - card-content :has(+footer)：CardFooter 全站仅 4 处（HostUpdateSection:148、
      PluginDependenciesSection:116、pack-market:255/392），排除对话框后仅 3 处。
    T12（用户裁决「十字删除」）：
    - board-module::after：看板模块十字整件撤销（T11 曾从 screen 迁到此处）。

    反向验证：把任一撤销锚点加回 85-textures.css 或输出面名单，本条红。
    """
    tex_file = _tex_source()
    for t in TEX_RETIRED:
        assert t not in tex_file, f"已撤销的锚点又回来了：{t}"
    # 输出面名单同步撤销（否则名单里留着不存在的锚点，假绿）
    out_file = (CSS_PARTS_DIR / "75-output-faces.css").read_text(encoding="utf-8")
    for t in TEX_RETIRED:
        assert t not in out_file, f"输出面名单仍留着已撤销锚点：{t}"
    # plain 名单也不得留死锚点
    plain = [(h, b) for h, b, c in _rules(theme_css())
             if "data-ef-ground='plain'" in h]
    joined = "\n".join(h for h, _ in plain)
    for t in TEX_RETIRED:
        assert t not in joined, f"plain 名单仍留着已撤销锚点：{t}"
