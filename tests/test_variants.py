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
    """浅色下所有图表系列取墨阶，强调色不参与数据。

    宿主的 --stats-series-0 = hsl(--color-chart-1)，series-5..7 还是
    color-chart-1/2/3 的 50% 版——所以源头必须改。0.5.6 之前浅色 chart-1
    是强调色，第 5 个以后的模型在图例里就是一个压白纸的小黄方块
    （真机：mimo-v2.5 前那个方块没有边界）。
    反向验证：把浅色 chart-1 改回 a_hsl，下面第一条立刻红。
    """
    import re
    v = module.resolve("yellow", "neutral", "standard")
    pre = module.build_preamble(v)
    light_block = pre.split("html.dark{")[0]
    dark_block = pre.split("html.dark{")[1]
    light = dict(re.findall(r"--color-chart-(\d):([^;]+);", light_block))
    assert set(light) == {"1", "2", "3", "4", "5"}, light
    for k, val in light.items():
        assert re.match(r"^0\.0 0\.0% [\d.]+% !important$", val.strip()), (
            f"浅色 chart-{k} 不是墨阶：{val}"
        )
    # 墨阶要从深到浅排开，否则系列之间分不出
    ls = [float(light[k].split()[2].rstrip('%')) for k in "12345"]
    assert ls == sorted(ls) and ls[0] < 15 and ls[-1] > 80, ls
    # 深色仍以强调色为主数据色（深底上黄可见），但第 5 色必须是墨阶：
    # 宿主的 --stats-series-4 在页面作用域外直接取 hsl(--color-chart-5)，
    # 留着薄荷绿就会在弹层/表格里冒出一段绿数据。
    assert "--color-chart-1:59.6 100% 50% !important" in dark_block
    dark5 = re.search(r"--color-chart-5:([^;]+);", dark_block)
    assert dark5 and dark5.group(1).strip().startswith("0.0 0.0%"), (
        f"深色 chart-5 不是墨阶：{dark5 and dark5.group(1)}"
    )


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


