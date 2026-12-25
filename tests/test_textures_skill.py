"""装饰纹理·skill 原始规格大件 + 窄屏 / 门控 / 输出面 / 体积（0.6.6）。

T13（用户裁定「按照 skill 做」）：几何一律照 endfield-ui skill 的 .ef-tex-*
原始规格。此前自创的 0.5~0.75rem 收缩件是「看不出来增加了哪里」的根因
（skill 件 2.4~10rem，差 5~20 倍）。本文件钉死 skill 尺寸、两处新增大件
落点（文件拖放区四角 L、空看板点阵）、窄屏收档、stylegate 逐分支门控、
forced-colors/print 隐藏名单与两个分件的体积门禁。
"""

from __future__ import annotations

from importlib import import_module

from _tex_common import *  # noqa: F401,F403

def test_login_pieces_match_skill_dimensions():
    """T13 核心：登录页各件必须是 skill 原始尺寸，不得再用自创收缩几何。

    用户「看不出来增加了哪里」的量化根因：skill 件普遍 2.4~10rem（38~160px），
    而 T11/T12 的实现只有 0.5~0.75rem（8~12px），差 5~20 倍。
    本条把 skill assets/endfield.css 的默认变量值逐个钉死：
    - .ef-tex-corner --s:2.4rem（四角 L）
    - .ef-tex-barcode --w:6rem --h:1.4rem（右上条码，16px 循环）
    - .ef-tex-matrix / .ef-tex-hatch --w:6rem --h:4rem（右下点阵 / 左缘斜线块）
    - .ef-tex-vdash --h:12rem（右缘竖向虚线，4px 实 / 6px 空）
    - .ef-tex-rule --k:0.8rem（登录卡折边线右端下折，见 26g）

    反向验证：把任一件改回 1.5rem/3rem/1.75rem 等旧收缩值，本条红。
    """
    css = theme_css()
    before = [b for h, b, c in _rules(css)
              if h.strip() == "[data-auth-page='true']::before" and c == ""]
    after = [b for h, b, c in _rules(css)
             if h.strip() == "[data-auth-page='true']::after" and c == ""]
    assert len(before) == 1 and len(after) == 1
    b0, b1 = before[0], after[0]
    # 四角 L：8 条 1px 线，长度一律 2.4rem
    assert b0.count(f"/ {SKILL_CORNER} 1px") == 4, "四角横线必须是 skill 2.4rem"
    assert b0.count(f"/ 1px {SKILL_CORNER}") == 4, "四角竖线必须是 skill 2.4rem"
    # 条码：6rem × 1.4rem，16px 循环（skill 的 8 段节奏）
    assert f"/ {SKILL_BARCODE_W} {SKILL_BARCODE_H} no-repeat" in b0, (
        "右上条码必须是 skill 6rem × 1.4rem")
    assert "transparent 13px 16px" in b0, "条码节奏必须是 skill 的 16px 循环"
    # 竖向虚线导引：1px × 12rem
    assert f"/ 1px {SKILL_VDASH_H} no-repeat" in b0, (
        "右缘竖虚线必须是 skill .ef-tex-vdash 的 12rem")
    assert "to bottom" in b0 and "0 4px, transparent 4px 10px" in b0, (
        "竖虚线节奏必须是 skill 的 4px 实 / 6px 空")
    # 点阵块与斜线块：各 6rem × 4rem（含 mask 收口）
    assert f"/ {SKILL_BLOCK_W} {SKILL_BLOCK_H} no-repeat" in b1, (
        "左缘斜线块必须是 skill .ef-tex-hatch 的 6rem × 4rem")
    assert b1.count(f"/ {SKILL_BLOCK_W} {SKILL_BLOCK_H} no-repeat") >= 3, (
        "点阵与斜线块的 background + 两份 mask 都要按 6×4rem 收口")
    assert "radial-gradient" in b1 and "12px 12px" in b1, (
        "点阵必须是 skill .ef-tex-matrix 的 12px 点距")


