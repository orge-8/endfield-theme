"""装饰纹理·各锚点几何与排除名单（0.6.6）。

逐个锚点钉死尺寸、偏移、定位上下文与排除名单：卡片头、SectionPanel 头、
侧栏散热缝、首页页眉、分组标题、卡片本体、登录卡折边线、空态底面。
排除名单全部按 MaiBot 1.5.0 源码精算（T6/T11），不靠类名子串猜。
"""

from __future__ import annotations

from _tex_common import *  # noqa: F401,F403

# ---------------------------------------------------------------- 卡片头（T6 + 源码精算）

def test_card_header_excludes_contexts_and_tight_padding():
    """容器/状态/内距三类排除，缺一即红。

    内距排除按源码 21 处非默认内距精算：pb-2 / py-1.5! / p-3 sm:p-3 顶距不足
    1rem；text-center 三处是提示/向导卡。用整词匹配 [class~=] 而非子串，
    避免误伤 gap-3 / pb-3（那些顶距仍是默认 1rem，应保留装饰）。
    """
    css = theme_css()
    excl = [(h, b) for h, b, c in _rules(css)
            if "[data-dashboard-card-header='true']::after" in h
            and "content: none" in b and c == ""]
    assert excl, "缺卡片头排除规则"
    joined = "\n".join(h for h, _ in excl)
    for key in HEADER_EXCLUDES:
        assert key in joined, f"排除名单漏了 {key}"
    # 子串匹配会误伤 gap-3/pb-3：p-3 必须整词
    assert "[class*='p-3']" not in joined, (
        "p-3 用子串会误伤 gap-3 / pb-3（那些卡头顶距仍是 1rem，应保留装饰）")


def test_header_mark_uses_skill_size_within_padding():
    """T13：卡片头 /// 用 skill .ef-tex-slashes 的 0.8rem，且仍不侵入内容区。

    T11 曾把件收缩到 0.5rem 以求「只落 padding 留白带」，结果真机
    「看不出来增加了哪里」——T13 按用户裁定改回 skill 原始规格：
    0.8rem 件 + right/top 0.2rem = 1rem，正好压在宿主 p-4(1rem) 边界上，
    既不缩到看不见，也不越进内容区（横排卡头控件在 padding 之内）。
    仍否掉两种旧做法：钉右上角控件位（T10.4 压按钮）、flex 末位项贴末行
    （CardDescription 无 data 锚点、长描述铺满整行）。

    反向验证：把尺寸改回 0.5rem（收缩件回潮）、或偏移改成 1rem
    （0.8+1=1.8rem 侵入内容区），本条红。
    """
    css = theme_css()
    body = [b for h, b, c in _rules(css)
            if h.strip() == "[data-dashboard-card-header='true']::after" and c == ""]
    assert len(body) == 1
    b = body[0]
    assert "position: absolute" in b, "钉留白带用绝对定位，不挤占 flex 行"
    assert "right: 0.2rem" in b and "top: 0.2rem" in b, (
        "0.2rem 偏移 + 0.8rem 件 = 1rem，正好抵 p-4 留白带边界")
    assert f"width: {SKILL_SLASH}" in b and f"height: {SKILL_SLASH}" in b, (
        "T13：必须用 skill 的 0.8rem；0.5rem 收缩件真机看不见")
    assert "margin-block-start" not in b, (
        "T11：负边距贴末行方案已否（CardDescription 无锚点、长描述铺满整行）")
    assert "flex: 0 0 auto" not in b, "定稿不是 flex 占位项"
    pos = [bb for h, bb, c in _rules(css)
           if h.strip() == "[data-dashboard-card-header='true']" and c == ""]
    assert any("position: relative" in bb for bb in pos), (
        "卡头缺定位上下文，装饰会飞到最近的 positioned 祖先")


# ---------------------------------------------------------------- 不抢既有伪元素

