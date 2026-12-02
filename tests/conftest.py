"""pytest 夹具：插件模块与「临时 dist + 假 dashboard」环境。

夹具必须定义在 conftest.py 里才会被 pytest 收集；共享函数在 `_util.py`。
"""

from __future__ import annotations

import pathlib
import sys
import tempfile
import types

import pytest

from _util import OFFICIAL_HTML, PLUGIN_DIR, build_context, bind_context, get_default_config, load_plugin_module
from fakehost import FakeHost


@pytest.fixture()
def module():
    return load_plugin_module(PLUGIN_DIR)


@pytest.fixture()
def env(module):
    """插件实例 + 临时 dist + 假 maibot_dashboard。"""
    plugin = module.create_plugin()
    host = FakeHost(plugin_id="github.orge-8.endfield-theme")
    ctx = build_context("github.orge-8.endfield-theme", rpc_call=host.rpc_call)
    bind_context(plugin, ctx, get_default_config(type(plugin).config_model))
    with tempfile.TemporaryDirectory() as tmp:
        dist = pathlib.Path(tmp) / "dist"
        dist.mkdir()
        (dist / "index.html").write_text(OFFICIAL_HTML, encoding="utf-8")
        mod = types.ModuleType("maibot_dashboard")
        mod.get_dist_path = lambda: str(dist)
        old = sys.modules.get("maibot_dashboard")
        sys.modules["maibot_dashboard"] = mod
        yield plugin, dist
        if old is not None:
            sys.modules["maibot_dashboard"] = old
        else:
            sys.modules.pop("maibot_dashboard", None)