def test_dropzone_corner_frame_is_skill_size_and_yields_to_remove():
    """T13 新增①：文件拖放区四角 L 定位框（skill .ef-tex-corner 2.4rem）。

    源码：management.tsx:244 dropzone 自带 position:relative
    （management.css:181）+ 2px 虚线边；内部 picker min-height:9rem /
    padding:1.25rem / text-align:center（management.css:194）→ 内容居中，
    四角是真留白，装得下 2.4rem 大件（这是本轮唯一能放 skill 大件的部件）。
    真机可达调用点 DataTransferWorkspace:215（导入 .zip 数据包）。
    已选文件时右上出现移除键（management.css:226 top/right .25rem）→
    :has([data-file-part='remove']) 必须摘掉右上两条，宽窄屏两条路径都要摘。

    反向验证：把 L 改回小值、删 :has(remove) 让位、或只在宽屏让位，本条红。
    """
    css = theme_css()
    wide = [b for h, b, c in _rules(css)
            if h.strip() == DROPZONE + "::before" and c == ""]
    assert len(wide) == 1, "拖放区四角框必须只有一处宽屏定义"
    assert "position: absolute" in wide[0] and "inset: 0" in wide[0]
    assert wide[0].count(f"/ {SKILL_CORNER} 1px") == 4, (
        "四角横线必须是 skill 2.4rem（大件，不是小角标）")
    assert wide[0].count(f"/ 1px {SKILL_CORNER}") == 4
    # 宿主自带 relative，主题不得重复补（补了会盖掉宿主既有包含块语义）
    assert not [b for h, b, c in _rules(css)
                if h.strip() == DROPZONE and c == "" and "position: relative" in b], (
        "dropzone 宿主已有 position:relative（management.css:181），不必自补")
    # 让位移除键：宽屏 + 窄屏各一条，且都不含右上角那两条
    yields = [(b, c) for h, b, c in _rules(css)
              if h.strip() == DROPZONE + ":has([data-file-part='remove'])::before"]
    assert len(yields) == 2, (
        "已选文件的让位规则必须宽窄屏各一条，否则窄屏会把右上 L 画回来压移除键")
    ctxs = {c for _, c in yields}
    assert "" in ctxs and any(x.startswith("@media (max-width: 719px)") for x in ctxs), (
        f"让位规则上下文不对：{ctxs}")
    for b, _ in yields:
        assert "right 0.625rem top" not in b and "right 0.375rem top" not in b, (
            "已选文件时右上 L 必须摘掉（移除键在 top/right .25rem）")
        assert b.count("no-repeat") == 6, "让位后只剩三角六条线"


def test_board_empty_dot_matrix_below_the_sentence():
    """T13 新增②：空看板底部点阵块（skill .ef-tex-matrix 6rem 宽）。

    源码：ObservationHome.tsx:876 空态 <p data-observation-board-empty> 是
    Board 内唯一子件（layout.top 与 statsSlots 都空时才渲染）；
    observation.css:602 margin:auto / padding:3rem 1rem → 句子下方 3rem 纯留白。
    点阵走 ::before（::after 已被 26d 行内 /// 占用），高收 2rem：
    skill 默认 4rem 会顶到句子基线。左墨条（§14）在句子左侧，不冲突。

    反向验证：把点阵挪到 ::after（与行内 /// 打架）、或删 relative，本条红。
    """
    css = theme_css()
    body = [b for h, b, c in _rules(css)
            if h.strip() == BOARD_EMPTY + "::before" and c == ""]
    assert len(body) == 1
    b = body[0]
    assert "position: absolute" in b and "left: 50%" in b
    assert f"width: {SKILL_BLOCK_W}" in b, "点阵宽度必须是 skill 的 6rem"
    assert "height: 2rem" in b, (
        "高收 2rem：句子下方只有 3rem 留白，skill 默认 4rem 会顶到基线")
    assert "radial-gradient" in b and "12px 12px" in b, "12px 点距（skill 值）"
    assert "pointer-events: none" in b
    pos = [bb for h, bb, c in _rules(css) if h.strip() == BOARD_EMPTY and c == ""]
    assert any("position: relative" in bb for bb in pos), (
        "宿主空态 <p> 无 position，主题必须自补 relative")
    # 不得抢 26d 的行内 ///
    inline = [bb for h, bb, c in _rules(css)
              if BOARD_EMPTY + "::after" in h and "content: ''" in bb and c == ""]
    assert inline and "display: inline-block" in inline[0], (
        "空态句尾行内 /// 必须还在（点阵走 ::before，两件并存）")

# ---------------------------------------------------------------- 窄屏收小

def test_narrow_screen_keeps_only_corner_marks():
    """≤719px：登录页只保四角 L（收小），条码/十字/点阵/斜线块整块去掉。"""
    narrow = [(h, b) for h, b, c in _rules(theme_css())
              if c.startswith("@media (max-width: 719px)")
              and "[data-auth-page='true']" in h]
    assert narrow, "缺窄屏降级"
    before = [b for h, b in narrow if h.strip().endswith("::before")]
    after = [b for h, b in narrow if h.strip().endswith("::after")]
    assert before and "repeating-linear-gradient" not in before[0], (
        "窄屏 ::before 还留着条码")
    assert before and "radial-gradient" not in before[0], "窄屏不得留点阵"
    assert after and "content: none" in after[0], "窄屏 ::after 应整块去掉"


