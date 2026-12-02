"""0.5.0 全站结构强化：标题 / 细线 / 记录行 / 大数字（第 3 部分）

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


def test_hover_states_are_deliberate():
    """悬停只抬一层，不许出现「跟着鼠标走的色块」或黄底白图标。

    真机（0.5.6）三张截图：
    - 日历里鼠标划过整周都在抖、左边落一条黄竖线——react-day-picker 是
      <table role="grid">，被 `tbody tr:hover { translateX(6px) }` 和首格 ::before
      色条一起抓走了；
    - 配置分区下拉每一行是 secondary 按钮，悬停整行变强调色，和「当前分区」混淆；
    - 按钮悬停变黄底时图标还是宿主写死的浅色，白图标压黄底看不清。
    反向验证：任意一条改回去，本用例红。
    """
    import re
    d = _decls()
    cal = re.search(r"table\[role='grid'\] tbody tr > td:first-child::before\s*\{([^}]*)\}", d)
    assert cal and "content: none" in cal.group(1), "日历首格还在落色条"
    cal_row = re.search(r"table\[role='grid'\] tbody tr,\s*table\[role='grid'\] tbody tr:hover\s*\{([^}]*)\}", d)
    assert cal_row and "transform: none" in cal_row.group(1), "日历行悬停还在位移"

    logo = re.search(r"\[data-observation-logo\]:hover \[data-observation-logo-mark\][^{]*\{([^}]*)\}", d)
    assert logo and "box-shadow: none" in logo.group(1), "logo 悬停又画环了"

    menu = re.search(r"\[data-config-section-menu-row\]\[data-dashboard-button\]:hover[^{]*\{([^}]*)\}", d)
    assert menu, "缺分区下拉悬停规则"
    body = menu.group(1)
    # 用户 12-02 明确要「悬停整行变黄」：整行填强调色，字/图标一律取恒墨
    # --ef-on-accent。这里不许出现 var(--ef-ink)——深色下它是 #EDEDED，
    # 就是第四轮"白图标压黄底"那个事故。
    assert "background: var(--ef-accent)" in body, "悬停没有把整行填成强调色"
    assert "var(--ef-on-accent)" in body, "黄底前景没用 --ef-on-accent"
    assert "var(--ef-ink)" not in body, "黄底上又在用配色墨（深色会变白字）"
    icon = re.search(
        r"\[data-config-section-menu-row\]\[data-dashboard-button\]:hover"
        r" :is\(span, svg[^{]*\{([^}]*)\}", d)
    assert icon, "缺「黄底上的图标/文字取墨」规则"
    assert "var(--ef-on-accent)" in icon.group(1), "钉固图标与文字没跟着转墨"
    # 宿主的属性名是 data-config-section-menu-row，少写 -row 整条规则静默失效：
    # 单测会因为断言里同样写错而照旧通过，真机则"像没装一样"（0.5.6 事故）。
    assert "[data-config-section-menu][data-dashboard-button]" not in d, (
        "属性名少了 -row：宿主是 data-config-section-menu-row，这条选择器永远不命中"
    )
    # 真正跟着鼠标走的灰块是宿主的滑动高亮层（行的兄弟节点，不在行里）。
    glide = re.search(
        r"\[role='menu'\]:has\(\[data-config-section-menu-row\]\)\s*>\s*"
        r"\[data-modern-glide-highlight\]\s*\{([^}]*)\}", d)
    assert glide, "缺「关掉分区菜单的滑动高亮层」规则"
    assert "display: none" in glide.group(1)

    start = d.find(".dashboard-button--secondary:hover :is(svg,")
    assert start > 0, "缺「黄底上的图标取墨」规则"
    brace = d.find("{", start)
    head = d[d.rfind("}", 0, start) + 1: brace]
    assert "var(--ef-on-accent)" in d[d.find("{", start): d.find("}", start)]
    assert "--outline" in head, "轮廓按钮也要覆盖"
    # --default 不能进这条：它的黄是 280ms 擦入的伪元素，图标立刻转墨会先「消失」一下
    assert "--default" not in head, "主按钮的图标不要在这里转墨"