def test_board_module_decoration_is_gone():
    """T12：看板模块十字**整件删除**（用户「十字删除」），两个伪元素都不碰。

    通电条占用 [data-board-module]::before（§20）；T11 曾把十字迁到
    module::after 的右下 padding 留白带，T12 按用户裁决整件撤销——
    看板件不再有任何装饰，落点改由 SectionPanel 头与侧栏散热缝补（26c/26h）。
    纹理文件里不得再出现 module/screen 的任何伪元素，也不得为十字补 relative。

    反向验证：把十字加回 module::after（或 screen::after、或抢 ::before），本条红。
    """
    tex_file = _tex_source()
    for sel in ("[data-board-module='true']::before",
                "[data-board-module='true']::after",
                "[data-board-screen='true']::after",
                "[data-board-screen='true']::before"):
        assert sel not in tex_file, f"T12 已撤销的看板装饰又回来了：{sel}"
    # 整表里 module::after 也不得由别的分节偷偷补上（十字不得换个文件回潮）
    css = theme_css()
    assert not [b for h, b, c in _rules(css)
                if "[data-board-module='true']::after" in h], (
        "看板模块 ::after 仍有规则：T12 十字整件删除")
    # 通电条基础规则必须还在（删十字不能顺手删掉结构件）
    assert any("transform: scaleX(0.14)" in b for h, b, c in _rules(css)
               if h.strip() == "[data-board-module='true']::before"), (
        "通电条（§20）被误删")


def test_section_panel_header_mark_uses_skill_size():
    """SectionPanel 头右端 ///：skill 0.8rem，窄屏整条不画。

    源码：management.tsx:41 header = cn('p-4', headerClassName)，内含
    leading / heading(flex:1) / actions(flex-shrink:0)，全部在 p-4 内容区。
    全站三个调用点（DataTransferWorkspace:62/210、AdapterManagementView:127/138、
    component-gallery-layouts:249）**无一传 headerClassName** → 头内距恒 1rem，
    0.8rem 件 + 0.2rem 偏移 = 1rem 抵留白带边界，不压 actions 按钮。
    窄屏 mobile.css:397（≤1023.98px）header 改 padding:0 .25rem .625rem .875rem
    且外框解散、groove 线 display:none → 顶距归零，必须整条不画。

    反向验证：把尺寸改回 0.5rem 收缩件、偏移改 1rem（侵入内容区）、
    删窄屏隐藏、或删 relative 定位上下文，本条红。
    """
    css = theme_css()
    body = [b for h, b, c in _rules(css)
            if h.strip() == SECTION_HEADER + "::after" and c == ""]
    assert len(body) == 1, "SectionPanel 头 /// 必须只有一处定义"
    b = body[0]
    assert "position: absolute" in b, "钉留白带用绝对定位，不挤占 flex 行"
    assert "right: 0.2rem" in b and "top: 0.2rem" in b
    assert f"width: {SKILL_SLASH}" in b and f"height: {SKILL_SLASH}" in b, (
        "T13：0.8rem 件 + 0.2rem 偏移 = 1rem，抵头 p-4 的留白边界")
    assert "pointer-events: none" in b
    pos = [bb for h, bb, c in _rules(css) if h.strip() == SECTION_HEADER and c == ""]
    assert any("position: relative" in bb for bb in pos), (
        "宿主 header 无 position，主题必须自补 relative")
    narrow = [(h, bb, c) for h, bb, c in _rules(css)
              if SECTION_HEADER + "::after" in h
              and c.startswith("@media (max-width: 1023.98px)")]
    assert narrow and all("content: none" in bb for _, bb, _ in narrow), (
        "窄屏 SectionPanel 头顶距归零（mobile.css:397），装饰必须整条不画")


