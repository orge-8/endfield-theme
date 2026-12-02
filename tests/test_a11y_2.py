"""0.4.4 无障碍焦点环 / 提示条 / 报错去红 / 深色装饰面（第 2 部分）

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


def test_log_page_inline_colors_taken_over():
    """日志页的内联色（模块名的调色板 / 级别标签）必须由主题接管。

    反向验证：删掉 [data-log-module='true'] 或 [data-log-message='true'] 那两条，
    日志页会重新出现蓝/青/橙模块名与黑字压深底（实测 1.54:1）。
    """
    d = _decls()
    assert "[data-log-module='true']" in d, "日志模块名内联色未接管"
    assert "[data-log-message='true'] *" in d, "日志正文内的内联色未接管"
    assert "[data-log-timestamp='true']" in d
    assert "[data-log-level='ERROR'] [data-log-message='true']" in d, "错误级别应靠字重表达"
    # 色系覆盖要够：宿主实际用到 teal / cyan / violet / purple / fuchsia / rose
    for fam in ("teal", "cyan", "violet", "purple", "fuchsia", "rose", "lime"):
        assert f"[class*='bg-{fam}-']" in d, f"底色缺 {fam} 系"
        assert f"[class*='text-{fam}-']" in d, f"文字色缺 {fam} 系"
    assert "[class*='ring-sky-']" in d, "级别标签的彩色描边环未清零"
    assert "[class*='text-muted-foreground/']" in d, "次要文字的透明度变体会掉到 4.43:1"


def test_leftover_radius_and_scale_entrances():
    """分段控件/增量胶囊的残留圆角清零；宿主两个缩放入场停表。"""
    d = _decls()
    assert "[data-pill-nav] button" in d and "[data-pill-nav] span" in d
    assert "[data-stats-delta]" in d
    assert "[data-dashboard-checkbox='true']" in d
    assert "[data-dashboard-radio-indicator='true']" in d
    assert "[data-dashboard-option-card='true'] [data-option-part='indicator'] svg" in d
    block = d.split("[data-dashboard-checkbox='true']")[1][:400]
    assert "animation: none !important" in block, "勾选框压缩动画必须停表"


def test_primary_button_ink_not_accent_fill():
    """主按钮静止必须是墨底（深色=浅墨、浅色=墨），黄穿才有落点。

    反向验证：把 `.bg-primary.text-primary-foreground` 的填充规则改回不排除
    `.dashboard-button`，主按钮立刻变成黄底墨字（0.5.6 真机症状），本用例红。
    """
    import re
    d = _decls()
    fill = re.search(r"\.bg-primary\.text-primary-foreground([^{]*)\{([^}]*)\}", d)
    assert fill, "缺强调色填充规则"
    assert ":not(.dashboard-button)" in fill.group(1), "填充规则必须排除按钮"
    assert "background: var(--ef-accent) !important" in fill.group(2)

    btn = re.search(
        r"\.dashboard-button--default\s*\{([^}]*)\}", d
    )
    assert btn, "缺主按钮规则"
    body = btn.group(1)
    assert "background-color: var(--ef-ink) !important" in body, "主按钮底色应为墨（长写）"
    assert "color: var(--ef-paper) !important" in body


def test_notice_skin_only_on_real_toast():
    """提示条外观只上给真 toast；裸 [role='status'] 不得被套壳。

    反向验证：把选择器改回 `[role='status'], .toast, ...`，图表 tooltip
    会重新吃到 4px 竖旗（0.5.6 真机症状：页面底部凭空出现白底细框 + 黄旗）。
    """
    import re
    d = _decls()
    rule = re.search(
        r"\[data-dashboard-toast='true'\], \.toast, \[role='status'\]\[data-state\]\s*\{([^}]*)\}", d
    )
    assert rule, "缺提示条外观规则"
    body = rule.group(1)
    assert "border-left: 4px solid var(--ef-ink) !important" in body

    # 裸 [role='status'] 不得再作为提示条选择器（上面的精确匹配已覆盖，这里守住意图）
    bare = re.search(r"(?<![\]\w-])\[role='status'\]\s*,\s*\.toast", d)
    assert bare is None, "提示条规则不得再命中裸 [role='status']"

    # 图表 tooltip：细线面板、无竖旗
    tip = re.search(
        r"\[data-dashboard-floating-content='true'\],[\s\S]{0,240}?\.recharts-default-tooltip\s*\{([^}]*)\}", d
    )
    assert tip, "缺图表 tooltip 面板规则"
    tbody = tip.group(1)
    assert "border-left: 1px solid var(--ef-rule) !important" in tbody, "tooltip 不得带竖旗"


def test_contour_decor_within_band_all_variants(module):
    """等高线装饰面：三纸色 × 深浅 × paper/panel 共 12 组必须落 1.06~1.60。

    深色 18% 会到 1.670~1.712 超上限，故降到 16%（1.570~1.590）。
    反向验证：把 dark_own 里的 16% 改回 18%，这条立刻红。
    """
    import re
    from importlib import import_module
    V = import_module("endfield_theme.et_variants")
    ratio, mix = _color_tools()
    # 读产物真值：从 build_preamble 的实际输出里取百分比，不读源码常量
    pre = module.build_preamble(module.resolve("lime", "neutral", "compact"))
    light_block, dark_block = pre.split("html.dark{")
    pat = r"--ef-contour:color-mix\(in srgb, var\(--ef-ink\) (\d+)%"
    lm = re.search(pat, light_block)
    dm = re.search(pat, dark_block)
    assert lm, "浅色块缺 --ef-contour 声明"
    assert dm, "深色块必须自带 --ef-contour 覆盖（否则沿用浅色 18% 会超装饰区间上限）"
    lp, dp = int(lm.group(1)), int(dm.group(1))
    assert lp == 18, "浅色等高线保持 18%（用户要求加强）"
    assert dp == 16, "深色等高线须降到 16% 才落装饰区间"

    for pname, pv in V.PAPERS.items():
        for mode, ink, pct in (("light", V.INK_LIGHT, lp / 100),
                               ("dark", V.INK_DARK, dp / 100)):
            for bn in ("paper", "panel"):
                bg = pv[mode][bn]
                v = ratio(mix(ink, pct, bg), bg)
                assert 1.06 <= v <= 1.60, (
                    f"{pname}/{mode}/{bn} 装饰面对比度 {v:.3f} 超出 1.06~1.60"
                )
    # 反面对照：深色沿用 18% 必超上限
    for pname, pv in V.PAPERS.items():
        for bn in ("paper", "panel"):
            bg = pv["dark"][bn]
            v = ratio(mix(V.INK_DARK, 0.18, bg), bg)
            assert v > 1.60, "反面对照失效：深色 18% 本应超上限"


def test_new_rules_survive_stylegate(env):
    """门控后 0.4.4 新规则逐分支仍带官方风格让位前缀。"""
    plugin, dist = env
    _apply(plugin)
    html = (dist / "index.html").read_text(encoding="utf-8")
    style = html.split('id="endfield-theme-style"')[1].split("</style>")[0]
    gate = _gate()
    # 注意：门控会把 html.dark X 改写成 html.dark:not(...):not(...) X，
    # 所以深色分支不能按 "html.dark [role='status']" 字面找。
    for key in (
        "button:focus-visible",
        "[role='switch']:focus-visible",
        "[role='status']",
    ):
        assert key in style, f"产物里缺 {key}"
        idx = style.index(key)
        start = max(style.rfind("}", 0, idx), style.rfind("{", 0, idx)) + 1
        end = style.index("{", idx)
        for b in style[start:end].split(","):
            assert gate in b, f"{key} 分支未门控：{b.strip()[:90]}"
    # 深色提示条竖旗分支单独验（门控后形态 html.dark:not(...):not(...) [role='status']）
    import re
    assert re.search(r"html\.dark" + re.escape(gate) + r" \[data-dashboard-toast='true'\]", style), (
        "产物里缺深色提示条竖旗规则"
    )


