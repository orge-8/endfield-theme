"""官方风格让位门控与 JS 反馈层

由 tests/test_endfield_theme.py 按主题拆分而来（0.5.6 文件体积整改）。
共享夹具在 conftest.py，共享函数在 _util.py。
"""

from __future__ import annotations

from _util import *  # noqa: F401,F403


# ---------------------------------------------------------------- 0.4.0 官方风格让位

def test_stylegate_all_rules_gated(module):
    """让位门控：每条规则选择器都带 millennium/future-retro 排除。

    反向验证：漏掉任何一条规则，千禧/复古下主题就会部分生效。
    """
    import re
    from importlib import import_module
    sg = import_module("endfield_theme.et_stylegate")

    css = theme_css()
    gated = sg.gate_css(css)

    def scan_rules(text):
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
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
            is_skip = bool(re.match(r"@(keyframes|-webkit-keyframes|font-face|property)", head, re.I))
            is_cond = bool(re.match(r"@(media|supports|container|layer)", head, re.I))
            if is_skip:
                i = j
                continue
            if is_cond:
                out.extend(scan_rules(text[brace + 1:j - 1]))
            elif head and not head.startswith("@"):
                out.append(head)
            i = j
        return out

    heads = scan_rules(gated)
    assert len(heads) > 150, "规则数异常，扫描器可能失效"
    for h in heads:
        for part in h.split(","):
            assert sg.GATE in part, f"漏网选择器：{part.strip()[:70]}"
    # 声明体逐字节不变（门控只动选择器）
    bodies = lambda t: re.findall(r"\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", t, flags=re.S))
    assert bodies(css) == bodies(gated), "门控改动了声明体"
    # keyframes 保留（引用它们的规则已被门控）
    assert "@keyframes ef-power-on" in gated


def test_stylegate_preamble_gated(module):
    from importlib import import_module
    sg = import_module("endfield_theme.et_stylegate")
    pre = sg.gate_preamble(module.build_preamble(module.resolve("lime", "neutral", "compact")))
    assert "html" + sg.GATE + "{" in pre
    assert "html.dark" + sg.GATE + "{" in pre
    assert pre.count(sg.GATE) == 2


def test_injected_style_gated(env):
    """注入产物整体门控：千禧/复古下 100% 官方原样。"""
    plugin, dist = env
    _apply(plugin)
    html = (dist / "index.html").read_text(encoding="utf-8")
    from importlib import import_module
    sg = import_module("endfield_theme.et_stylegate")
    style = html.split('id="endfield-theme-style"')[1].split("</style>")[0]
    assert sg.GATE in style
    assert "html" + sg.GATE + "{" in style, "preamble 未门控"
    # 字体声明（@font-face）跳过门控是允许的——字体无副作用
    assert "@font-face" in style


# ---------------------------------------------------------------- 0.4.0 JS 反馈层

def test_fx_js_exists_and_syntax():
    """fx.js 存在、非空、node 语法检查通过（若 node 可用）。"""
    import shutil
    import subprocess

    fx = PLUGIN_DIR / "theme" / "endfield-fx.js"
    assert fx.is_file() and fx.stat().st_size > 3000
    src = fx.read_text(encoding="utf-8")
    # 操作反馈四件套都在
    assert "flashDone" in src
    assert "ef-is-done" in src
    assert "ghostWipeOut" in src
    assert "flipFrozen" in src or "frozenRows" in src
    assert "startViewTransition" in src
    # 静止条件齐全
    assert "prefers-reduced-motion: reduce" in src
    assert "efMotion === 'calm'" in src or 'efMotion === "calm"' in src
    assert "millennium" in src and "future-retro" in src
    assert "no-animations" in src
    # 展示页语法不进后台
    assert "scramble" not in src, "乱码落定不应进后台"
    assert "wireParallax" not in src, "指针视差不应进后台"
    assert "wireReadouts" not in src
    node = shutil.which("node")
    if node:
        r = subprocess.run([node, "--check", str(fx)], capture_output=True, text=True)
        assert r.returncode == 0, f"fx.js 语法错误：{r.stderr}"