# ---------------------------------------------------------------- 门控

def test_textures_survive_stylegate():
    """门控后纹理逐分支带 GATE：屏幕态、plain 隐藏、窄屏、窄容器一个不漏。

    反向验证：绕过 gate_css 直接注入 85-textures.css，本条红。
    """
    sg = import_module("endfield_theme.et_stylegate")
    gated = sg.gate_css(theme_css())
    hits = [(h, b, c) for h, b, c in _rules(gated)
            if any(t in h for t in TEX_PSEUDOS)]
    assert hits, "门控后纹理全丢了"
    for h, _, _ in hits:
        for part in h.split(","):
            p = part.strip()
            if any(t in p for t in TEX_PSEUDOS):
                assert sg.GATE in p, f"纹理漏门控：{p[:80]}"
    for key in ("data-ef-ground='plain'", "@media (max-width: 719px)",
                "@media (max-width: 1023.98px)", "@container observation-home"):
        assert key in gated, f"门控后丢了 {key}"


def test_textures_avoid_is_with_comma():
    """门控按逗号切选择器列表：85-textures.css 的规则禁用 :is(...)
    （坑：括号内逗号被拆坏）。只查纹理文件本身——§20 通电条的
    :is(:hover, :focus-within) 是 0.6.3 既有结构件，不在本轮范围。"""
    tex_file = _tex_source()
    for h, _, _ in _rules(tex_file):
        assert ":is(" not in h, f"括号内逗号会被门控拆坏：{h[:80]}"


# ---------------------------------------------------------------- 输出面隐藏

def test_output_faces_hide_all_textures():
    """forced-colors 与 print 两段都必须把 12 个锚点整块摘掉（content:none）。

    反向验证：从 75-output-faces.css 任一名单删一个锚点，本条红。
    """
    css = theme_css()
    for ctx in ("@media (forced-colors", "@media print"):
        rules = [(h, b) for h, b, c in _rules(css) if c.startswith(ctx)]
        assert rules, f"缺 {ctx} 段"
        tex = [(h, b) for h, b in rules
               if any(t in h for t in TEX_PSEUDOS)]
        assert tex, f"{ctx} 缺纹理隐藏规则"
        joined = "\n".join(h for h, _ in tex)
        for t in TEX_PSEUDOS:
            assert t in joined, f"{ctx} 隐藏名单漏了 {t}"
        for h, b in tex:
            assert "content: none !important" in b, (
                f"{ctx} 纹理隐藏必须 content:none：{h[:60]}")


# ---------------------------------------------------------------- 体积与装配

def test_texture_part_fits_size_gate():
    """两个纹理分件各自 < 20KB（仓库体积门禁）。

    T13 按 skill 规格放大后 85 单文件涨到 21.8KB 超限 → 大件与窄屏降级
    拆到 86-textures-marks.css（§26b），两文件都必须在门禁内。
    """
    for name in TEX_FILES:
        p = CSS_PARTS_DIR / name
        assert p.exists(), f"缺 {name}"
        assert p.stat().st_size < 20000, f"{p.name} 超 20KB 门禁"


def test_narrow_screen_shrinks_large_pieces():
    """T13：窄屏（≤719px）大件必须收档，不能拿宽屏尺寸硬塞。

    登录页卡片 max-w-md=28rem 居中，719px 视口下左右各余约 8rem，
    skill 6rem 块 + 1.5rem 偏移 = 7.5rem 会贴到卡缘 → 四角 L 收 1.2rem、
    条码/十字/竖虚线/点阵/斜线块整块去掉。拖放区四角同步收 1.2rem。

    反向验证：删窄屏降级、或窄屏仍留 6rem 大件，本条红。
    """
    css = theme_css()
    narrow = [(h, b) for h, b, c in _rules(css)
              if c.startswith("@media (max-width: 719px)")]
    assert narrow, "缺窄屏降级"
    auth_before = [b for h, b in narrow if h.strip() == "[data-auth-page='true']::before"]
    assert auth_before and auth_before[0].count("/ 1.2rem 1px") == 4, (
        "窄屏四角 L 必须收到 1.2rem")
    assert SKILL_BLOCK_W not in auth_before[0], "窄屏不得留 6rem 大件"
    dz = [b for h, b in narrow if h.strip() == DROPZONE + "::before"]
    assert dz and dz[0].count("/ 1.2rem 1px") == 4, "拖放区窄屏四角也要收档"
