"""endfield-theme preamble 生成：把变体字典写成注入样式块开头的变量声明。

由 et_variants.build_preamble 原样搬出（0.6.3 文件体积整改）：
et_variants.py 涨到 20.7 KB 超仓库 20 KB 门禁，按功能拆开。
常量表 / resolve / variant_attrs 仍在 et_variants.py；调用方不变（et_variants 再导出）。
"""

from __future__ import annotations

try:
    from .et_variants import (
        CHART_DARK, CHART_LIGHT, COMMAND_BAR, DANGER_DARK, DANGER_LIGHT,
        INFO, INFO_INK, INK_DARK, INK2_DARK, INK2_LIGHT, INK_LIGHT, hex_to_hsl,
    )
except ImportError:  # 平铺加载兜底
    from et_variants import (
        CHART_DARK, CHART_LIGHT, COMMAND_BAR, DANGER_DARK, DANGER_LIGHT,
        INFO, INFO_INK, INK_DARK, INK2_DARK, INK2_LIGHT, INK_LIGHT, hex_to_hsl,
    )


def build_preamble(variant: dict) -> str:
    """生成注入样式块开头的变量声明（html 与 html.dark 两套）。

    dashboard 的主题管线把 token 写在 documentElement 的行内样式上，
    行内优先级高于样式表，所以这里全部用 !important 压过去。
    """
    a_hsl = variant["accentHsl"]
    a_hex = variant["accentHex"]
    scale = variant["scale"]

    def color_block(p: dict, ink: str, ink2: str, danger: str, trace_hsl: str,
                    primary_hsl: str, *, light: bool) -> str:
        # 看板层（board.css）与外壳层（surfaces.css）另有一套变量。
        # 宿主把 --board-chart-1 **直接当颜色值**用：ObservationHome 的
        # `fill="var(--board-chart-1)"`、observation.css 的
        # `background: var(--board-chart-1)`——所以这里必须是完整颜色值（hex），
        # 不能像 --color-chart-* 那样写裸 HSL 三元组：0.6.2 前浅色写的
        # `0.0 0.0% 8.6%` 不是合法 CSS 颜色，柱子 fill 静默失效回退成纯黑
        # （真机实测 computed fill = rgb(0,0,0)）。
        # 0.6.3（用户裁决「柱图统一成墨阶」）：深浅两套都取主题墨
        # （#161616 / #EDEDED），深色不再用强调色黄柱。
        chart_ink = INK_LIGHT if light else INK_DARK
        board = (
            f"--board-chart-1:{chart_ink} !important;"
            f"--board-chart-2:color-mix(in srgb, {ink} 45%, transparent) !important;"
            f"--board-chart-grid:{p['rule']} !important;"
            f"--board-chart-axis:{p['rule']} !important;"
            f"--board-chart-ink:{ink2} !important;"
        )
        # 图表系列色：--color-chart-* 是所有系列色的源头（--stats-series-N =
        # hsl(--color-chart-N)，series-5..7 还是 1/2/3 的 50% 版），这里必须是
        # HSL 三元组（宿主拿它套 hsl(...)）。深浅两套都走墨阶：浅色 100/72/46/
        # 26/12 墨，深色换同一阶梯的浅墨；强调色不当数据色（浅色压白纸没边界，
        # 深色整片黄柱和浅色的墨柱读起来不像同一套设计）。
        charts = "".join(
            f"--color-chart-{i + 1}:{hex_to_hsl(c)} !important;"
            for i, c in enumerate(CHART_LIGHT if light else CHART_DARK)
        )
        # primary 语义 = 可读的「品牌色」：dashboard 大量用 text-primary 渲染文字/图标
        # （运行中计数、当前 Bot 名、GATEWAY 路径、插件卡的下载/评分等）。
        # 浅色纸面上强调色对比度约 1.1:1，只能取墨；深色曾取强调色，但真机插件页
        # 一页就有 1268 个黄字（每张卡 4 个数字），与「强调色只做填充」直接冲突。
        # 0.5.6 起深浅两套 primary 都取墨，强调色回到纯填充语义
        # （按钮/开关/进度条/当前导航/徽章）。
        # 删除语义上的前景色（0.6.5）：浅色删除底是深红 #B3261E，白字 6.54:1；
        # 深色删除底是浅鲑红 #FF8A7A，白字只有 2.29:1 → 深色改墨字 7.9:1。
        # 宿主的一切 text-destructive-foreground / Badge destructive 都消费这个 token。
        danger_fg = "0 0% 100%" if light else hex_to_hsl(INK_LIGHT)
        return (
            f"--color-background:{hex_to_hsl(p['paper'])} !important;"
            f"--color-foreground:{hex_to_hsl(ink)} !important;"
            f"--color-card:{hex_to_hsl(p['panel'])} !important;"
            f"--color-card-foreground:{hex_to_hsl(ink)} !important;"
            f"--color-popover:{hex_to_hsl(p['panel'])} !important;"
            f"--color-popover-foreground:{hex_to_hsl(ink)} !important;"
            f"--color-primary:{primary_hsl} !important;"
            f"--color-primary-foreground:{hex_to_hsl(INK_LIGHT)} !important;"
            f"--color-primary-gradient:none !important;"
            f"--color-secondary:{hex_to_hsl(p['chip'])} !important;"
            f"--color-secondary-foreground:{hex_to_hsl(ink)} !important;"
            f"--color-muted:{hex_to_hsl(p['chip'])} !important;"
            f"--color-muted-foreground:{hex_to_hsl(ink2)} !important;"
            f"--color-accent:{hex_to_hsl(p['chip'])} !important;"
            f"--color-accent-foreground:{hex_to_hsl(ink)} !important;"
            f"--color-destructive:{hex_to_hsl(danger)} !important;"
            f"--color-destructive-foreground:{danger_fg} !important;"
            f"--color-border:{hex_to_hsl(p['rule'])} !important;"
            f"--color-input:{hex_to_hsl(p['rule'])} !important;"
            f"--color-ring:{trace_hsl} !important;"
            + charts
            + board
        )

    shared = (
        # 强调色块上的字/图标专用墨：**不跟配色走**。黄底上的字永远只能是
        # #161616；--ef-ink 在深色是 #EDEDED，拿它写「黄底取墨」就会变成
        # 白字压黄底（真机：当前导航项的立方体图标、选中会话行的齿轮与标题）。
        # 放在 shared 里，两套配色各自都有定义，不依赖继承顺序。
        f"--ef-on-accent:{INK_LIGHT};"
        # 形状：圆角一律 0，阴影一律无
        "--visual-radius-sm:0px !important;--visual-radius-md:0px !important;"
        "--visual-radius-lg:0px !important;--visual-radius-xl:0px !important;"
        "--visual-radius-full:0px !important;"
        "--visual-shadow-sm:none !important;--visual-shadow-md:none !important;"
        "--visual-shadow-lg:none !important;--visual-shadow-xl:none !important;"
        "--visual-blur-sm:0px !important;--visual-blur-md:0px !important;"
        "--visual-blur-lg:0px !important;"
        # 字体：Saira 宽体拉丁 + 中文黑体；字号随密度缩放
        '--typography-font-family-base:"Saira","Noto Sans SC","Microsoft YaHei UI",system-ui,sans-serif !important;'
        f"--typography-font-size-xs:{0.75 * scale:.4f}rem !important;"
        f"--typography-font-size-sm:{0.875 * scale:.4f}rem !important;"
        f"--typography-font-size-base:{1 * scale:.4f}rem !important;"
        f"--typography-font-size-lg:{1.125 * scale:.4f}rem !important;"
        f"--typography-font-size-xl:{1.25 * scale:.4f}rem !important;"
        f"--typography-font-size-2xl:{1.5 * scale:.4f}rem !important;"
        "--typography-font-weight-normal:400 !important;"
        "--typography-font-weight-medium:600 !important;"
        "--typography-font-weight-semibold:700 !important;"
        "--typography-font-weight-bold:700 !important;"
        "--typography-letter-spacing-wide:0.14em !important;"
        # 间距随密度缩放
        f"--layout-space-xs:{0.5 * scale:.4f}rem !important;"
        f"--layout-space-sm:{0.75 * scale:.4f}rem !important;"
        f"--layout-space-md:{1 * scale:.4f}rem !important;"
        f"--layout-space-lg:{1.5 * scale:.4f}rem !important;"
        f"--layout-space-xl:{2 * scale:.4f}rem !important;"
        f"--layout-space-2xl:{3 * scale:.4f}rem !important;"
        # 动效：短硬机械，snap 出现 / mech 退出
        "--animation-anim-duration-fast:100ms !important;"
        "--animation-anim-duration-normal:200ms !important;"
        "--animation-anim-duration-slow:320ms !important;"
        "--animation-anim-easing-default:cubic-bezier(0.2,0.7,0.1,1) !important;"
        "--animation-anim-easing-in:cubic-bezier(0.7,0,0.2,1) !important;"
        "--animation-anim-easing-out:cubic-bezier(0.16,1,0.3,1) !important;"
        "--animation-anim-easing-in-out:cubic-bezier(0.7,0,0.2,1) !important;"
        # 看板层：麦麦观察首页 / 机器人管理 / 桌宠页共用（board.css）。
        # 原生 module-radius 0.75rem + 双层投影、number/code-font inherit，
        # 这里直角细线 + Saira 宽体数字与代号。
        "--board-module-radius:0px !important;"
        "--board-module-shadow:none !important;"
        "--board-module-border:1px solid var(--ef-rule) !important;"
        "--board-module-bg:var(--ef-panel) !important;"
        "--board-screen-radius:0px !important;"
        "--board-screen-shadow:none !important;"
        "--board-screen-border:0 !important;"
        "--board-shadow:none !important;"
        "--board-border:0 !important;"
        "--board-bg:transparent !important;"
        "--board-rule:1px solid var(--ef-rule) !important;"
        "--board-ink:var(--ef-ink) !important;"
        "--board-dim:var(--ef-ink2) !important;"
        # 链接/引号等文字语义：浅色=墨（强调色白底不可读），深色块改成强调色
        "--board-accent:var(--ef-ink) !important;"
        '--board-number-font:"Saira","Noto Sans SC","Microsoft YaHei UI",system-ui,sans-serif !important;'
        '--board-code-font:"Saira","Noto Sans SC","Microsoft YaHei UI",system-ui,sans-serif !important;'
        # 公共外壳层（surfaces.css）：页面框 / 数据屏 / 列表选中
        "--surface-radius:0px !important;"
        "--surface-frame-shadow:none !important;"
        "--surface-data-shadow:none !important;"
        "--surface-texture:none !important;"
        "--surface-data-texture:none !important;"
        "--surface-data-stroke:1px !important;"
        "--surface-separator-stroke:1px !important;"
        "--surface-frame-bg:var(--ef-panel) !important;"
        "--surface-data-bg:var(--ef-paper) !important;"
        "--surface-line:var(--ef-rule) !important;"
        "--surface-ink:var(--ef-ink) !important;"
        "--surface-focus:var(--ef-ink) !important;"
        "--list-selected-bg:var(--ef-accent) !important;"
        f"--list-selected-ink:{INK_LIGHT} !important;"
        "--list-hover-bg:var(--ef-chip) !important;"
        # 首页专属（observation.css）：标题字体、编辑态描线
        '--obs-heading-font:"Saira","Noto Sans SC","Microsoft YaHei UI",system-ui,sans-serif !important;'
        '--obs-plate-font:"Saira","Noto Sans SC","Microsoft YaHei UI",system-ui,sans-serif !important;'
        "--obs-edit:var(--ef-ink) !important;"
        # 聊天气泡：直角、无投影；发出方=强调色填充 + 墨字
        "--chat-bubble-radius:0px !important;"
        "--chat-bubble-shadow:none !important;"
        "--chat-bubble-bg:var(--ef-chip) !important;"
        "--chat-bubble-ink:var(--ef-ink) !important;"
        "--chat-outgoing-bg:var(--ef-accent) !important;"
        f"--chat-outgoing-ink:{INK_LIGHT} !important;"
        # 本主题自有变量
        f"--ef-accent:{a_hex};"
        f"--ef-accent-hsl:{a_hsl};"
        # 强调色的「能写字 / 画线」压暗档（浅色专用：亮黄压白纸只有 1.1:1）。
        # 0.6.1 登记时一处不用；0.6.5 起按用户裁决只给 §18b 更新提示的**浅色描边**用
        # （升级角标 / 市场丝带 / 详情徽章的 1px 边），**不得当文字色**。
        # 留着是为了别让人自己发明一个亮色当文字色。深色下强调色本身可读，
        # 文字语义走 --board-accent / --surface-focus，不需要这一档。
        f"--ef-accent-text:{variant['accentText']};"
        # 进度蓝（固定功能色，不随变体换色）。**登记但一处不用**：dashboard 的
        # 13 处大数字全是累计值或静态读数，没有「进行中」的场景（见 INFO 常量注释）。
        f"--ef-info:{INFO};--ef-info-ink:{INFO_INK};"
        f"--ef-ink:{INK_LIGHT};--ef-ink2:{INK2_LIGHT};"
        f"--ef-paper:{variant['light']['paper']};--ef-panel:{variant['light']['panel']};"
        f"--ef-rule:{variant['light']['rule']};--ef-chip:{variant['light']['chip']};"
        f"--ef-danger:{DANGER_LIGHT};"
        f"--ef-command-bar:{COMMAND_BAR};"
        f"--ef-scale:{scale};"
        # 切角幅度：只有卡片标题条上的小图标键带切角（4px，随 cut 缩放
        # tight ×0.6 / standard ×1 / wide ×1.6）。按钮 0.5.6 起改直角，
        # 原先的 --ef-cut-k / --ef-cut-btn 两档已无消费者，删掉。
        f"--ef-cut-action:{4 * variant['cutK']:g}px;"
        "--ef-snap:cubic-bezier(0.16,1,0.3,1);"
        "--ef-mech:cubic-bezier(0.7,0,0.2,1);"
        "--ef-ease:cubic-bezier(0.2,0.7,0.1,1);"
        # 等高线底纹：墨色 18%（skill 基准 9%，按用户要求加强；只铺两角不闭合）
        # 浅色实测合成对比度 1.453~1.469，落在装饰面区间 1.06~1.60 内。
        # 深色同用 18% 会到 1.670~1.712（超上限），故在 dark_own 里降到 16%。
        "--ef-contour:color-mix(in srgb, var(--ef-ink) 18%, transparent);"
        # 斜线纹（ground=hatch 与处理中/禁用共用）：45° 墨色 22%
        "--ef-hatch:repeating-linear-gradient(-45deg, transparent 0 5px,"
        "color-mix(in srgb, var(--ef-ink) 22%, transparent) 5px 6.5px);"
    )
    # primary：深浅两套都取墨。强调色只做填充，不做正文/数字的文字色。
    light = color_block(variant["light"], INK_LIGHT, INK2_LIGHT, DANGER_LIGHT,
                        hex_to_hsl(INK_LIGHT), hex_to_hsl(INK_LIGHT), light=True)
    dark = color_block(variant["dark"], INK_DARK, INK2_DARK, DANGER_DARK,
                       a_hsl, hex_to_hsl(INK_DARK), light=False)
    dark_own = (
        f"--ef-ink:{INK_DARK};--ef-ink2:{INK2_DARK};"
        f"--ef-paper:{variant['dark']['paper']};--ef-panel:{variant['dark']['panel']};"
        f"--ef-rule:{variant['dark']['rule']};--ef-chip:{variant['dark']['chip']};"
        f"--ef-danger:{DANGER_DARK};"
        # 深色纸面上强调色可读，链接/引号等文字语义直接用强调色
        "--board-accent:var(--ef-accent) !important;"
        "--surface-focus:var(--ef-accent) !important;"
        "--obs-edit:var(--ef-accent) !important;"
        # 等高线深色档：浅墨 #EDEDED 在深底上比墨在浅底上更"跳"，
        # 同样 18% 合成对比度到 1.670~1.712，超出装饰面区间上限 1.60。
        # 16% 实测 1.570~1.590（三纸色 × paper/panel 六组合全部落区间），
        # 是合规范围内的最浓一档，保留用户要的"明显"。
        "--ef-contour:color-mix(in srgb, var(--ef-ink) 16%, transparent);"
    )
    return (
        f"html{{{light}{shared}}}\n"
        f"html.dark{{{dark}{dark_own}}}\n"
    )