def test_fx_injected_and_removed(env):
    """JS 注入-移除闭环：script 标签 + 资产分发 + 卸载清理。"""
    plugin, dist = env
    _apply(plugin)
    html = (dist / "index.html").read_text(encoding="utf-8")
    assert 'id="endfield-theme-fx"' in html
    assert html.count('id="endfield-theme-fx"') == 1
    assert 'src="/fonts/endfield/endfield-fx.js"' in html
    assert "defer" in html.split('id="endfield-theme-fx"')[1].split(">")[0]
    fx_dist = dist / "fonts" / "endfield" / "endfield-fx.js"
    assert fx_dist.is_file()
    assert fx_dist.read_bytes() == (PLUGIN_DIR / "theme" / "endfield-fx.js").read_bytes()
    # 幂等
    _apply(plugin)
    assert (dist / "index.html").read_text(encoding="utf-8") == html
    # 卸载还原
    asyncio.run(plugin.on_unload())
    assert (dist / "index.html").read_text(encoding="utf-8") == OFFICIAL_HTML
    assert not (dist / "fonts" / "endfield").exists()


def test_html_variant_attrs_lifecycle(env):
    """ground/motion 属性写进 <html>，热更新换值，卸载摘除。"""
    plugin, dist = env
    _apply(plugin)
    html = (dist / "index.html").read_text(encoding="utf-8")
    assert 'data-ef-ground="contours"' in html
    assert 'data-ef-motion="full"' in html
    # 属性在 <html> 标签上，不在别处
    import re
    tag = re.search(r"<html\b[^>]*>", html).group(0)
    assert "data-ef-ground" in tag
    # 热更新换 ground/motion
    _set_config(plugin, ground="grid", motion="calm")
    asyncio.run(plugin.on_config_update("self", {}, "0.4.2"))
    html2 = (dist / "index.html").read_text(encoding="utf-8")
    assert 'data-ef-ground="grid"' in html2
    assert 'data-ef-motion="calm"' in html2
    assert 'data-ef-ground="contours"' not in html2, "旧 ground 值残留"
    tag2 = re.search(r"<html\b[^>]*>", html2).group(0)
    assert tag2.count("data-ef-ground") == 1, "html 标签上 ground 属性重复"
    assert tag2.count("data-ef-motion") == 1
    # 卸载摘除
    asyncio.run(plugin.on_unload())
    html3 = (dist / "index.html").read_text(encoding="utf-8")
    assert html3 == OFFICIAL_HTML
    assert "data-ef-" not in html3


def test_css_js_feedback_parts():
    """JS 配套 CSS：完成黄穿 / 删行擦出 / view-transition 层抑制。"""
    css = theme_css()
    assert "@keyframes ef-done" in css
    assert ".dashboard-button--default.ef-is-done::before" in css
    assert "translateX(101%)" in css, "黄穿应穿过按钮右侧"
    assert ".ef-out-wipe" in css
    assert "html.ef-theming::view-transition-old(root)" in css
    assert "html.ef-theming::view-transition-new(root)" in css
    assert "::view-transition-old(root)" in css


def test_default_appearance_current(env):
    """0.5.0 默认产物：标准黄 + cut×1 / contours / full。"""
    plugin, dist = env
    _apply(plugin)
    html = (dist / "index.html").read_text(encoding="utf-8")
    assert "--ef-accent:#FFFA00" in html
    assert "--ef-cut-action:4px" in html
    assert 'data-ef-ground="contours"' in html
    assert 'data-ef-motion="full"' in html
    # ground 变体规则存在但默认不激活（contours 无属性选择器分支）
    assert "html[data-ef-ground='grid']" in html


