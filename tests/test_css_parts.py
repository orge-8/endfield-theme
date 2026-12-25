"""样式表拆分后的完整性：分节文件必须拼回一张完整、有序、可注入的表。

0.5.6 把 103 KB 的 `theme/endfield-theme.css` 按设计分节拆成 `theme/parts/*.css`，
守住仓库「单文件 ≤ 5000 token（≈20 KB）」的体积门禁。拆分最容易出的错是
**顺序错 / 漏一节 / 段落被截断**，这三类都不会让浏览器报错，只会让某段皮肤悄悄失效，
所以这里用结构断言把它们钉住。
"""

from __future__ import annotations

import re

from _util import CSS_PARTS_DIR, PLUGIN_DIR, _apply, theme_css


def test_parts_cover_every_section_in_order():
    """每个分节头都必须恰好出现一次，且文件顺序 = 节号顺序。"""
    parts = sorted(CSS_PARTS_DIR.glob("*.css"))
    assert len(parts) >= 5, "分节文件太少，等于没拆"

    heads = []
    for p in parts:
        text = p.read_text(encoding="utf-8")
        nums = re.findall(r"^/\* =+ ([0-9]+[a-z0-9]*)\. ", text, flags=re.M)
        assert nums, f"{p.name} 没有分节头，可能被截断"
        heads.extend(nums)

    # 节号在整表里唯一且连续；顺序必须与文件名顺序一致（拼接依赖文件名排序）
    assert len(heads) == len(set(heads)), f"分节重复：{heads}"
    order = ["0", "1", "2", "2a", "2b", "3", "3b", "4", "4b", "4c", "4c2", "4d", "4e",
             "4f", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16",
             "17", "18", "18b", "19", "20", "21", "22", "23", "24", "25", "26", "26b"]
    assert heads == order, f"分节顺序不对：{heads}"


def test_each_part_fits_the_size_gate():
    """单个分节文件必须小于仓库门禁的 20 KB，否则拆分没意义。"""
    for p in sorted(CSS_PARTS_DIR.glob("*.css")):
        size = p.stat().st_size
        assert size < 20000, f"{p.name} 仍有 {size} 字节，超过 20 KB 门禁"


def test_single_file_is_gone():
    """旧的单文件必须删掉：留着就会和 parts 双份维护，改一边忘一边。"""
    assert not (PLUGIN_DIR / "theme" / "endfield-theme.css").exists(), (
        "theme/endfield-theme.css 还在：拆分后应删除，避免双份来源"
    )


def test_join_is_a_complete_stylesheet():
    """拼回来的表要有头有尾：开头是文件头注释，结尾是最后一节（26b 纹理续篇）。"""
    css = theme_css()
    assert css.startswith("/* endfield-theme："), "拼接后缺文件头"
    assert "22. 悬停不要抢戏" in css, "悬停节丢了"
    assert "26. 部件级装饰纹理" in css, "纹理节丢了"
    assert "26b. 装饰纹理·大件与窄屏降级" in css, "最后一节（纹理续篇）丢了"
    assert css.rstrip().endswith("}"), "拼接后结尾被截断"
    # 拆分的两个边界处不能出现半个规则：大括号必须配平
    assert css.count("{") == css.count("}"), "大括号不配平，说明切在了规则中间"


def test_injected_style_is_the_joined_stylesheet(env):
    """真机路径读的必须是拼接结果：注入块里同时有第 0 节与第 22 节的规则。"""
    plugin, dist = env
    _apply(plugin)
    html = (dist / "index.html").read_text(encoding="utf-8")
    assert "0. 基底" in html or "--ef-ink" in html
    assert "data-modern-glide-highlight" in html, "第 22 节的规则没进注入块"