def test_sidebar_vent_restored_with_light_ink():
    """T12 扩面②：侧栏铭牌散热缝——恢复宿主原生空白带，恒深底用浅墨。

    源码：ObservationSidebar.tsx:739 `{!collapsed && <span data-observation-brand-vent>}`；
    observation.css:153 vent = flex:1 / height .875rem / 自带 3px-8px 散热缝，
    modern 下 --obs-vent-color 未定义（transparent）→ 是宿主留好的纯空白带。
    00-shell.css:136 曾整件 display:none !important；这里必须用同特异性
    display:block !important 且**文件顺序在后**才能恢复（85 > 00）。
    浓度：命令栏恒深 #161616，--ef-contour 浅色档是墨压纸 → 1.000:1 隐形，
    故用侧栏既有字色 #EDEDED 16%（≈1.543:1，验算见对比度用例）。
    窄屏无需降级：ObservationLayout.tsx:209 `{isDesktop && <ObservationSidebar/>}`
    （min-width:1024px），窄屏不渲染侧栏；折叠态 vent 节点不存在。

    反向验证：删 display:block !important、把缝改回 var(--ef-contour)、
    或把 26h 挪到 00-shell 之前，本条红。
    """
    css = theme_css()
    base = [b for h, b, c in _rules(css)
            if h.strip() == "[data-observation-brand-vent='true']" and c == ""]
    assert base, "缺散热缝基础规则"
    assert any("display: block !important" in b for b in base), (
        "00-shell 的 display:none !important 仍在，必须同特异性 !important 恢复")
    body = [b for h, b, c in _rules(css) if h.strip() == VENT_SELECTOR and c == ""]
    assert len(body) == 1
    assert "position: absolute" in body[0]
    assert "inset: 0" in body[0], "缝铺满宿主留好的 vent 带，不自定尺寸"
    assert "repeating-linear-gradient(90deg" in body[0]
    assert "right center / 2rem 100% no-repeat" in body[0], (
        "沿用宿主原生几何：只留靠右 2rem 一小段")
    assert f"{VENT_INK} 16%" in body[0] and "var(--ef-contour)" not in body[0], (
        "恒深命令栏上必须用浅墨 #EDEDED 16%，--ef-contour 会隐形")
    assert "pointer-events: none" in body[0]
    # 文件顺序：恢复规则必须排在 00-shell 的 display:none 之后（同特异性靠顺序）
    shell = (CSS_PARTS_DIR / "00-shell.css").read_text(encoding="utf-8")
    assert "[data-observation-brand-vent='true'] { display: none !important; }" in shell
    names = [p.name for p in sorted(CSS_PARTS_DIR.glob("*.css"))]
    assert names.index("00-shell.css") < names.index("85-textures.css"), (
        "拼接按文件名排序：85 必须在 00 之后，否则 display:none 赢")
    i_none = css.find("[data-observation-brand-vent='true'] { display: none !important; }")
    i_block = css.find("display: block !important")
    assert 0 <= i_none < i_block, "恢复规则必须在隐藏规则之后"

def test_home_head_spacer_barcode_only_wide_container():
    """T11 扩面①：首页页眉空白带条码。

    源码：ObservationHome.tsx:796-836 页眉 = 资讯条(flex:0 1 35rem) +
    head-spacer(flex:1 空 span，observation.css:615) + 版本块 + 编辑键。
    资讯条不伸长 → 宽屏剩余空间全归 spacer，是真机最宽的一条纯空白带。
    窄容器（observation.css:1271 @container observation-home 56rem）页眉
    flex-wrap、资讯条 flex:1 → spacer 被挤到 0 宽，条码会压资讯文字 → 不画。

    反向验证：删掉窄容器隐藏，或把条码钉到资讯条/版本块上，本条红。
    """
    css = theme_css()
    body = [b for h, b, c in _rules(css)
            if h.strip() == "[data-observation-head-spacer='true']::after" and c == ""]
    assert len(body) == 1
    assert "position: absolute" in body[0] and "left: 50%" in body[0], (
        "条码钉 spacer 中段（唯一 flex:1 空白带）")
    assert "repeating-linear-gradient(90deg" in body[0]
    assert f"width: {SKILL_BARCODE_W}" in body[0], (
        "T13：条码必须是 skill 的 6rem 宽（原 2.25rem 真机看不见）")
    assert f"height: {SKILL_BARCODE_H}" in body[0], "skill 条码高 1.4rem"
    assert "transparent 13px 16px" in body[0], "16px 循环（skill 节奏）"
    narrow = [(h, b, c) for h, b, c in _rules(css)
              if "data-observation-head-spacer" in h
              and c.startswith("@container observation-home")]
    assert narrow and all("content: none" in b for _, b, _ in narrow), (
        "窄容器页眉换行后 spacer 归零，条码必须去掉")
    pos = [b for h, b, c in _rules(css)
           if h.strip() == "[data-observation-head-spacer='true']" and c == ""]
    assert any("position: relative" in b for b in pos), "spacer 缺定位上下文"


