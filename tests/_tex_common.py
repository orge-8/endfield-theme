"""装饰纹理守护用例的共享常量与工具（0.6.6）。

test_textures.py 按功能拆成三份后，锚点清单/skill 规格常量/读取工具集中在此，
避免三份各写一遍导致名单漂移（名单一致性本身就是被守护的契约）。
"""

from __future__ import annotations

import _util
from _util import *  # noqa: F401,F403
from test_flavor_light import _rules

TEX_PSEUDOS = (
    "[data-auth-page='true']::before",
    "[data-auth-page='true']::after",
    "[data-auth-page='true'] [data-dashboard-card='true']::after",
    "[data-dashboard-card-header='true']::after",
    "[data-dashboard-section-panel='true'] > [data-section-part='header']::after",
    "[data-observation-empty='true']::after",
    "[data-observation-board-empty='true']::after",
    "[data-observation-library-empty='true']::after",
    "[data-observation-head-spacer='true']::after",
    "[data-form-section-heading='true']::after",
    "[data-dashboard-card='true']::after",
    "[data-observation-brand-vent='true']::after",
    "[data-dashboard-file-dropzone='true']::before",
    "[data-observation-board-empty='true']::before",
)

# T13：几何一律照 endfield-ui skill 的 .ef-tex-* 原始规格（此前自创的
# 0.5~0.75rem 收缩件是用户「看不出来增加了哪里」的根因）。
SKILL_CORNER = "2.4rem"      # .ef-tex-corner --s
SKILL_BARCODE_W = "6rem"     # .ef-tex-barcode --w
SKILL_BARCODE_H = "1.4rem"   # .ef-tex-barcode --h
SKILL_BLOCK_W = "6rem"       # .ef-tex-hatch / .ef-tex-matrix --w
SKILL_BLOCK_H = "4rem"       # 同上 --h
SKILL_SLASH = "0.8rem"       # .ef-tex-slashes font-size
SKILL_RULE_K = "0.8rem"      # .ef-tex-rule --k（右端下折长度）
SKILL_VDASH_H = "12rem"      # .ef-tex-vdash --h
DROPZONE = "[data-dashboard-file-dropzone='true']"
BOARD_EMPTY = "[data-observation-board-empty='true']"
TEX_FILES = ("85-textures.css", "86-textures-marks.css")


def _tex_source() -> str:
    """两个纹理分件的源码拼接（85 主体 + 86 大件与窄屏）。"""
    return "".join((CSS_PARTS_DIR / n).read_text(encoding="utf-8") for n in TEX_FILES)

# T11 撤销的三个锚点：源码证明无落点或无留白，不得再出现在纹理文件里
# T12 追加第四个：看板模块十字（用户「十字删除」），整件撤销不得回潮
TEX_RETIRED = (
    "[data-stats-ticker='true']::after",
    "[data-board-rule-line='true']::after",
    "[data-dashboard-card-content='true']::after",
    "[data-board-module='true']::after",
)

# 恒深命令栏上的唯一字面色例外（26h 散热缝）：侧栏既有字色，同墨阶不新增 token
VENT_SELECTOR = "[data-observation-brand-vent='true']::after"
VENT_INK = "#EDEDED"
SECTION_HEADER = "[data-dashboard-section-panel='true'] > [data-section-part='header']"

# T6 + 源码精算：卡片头排除的容器/状态/内距特征
HEADER_EXCLUDES = (
    "[data-dashboard-dialog-content='true']",
    "[data-dashboard-floating-content='true']",
    "[data-config-field-path]",
    "[data-dashboard-card-header='true'][data-state]",
    "[data-plugin-market-card='true']",
    "[class~='text-center']",
    "[class*='py-1.5']",
    "[class~='pb-2']",
    "[class~='p-3']",
    "[class~='sm:p-3']",
)


def _tex_rules(css: str):
    """选择器任一支命中纹理锚点的规则（含 at-rule 上下文）。"""
    return [(h, b, c) for h, b, c in _rules(css)
            if any(t in h for t in TEX_PSEUDOS)]


# 星号导入默认跳过下划线开头的名字（_rules / _tex_source / _tex_rules 全是），
# 必须显式声明 __all__ 才能传给三份用例文件；_util 的 __all__ 一并并进来。
__all__ = [
    "TEX_PSEUDOS",
    "TEX_FILES",
    "TEX_RETIRED",
    "SKILL_CORNER",
    "SKILL_BARCODE_W",
    "SKILL_BARCODE_H",
    "SKILL_BLOCK_W",
    "SKILL_BLOCK_H",
    "SKILL_SLASH",
    "SKILL_RULE_K",
    "SKILL_VDASH_H",
    "DROPZONE",
    "BOARD_EMPTY",
    "VENT_SELECTOR",
    "VENT_INK",
    "SECTION_HEADER",
    "HEADER_EXCLUDES",
    "_rules",
    "_tex_source",
    "_tex_rules",
] + list(_util.__all__)
