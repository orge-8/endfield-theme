"""endfield-theme 测试公共件：路径、夹具依赖、样式读取。

拆分说明：测试按主题拆成多个 `test_*.py`，共享的部分集中在这里，
`conftest.py` 只留 pytest 夹具（pytest 只从 conftest 收集夹具）。
"""

from __future__ import annotations

import asyncio
import pathlib
import re
import sys
import tempfile
import types

import pytest

TESTS_DIR = pathlib.Path(__file__).resolve().parent
PLUGIN_DIR = TESTS_DIR.parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from fakehost import (  # noqa: E402
    FakeHost,
    bind_context,
    build_context,
    get_default_config,
    load_plugin_module,
)

OFFICIAL_HTML = (
    "<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
    "<title>MaiBot Dashboard</title></head><body><div id=\"root\"></div></body></html>"
)

CSS_PARTS_DIR = PLUGIN_DIR / "theme" / "parts"


def theme_css() -> str:
    """拼接 theme/parts/*.css（按文件名顺序），返回完整样式表。

    0.5.6 起样式表按分节拆成多个文件，守仓库的「单文件 ≤ 5000 token」体积门禁；
    拼接结果与旧单文件逐字节一致，用例直接对这种「逻辑上的一张表」断言。
    """
    return "".join(p.read_text(encoding="utf-8") for p in sorted(CSS_PARTS_DIR.glob("*.css")))


def _decls() -> str:
    """去掉注释的完整样式表：断言只看声明，不受注释里的示例干扰。"""
    return re.sub(r"/\*.*?\*/", "", theme_css(), flags=re.S)


def _gate() -> str:
    """官方风格让位门控串的唯一出处：et_stylegate.GATE（测试不复制字面量）。"""
    from importlib import import_module

    return import_module("endfield_theme.et_stylegate").GATE


def _apply(plugin):
    asyncio.run(plugin.on_load())


def _set_config(plugin, **appearance):
    cfg = get_default_config(type(plugin).config_model)
    cfg["appearance"].update(appearance)
    bind_context(plugin, plugin.ctx, cfg)
    return cfg


def _color_tools():
    """对比度工具（WCAG 2.x 相对亮度），多个无障碍用例共用。"""

    def lin(v):
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    def hx(h):
        h = h.lstrip("#")
        return [int(h[i:i + 2], 16) for i in (0, 2, 4)]

    def lum(p):
        return 0.2126 * lin(p[0]) + 0.7152 * lin(p[1]) + 0.0722 * lin(p[2])

    def ratio(a, b):
        la, lb = lum(hx(a)), lum(hx(b))
        return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

    def mix(fg, alpha, bg):
        f, b = hx(fg), hx(bg)
        return "#%02X%02X%02X" % tuple(
            round(x * alpha + y * (1 - alpha)) for x, y in zip(f, b)
        )

    return ratio, mix


__all__ = [
    "PLUGIN_DIR",
    "TESTS_DIR",
    "CSS_PARTS_DIR",
    "OFFICIAL_HTML",
    "FakeHost",
    "bind_context",
    "build_context",
    "get_default_config",
    "load_plugin_module",
    "theme_css",
    "_decls",
    "_gate",
    "_apply",
    "_set_config",
    "_color_tools",
    "asyncio",
    "pathlib",
    "pytest",
    "sys",
    "tempfile",
    "types",
]