def test_form_section_heading_mark_excludes_fold_and_dialog():
    """T11 扩面②：分组标题右端 ///。

    源码：form-section.tsx:26 heading = h3 + action，flex justify-between
    width:100%（form-section.css:26）。FormSection 全站 14 处，10 处在对话框内、
    1 处是组件展厅示例；真机可达 6 处全在 /config/bot?mode=common
    （CommonSettings:137 三组 + 237/242 两组），且无一处传 action → 右端真空白。
    FoldSection（form-section.tsx:120）heading 是 <button data-fold-trigger>，
    右端有折叠箭头且整行可点 → 必须排除。

    反向验证：删掉 fold-trigger 排除或对话框排除，本条红。
    """
    css = theme_css()
    body = [b for h, b, c in _rules(css)
            if h.strip() == "[data-form-section-heading='true']::after" and c == ""]
    assert len(body) == 1
    assert "margin-inline-start: auto" in body[0], (
        "justify-between 下靠 auto 边距推到右端空白")
    assert "position: absolute" not in body[0], (
        "heading 是 flex 行，用 flex 末位项即可，不必绝对定位")
    excl = [(h, b) for h, b, c in _rules(css)
            if "data-form-section-heading='true']::after" in h
            and "content: none" in b and c == ""]
    assert excl, "缺分组标题排除规则"
    joined = "\n".join(h for h, _ in excl)
    for key in ("[data-fold-trigger]",
                "[data-dashboard-dialog-content='true']",
                "[data-dashboard-floating-content='true']",
                "[data-config-field-path]",
                "[data-task-editor]"):
        assert key in joined, f"分组标题排除名单漏了 {key}"


def test_card_mark_on_card_body_with_precise_excludes():
    """T11 扩面③：卡片右下角 /// 改钉 Card 本体（131 处），不再钉 CardContent。

    原方案 :has(+ CardFooter) 覆盖面几乎为零（CardFooter 全站 4 处）。
    改钉 Card 后右下角留白由 CardContent/CardFooter 的 p-4 保证（81 处
    CardContent 无一 pb-0/p-0，且全站无负边距变体）。
    排除按源码精算：Card 自身整词 p-0（GeneralTab:29）；末位子件有效内距
    <1rem 的 6 处（manage:77 p-1、plugin-config:982/1035/1046 p-3、
    plugin-config:1629 与 PluginMarketplacePage:1156 py-3!）→ 用
    :has(> content[class~=...]) 精确钉死；容器级 T6 四类 + 市场卡。

    反向验证：去掉 :has(> content/footer) 限定、删任一精确排除，本条红。
    """
    css = theme_css()
    gen = [(h, b) for h, b, c in _rules(css)
           if "[data-dashboard-card='true']" in h and "::after" in h
           and "content: ''" in b and c == ""
           and "data-auth-page" not in h]
    assert gen, "缺卡片右下角纹理"
    for h, b in gen:
        assert (":has(> [data-dashboard-card-content='true'])" in h
                or ":has(> [data-dashboard-card-footer='true'])" in h), (
            "只给有内容区/脚的卡画（无内容区的卡右下无保证留白）")
        assert "position: absolute" in b and "right: 0.2rem" in b
        assert "bottom: 0.2rem" in b and f"width: {SKILL_SLASH}" in b, (
            "T13：skill 0.8rem 件 + 0.2rem 偏移 = 1rem，抵 p-4 留白边界")
    excl = [(h, b) for h, b, c in _rules(css)
            if "[data-dashboard-card='true']" in h and "::after" in h
            and "content: none" in b and c == ""
            and "data-ef-ground" not in h]
    assert excl, "缺卡片排除规则"
    joined = "\n".join(h for h, _ in excl)
    for key in ("[data-dashboard-dialog-content='true']",
                "[data-dashboard-floating-content='true']",
                "[data-config-field-path]",
                "[data-plugin-market-card='true']",
                "[class~='p-0']",
                "[class~='p-1']",
                "[class~='p-3']",
                "[class*='py-3']"):
        assert key in joined, f"卡片排除名单漏了 {key}"
    assert "[class*='p-0']" not in joined, (
        "p-0 用子串会误伤 p-0.5 等（整词匹配才精确）")
    pos = [(h, b) for h, b, c in _rules(css)
           if "[data-dashboard-card='true']:has(" in h and "::" not in h and c == ""]
    assert pos and all("position: relative" in b for _, b in pos), (
        "Card 默认无 position，主题必须自补 relative")


