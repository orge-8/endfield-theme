"""变体解析与 preamble：六维取值、强调色、图表色阶

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


# ---------------------------------------------------------------- 变体解析

def test_resolve_defaults(module):
    v = module.resolve("lime", "neutral", "compact")
    assert v["accentHex"] == "#B8FF3D"
    assert v["scale"] == 0.9375
    assert v["light"]["paper"] == "#F4F4F2"
    assert v["dark"]["paper"] == "#191919"


def test_resolve_invalid_falls_back(module):
    v = module.resolve("red", "hot", "huge")
    assert v["accent"] == "yellow"
    assert v["paper"] == "neutral"
    assert v["density"] == "compact"


def test_default_accent_is_standard_yellow(module):
    """0.5.0 新配置默认标准黄；显式选择 lime 等其它配色仍然可用。"""
    cfg = module.EndfieldThemeConfig()
    assert cfg.appearance.accent == "yellow"
    default = module.resolve(cfg.appearance.accent, "neutral", "compact")
    assert default["accentHex"] == "#FFFA00"
    lime = module.resolve("lime", "neutral", "compact")
    assert lime["accentHex"] == "#B8FF3D"


def test_resolve_all_combinations(module):
    for a in ("yellow", "lime", "ice", "amber"):
        for p in ("neutral", "warm", "cool"):
            for d in ("compact", "standard", "roomy"):
                v = module.resolve(a, p, d)
                assert v["accent"] == a and v["paper"] == p and v["density"] == d


def test_hex_to_hsl_known_values(module):
    from importlib import import_module
    ev = import_module("endfield_theme.et_variants")
    assert ev.hex_to_hsl("#FFFFFF") == "0.0 0.0% 100.0%"
    assert ev.hex_to_hsl("#000000") == "0.0 0.0% 0.0%"
    assert ev.hex_to_hsl("#FF0000") == "0.0 100.0% 50.0%"


# ---------------------------------------------------------------- preamble

def test_preamble_important_overrides(module):
    v = module.resolve("yellow", "neutral", "standard")
    pre = module.build_preamble(v)
    # dashboard 管线写行内样式，必须 !important 才压得住
    assert "--visual-radius-lg:0px !important" in pre
    assert "--visual-shadow-md:none !important" in pre
    assert "html.dark{" in pre, "缺深色主题块"


def test_light_chart_series_are_ink(module):
    """两套配色下所有图表系列都取墨阶，强调色不参与数据（0.6.3 柱图统一成墨阶）。

    宿主的 --stats-series-0 = hsl(--color-chart-1)，series-5..7 还是
    color-chart-1/2/3 的 50% 版——所以源头必须改。0.5.6 之前浅色 chart-1
    是强调色，第 5 个以后的模型在图例里就是一个压白纸的小黄方块
    （真机：mimo-v2.5 前那个方块没有边界）。
    0.6.3（用户裁决「柱图统一成墨阶」）起深色也走墨阶（CHART_DARK），
    不再让整片黄柱出现——两套主题只差亮度，数据语义完全一致。
    反向验证：把任一分支的 chart-1 改回强调色 HSL，下面断言立刻红。
    """
    import re
    v = module.resolve("yellow", "neutral", "standard")
    pre = module.build_preamble(v)
    light_block = pre.split("html.dark{")[0]
    dark_block = pre.split("html.dark{")[1]
    for name, block in (("light", light_block), ("dark", dark_block)):
        m = dict(re.findall(r"--color-chart-(\d):([^;]+);", block))
        assert set(m) == {"1", "2", "3", "4", "5"}, f"{name} 缺系列色：{m}"
        for k, val in m.items():
            assert re.match(r"^0\.0 0\.0% [\d.]+% !important$", val.strip()), (
                f"{name} chart-{k} 不是墨阶：{val}"
            )
        # 墨阶要从深到浅排开（浅色 8.6%→85%，深色 92.9%→30% 反序），
        # 否则系列之间分不出
        ls = [float(m[k].split()[2].rstrip('%')) for k in "12345"]
        if name == "light":
            assert ls == sorted(ls) and ls[0] < 15 and ls[-1] > 80, ls
        else:
            assert ls == sorted(ls, reverse=True) and ls[0] > 85 and ls[-1] < 40, ls
        # 强调色不得出现在任何一档
        assert f"--color-chart-1:{v['accentHsl']}" not in block, (
            f"{name} chart-1 不得再取强调色")


def test_preamble_primary_is_ink_in_both_schemes(module):
    """深浅两套 primary 都取墨：text-primary 是文字色，强调色只做填充。

    反向验证：深色曾取强调色，真机插件页一页 1268 个黄字（每卡 4 个数字）。
    把深色 primary 改回 accent，本用例立刻红。
    """
    v = module.resolve("lime", "neutral", "compact")
    pre = module.build_preamble(v)
    light_block = pre.split("html.dark{")[0]
    dark_block = pre.split("html.dark{")[1]
    light_ink = "0.0 0.0% 8.6%"      # INK_LIGHT
    dark_ink = "0.0 0.0% 92.9%"      # INK_DARK
    accent_hsl = v["accentHsl"]
    assert f"--color-primary:{light_ink} !important" in light_block, "浅色 primary 必须是墨色"
    assert f"--color-primary:{accent_hsl} !important" not in light_block
    assert f"--color-primary:{dark_ink} !important" in dark_block, "深色 primary 也必须是墨色"
    assert f"--color-primary:{accent_hsl} !important" not in dark_block, "深色 primary 不得再用强调色"
    # 四种强调色下两套 primary 恒为墨
    for a in ("yellow", "lime", "ice", "amber"):
        p = module.build_preamble(module.resolve(a, "neutral", "compact"))
        assert f"--color-primary:{light_ink} !important" in p.split("html.dark{")[0]
        assert f"--color-primary:{dark_ink} !important" in p.split("html.dark{")[1]


def test_css_accent_fills_and_status(module):
    """强调色只做填充：选中件显式 --ef-accent；状态色不用红绿。"""
    css = theme_css()
    # 选中/当前填充件
    assert ".bg-primary.text-primary-foreground" in css
    # 分段条：成功/运行=墨、加载中=墨45%、熔断=墨72%、失败=强调色（红色仍只给删除）
    assert "[data-dashboard-segmented-meter='true'] > span {" in css
    assert "[data-dashboard-segmented-meter='true'] > span.bg-primary {" in css
    assert "[data-dashboard-segmented-meter='true'] > span.bg-sky-500 {" in css
    assert "[data-dashboard-segmented-meter='true'] > span.bg-red-500," in css
    assert "[data-dashboard-segmented-meter='true'] > span.bg-destructive {" in css
    # 状态灯：方形无辉光，error 不用红
    assert "[data-status-light='true'][data-status='error']" in css
    assert "box-shadow: none !important" in css
    # 统计告警色改墨
    assert "--stats-alert: var(--ef-ink)" in css


def test_preamble_dark_trace_is_accent(module):
    v = module.resolve("ice", "cool", "standard")
    pre = module.build_preamble(v)
    dark_block = pre.split("html.dark{")[1]
    # 深色主题 ring/trace = 强调色；浅色 = 墨色
    assert "--color-ring:191.9 100% 74.5% !important" in dark_block
    light_block = pre.split("html.dark{")[0]
    assert "--color-ring:0.0 0.0% 8.6% !important" in light_block


def test_preamble_density_scales_type(module):
    compact = module.build_preamble(module.resolve("lime", "neutral", "compact"))
    roomy = module.build_preamble(module.resolve("lime", "neutral", "roomy"))
    assert "--typography-font-size-base:0.9375rem !important" in compact
    assert "--typography-font-size-base:1.0625rem !important" in roomy


def test_preamble_paper_variants_differ(module):
    warm = module.build_preamble(module.resolve("lime", "warm", "standard"))
    cool = module.build_preamble(module.resolve("lime", "cool", "standard"))
    assert "--ef-paper:#F3F1EA" in warm
    assert "--ef-paper:#F0F3F5" in cool
    assert warm != cool




def test_accent_text_tier_only_used_by_update_hint_borders(module):
    """强调色的「能写字 / 画线」压暗档：0.6.1 登记，0.6.5 起只许给更新提示的浅色边框用。

    用户裁决（2026-12-23）：升级提示黄块的边「墨边换成同色相压暗档」。
    边界仍然很窄——只许出现在 §18b 更新提示的浅色描边规则里，且**不得当文字色**：
    浅色下带颜色的字一律取墨（0.5.6 真机 1268 个黄字）。
    反向验证：把 ACCENTS 里的 text 档删掉，本用例立刻红。
    """
    import re

    expected = {"yellow": "#747100", "lime": "#4E7A00", "ice": "#007895", "amber": "#966300"}
    for name, text in expected.items():
        pre = module.build_preamble(module.resolve(name, "neutral", "compact"))
        assert f"--ef-accent-text:{text}" in pre, f"{name} 缺文字档"
    css = theme_css()
    uses = re.findall(r"([^{}]+)\{[^}]*var\(--ef-accent-text\)[^}]*\}", css)
    assert uses, "文字档应有消费者（§18b 更新提示的浅色描边）"
    for sel in uses:
        s = sel.strip()
        assert s.startswith("html:not(.dark)"), f"压暗档只许在浅色用：{s[:80]}"
        assert (
            "data-plugin-update-button" in s
            or "data-plugin-update-ribbon" in s
            or "border-orange-500" in s
        ), f"压暗档跑出了更新提示的范围：{s[:80]}"
    assert not re.search(r"(?<!border-)color:\s*var\(--ef-accent-text\)", css), (
        "压暗档不得当文字色（border-color 除外）"
    )


def test_progress_blue_registered_but_unused(module):
    """0.6.1：进度蓝登记进 preamble，但 dashboard 无「进行中大数字」场景。

    核宿主 1.10.8 源码：13 处 data-board-number 全是累计值或静态读数。
    CSS 里不得出现 var(--ef-info) —— 进度条/滑条保持强调色。
    """
    pre = module.build_preamble(module.resolve("yellow", "neutral", "compact"))
    assert "--ef-info:#0092DC" in pre
    assert "--ef-info-ink:#0075B3" in pre
    css = theme_css()
    assert "var(--ef-info)" not in css, "进度蓝登记但不许被消费"


def test_settings_tabs_active_is_accent_view_switch():
    """0.6.1：设置页顶栏页签是整页切换（算导航），当前段用强调色块。

    其余 Radix Tabs 与选值分段必须保持墨底反白——一屏黄块最多三处。
    反向验证：把 settings-tabs 的 active 改回 var(--ef-ink)，本用例立刻红。
    """
    css = theme_css()
    block = css.split("[data-dashboard-settings-tabs='true'][data-state='active']")[1][:300]
    assert "background: var(--ef-accent) !important" in block, "设置页顶栏当前段应为强调色"
    assert "color: var(--ef-on-accent) !important" in block, "黄底上的字必须用 --ef-on-accent"
    # 通用页签仍是墨底反白（页内切换 / 选值）
    generic = css.split("[role='tab'][data-state='active']")[1][:300]
    assert "background: var(--ef-ink) !important" in generic, "通用页签应保持墨底反白"


def test_progress_bar_220ms_matches_skill_figfill():
    """0.6.1：进度条按格跳 240ms → 220ms，对齐 skill motion.md 的 figFill 档。"""
    css = theme_css()
    assert "transition: transform 220ms steps(24, end)" in css
    assert "transform 240ms steps(24, end)" not in css


def test_theme_reveal_duration_follows_radius():
    """0.6.1：深浅揭幕时长按半径算（240–600ms，恒定约 3000 像素/秒）。

    反向验证：把 fx.js 里的 Math.max(240, Math.min(600, r / 3)) 改回固定 420，本用例立刻红。
    """
    fx = (PLUGIN_DIR / "theme" / "endfield-fx.js").read_text(encoding="utf-8")
    assert "Math.max(240, Math.min(600, r / 3))" in fx
    assert "duration: 420" not in fx, "揭幕不应再是固定 420ms"