def test_auth_card_fold_line_wins_over_card_mark():
    """登录卡 ::after 是折边横线（26a 件），不被卡片右下角 /// 覆盖。

    Card ::after 全站只有一处定义（26g），登录卡靠源码顺序在其后覆盖几何。
    反向验证：把登录卡覆盖规则删掉或挪到 26g 之前，本条红。
    """
    css = theme_css()
    auth = [(h, b, c) for h, b, c in _rules(css)
            if h.strip() == "[data-auth-page='true'] [data-dashboard-card='true']::after"
            and c == ""]
    assert len(auth) == 1, "登录卡折边线必须只有一处定义（避免两处维护）"
    h, b, _ = auth[0]
    assert "content: ''" in b
    assert "bottom: -1.25rem" in b and f"height: {SKILL_RULE_K}" in b, (
        "T13：折边线按 skill .ef-tex-rule --k:0.8rem，画在卡片下缘外侧")
    assert "width: auto" in b and "left: 0" in b and "right: 0" in b
    assert "pointer-events: none" in b and "position: absolute" in b
    # 顺序：登录卡覆盖必须在卡片排除名单之后
    tex_file = _tex_source()
    i_excl = tex_file.find("[data-plugin-market-card='true']::after")
    i_auth = tex_file.find("[data-auth-page='true'] [data-dashboard-card='true']::after {\n  content: '';")
    assert i_excl > 0 and i_auth > i_excl, (
        "登录卡折边线必须排在卡片排除名单之后，否则被 content:none 摘掉")


def test_empty_state_base_rules_unchanged():
    """空态左墨条（§14 浅色限定）不动：纹理只加伪元素，不改句子底面。

    T13 给 board-empty 补了 position:relative（点阵的定位上下文），
    所以这里断言「墨条规则仍在」而非「每条基础规则都带墨条」。
    """
    css = theme_css()
    for sel in ("[data-observation-empty='true']",
                "[data-observation-board-empty='true']",
                "[data-observation-library-empty='true']"):
        base = [(h, b) for h, b, c in _rules(css)
                if sel in h and "::" not in h and c == ""
                and "data-ef-ground" not in h]
        assert base, f"{sel} 基础规则丢了"
        assert any("border-inline-start: 3px solid var(--ef-ink)" in b
                   for _, b in base), f"{sel} 左墨条规则被改掉了"
        for h, b in base:
            assert "repeating-linear-gradient" not in b, "句子底面仍不铺纹"
            assert "radial-gradient" not in b, "句子底面不铺点阵（点阵只在伪元素）"
