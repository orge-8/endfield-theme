# Changelog

## 0.6.6 (2026-12-25)

部件级装饰纹理：单色丝印小件落到真实锚点（决策记录 `docs/decisions-textures.md` T1–T12，
拷打三轮用户逐条裁决；skill `endfield-ui` 收录 14 件中经宿主 DOM 勘察收 6 砍 8）。
**纯 CSS 伪元素 + 多层背景，不插 DOM、不新增颜色 token、不新增配置维度。**
真机首轮反馈「多处重叠、落点不够多」→ T11 第二轮：锚点全部按 1.5.0 源码逐点数过，
**装饰一律落 padding 留白带、不落内容区**；撤 2 处死锚点、扩 3 处真空白。
真机第三轮反馈「**十字删除，增加装饰性纹理的地方不够多**」→ T12：看板模块十字
**整件删除**（不再迁位），再扩 2 处源码取证的真空白（SectionPanel 头、侧栏铭牌散热缝）。
真机第四轮反馈「**看不出来增加了哪里**」+ 裁定「**按照 skill 做**」→ T13：
**几何全部改回 `endfield-ui` skill 的 `.ef-tex-*` 原始规格**。根因是尺寸不是浓度——
skill 件 2.4~10rem（38~160px），而 T11/T12 为守「只落 padding 留白带」这条**自创约束**
把件缩到 0.5~0.75rem（8~12px），差 5~20 倍。本轮推翻该约束：**按 skill 取尺寸，
落点仍不压控件**（小件 0.8rem + 0.2rem 偏移 = 1rem 正好抵宿主 `p-4` 边界），
大件只放源码证明有足量留白的锚点，并再扩 2 处大件落点。锚点 12 → **14**。

| 件 | 锚点 | 说明 |
|---|---|---|
| 四角 L 角标（**2.4rem**）+ 左缘十字（0.8rem）+ 右上条码（**6×1.4rem**，16px 循环，无数字）+ **右缘竖虚线（1px×12rem）** | 登录页 `[data-auth-page]::before` | **T13 全部照 skill `.ef-tex-corner` / `.ef-tex-barcode` / `.ef-tex-vdash` 原始尺寸**；多层 linear/repeating-linear-gradient 一次画完；窄屏（<720px）只保四角 L 且收 1.2rem |
| 点阵块（**6×4rem**，12px 点距）+ 左缘斜线块（**6×4rem**，-45° 4px/1px） | 登录页 `::after` | **T13 照 skill `.ef-tex-matrix` / `.ef-tex-hatch`**（原 3rem / 1.75rem 见方真机看不见）；双层 mask 收口只铺一角；窄屏整块去掉 |
| 折边横线（右端下折 **0.8rem**） | 登录卡片 `[data-dashboard-card]::after` | **T13 照 skill `.ef-tex-rule --k`**；画在卡片下缘外侧 -1.25rem（26g 末尾统一定义，登录卡不画右下角 ///） |
| **四角 L 定位框（2.4rem）** | **文件拖放区 `[data-dashboard-file-dropzone]::before`** | **T13 新增①**：`management.css:180` 自带 `relative` + 2px 虚线边，picker `min-height:9rem` / `padding:1.25rem` / 内容居中（`:194`）→ 四角真留白，是本轮唯一装得下 skill 大件的部件。真机可达 `DataTransferWorkspace:215`（导入 .zip）。**已选文件时右上有移除键**（`:226` top/right .25rem）→ `:has([data-file-part='remove'])` 摘掉右上两条，**宽窄屏各一条**（只写宽屏会被窄屏规则覆盖回来压键，本轮实测抓到并修掉） |
| **底部点阵块（6rem 宽 × 2rem 高）** | **空看板 `[data-observation-board-empty]::before`** | **T13 新增②**：`ObservationHome:876` 空态是 Board 内唯一子件，`observation.css:602` `margin:auto` / `padding:3rem 1rem` → 句子下方 3rem 纯留白。走 `::before`（`::after` 已被行内 /// 占用），**高按实测收 2rem**（skill 默认 4rem 会顶到句子基线，本轮唯一收档项）；主题自补 `relative` |
| `///` 标记组（**0.8rem**） | 页面级卡片头 `[data-dashboard-card-header]::after` | **T13 照 skill `.ef-tex-slashes` 0.8rem**（原 0.5rem = 8px 真机看不见）：0.8rem 件 + 0.2rem 偏移 = 1rem，正好抵宿主 `p-4` 留白带边界，仍不进内容区；推翻 T10.4「钉右上角」——源码 18/70 处卡头带右端控件会被压。**10 条排除**：对话框 / 浮层 / 表单卡 / 可点折叠头（`[data-state]`）/ 市场卡 / `text-center` / `py-1.5` / `pb-2` / 整词 `p-3` / `sm:p-3`（内距不足留白装不下） |
| `///` 标记 | 公共窗口头 `[data-dashboard-section-panel] > [data-section-part='header']::after` | **T12 扩面①**（接替已删的看板十字）：`management.tsx:41` 头恒 `p-4`、全站无一传 `headerClassName`，leading/heading/actions 全在内容区 → **T13 改 skill 0.8rem 件 + 0.2rem 偏移 = 1rem** 抵留白边界；真机 3 处调用点（数据导出/导入、适配器组、组件展厅）。**≤1023.98px 顶距归零**（`mobile.css:397` 改 `padding:0 .25rem .625rem .875rem` + 外框解散）→ 整条不画 |
| 散热缝（3px 实 / 5px 空，靠右 2rem） | 侧栏铭牌 `[data-observation-brand-vent]::after` | **T12 扩面②**：宿主原生 `flex:1` 空白带（`observation.css:153`，modern 下 `--obs-vent-color` 未定义 = transparent），0.6.x 曾整件 `display:none`（`00-shell:136`）→ 用同特异性 `display:block !important` 靠文件顺序恢复。**恒深命令栏例外**：`--ef-contour` 浅色档是墨压纸（`#161616` 压 `#161616` = 1.000:1 隐形）→ 改用侧栏既有字色 `#EDEDED 16%` ≈ **1.543:1**，同墨阶不新增 token。**每个宽屏页面常驻**；窄屏不渲染侧栏（`ObservationLayout:209` `isDesktop`）、折叠态 vent 节点不存在（`ObservationSidebar:739`）→ 天然无，无需降级 |
| `///` 行内小标记（**1.2×0.8rem**） | 三处空态句尾 `::after` | T13 放大（原 0.75×0.625rem）；左墨条规则（§14）不动，行内渐变不占布局 |
| 条码（**6×1.4rem**，无数字） | 首页页眉 `[data-observation-head-spacer]::after` | T11 扩面①：`flex:1` 空 span 是真机最宽纯空白带；**T13 照 skill 尺寸**（原 2.25×0.75rem）；窄容器（≤56rem）spacer 归零 → 整条不画 |
| `///` 标记（**1.6×0.8rem** 双组） | 分组标题 `[data-form-section-heading]::after` | T11 扩面②：flex 末位项靠右；真机可达 6 处全在公共设置页且无一传 action → 右端真空白；折叠头/对话框/浮层/表单卡/任务编辑器排除 |
| `///` 标记（**0.8rem**） | 卡片右下角 `[data-dashboard-card]:has(> content/footer)::after` | T11 扩面③：原 `:has(+footer)` 方案真机仅 3 处，改钉 Card 本体（131 处）；**T13 改 skill 0.8rem + 0.2rem 偏移**；右下留白由 content/footer 的 bottom padding ≥1rem 保证；整词 `p-0`/`p-1`/`p-3`/`sm:p-3`/`py-3` 等 9 条排除 |

**T11 撤两处**（源码证明不存在或无空白）：统计页非嵌入页眉条码（StatisticsPage 唯一调用点
logs.tsx:1301 恒传 embedded，页眉永不渲染 = 死代码）；看板刻线右端纹段（BoardRule 全站 6 处
line 之后全部紧跟控件/长文本）。

**T12 撤一处（用户裁决「十字删除」）**：看板模块十字 `[data-board-module]::after` **整件删除**。
T11 曾把它从 screen（内容区，压读数）迁到 module 的 padding 留白带，但看板本身已有通电条
（`::before`）、编号块、标题斜线纹带三件结构装饰，再加贴花是叠加而非补白 → 本轮看板件零装饰，
落点由 SectionPanel 头与侧栏散热缝补。锚点总数 11 → **12**（撤 1 增 2）。

**T13 几何改回 skill 规格 + 再扩两处大件**：登录页四角 L 1.5→**2.4rem**、条码 3×1.1→**6×1.4rem**
（24px→16px 循环）、点阵 3rem 见方→**6×4rem**、斜线块 1.75→**6×4rem**、折边线下折 0.5→**0.8rem**，
并**新增右缘竖虚线 1px×12rem**（skill `.ef-tex-vdash`，此前完全没有）；卡头/SectionPanel 头/卡片右下角
/// 一律 0.5~0.75→**0.8rem**（偏移 0.25→0.2rem，合计仍 1rem 抵 `p-4` 边界）；空态句尾 →**1.2×0.8rem**、
分组标题 →**1.6×0.8rem**、页眉条码 →**6×1.4rem**。侧栏散热缝**不动**（本就是宿主原生几何）。
新增落点：文件拖放区四角 L（2.4rem）、空看板底部点阵（6×2rem）。锚点 12 → **14**。
**推翻 T11 自创约束**「装饰只落 padding 留白带」——它解决了重叠却把件缩到看不见；
新口径是「按 skill 取尺寸，落点仍不压控件」。浓度带 1.06~1.60 是 skill 契约，本轮不动。

### 契约与开关

- 单色复用 `--ef-contour`（浅 18% / 深 16%）：装饰对比度 12 组（三纸色 × 深浅 × paper/panel）
  验算 1.442~1.590 全落 1.06~1.60；深色 16% 在 neutral/warm chip 底 1.606/1.600 越界 →
  **纹理不落 chip 底面**（全部锚点底面本就是 paper/panel），反面对照入守护用例。
- **唯一字面色例外（T12）**：侧栏散热缝在恒深命令栏 `#161616` 上，`--ef-contour` 浅色档
  1.000:1 隐形 → 用侧栏既有字色 `#EDEDED 16%`（1.543:1）。守护用例钉死「只此一个锚点、
  只此一个色值、浓度必须 16%」，并补反面对照（18% → 1.666 超上限；浅色墨压命令栏 <1.06）。
- `ground='plain'` 时整组隐藏（T5：选「无底纹」的人也不要角上贴花），其余四态常开；
  不新增 `[appearance]` 配置项。
- 全部静态无动画、`pointer-events:none`、无圆角/切角、不编数据（无 counter/attr 内容）；
  forced-colors 与 print 两段整块 `content:none`（含 flex 占位，75-output-faces 名单同步）。
- stylegate 逐分支门控（含 plain 隐藏与窄屏段）；选择器不用带逗号的 `:is(...)`。

### 宿主基线与版本区间

- 锚点按 **MaiBot 1.5.0 / dashboard 1.10.12** 官方源码逐一复核（真机已是 1.5.0，用户告知）：
  auth.tsx:282/296、card.tsx:23/66、board.tsx:108/146、ObservationHome.tsx:876/1133、
  ObservationConversations.tsx:303/307、DynamicConfigForm.tsx:145、plugin-config.tsx:640。
- **声明区间放宽到覆盖当前官方基线**（T14，用户裁定，推翻 T7「区间不动」）：
  **host 1.4.2~1.5.99 / sdk 2.23.0~2.24.99**。官方渠道实测（2026-12-25）：
  MaiBot 最新 **v1.5.0**（2026-12-20 发布）、SDK 最新 **2.24.0**（PyPI），
  devkit venv 本地 SDK 也是 **2.24.0** —— 原声明 max 1.4.99 / 2.23.99 虽已是
  `xx.xx.99` 形式，但**盖不住这两个基线**，真机与测试环境都落在区间外。
- 放宽前的问题是「不拒载但有警告」：加载探针实测（devkit loader_probe + 1.5.0 源码）
  host 超区间走 `is_compatible_host_upgrade` 兼容窗口 → 兼容模式加载 + 警告；
  SDK 超区间同样警告放行。**放宽后两者都落进声明区间，不再触发兼容模式警告。**
- 上限取 `xx.xx.99` 形式：插件中心机械校验只禁**前两段**为 99/999，第三位放开，
  故 `1.5.99` / `2.24.99` 合规（`validate_manifest.cjs`；`sdk` 节市场根本不校验）。
- 测试环境边界：devkit venv **SDK 2.24.0**（现已在声明区间内），测试结论以此为界。

### 改动文件

- `theme/parts/85-textures.css` 新增（§26，26a–26j，**15307 B**）：T11 重写 + T12 撤十字/扩两处
  + **T13 几何全部改回 skill 规格**；源码取证长名单移交决策记录，CSS 只留几何依据。
- `theme/parts/86-textures-marks.css` **新增（§26b，6853 B）**：T13 大件（26k 拖放区四角 L、
  26l 空看板点阵）与窄屏收档。按 skill 放大后 85 单文件涨到 21795 B 超 20 KB 门禁，
  精简注释仍不够 → 按仓库既有做法拆分节，两文件均在门禁内。
- `theme/parts/75-output-faces.css` 强制色/打印两段同步 **14 锚点**隐藏名单（与 26i plain 名单一致）。
- 装饰守护 **26 条**按功能拆三份（提交体积门禁 ≤20000 B/文件，不跳钩子）：
  `test_textures.py` 7 条（契约与浓度、plain/撤销，9400 B）、
  `test_textures_anchors.py` 10 条（各锚点几何与排除名单，18816 B）、
  `test_textures_skill.py` 9 条（skill 大件 + 窄屏/门控/输出面/体积，12467 B）；
  共享锚点清单与 skill 常量收进 `tests/_tex_common.py`（4177 B，显式 `__all__`
  ——星号导入默认不带下划线开头的名字，`_rules`/`_tex_source`/`_tex_rules` 必须列出）。
  `test_flavor_light.py` 同因超限（22006 B）拆出 `test_flavor_gates.py`
  （浅色限定/门控/输出面 6 条，7308 B），原文件留 12 条画法用例（15308 B）。
- 三份纹理守护覆盖内容（浓度/对比度 12 组 + 命令栏 1 组 + 三组反面对照、
  静态惰性、plain 隐藏逐锚点、10 条卡头排除、整词 `[class~=]` 选择器
  （`[class*='p-3']` 误伤 `gap-3` 反面对照）、**十字整件已删不得回潮且通电条必须还在**、
  **SectionPanel 头 skill 尺寸 + ≤1023.98px 隐藏**、**散热缝 display 恢复 + 恒深浓度例外**、
  **T13 新增：登录页各件 skill 尺寸逐项钉死（含 12rem 竖虚线与 16px 条码循环）、
  拖放区四角框 2.4rem + 已选文件让位宽窄屏各一条、空看板点阵走 ::before 且不抢行内 ///、
  窄屏大件收 1.2rem**；原「落 padding 带」两条重写为「用 skill 尺寸且不越界」；
  体积门禁改查两个分件）；
  `tests/test_flavor_light.py` 空态断言改为只锁底面规则（`_is_light_only_rule` 排除纹理伪元素，
  **T13 再加 `_is_positioning_only`**：纯 `position` 一条声明才豁免，掺颜色/边框/背景不豁免，
  避免底面规则借口子绕过浅色限定守护）；
  `tests/test_css_parts.py` 节号表补 `26`/`26b`，完整性断言改查续篇节头。
- 版本号三处同步 `0.6.6`（`_manifest.json` / `et_config.py` / README 配置表；
  `plugin.py` 经 `SUPPORTED_CONFIG_VERSION` 自动跟随）；README 故障排查表更新
  dashboard 基线表述并新增「贴花消失」条目（plain / 窄屏 / 输出面为有意行为）。
- `docs/decisions-textures.md` 决策记录 **T1–T13**（T12 含 SectionPanel/vent 源码取证表、
  恒深底浓度验算表、覆盖面账；并修订 T11「未采用候选」里对 SectionPanel 的误判——
  当时只看 body 没看 header；**T13 含 skill 原始规格 vs 旧实现的倍数差对照表、
  推翻自创约束的说明、逐件新几何表、两处新落点源码取证表、未采用 skill 件的理由**）；
  `docs/_preview/_calc_tex_contrast.py` 对比度验算脚本保留。
  手搓预览页生成器与临时截图已作废删除（T11：用户改为自己装真机看）。

### 验证

- 按 1.5.0 源码 DOM 逐点复核 + 加载探针 + 对比度验算 + **26 条**守护用例。
- **T13 反向验证 11 处全部按预期变红**，改完逐字节还原核对通过：登录四角 L 退回 1.5rem /
  登录条码退回 3rem / 卡头 /// 退回 0.5rem / SectionPanel 头退回 0.5rem / 页眉条码退回 2.25rem /
  拖放区大件退回 1rem / 空看板点阵退回 3rem / 删窄屏「已选文件让位」/ print 名单漏拖放区 /
  forced-colors 名单漏空看板点阵 / plain 名单漏两件。
  （T12 的 7 处反向验证见上一段历史记录，同样全部变红后还原。）
- **拆分后复验**：全量 pytest 仍 **198 passed**（用例一条没丢、没跳）；在新文件布局下
  重抽 7 处反向验证（登录四角横线 / 登录条码宽 / 右缘竖虚线 / 卡头 /// / 页眉条码 /
  空看板点阵 / print 名单漏拖放区）**全部变红**，确认拆分没把守护变成假绿。
- **名单一致性实测**：14 锚点在生成态 / plain / forced-colors / print **四处各 14/14 无缺**。
- **`check_plugin.py --plugin endfield-theme`：PASS 38 / WARN 1 / FAIL 0**
  （WARN 为「未发现组件装饰器」，纯注入式主题无组件，历轮同）；**pytest 198 passed**。
- ⚠️ **统一门禁入口 `gate.sh endfield-theme` 本轮未跑完**：执行被环境安全策略拦截
  （`NotADirectoryError` + 拦截提示），按规则不重试、不绕道。结构自检与全量 pytest 已
  分别单独跑过并全绿，但**门禁入口的 PASS 3 未取得**，如实记录，不当作已验证；
  下次会话需补跑一次。
- 观感由用户自装真机裁决（T11–T13，覆盖 T8 的预览截图方案）；如仍有重叠/覆盖面问题，
  按「先读源码再改」流程处理。
- **发布状态**：commit `262fd4d` → push `origin/main`（`608b05d..262fd4d` fast-forward，
  一并带上 0.6.5 的 4 个提交）→ tag `v0.6.6` 已推送。首次 push 因本机代理对
  `github.com:443` 恒 502 失败，网络恢复后重试成功。

## 0.6.5 (2026-12-22 ~ 12-23)

真机截图（浅色报错提示条白字、深色「安装中」圆环、插件管理页升级键、侧栏按钮、黄块边框、点赞按钮）
对应的七类修复。宿主 DOM 钩子按 `MaiBot-host-1.4.8/dashboard`（1.10.8）源码核对；
根因全部是主题接了一半颜色：

| # | 现象 | 根因 | 修复 |
|---|---|---|---|
| 1 | 浅色下错误提示条白底、文字全白；右侧竖线+×，左下一条红杠 | `45-notice-data.css` 把 toast 底刷成 `--ef-panel`（浅色白）却没接管字色；宿主 `.destructive` 带 `text-destructive-foreground`，preamble 两套配色都是白色 → 白压白 | toast 基础规则补 `color: var(--ef-ink) !important`；底部进度条（宿主 `bg-destructive/70`）统一成与左竖旗同色：浅色墨 / 深色强调色 |
| 2 | 深色「安装中」按钮的圆环看不清 | 深色主按钮底是浅墨 `#EDEDED`、字 `#191919`，`html.dark svg.animate-spin { color: accent }` 把 Loader2 染成黄 → 正常态 1.06:1，禁用态（`opacity:.5` 合成 `#878787`）3.24:1 | `.dashboard-button svg.animate-spin` 浅/深都 `color: inherit`（继承按钮文字色）；深主按钮 15.0:1、禁用 50% 合成后 4.7:1 |
| 3 | 插件管理页升级键「有更新」不明显（右上角只剩灰方块） | 宿主在 `[data-plugin-update-button]` 内渲染 12px `bg-yellow-400 ring-2 ring-background` 角标；§18(a) 状态色清零把 `bg-yellow-*` 刷成 `--ef-chip` | 新增 §18b：角标恢复强调色填充；同套样式统一市场卡 `[data-plugin-update-ribbon]` 丝带、详情页 `Badge`「可更新」（`border-orange-500 text-orange-500`）与侧栏 `SidebarUpdateButton` 的本体更新点。适配器管理页 `AdapterManagementView` 的中性 outline「可更新」无颜色类 / 无 data 属性，CSS 选不到，按裁决不引入 JS 文本匹配 |
| 4 | 深色删除按钮 / 深色 `Badge destructive`（不兼容、已禁用等）对比度不足 | `--color-destructive-foreground` 两套都是白，深色 `--ef-danger #FF8A7A` 是浅鲑红 → 白字 2.29:1 | 深色 `--color-destructive-foreground` 改墨（`0.0 0.0% 8.6%`，7.9:1）+ `html.dark .dashboard-button--destructive` 前景改 `--ef-on-accent`；浅色保持白字压 `#B3261E`（6.54:1） |
| 5 | 浅色主题下侧栏 outline 按钮文字消失 | 侧栏恒深、字色写死 `#EDEDED`，但底色仍取 `10-controls` 的 `--ef-chip`（浅色 `#E4E4E0`）→ 约 1.05:1 | `[data-observation-sidebar='true'] .dashboard-button--outline` 静止底色写死 `#222222`（与侧栏输入框一致），字 13:1 以上；悬停仍由 `10-controls` 的强调色接管 |
| 6 | 升级提示的黄块「边框不好看」（用户真机截图） | 0.6.5 首版给角标加了 1px 墨边并保留宿主 2px 纸色挖孔，丝带加了 inset 墨边——三层叠加像贴纸；全去掉后浅色下黄块压浅灰/白底约 1.15:1 又太软 | 用户两轮裁决定版：**浅色**用同色相压暗档 `--ef-accent-text`（黄 `#747100` / 青柠 `#4E7A00` / 冰蓝 `#007895` / 琥珀 `#966300`）描 1px 边（对白 5.1:1、对 chip 4.0:1、对自身填充 2.9~4.6:1），**深色**不加边；宿主的 2px 纸色挖孔（`ring-2`）始终压掉。侧栏本体更新点处在恒深命令栏里，同样不加边 |
| 7 | 插件市场已点赞与未点赞按钮看着一样 | 宿主按 `isLiked` 切 `variant`（`secondary` / `outline`），而 `10-controls` 把两者写成同一套（浅灰底 + 细线边 + 墨字） | `[data-plugin-like-button='true'][data-liked='true']` 定向覆盖为墨底反白（图标与数字继承反色、边框一起染墨作形状备份），悬停仍换强调色；不动全站其它 secondary 按钮。强制色 / 打印两段补描边与字色翻转 |

### 改动文件

- `et_preamble.py`：`color_block` 新增 `danger_fg`（浅色白 / 深色墨）写入 `--color-destructive-foreground`。
- `theme/parts/00-shell.css`：侧栏 outline 按钮静止底色写死 `#222222`。
- `theme/parts/10-controls.css`：`html.dark .dashboard-button--destructive { color: var(--ef-on-accent) }`。
- `theme/parts/30-widgets.css`：已点赞按钮墨底反白（含图标 / 数字继承与悬停）。
- `theme/parts/45-notice-data.css`：toast `color`、toast 进度条浅/深两规则、按钮内 `svg.animate-spin { color: inherit }`。
- `theme/parts/60-mobile-fx-audit.css`：新增 §18b 更新提示四条（升级角标 / 市场丝带 / 详情徽章 / 侧栏本体更新点；浅色 1px 同色相压暗档边，深色无边）。
- `theme/parts/75-output-faces.css`：强制色 / 打印两段把已点赞按钮加入「墨底浅字翻转」与「补描边」名单。
- `tests/test_fix_065.py` 新增 10 条；`tests/test_variants.py` 的「文字档登记但不许被消费」改为「只许给 §18b 更新提示的浅色描边用、不得当文字色」；`tests/test_css_parts.py` 节号表补 `18b`；版本号/README 同步 `0.6.5`。

### 顺带说明

- `--color-destructive-foreground` 改墨后，浅色下其余引用该 token 的宿主组件（如个别未走 `dashboard-button` 的
  `bg-destructive text-destructive-foreground` 按钮）仍为白字，不受影响；深色下这些元素也会一并变墨（更好读）。

### 验证

未连真机（本机无 dashboard dist）；按源码 DOM + 颜色对比度 + 单测验证。

| 面 | 程度 | 说明 |
|---|---|---|
| 注入闭环 / 门禁 | `verified` | 门禁 PASS 3（check_plugin PASS 38 / WARN 1 / FAIL 0；smoke OK；pytest **172 passed**） |
| 变异验证 | `verified` | 7 条逐条改回旧实现即红：去掉 toast 文字色 / 转圈改回黄 / 角标改回 chip / 深色删除前景改回白 / 角标加回墨边 / 已点赞改回 chip / 压暗档边改回墨边 |
| 根因（宿主 DOM 钩子） | `verified` | 对照 dashboard 1.10.8 源码：toast.tsx / plugin-config.tsx:2196-2207 / PluginCard.tsx:194 / PluginCard.tsx:289-296 / plugin-detail.tsx:628-630 / SidebarUpdateButton.tsx:77 / AdapterManagementView.tsx:192-195 |
| 对比度 | `verified` | 单测内 WCAG 断言：白压白 1:1、墨压白 18.1、黄压 `#EDEDED` 1.06、黄压 `#888888` 3.19、墨压 `#FF8A7A` 7.9、白压 `#FF8A7A` 2.29、黄压 `#E4E4E0` 1.15、压暗档 `#747100` 压白 5.1 / 压 chip 4.0 / 压黄 4.6、深色主按钮文字压底 15.0、禁用合成后 4.7、侧栏 `#EDEDED` 压 `#222222` ≥4.5、已点赞纸色压墨 18:1 |
| 真机观感 | `partial` | 未部署真机复测；各元素形态按宿主源码核对 |

## 0.6.4 (2026-12-20)

### 动效清单补全（endfield-ui `references/motion.md` 里剩下的 7 项）

对主题做了动效盘点后，只补 skill 清单内**有真实落点**的缺口；乱码落定 / 指针视差 /
圆盘组装三项保留仓库禁令（`test_stylegate_fx.py` 仍断言不进后台），悬停大数字黄底灌满不做，
不留决策文档。①–④⑥⑦ 为纯 CSS；⑤ 列表逐行亮起因真机反馈改由 `endfield-fx.js` 判视口（见下）；
真机钩子先按 dashboard 1.10.9 bundle 核对过
（`[data-board-module]` 是 `[data-board-grid]` 直接子级、`data-editing/dragging` 写在 section 上、
`value=null` 的进度指示不写 `style`）。

| # | 动效 | 挂点 | 数值 | 文件 |
|---|---|---|---|---|
| ① | 主按钮悬停亮边扫过 | `.dashboard-button--default:hover::after`（仅主按钮、非触屏、`:not(:disabled)`） | `ef-edge` 300ms mech，3px 竖线（`--ef-on-accent`），`z-index:-1` | `10-controls.css` |
| ② | 按压缩放 | `.dashboard-button:not(.absolute)…:active`（全按钮） | `translateY(1px) scale(0.985)`，100ms（排除宿主 absolute 图标键） | `10-controls.css` |
| ③ | 标题三色条扫过 | `[data-dashboard-main] h1…::after` | `ef-sweep` 600ms ease，原点左 | `50-texture-motion.css` |
| ④ | 看板模块通电错峰 | `[data-board-grid] > [data-board-module]`（排除编辑/拖动态） | `ef-power-on` 520ms mech backwards，初始 120ms、每块 100ms，第 4 块起封顶（末块止于 940ms ≤ sequenceMax 1000ms） | `50-texture-motion.css` |
| ⑤ | 列表逐行亮起 | `tbody tr` / `[data-dashboard-list-item]` **挂载时视口内**的行（`data-ef-come` 标记） | `ef-come` 320ms snap backwards，行间 38ms；视口外直接显示 | `50-texture-motion.css` + `endfield-fx.js` |
| ⑥ | 未知进度条黄格横走 | 既有静止 25% 宽的 `[data-dashboard-progress-indicator]:not([style*='translateX'])` | `ef-indeterminate` 1200ms `steps(24)` infinite（压过宿主 1.4s 呼吸） | `45-notice-data.css` |
| ⑦ | 「活动」荧光笔从左划出 | `html:not(.dark) [data-observation-hero='running']` | `ef-stroke` 420ms mech 晚 420ms，`background-size 0% 55% → 100% 55%` | `50-texture-motion.css` |

### calm / 减少动效

- `calm` 档压掉全部「挂载/开页即播」入场：③④⑤⑦ 加进既有 `html[data-ef-motion='calm']` 块
  （`animation: none !important`）；①悬停亮边、②按下、⑥加载条保留。
- 所有新入场都写在 `@media (prefers-reduced-motion: no-preference)` 内，减少动效时整段不生效；
  播放填充统一用 `backwards`，播完把 transform / clip-path / background-size 交还常规声明，
  不压既有 hover 的 `translateX(6px)`。日历 `table[role='grid']` 行在既有排除规则里补 `animation: none !important`。

### ⑤ 列表逐行亮起：改为只播「挂载时视口内」的行（真机反馈只有前 8 条有）

首版用纯 CSS `:nth-child(-n+8)` 近似「看得见的行」，用户真机截图（每页 20 条语料列表）
指出「列表出场动效只有前八条有」；用户裁决改为**只播首屏可见行**（推翻本条「不改 fx.js」）：

- CSS：删掉 `:nth-child(-n+8)` 与 7 条 `--i` 规则；改为只认标记
  `tbody tr[data-ef-come='true'], [data-dashboard-list-item='true'][data-ef-come='true']`
  （仍 320ms snap backwards、`calc(var(--i, 0) * 38ms)`；日历 `table[role='grid']` 行仍压掉）。
- `endfield-fx.js` 新增 `markComeRows()`：在 `MutationObserver` 收到新增节点的同一微任务里
  （尚未绘制，不会先闪一帧）批量量 `getBoundingClientRect()`；视口内且尺寸非零的行
  按同父容器顺序给 `--i`（`data-ef-come='true'`，第 19 条起封顶 i=17，末条 966ms ≤ 1000ms）；
  视口外的行不打标记，之后滚进来也直接显示（不做滚动触发入场）。
  静止条件（calm / reduce / 让位 / no-animations）整段跳过；播完（timeout）摘掉标记与 `--i`。
  脚本启动时对存量行补判一次；JS 未加载时列表直接显示（无入场）。

### 测试

- 新增 `tests/test_motion_064.py`（9 条）：逐项锁定 ①–⑦ 的挂点/曲线/时长/错峰封顶，
  calm 名单与「保留项不进 calm」，新规则过门控、声明体不变；⑤ 断言 CSS 按
  `data-ef-come` 标记且不再有 `nth-child(-n+8)`，fx.js 量视口几何、排除日历行、遵守静止条件。

### 验证

门禁 PASS 3（check_plugin PASS 38 / smoke OK / pytest **162 passed**）；
`50-texture-motion.css` 19612 B、`endfield-fx.js` 17797 B（均 < 20000 B 单文件门禁）。
仅本地验证（未部署真机复测）。

## 0.6.3 (2026-12-20)

### 统一浅色和深色（用户真机对比截图 + 裁决「就按 B，柱图统一成墨阶」）

用户给两张对比截图要求「统一一下浅色和深色」。逐项查实后共 5 处差异，
用户选 **B = A（结构件补齐深色）+ 柱图统一成墨阶**；「活动」半高荧光笔保持现状。

| # | 差异 | 浅色 | 深色（0.6.2） | 0.6.3 |
|---|---|---|---|---|
| 1 | 卡片编号 `No.01`… | 有 | **完全没有** | 两套都有（墨底反白） |
| 2 | 标题后的斜线纹带 | 有 | 没有 | 两套都有（深色 16%） |
| 3 | 柱图（请求趋势 / Token 消耗） | 墨柱 | **整片黄柱** | 两套都是墨阶 |
| 4 | 「活动」状态 | 半高荧光笔 | 纯黄字 | 保持现状（不动） |
| 5 | 缓存命中率条 / 磁盘条 | 墨格 | 墨阶（浅色自动变） | 两套都只改亮度 |

### 根因（真机实测，比「B 是什么」更底层）

用 `playwright` + Edge headless 在真机 dashboard（`127.0.0.1:8001`，1.10.9）上量 computed style：

- 浅色 `--board-chart-1` 是裸 HSL 三元组 `0.0 0.0% 8.6%`，宿主拿它直接当 SVG
  `fill="var(--board-chart-1)"` / `background` 用——该值不合法 → **回退纯黑 `rgb(0,0,0)`**；
  深色是合法 hex `#FFFA00` → **整片黄**。
- 浅色三条柱图规则（墨 46% / 末柱黄 / 悬停加深）的选择器
  `.recharts-bar-rectangles > .recharts-bar-rectangle path` 在真机**命中 0 条**
  （recharts 在容器与柱间还套一层 `g.recharts-layer`）→ 从未生效过，末柱黄根本没出现过。

### 改动

1. **`et_variants.py`**
   - `--board-chart-1` → 合法 hex 墨：浅 `#161616` / 深 `#EDEDED`（宿主直接消费颜色值）；
   - `--color-chart-1..5` 深色改走新 `CHART_DARK`（`#EDEDED / #C2C2C2 / #969696 / #6E6E6E / #4D4D4D`，
     同一 100/72/46/26/12 阶梯的浅墨），深浅都只差亮度。
2. **`theme/parts/20-board.css`**：编号块 `No.XX`、斜线纹带、悬停黄底去掉 `html:not(.dark)`；
   深色纹带单独写 **16%**（18% 浅墨压深板 1.67~1.71 超装饰面上限 1.60，16% = 1.57~1.59）；
   强制色 / 打印两段同步去门控（深色打印墨底反白不再变白底白字）；
   模型占比色阶 `index 0..3` / 色点去掉门控（`--board-chart-1` 改墨后，深色占比条
   高亮段的黄只能靠这条规则保住；描边仍只写浅色，深色黄对深底 14:1 已有边）。
3. **`theme/parts/65-light-edges.css`**：删掉那三条从未命中的浅色柱图刷色规则，
   颜色由 `--board-chart-1` 墨阶自己给出；末柱黄整条删除（数据不占强调色预算）。

### 测试

- 9 条旧断言随设计改写（`test_flavor_light` 的 `NEW_VISIBLE` → 拆出 `BOTH_SCHEMES`；
  `test_board` 的 `--board-chart-1` 断言；`test_variants` 的深色 chart 断言；
  `test_a11y_1` 的「柱图默认灰柱」→ 改为「柱图规则不得回魂」）。
- 新增：`test_structure_parts_apply_to_both_schemes`、深色 16% 纹带的六组合对比度断言。
- 变异验证 5 条全部红：编号块加回门控 / 深色纹带改回 18% / 深色柱图回黄 /
  深色 chart-* 仍走浅色墨阶 / 柱图规则回魂。

### 文件体积整改（pre-commit 体积门禁拦截）

`et_variants.py` 本轮涨到 20.7 KB，超过仓库 pre-commit 的 20 KB 限制（拒绝提交，未用
`--no-verify` 绕过）。按功能拆出 `et_preamble.py`：`build_preamble` 原样搬走，
常量表 / `resolve` / `variant_attrs` 留在 `et_variants.py`；`et_variants` 用模块级
`__getattr__` 懒加载再导出 `build_preamble`，所以 `plugin.py` 与测试的 import 路径不变，
也避开了 `et_preamble` 顶部 import 常量造成的循环导入。平铺加载兜底路径已实测。

### 验证

门禁 PASS 3（check_plugin / smoke / pytest **153 passed**）；已部署真机并复测 computed fill。

| 面 | 程度 | 说明 |
|---|---|---|
| 结构 / 注入闭环 | `verified` | 门禁 + 153 单测 |
| 根因（裸 HSL 回退、选择器命中 0） | `verified` | 真机 1.10.9 computed style 实测 |
| 真机观感 | `partial` | 已部署，等用户看浅/深两套 |

### 未纳入 B（留给用户裁决，未动）

- 模型行编号（`[data-observation-model-row]::before`）仍只写浅色；
- 空状态左侧墨竖条（`50-texture-motion.css:141`）仍只写浅色；
- 统计页 `--stats-series-*` 在 `60-mobile-fx-audit.css`（无门控）与 `65-light-edges.css`
  （`html:not(.dark)`）两处重叠，深浅取值不一致（series-5 一处 55% 黄 / 一处 34% 墨）；
- 浅色图例色块的 1px 墨描边仍只写浅色。

## 0.6.2 (2026-12-20)

### 观感：「活动」整块垫黄改半高荧光笔（用户真机反馈「不好看」）

用户真机截图反馈观察首页的「活动」二字不好看。三个问题：

1. 黄块**撑满整个字高**，视觉重量远超「一处结论词」；
2. 1px 墨内描边 + `padding: 0 0.2em` 几乎贴字，看起来像**贴上去的标签**；
3. 与同一行的「0小时18分」抢——黄块那侧压过了真正的数据读数。

改为**半高荧光笔**：黄只垫文字下半部，字本身墨色压在黄上。

```css
background: linear-gradient(var(--ef-accent), var(--ef-accent)) left bottom / 100% 55% no-repeat;
color: var(--ef-on-accent) !important;   /* 去掉 box-shadow 墨描边 */
```

- 去掉 1px 墨内描边：字是墨色、黄只在字的下半部，形状靠字本身成立，不需要那圈黑线。
- 黄块不再撑满字高，不再压过同行的运行时长读数。
- skill 对马克笔的描述是「一行黄底墨字粗体，**像荧光笔划过**」——旧版是整块填充，不是划过。
- 保留：黄底上的字仍用 `--ef-on-accent`（恒 `#161616`，不能用 `--ef-ink`，坑 #15）；
  只写浅色（深色下 running 本是强调色文字，再垫黄会变成黄字压黄底）；一页仍只此一处、2 个字。

守护用例 `test_running_hero_pads_accent_in_light` → `test_running_hero_is_half_height_marker_in_light`，
新增两条断言（必须 `left bottom / 100% 55%`、不得有 `box-shadow`）。
变异验证两条：改回整块填充 → 红；加回描边 → 红。

### 验证

门禁 PASS 3（check_plugin PASS 38 / smoke OK / pytest **152 passed**）。

| 面 | 程度 | 说明 |
|---|---|---|
| 结构 / 注入闭环 | `verified` | 门禁 + 152 单测 |
| 半高荧光笔的 CSS 形态 | `verified` | 两条变异验证 |
| 真机观感 | `partial` | 已部署真机（dashboard 1.10.9），等用户看效果 |

## 0.6.1 (2026-12-20)

对齐 endfield-ui skill 12-19 更新（新增档案舞台、时长表重测、术语表、验证分级）。
本轮范围经用户逐项裁决：**只补硬规则缺口 + 新增能力，不动 0.5.6 真机定版的切角与圆角**。
真机（dashboard dist）本地不可用，视觉面全部 `blocked`，详见文末验证分档。

### 新增：背景纹理 `dots`（点阵，只铺右下角一片）

skill `variation.md` 的 ground 五态里 `dots` 是 12-19 新增的（游戏档案库实测）。
纯 CSS 径向渐变，**不引图片资产**：13px 间距、墨 26%、椭圆遮罩收在右下角
（`ellipse 24rem 16rem at 94% 82%`）。skill `components.md` 明确「点阵只许铺右下角
一片，不能拿点阵或方格纸替换整屏等高线」——所以是遮罩收口，不是全屏平铺。

- `et_variants.GROUNDS` 加 `dots`；`et_config` 的 ground 枚举与中英 choice 同步。
- 守护用例 `test_resolve_dots_ground_accepted`；原 `test_resolve_invalid_new_dims_fall_back`
  拿 `dots` 当非法样本，改用 `dotted`。

### 新增：设置页顶栏页签当前段用亮色块

skill：切换视图的分段算导航，当前段可以用黄；选值分段必须墨底反白。
宿主源码注释与此完全一致——`SegmentedControl` 用 RadioGroup 并注明
「单选设置使用 radio group 的方向键逻辑，不借用切换页面的 tab 语义」。

- 只染 `[data-dashboard-settings-tabs='true'][data-state='active']`（`routes/settings/index.tsx`
  的顶栏，整页切换）；其余 Radix Tabs（外观页内那组选「背景作用于哪个部件」、
  机器人配置、包详情）与选值分段保持墨底反白。
- 依据 skill「一屏黄块最多三处：导航当前、主按钮、视图切换」——设置页会同时出现
  两组页签，全染会到 4 处。
- 黄底上的字用 `--ef-on-accent`（恒 `#161616`），不能用 `--ef-ink`（深色是 `#EDEDED`，
  AGENTS.md 坑 #15）。页签图标规则本就是 `color: inherit`，自动跟随。

### 登记但不启用：强调色文字档与进度蓝

两项都核过宿主 1.10.8 源码后确认 dashboard **没有对应场景**，登记是为了别让人自己发明。

- `ACCENTS` 补 `text` 档（yellow `#747100` / lime `#4E7A00` / ice `#007895` / amber `#966300`，
  浅色纸面 4.63–4.67:1）。浅色下带颜色的字一律取墨（0.5.6 真机：插件页一页 1268 个黄字），
  所以 `--ef-accent-text` **零消费者**，由 `test_accent_text_tier_registered_but_unused` 守住。
- `INFO` `#0092DC` / `INFO_INK` `#0075B3`。核源码：13 处 `data-board-number` 全是累计值或
  静态读数（运行时长、请求数、花费、磁盘占用、缓存命中率、机器人总数），
  **没有一个是「进行中」**；「运行中 2」是状态计数而非进度，用蓝染它等于把进度色当状态色。
  构建/上传进度在 dashboard 里是进度条（保持强调色）。`--ef-info` **零消费者**。

### 变更：动效时长对齐 skill 12-19 重测表

- 进度条按格跳 240ms → **220ms**（对齐 `figFill`）。
- 深浅切换扩散圆：固定 420ms → **`Math.max(240, Math.min(600, r / 3))`**
  （skill `themeReveal`：min 240 / max 600 / pxPerMs 3，速度恒定约 3000 像素/秒）。
  **观感变化**：从屏幕角落点会拉长到 600ms，从中间点约 370ms。用户已知悉并确认。
- 模式叠层注释订正：原写「240ms mech」，实际值是 opacity 200ms + transform 280ms，
  值未动。

### 变更：README 术语换成用户能看懂的说法

skill `glossary.md`：产品界面、用户文档、宣传文字里不出现内部术语。
本插件正好卡在「产品本身就在介绍这套设计」的线上，按 glossary 的「对人怎么说」列替换：

| 原 | 现 |
|---|---|
| 黄穿 | 黄色扫过 |
| 通电 | 从上往下展开 / 展开 |
| 擦入 / 擦出 | 扫入 / 扫出 |
| 记录行 | 列表项 |
| 揭幕 | 从点击处扩散一个圆 |
| 逐行亮起 | 逐行出现 |
| 字段（配置表头） | 配置项 |

**CHANGELOG 作为历史记录不动**——0.5.6 那些「真机五轮返工」的记录里，术语正是当时的语境。

### 验证

门禁 PASS 3（check_plugin PASS 38 / smoke OK / pytest **152 passed**）。
新增 5 条守护用例，其中 3 条做过变异验证（改回旧实现即变红）：页签墨底、揭幕固定 420、进度条 240。

| 面 | 程度 | 说明 |
|---|---|---|
| 结构 / 注入闭环 | `verified` | 门禁 + 152 单测，含 smoke 全生命周期 |
| 动效数值 | `verified` | 三条新断言逐条变异验证 |
| `dots` 底纹渲染 | `blocked` | 本地无 dashboard dist（`maibot_dashboard` 包未装、全盘无 `dist/index.html`），无法截图 |
| 页签亮色块观感 | `partial` | 语义判定来自宿主 1.10.8 源码（`routes/settings/index.tsx`），未真机看过 |
| 揭幕时长观感 | `partial` | 公式与 skill `fx.js:117` 一致，未真机看过大屏拉长效果 |
| 强制色 / 打印下的新页签色 | `partial` | 读代码确认 `75-output-faces.css` 第 3/4/5 条已覆盖 `settings-tabs`，未实际输出验证 |
| 「一屏黄块 ≤ 3」实测 | `not tested` | 需真机量像素占比 |

### 顺带发现（未修）

`60-mobile-fx-audit.css:199` 的 `[data-pill-nav]` 在宿主 1.10.8 源码里**零命中**，
是死选择器——正是 AGENTS.md 坑 #18 说的那类问题（属性名写错但单测照绿）。
不在本轮范围，记一笔待查。

## 0.6.0 (2026-12-16)

0.5.6 之后的积压清理：**新增两个输出面（强制色/打印）、补上正文皮肤、修掉一个把徽章
刷成黄底的字色 bug，并把配置项从设计术语换成用户能看懂的说法**。

### 修 bug：「请求成功」徽标在深色下看不清（用户：「右下的请求成功看不清」）

`60-mobile-fx-audit.css` 里「绿块 → 强调色」那条按类名子串命中
`bg-emerald-500/10` 这类**半透明底**，把状态 chip、提示面板、图标圆底一律刷成黄底；
再叠上 `text-emerald-*` 的 `color: var(--ef-ink)`，深色下就是「浅墨字压黄底」——
实测 **1.3:1**，字直接没了。

- 删掉这条兜底。真正的条（分段计量条/进度条）各有自己的语义分色，不需要它。
- `:not([class*='badge'])` 当初想拦住徽章，但宿主的徽章类名是
  `border-emerald-500/30 bg-emerald-500/10 text-emerald-700`——**里面根本没有
  `badge` 这个词**（`badge` 是 `data-dashboard-badge` 属性），`:not()` 形同虚设。
- 顺带把「底色与边框同色系」的 chip 彩色边框（`border-emerald-500/30` 等）
  回细线色：底已经回浅填充，留一条绿/红边就是宿主颜色漏出来，红色还撞「红色只给删除」。
- 删除按钮（`.dashboard-button--destructive`）显式排除在外。

### 修 bug：浅色首页九个状态灯开/关都是灰黑块

`40-inputs-overlay.css` 里 `[data-status-light='true'][data-status='on']` 本来是
`background: var(--ef-accent)`，被 `65-light-edges.css` 那条把所有「绿底」刷成墨块的
规则按更高特异性压死（两份都是 `!important`，赢的是特异性高的那份）——`on` 态成了
**永远不生效的死规则**，首页 STATUS 卡分不出哪个功能开着。

- 把 `on` 从墨方块规则里摘出来，恢复 `--ef-accent` + `--ef-ink` 描边；
  实心绿点（`bg-emerald-500`，无 `/` 后缀）仍取墨块。
- 新增守护用例 `test_running_hero_pads_accent_in_light` 同款思路，防止再被压回去。

### 新增：其他输出面（`75-output-faces.css`）

`skill outputs.md`：颜色是唯一的区别时，换个输出面就没有区别了。补法不是加颜色，
是给一个**非颜色的备份**。两段都遵守同一套三级阶梯：普通 1px / 当前位置 2px + 800 / 删除 3px。

- **强制色**（`@media (forced-colors: active)`）：质感全关；靠填充表达的块补内描边；
  当前位置改系统高亮；墨底浅字显式改 `CanvasText`（强制色会去掉 `background`
  但**不会**去掉 `color`，「墨底浅字」的块会变成浅字落白底、整块消失）；骨架变虚线框。
- **打印**：先换纸（深色不会印成黑页）；墨底白字成对翻转；导航与浮层不上纸；
  断页避开标题与记录行。默认不勾「背景图形」时 `background-color`/`background-image`
  一律不印、`color` 照印，所以先按「颜色全丢」写，再把颜色当加分项。

⚠ 两个坑写进文件头注释：选择器列表里**不能夹注释**，也不能用 `:is(a, b)`——
让位门控按逗号拆选择器，括号内逗号与行内注释会让整段漏门控。

### 新增：Markdown 正文皮肤（`80-content.css`）

宿主的 `MarkdownRenderer` 给容器挂 `prose prose-sm dark:prose-invert max-w-none`，
但真机 dist 的全部 CSS 资产里**搜不到任何一条 `prose` 规则**（typography 插件没进
构建），容器类等于没写；再叠上 Tailwind preflight（标题字号字重退回继承、列表符号
清零、段距清零），正文是**一堵没有层级的字墙**。

- 按 `skill content.md` 补齐：标题阶梯只靠字号/字重/线粗，正文里黄色总面积目标为 0
  （只留链接下划块与 `mark`）。
- 宿主工具类都在 `@layer utilities` 里，本文件规则不在任何 layer → 不用 `!important`
  就能压过去。
- 栏宽不写（宿主显式要了 `max-w-none`），字体不写（继承 preamble 已换好的栈）。

### 变更：浅色下加亮的三处（用户：「首页大部分是黑白不好看」）

先量化再动手。实测浅色首页 2828×1560 = 4,411,680 px，黄色仅 **13,649 px = 0.31%**，
落点只有右下「提问」按钮与答疑模式小灯。零假设基线干净（换 lime/ice/amber 去量同一张图
分别 0%/0.000%/0.026%）。对照 skill 自带参考截图：`console-light` 0.68%、
`showcase-light` 0.60%、`reading-light` 0.68%、`specimen-light` 1.24%、`app-light` 2.78%。
⇒ 差的是**一倍**，不是六倍。

只加在**有真实信号**的地方，不垫「不表示任何东西的黄」：

- **「活动」运行状态大字垫黄**（`20-board.css`）：唯一被 skill 明确允许的加黄点。
  浅色 `--ef-accent` 底 + `--ef-on-accent` 字 + 1px 墨内描边；深色保持黄字不垫底
  （否则黄字压黄底）。新增 `test_running_hero_pads_accent_in_light` 守三条硬约束。
- **状态灯「运行中」恢复亮色**（`65-light-edges.css`，见上）。
- **三色条回归**（`00-shell.css`）：3px 品红/亮色/薄荷三等分，用 `linear-gradient` 硬色标
  切三段实色。挂 `h1::after`——首页没有 `<h1>`（`ObservationHome.tsx` 与
  `ObservationLayout.tsx` 里一个都没有），所以**只作用在有页标题的页面**，
  首页本来就不出现。

预期 0.31% → 约 **0.49%**（旧副本同步 +0.08% + 状态灯 +0.01% + 「活动」+0.09%），
仍略低于 skill 控制台的 0.68%。**补不上**，除非加「不表示任何东西的黄」（skill 明令禁止）。

### 变更：配置项改用用户能看懂的说法

| 原来 | 现在 |
|---|---|
| 强调色 / Accent | 亮色 / Highlight |
| 纸色 / Paper | 底色 / Background |
| 底纹 / Ground | 背景纹理 / Background texture |
| 等高线 / Contours | 曲线纹理 / Curved lines |
| 斜线纹 / Hatching | 斜线底纹 / Diagonal hatch |

`accent`/`paper`/`ground` 三个**配置键名不变**（英文枚举也不变），只改 `label`/`hint`/
`choice:*` 的显示文案，所以旧 `config.toml` 不用迁移。README 配置表同步。

### 内部

- 新增测试 `tests/test_output_faces.py`（171 行）、`tests/test_content.py`（291 行）、
  `tests/test_flavor_light.py`（311 行）。
- `tests/test_a11y_1.py` / `test_structure_1.py` / `test_structure_2.py` / `test_board.py`
  同步断言，并全部做了**反向验证**（把改动改回旧写法，确认对应断言精确变红）。
- 门禁 `PASS 3 / SKIP 0 / FAIL 0`，pytest **146 passed**（0.5.6 为 145）。

## 0.5.6 (2026-11-30)

切角收敛。**这是语法修订，不是修 bug**：0.4.0 起写的「切角=可点击」让整行、整卡、
徽章都带上了角，页面上角太多、26px 大角最扎眼。新判据写进 README：
**切角=按下立刻有结果的小控件；整行/整卡用左色条与描边表达可点。**

### 切角从 10 处收到 2 处

保留（小控件，按下立刻有结果）：

- `.dashboard-button` —— 按钮，`--ef-cut-btn`（8px，随 cut 档缩放）
- `[data-observation-card-action]` —— 卡片标题条上的小图标键，`--ef-cut-action`（4px）

去掉（大块 / 不可点 / 与当前态重复表达）：

| 去处 | 原来 | 现在 |
|---|---|---|
| 侧栏当前项 `[data-dashboard-nav-item][data-active]` | 黄块 + 右下角 | 黄块 + 加粗 |
| 移动端标签栏当前项 `[aria-current=page]` | 黄块 + 右下角 | 黄块 + 加粗 |
| 首页键位 `[data-observation-key][data-active]` | 黄块 + 右下角 | 黄块 + 加粗 |
| 首页图标键 `[data-observation-icon-key][data-active]` | 黄块 + 右下角 | 黄块 |
| 可选列表行 `[data-dashboard-list-item]` | 整行右下小角 | 直角 + 悬停 2px 左色条 |
| 统计按钮行 `button[data-stats-row]` | 整行右下小角 | 直角 + 悬停 2px 左色条 |
| 未读徽章 `[data-board-badge]`、主徽章 `.bg-primary.text-primary-foreground` | 强调色块 + 角 | 强调色块，不可点所以直角 |
| 插件市场整卡 `[data-plugin-market-card]` | 26px 大角（三角遮罩 + 斜边线） | 直角，可点靠悬停/聚焦描边（深色转强调色）；底部 26px 切角留白一并移除 |

### 浅色下强调色填充补 1px 墨边（用户："黄色和白色之间的边界不清晰"）

- 实测：黄 `#FFFA00` 压在纸 `#F4F4F2` / 面板白上，**边界对比度 1.01–1.15**——等于没有边。
  受影响的都是"靠一块黄表达状态"的部件：勾选框、开关、单选、徽章、磁盘占用条、
  状态灯、未读标记、统计系列条、主按钮悬停时的黄穿。
- 改法：`html:not(.dark) :is(…):not([data-observation-sidebar='true'] *)` 上
  `box-shadow: inset 0 0 0 1px var(--ef-ink)`。用 inset shadow 而不是 border：
  不动布局（8×8 的状态灯不会被挤成 6×6），且跟着直角与 clip-path 一起裁。
  墨对黄 13:1，边立刻成立。
- 排除两类：
  - 深色主题（黄对 `#191919` 是 15.8:1，本来就有边）；
  - 深色命令栏（两套配色恒深）里的黄块 —— 在深底上套黑线只是徒增一条暗边。
- 整行/整条**不描边**：选中行加一圈黑会变成"带框卡片"，违背"用细线分区"。
  改为 `inset 3px 0 0 var(--ef-ink)` 左墨条：既是形状标记，也是打印/强制色
  （背景被丢掉）时的备份。
- 次级/轮廓按钮悬停时底色换强调色，边框同步从强调色改成墨色（原来是黄底黄框＝没边）。
- 主按钮的黄穿墨线画在 `::before`（黄层）上 —— 写在外层会被黄层盖住。
- 统计页 KPI 的 9px 微型趋势柱例外：浅色改用 `--ef-ink2`（9px 柱描边会像一排梯子），
  深色仍取强调色。
- 验证：新增 `test_accent_fills_have_edge_in_light`（删掉描边规则即红，已实测变异）；
  六页浅色实测"无边黄块 = 0"，深色保持原样；门禁 `PASS 37 / smoke OK / pytest 83 passed`。

### 描边那一版的两处返工（用户："不好看，而且有些黄色溢出来了"）

上一版给所有强调色填充一律加 1px 墨线，真机暴露出两个问题，都改了：

1. **黄色溢出到黑线外侧**：开关/勾选/单选自带 `border`（开关 2px 透明、勾选 1px 强调色），
   `background-clip` 默认是 border-box，填充色会铺满边框区。内描边画在边框里侧，
   于是变成「黄边 → 黑线 → 内容」三层。改成**把已有边框直接染墨**，不再叠内描边：
   不新增线条、不改布局、黄也不会漏出去。
2. **开关黑框和黑拇指糊成一块**：宿主是 20px 高 + 16px 拇指 + 2px 边框，正好填满。
   边框染黑后拇指贴上边框，看不出是开关。浅色下把开关边框收到 1px，上下各留 1px 黄缝，
   「黑框 / 黄轨 / 黑拇指」三段分开才成立；关态一并染墨（浅灰轨道压白底也只有 1.35:1）。

顺带按 skill 的规定修了一处**用法错误**：

- 比例条 / 计量条 / 滑块轨道在浅色下改用 **trace（墨）** 填充，不再用强调色。
  skill 写的是「强调色只给当前位置 / 可点击 / 醒目提醒，比例条用 trace」；
  之前用黄填充比例条，既没有边界（1.1:1），套上 1px 黑框又变成一排「空心方框」。
  深色仍保留强调色（黄在深底上可见）。实测磁盘占用条现在读起来像仪表，不再像选框。

验证：`test_accent_fills_have_edge_in_light` 已同步（新增"有边框控件走染墨""比例条走墨填充"
两条断言）；六页浅色复查无「无边黄块」、无「黄溢出」；门禁 `PASS 37 / smoke OK / pytest 83 passed`。

### 真机第二轮：页签图标、计量条外框、徽章描边、悬停字

四张截图逐条对到根因，改完之后每条都用真机量过：

| 截图里看到的 | 根因 | 改法 |
|---|---|---|
| 「分工 / 模型库」当前段只剩文字，图标不见了 | 宿主写死 `[data-state=active] [data-dashboard-folder-tab-icon] { color: hsl(var(--primary)) }`；浅色 primary=墨，压在墨底上；深色反过来（底 #EDEDED、图标也 #EDEDED） | 当前段图标 `color: inherit`，跟文字同色，两套配色自洽 |
| 计量条黄段和白色面板糊在一起 | 黄段右端就是整条右端，压在面板上没有边（1.1:1） | 整条给一圈 1px 墨框，画在 `::after` 上——`inset box-shadow` 会被 100% 宽高的段子元素盖住（先试过，框完全看不见） |
| 橙色「兼容模式」标记被套了一圈黑框 | 第 19 节的描边清单里有 `[data-dashboard-badge='true']`，把 outline 变体（自带细线）和插件的彩色内容标记一并套上 | 从清单移除；强调色填充的徽章本来就带 `bg-primary + text-primary-foreground`，第一条选择器已覆盖 |
| 鼠标放到「重新加载」上，整块变黄、字没了 | 主按钮黄穿层 `z-index: 0`——定位元素会盖住**裸文本节点**（不是 `<span>`，`.dashboard-button--default > *` 那条子规则管不到它） | 按 skill 套件的写法：按钮 `isolation: isolate` + 黄层 `z-index: -1`，黄层落在「按钮背景之上、文字之下」 |

顺带收掉一处**双份规矩**：分段计量条的配色原来有两份 `!important` 抢同一个元素——旧的「emerald→强调色、amber→斜线纹」在 19 节之外，就出现深色下「成功黄、失败也黄」，两段分不出来。现在只有一份语义映射（成功/运行=墨、加载中=墨 45%、熔断=墨 72%、失败=强调色、空闲=细线色），深浅共用；「占比条绿块→强调色」那条附加了 `:not([data-dashboard-segmented-meter='true'] *)`，不再越权。

验证：

- 新增 `test_no_edge_regressions_from_real_device`，四条修复各一条断言。**四条都做了变异验证**：把页签图标改回主色 / 去掉计量条外框 / 把徽章加回描边清单 / 把黄层改回 `z-index: 0`，用例逐一变红；还原后 84 passed。
- 真机（本机 MaiBot 1.4.8 + Edge）复核：页签当前段图标色 = 字色（浅色 `#F4F4F2`、深色 `#191919`）；计量条 `::after` 实测 `inset 0 0 0 1px`；`[data-dashboard-badge]` 的 `box-shadow: none`；市场页悬停 `我知道了` 按钮为黄底黑字。
- 浅色七页（`/`、`/plugins`、`/plugin-config`、`/settings/components`、`/statistics`、`/logs`、`/config/model`）扫描：无边黄块 **0**、黄底浅色字 **0**。
- 门禁 `check_plugin PASS 37 / smoke OK / pytest 84 passed`。

### 一轮返工：图表/状态点取墨、计量条分段、按钮改直角

用户连发四张真机截图（图表黄柱、模型花费黄条、状态点黄方、编辑按钮缺角），逐条处理：

| 位置 | 问题 | 改法 |
|---|---|---|
| 请求趋势柱 / Token 图 | 黄柱压白底没有边 | 浅色 `recharts` 柱改 `fill: var(--ef-ink)` |
| 模型花费分布条 + 图例 | 同上，且 100% 一条黄杠 | 浅色 `--stats-series-*` 改墨阶（100 / 72 / 46 / 26 / rule） |
| 状态点（在线/已连接/已启用） | 8px 上叠了「黄边框 + 墨内描边」三层，放大看是套框小黄方 | 浅色直接取墨块，去掉描边与边框色 |
| 插件统计条 | **我上一版把所有分段刷成墨色**，"已启用 9 / 已禁用 6" 并成一条黑杠，读不出 | 按语义分段：成功=墨、加载中=墨 45%、熔断=墨 72%、失败=强调色（"要看一眼"，红色仍只给删除） |
| 选中会话行右侧的设置齿轮 | 宿主用 `text-background`（纸色）画图标，压黄底看不见 | 强调色底上的 `button / svg` 一律取墨 |
| 编辑按钮右下缺角 | 填充按钮带 1px 边框时，clip-path 把斜边那道边框一起裁掉 | **按钮改直角**。斜边补线试过两版都不成立（画在切边上被裁；内缩 1px 变成浮着的黑杠），放弃 |

连带清理：`--ef-cut-btn` 与 `--ef-cut-k` 失去消费者，从 preamble 删除；切角只剩
`--ef-cut-action`（卡片标题条上的图标键 4px，仍随 cut 档缩放）。配置页「切角幅度」
说明改为「只影响卡片标题条上的图标键」。

验证：门禁 `PASS 37 / smoke OK / pytest 83 passed`；浅色六页复查无"无边黄块"、无"黄溢出"；
分段计量条实测两段可分（919px 墨 + 115px 黄）。图表因本机无数据，用注入的同一份 CSS
在本地复现三个元素验证取墨生效。

### 深色 primary 从强调色改为墨色

- 症状：深色插件页一页有 **1268 个黄字**（每张卡 4 个数字：下载 / 评分 / 装 / 天数），
  绿色统计页的"查看明细"等也带黄。强调色被当成了正文色，与「单一强调色只做填充」冲突。
- 根因：`--color-primary` 在深色取强调色（当时理由是"深底上黄可读"）。宿主大量用
  `text-primary` 渲染**数字与次要标签**，可读不等于该用。
- 改法：深浅两套 primary 都取墨（深色 `0 0 0% 92.9%`）。强调色回到纯填充语义
  （按钮 / 开关 / 进度条 / 当前导航 / 徽章）。
- 实测：深色插件页黄字 **1268 → 0**，黄填充仍是 5 处（侧栏当前项、开关滑块等）；
  统计页 15 处、日志页 15 处黄填充不变。浅色无变化。
- 反向断言：`test_preamble_primary_is_ink_in_both_schemes`（把深色 primary 改回 accent 即红）。
- 注：`--color-primary` 被宿主当 `hsl(var(--color-primary))` 用，只能塞 HSL 三元组；
  塞 hex 会让整条声明失效、颜色回落到继承值（调试时踩过）。

### 日志页与统计页的彩色全部归零（真机审计）

真机（本机 MaiBot 1.4.8 + Edge）逐页量过之后补的一组，全部有实测数据：

| 位置 | 原来 | 现在 |
|---|---|---|
| 日志模块名 | 宿主按「模块名 → 调色板」写成**内联 style**（蓝 `#5F87FF` 30+ 处、青 `#008080` 12 处、橙 `#FFAF00` 3 处） | 次要墨 `--ef-ink2` |
| 日志级别标签 | `bg-sky-500/10 text-sky-700 ring-sky-500/20` 等 | 浅填充 + 墨字，彩色描边环一并清零 |
| 日志正文 | 深色下出现黑字压 `#2E2E2E`，实测 **1.54:1** | 墨字；ERROR/CRITICAL 用 600 字重区分 |
| 统计页系列色 | 宿主在 `[data-statistics-page]` 上用更高特异性把 `--color-chart-2/3` 换成绿/青，实际渲染出绿/蓝/橙/粉四条 | `--stats-series-*` 改成「强调色 + 墨阶」，与首页柱图同一套 |
| 统计页告警数字 | `--stats-alert` = 红，`100.0%` 这类读数标红 | 墨色；红色只留删除 |
| 色系覆盖 | 只清了 emerald/green/sky/blue/indigo/amber/orange/yellow 八个 | 补齐到 16 个（加 red/lime/teal/cyan/violet/purple/fuchsia/rose），并连同 `color` 一起写 |

顺带两处：

- `[class*='text-muted-foreground/']`（宿主的 80% 透明度变体）会把深色下次要文字从 6.3:1 拉到
  4.43:1，压在 11px 上刚好不达标；直接回到不透明的 `--ef-ink2`。
- 上一轮报的「浅色次要文字 `#A3A3A3` 压白板 2.6:1」**是我的审计脚本错了**：它给深色侧栏里的
  文字配了页面纸色当底。逐元素按最近不透明祖先取底后复测，`#A3A3A3` 全部落在深色面上，
  实测 5.38–6.76，全部达标。这条撤回。

验证：`test_log_page_inline_colors_taken_over`（删掉日志两条接管规则即红）；门禁
`PASS 37 / smoke OK / pytest 82 passed`；实测日志页深浅两套只剩「强调色 / 墨 / 次要墨 / 细线」四种颜色。

### 提示条误伤图表 tooltip 与加载占位

- 症状（真机）：页面底部凭空冒出一个「白底细框 + 左侧一面黄色小旗」的框，
  关不掉、也不像提示。
- 根因：第 9 节提示条外观写的是 `[role='status'], .toast, [data-dashboard-toast='true']`。
  宿主的**图表 tooltip**（`.recharts-default-tooltip`）、路由加载占位、各类 live region
  全都带 `role="status"`，于是统一被套上 `border-left: 4px` 竖旗。
  0.4.3 只给「含 `.animate-bounce` 子元素」的那一种加了豁免，其余仍中招。
- 改法：提示条只上给真 toast —— `[data-dashboard-toast='true'], .toast,
  [role='status'][data-state]`（toast 由宿主打 `data-dashboard-toast`，Radix toast 另带
  `data-state`）；图表 tooltip 自身补 `border-left: 1px solid var(--ef-rule)`，四面细线。
- 反向断言：`test_notice_skin_only_on_real_toast` —— 选择器改回裸 `[role='status']`，
  或 tooltip 重新出现 4px 左框，立即红。

### 插件图标

- `_manifest.json` 新增 `display.icon`（`type: local, value: icon.svg`），WebUI / 插件中心
  按插件目录内的 `icon.svg` 显示图标。
- 图标换成「极简看板」：纸色底 + 细线切角画框 + 顶部三色条 + 左侧深色命令栏
  + 主区宽体墨色字标与记录行 + 一块强调色按钮。24px 下左侧命令栏与三色条仍可辨。
  已补 `<title>` / `<desc>` / `role="img"`（原文件无）。
- 图标强调色用标准黄 `#FFFA00`，与 0.5.0 起的默认 accent 一致；三色条中段也随强调色
  （与 CSS 里品红 / `--ef-accent` / 薄荷的取色规则对齐），不是固定青柠。

### 配置与产物变化

- `--ef-cut-sm` / `--ef-cut-panel` / `--ef-cut-badge` 三档没人用了，从 preamble 删除；
  只留 `--ef-cut-k` / `--ef-cut-btn` / `--ef-cut-action`。
- 配置页「切角幅度」说明改为「只影响按钮与卡片图标键，整行整卡一律直角」（中英同步）。
- `--ef-cut-panel` 移除后，插件市场卡片底部多出的 26px 留白消失，间距回到宿主原值。

### 验证

- 新增反向断言 `test_cut_only_on_small_controls`：列表行 / 统计行 / 徽章 / 当前导航项 /
  首页键位 / 标签栏 / 整卡任一处把 `clip-path` 加回来，用例立刻红。
  已实测：向徽章注入 `clip-path` 后该用例 FAIL，还原后 77 passed。
- `test_market_card_square_with_hover_border` 替代原先的「大切角」用例，
  断言 `::after` 遮罩已删除、悬停描边仍在、切角留白已移除。
- 门禁：**PASS 3 / SKIP 0 / FAIL 0**；pytest **77 passed**；smoke OK。
- 未做真机复核（改的是纯 CSS 产物与 token，无 JS 行为变化）。

### 真机第三轮：悬停柱消失、图例方块无边、标题三色条

四张截图对到三个根因，两个是**我自己的规则越界**：

| 截图里看到的 | 根因 | 改法 |
|---|---|---|
| 鼠标移到柱子上，柱子「看不见了」 | recharts 悬停时给整列画 `<rect class="recharts-rectangle recharts-tooltip-cursor">`，原生是 12% 淡带；第 19 节「数据取墨」把所有 `.recharts-rectangle` 刷成实心墨，23px 的带子把 14px 的柱子整个吞掉 | 光标带排除在刷墨之外，固定 `color-mix(--ef-ink 12%)`。深浅都写 |
| 表格里 `mimo-v2.5` 前面的小方块只剩一团黄、边界不清 | 浅色只改了页面内的 `--stats-series-*`，但宿主把它们定义成 `hsl(var(--color-chart-N))`，而 **`--color-chart-1` 两套配色都取强调色**；系列 5–7 更是 `chart-1/2/3` 的 50% 版。第 5 个以后的模型就落回黄色 | 源头改：浅色 `--color-chart-1..5` 换成墨阶（`#161616/#4E4E4E/#8A8A8A/#B9B9B9/#D9D9D9`），`--board-chart-1` 同步取墨；页面内 `--stats-series-5..7` 补齐 |
| 图例小方块形状糊 | 10px 方块靠填充表达边界，浅阶（26% / 12%）压白纸只有 1.2–1.9:1 | 色块加 1px 墨边、去圆角。**必须排除 `[style*='width']`**——占比条分段用同一个变量，但每段都带行内 width，一刀切会让 100% 占比条变成一排黑框（已实测排掉） |
| 标题下那条品红/黄/薄荷的小色带「不好看」 | 全站唯一的彩色，48px 里三个 16px 饱和色块，读起来像印刷套准标记 | 改成一条 3px 墨条，上下留白（`margin: 0.5rem 0 0.75rem`）。色带还在，只表达「这里开始」 |
| 768 宽底部标签栏的当前项「首页」 | 整格黄块压在纸色标签栏上，1.1:1，看不出是一格按键（1500 宽的扫描扫不到，标签栏只在窄屏出现） | 加进浅色描边名单：`[data-mobile-tab='true'][data-active='true']` |

侧栏的品牌标记（`[data-observation-logo-mark]` 三格）保持原样：那是 logo，不是页面装饰。

验证：

- 新增 `test_light_chart_series_are_ink`、`test_chart_hover_cursor_stays_a_tint`、
  `test_legend_swatches_have_edge_in_light`；`test_structural_page_titles_use_real_content`
  改为断言「墨条且不含 `--ef-tri-a` / `linear-gradient`」。pytest **87 passed**。
- 真机（本机 MaiBot 1.4.8 + Edge）实测：悬停光标带 `fill` 从 `rgb(22,22,22)` 变
  `color(srgb .086 .086 .086 / .12)`，柱子在带子里仍是唯一实心块；图例 10×10 色块
  `box-shadow: inset 0 0 0 1px rgb(22,22,22)`、`border-radius: 0`，而 238×12 / 441×24 的
  占比条分段**没有**被描边；标题起始条 `background: none` + `::after` 墨色。
- 深浅两套 + 1500 宽复看首页与统计页，无新增无边块、无错色。

### 真机第四轮：深色下黄底上的字与灯

三张深色截图，其实是**同一个根因**的三个表现：黄底上的前景色写成了 `var(--ef-ink)`，
而 `--ef-ink` 跟着配色走（深色 = `#EDEDED`）。

| 截图里看到的 | 位置 | 为什么 |
|---|---|---|
| 当前导航项「模型」的立方体图标是白的 | 侧栏 | `:is(button, svg) { color: var(--ef-ink) }`，深色下等于 `#EDEDED` |
| 选中会话行的标题、右侧齿轮是白的 | 会话列表 | 标题 `<strong>` 根本没被覆盖；齿轮命中同一条 `var(--ef-ink)` |
| 选中项里「学习 / 使用」两个状态灯消失 | 学习页 | 灯本身就是强调色填充，黄压黄 |
| 选中项左边一道白缝 | 学习页 / 记录行 | 左墨条 `inset 3px 0 0 var(--ef-ink)`，深色下是 3px 白条 |

改法：

- 新增 token `--ef-on-accent: #161616`，写在 `shared` 里（两套配色同值，不跟主题走）。
  黄底上的字/图标/描边一律用它，不用 `--ef-ink`。
- 覆盖范围从「按钮和 svg」扩到**黄块里的每个后代**：
  `:is(容器) *:not([data-conversation-avatar='true'] *):not(.dashboard-button--default *)`。
  头像除外（它压着自己的深/浅底，取墨会变成黑字压黑底），主按钮除外（自带墨底反白）。
- 状态灯按「填充」处理：黄块上的灯取墨，灭灯取墨 40%（灰点在黄底上仍读得出是灭的）。
- 选中记录行的左墨条改用 `--ef-on-accent`：深色下从「白条夹在黄底左边」变成一条墨脊。

验证：

- 新增 `test_on_accent_ink_is_scheme_independent`：token 只能定义一次且恒为 `#161616`；
  该族规则的文字/填充色不得出现 `var(--ef-ink)`（描边色允许）；左墨条必须用 on-accent。
  **三次变异验证**：后代取墨改回 `--ef-ink` → 红；亮灯背景改回 `--ef-ink` → 红；
  左墨条改回 `--ef-ink` → 红（同时打到旧的描边用例）。
- 真机实测（深色）：导航 svg `stroke` `rgb(237,237,237)` → `rgb(22,22,22)`；
  会话行 `<strong>` / 齿轮 `rgb(237,237,237)` → `rgb(22,22,22)`；
  状态灯 `rgb(255,250,0)` → `rgb(22,22,22)`；左边缘像素 `#EDEDED` → `#161616`。
- 全站审计脚本（黄底 × 前景对比度 < 3:1 的文字与 svg）：七页 × 深浅 = **0 处**。
  审计本身做了变异：把 `--ef-on-accent` 临时改成 `#EDEDED`，立刻报出 2 处 1.06:1。
- 门禁 `check_plugin PASS 37 / smoke OK / pytest 88 passed`。

### 真机第五轮：命令栏里的悬停底色、品牌标记、输入框里的图标按钮

| 截图里看到的 | 真因 | 改法 |
|---|---|---|
| 浅色主题下，会话行右侧的设置齿轮是「浅灰方块 + 浅色图标」，几乎看不见 | `.dashboard-button--ghost:hover { background: var(--ef-chip) }`——浅色主题的 chip 是 `#E4E4E0`，而侧栏命令栏两套配色都是深色。图标那头由 `[data-observation-sidebar] .dashboard-button--ghost { color: #EDEDED }` 固定成浅色，于是 1.06:1 | 侧栏内单独给悬停底色 `#3A3A3A` + 浅色图标，实测 8:1 |
| 品牌标记是品红/黄/薄荷三块 + 2px 纸色外框，像印刷套准色标 | 三色条带在两套配色里都压在深色命令栏上；48px 里三个饱和色块是整站唯一的彩色 | 收成三格墨白竖条（2px 缝、无外框），强调色只留给右边的 MAIBOT 名牌 |
| 「聊天流 ID」填了值之后，✕ 掉到输入框下沿，放大镜也被顶下去 | `.dashboard-button { position: relative }` 与宿主清空按钮的 `.absolute` 同特异性、本表更靠后——✕ 变回文档流，撑高包裹层 36 → 65px；搜索图标的 `top-1/2` 按 65px 算，自然下沉 | 把 `position: relative` 从 `.dashboard-button` 挪到 `.dashboard-button--default`（只有它要定位，黄穿层是绝对定位的 `::before`） |

第三条最容易看走眼：空输入框不渲染清空按钮，所以空白表单一切正常；只有**填了值**才暴露
（第一次按 4 个宽度量都量不出问题，就是因为没填值）。

顺带清账：`--ef-tri-a` / `--ef-tri-c` 与 `TRI_A` / `TRI_C` 失去最后一个消费者，整组删除。

验证：

- 新增 `test_command_bar_uses_fixed_dark_surfaces`：侧栏 ghost 悬停必须 `#3A3A3A`（不许 `var(--ef-chip)`）、
  标记必须无外框且竖条统一 `#EDEDED`、preamble 里不许再有 `--ef-tri-`。
  新增 `test_base_button_does_not_claim_position`：`.dashboard-button` 不许声明 `position`，
  `.dashboard-button--default` 必须保留 `relative`。**三条变异各红一次**。
- 真机实测（浅色主题）：齿轮 `background: rgb(58,58,58)` / `color: rgb(237,237,237)`；
  品牌标记 `border-top-width: 0px`、三格全 `rgb(237,237,237)`；
  填值后的「聊天流 ID」：包裹层 `36px`（原 65px）、✕ `position: absolute` 落在右侧
  `[664,356,28,28]`、放大镜 `[345,362,16,16]`，两者中线都在 370（输入框 352..388）。
- 主按钮未被误伤：静止 `::before` `matrix(0,0,0,1,0,0)`，悬停变 `matrix(1,...)`（黄穿仍在）。
- 门禁 `check_plugin PASS 37 / smoke OK / pytest 90 passed`。

### 真机第六轮：悬停抢戏

四张截图都是「鼠标放上去」这一件事：悬停不该改语义，也不该挡住内容。

| 截图里看到的 | 真因 | 改法 |
|---|---|---|
| logo 上多一圈黄框 | 宿主拿 `--color-ring` 画 2px 环，深色下 trace = 强调色，于是标识被套了个黄框 | 标记在 logo 悬停/聚焦时不画环 |
| 日历里鼠标划过整周都在抖，左边落一条黄竖线 | react-day-picker 是 `<table role="grid">`，被「记录行语法」抓走：`tbody tr:hover{translateX(6px)}` + 首格 `::before` 色条 | 整组对 `table[role='grid']` 关掉 |
| 配置分区下拉里一条黄条跟着鼠标走；改灰底后又成了「贴在行上的浅灰方块」 | 每一行其实是 secondary 按钮，落进「次级按钮悬停换强调色」；改灰底只是把黄换成灰——这一列里「当前分区」是实心黄块，悬停再填一块（无论黄灰）都是多出来一个方块 | 悬停不填底：只描一圈 1px 细线 + 文字转墨 |
| 黄方块里一个白图标 | 宿主把图标颜色写死在子元素上（`text-background`），只改按钮的 `color` 压不住 | secondary / outline 悬停时，后代 `svg/span` 一并取 `--ef-on-accent` |

图标那条**故意不写 `--default`**：主按钮的黄是一层 280ms 擦入的伪元素，图标若立刻转墨，
前 100ms 会压在同为墨色的按钮底上「消失」一下；它靠 `color` 继承翻色即可（实测已正确）。

验证：

- 新增 `test_hover_does_not_steal_the_spotlight`，四条各一条断言。
  **三次变异各红一次**：日历色条改回 `content: ''`、分区下拉悬停改回 `var(--ef-accent)`、
  logo 改回画 `2px` 环；另有一次变异（把 `--default` 塞回图标规则）也红。
- 真机实测：logo 标记悬停 `box-shadow: none`；日历 `<table role=grid>` 的 `tr` `transform: none`、
  首格 `::before` `content: none`。
- **未复核**：分区下拉悬停与 secondary 按钮的图标色，本轮在本机没能再次打开那个下拉
  （触发器的位置随布局漂移，坐标点击打空），两条只有单测 + 变异证据。
- 门禁 `check_plugin PASS 37 / smoke OK / pytest 91 passed`。

### 真机第六轮补：那条规则其实一直没命中（用户："装到本机了吗，我没看出来变化"）

上一轮的分区下拉修复有**两个错**，都是"写了但没生效"，所以真机上看起来像没装：

| 问题 | 真因 | 改法 |
|---|---|---|
| 悬停仍然整行变黄 | 属性名写成 `data-config-section-menu`，宿主实际是 `data-config-section-menu**-row**`。规则一条都没匹配，而且单测断言里写的也是同一个错词，测试照旧绿 | 选择器改 `-row`；测试里加一条「不许再出现少了 -row 的写法」 |
| 改灰底后仍有一块浅灰方块贴着文字 | 那块灰**不是行的悬停底色**，是宿主 modern 的滑动高亮层 `div[data-modern-glide-highlight]`：绝对定位、行的**兄弟节点**，行悬停时贴到该行文字区（96×18，不是整行 142×36），底色 `hsl(var(--accent)/0.11)` 压 #222 = **#383838**。前面所有"改行的背景"的规则都碰不到它 | `[role='menu']:has([data-config-section-menu-row]) > [data-modern-glide-highlight] { display: none }`——只关这个菜单的滑动填充，别处的菜单高亮不动 |

定位过程（免得下次再猜）：逐层对比像素 → `#383838` 不在任何元素的 computed `background` 上 →
把所有"行/项"的背景改成红/绿做覆盖实验 → 关掉主题样式表，灰块随之消失，确认是主题引入 →
用 CDP `CSS.getMatchedStylesForNode` 找到 `[data-modern-glide-container]` 这一层。
最后用"鼠标移开仍在同一点"排除了 `:focus`。

验证：

- 真机实测（1500 宽 · 深色 · 本机 1.4.8）：悬停「能力」行，行 `background: rgba(0,0,0,0)` +
  `box-shadow: rgb(53,53,53) 0 0 0 1px inset`；滑动高亮层 `display: none`；
  该行截图里 `#383838` 像素 **24141 → 18**。
- 单测 `test_hover_does_not_steal_the_spotlight` 增两条断言（`-row` 命名、滑动层 `display:none`）；
  **变异验证**：把滑动层那条改回 `display: block` → 立刻红。
- 门禁 `check_plugin PASS 37 / smoke OK / pytest 91 passed`；本机 `index.html` 166,589 字节，
  含 `id="endfield-theme-style"`，宿主 `plugin_usage.json` 里有 `github.orge-8.endfield-theme`。

> 上面「悬停只描 1px 细线」的结论已被下一节推翻（用户要求整行变黄）。这一节保留为
> **定位记录**：属性名错词、`data-modern-glide-highlight` 这两条教训仍然成立。

**教训**：选择器写错不会报错，只会静默失效；断言里写同一个错词，就等于把错词钉成"预期"。
凡是"改了没反应"，第一步不是再加规则，而是先在真机 `document.querySelectorAll(选择器)` 里数节点。

### 文件拆分：样式表按设计分节 10 份、测试按主题 11 份

起因是仓库自己的 pre-commit 体积门禁（单文件 ≤ 20 KB）：`theme/endfield-theme.css`
长到 103 KB、`tests/test_endfield_theme.py` 长到 100 KB，提交被拦。拆的时候只动**组织方式**，
不动任何一个字节的行为：

- **样式**：按原有的 `/* ===== N. 标题 ===== */` 分节切，`theme/parts/` 下 10 个文件
  （`00-shell` `10-controls` `20-board` `30-widgets` `40-inputs-overlay`
  `45-notice-data` `50-texture-motion` `60-mobile-fx-audit` `65-light-edges`
  `70-accent-hover`），`plugin.load_theme_css()` 按文件名顺序拼接后过门控。
  拆分前后**拼接结果逐字节相同**（103,578 字节），本机注入后的 `index.html` 仍是
  166,714 字节，与拆分前一致。
- **测试**：`conftest.py` 只留 `module` / `env` 两个夹具，共享函数与常量进 `_util.py`，
  11 个 `test_*.py` 按主题切（变体 / 注入 / 看板 / 让位与反馈层 / 侧栏与图表 /
  动效 / 无障碍×2 / 结构×3）。
- 新增 `tests/test_css_parts.py`：分节头必须**恰好各一次且顺序正确**、每份 < 20 KB、
  旧单文件必须不存在、拼接后大括号配平且首尾完整。这四类错浏览器都不会报错，
  只会让某段皮肤悄悄失效。

验证：`pytest 96 passed`（原 91 + 新增 5），门禁 `PASS 3 / SKIP 0 / FAIL 0`；
本机实例同步后注入大小 166,714 字节不变。

### 插件名改中文：`endfield-theme` → `终末地主题`

插件中心的索引（`plugins.json`）只存 `id` + `repositoryUrl`，**界面显示名取自仓库里的
`_manifest.json`**，所以改名要发新版本才会体现在插件中心里。本次只改显示名：

- `_manifest.json` → `"name": "终末地主题"`；
- `id` 保持 `github.orge-8.endfield-theme` **不动**（改了 id 等于另一个插件，现有收录会断）；
- `version` 仍 0.5.6（未发布，与其他改动一起发）；
- README 标题同步为「终末地主题（endfield-theme）」，仓库名与代码里的标识（`STYLE_ID`、
  日志前缀）不改——那些是内部标识，不是展示名。

`check_submission.py` 复跑：**PASS 26 / FAIL 0 / WARN 3**（WARN 是原有的
`maibot_dashboard` 依赖声明、`docs/` 里的示例路径、跨目录读取，未新增）。

### 悬停改回整行强调色（用户："能否让悬停整行变黄"）

上一轮为了消掉"跟着鼠标走的方块"，把悬停收成了 1px 细线；用户明确要整行变黄，改回来——
但这次是**明确的按行填充**，不是宿主的滑动高亮：

- 行：`background: var(--ef-accent)`，`box-shadow: none`，`border-color: transparent`；
- 行内所有后代（钉固 `svg`、文字、✓）：`--ef-on-accent`（恒 `#161616`），
  **不许出现 `var(--ef-ink)`**——深色下它是 `#EDEDED`，就是第四轮"白图标压黄底"；
- 键盘/Radix 高亮（`data-highlighted`）与 hover、`focus-visible` 同一套，
  鼠标和方向键看到的是同一种黄；
- 宿主的滑动高亮层**继续 `display: none`**：整行已经黄了，再滑过来一块 11% 白灰
  就是在黄底上盖脏块，也仍然只有 96×18（文字区），会露出"半行黄 + 半行灰"。

实测（本机 1.4.8，深/浅各一次，1500 宽）：

| | 行底色 | 行文字 | 钉固图标 | 滑动层 |
|---|---|---|---|---|
| 深色 | `rgb(255,250,0)` | `rgb(22,22,22)` | `rgb(22,22,22)` | `display:none` |
| 浅色 | `rgb(255,250,0)` | `rgb(22,22,22)` | `rgb(22,22,22)` | `display:none` |

该行截图统计：142×36 的整行里 77,204/81,792 像素是 `#FFFA00`（其余是字形与 1px 边），
即整行填满、不是只有文字区。

用例 `test_hover_states_are_deliberate`（原名 `..._does_not_steal_the_spotlight`）改为断言
`background: var(--ef-accent)` + `--ef-on-accent` + 禁止 `--ef-ink`；变异（把黄底改回透明）立刻红。
门禁 `check_plugin PASS 37 / smoke OK / pytest 91 passed`。

## 0.5.5 (2026-11-28)

插件卡右下切角重做，以及「已安装」徽章仍然只露一半。

### A. 切角不再用 clip-path

- `clip-path` 裁的是整个元素盒子，斜边处**没有描边**：右边框和下边框在切口突然断掉，
  看起来像「被啃掉一角」，而不是切角。
- 改用「与页面同色的三角遮罩 + 斜边 1px 细线」：
  - `::after` 26×26（跟随 `--ef-cut-panel`），`right/bottom: -1px` 盖住卡片边框角；
  - 两层 `linear-gradient(to bottom right, …)`：一层铺 `--ef-paper` 盖出三角，
    一层在 50% 处画 `--ef-rule` 1px 线，边框沿斜边收口；
  - `pointer-events: none`，不影响整卡点击。

### B. 「已安装」徽章的位移不在徽章身上

- 宿主结构是 `<div class="absolute left-4 top-0 -translate-y-1/2">…<span data-plugin-installed-badge>`，
  `-translate-y-1/2` 写在**父级容器**上，只清 span 的 `translate` 没有作用。
- 补 `[data-plugin-market-card] div:has(> [data-plugin-installed-badge])` 一并清零。
- 真机实测：`installed.y = 841 / card.y = 840`（此前是 829，被顶出 11px）。

### 验证

- pytest：**76 passed**（切角用例改为断言遮罩 + 斜边线，新增父级位移断言）。
- 真机：左右徽章 `inside: true`，growth 黄底、installed 墨底，
  切角斜边有 1px 线、三角与页面底色一致。
- 门禁：**PASS 3 / SKIP 0 / FAIL 0**。

## 0.5.4 (2026-11-28)

插件市场的榜单/已安装徽章只显示一半。

### 原因

- 宿主把徽章做成跨边框贴纸：`top-0` + `-translate-y-1/2`，一半压在卡片上边框外侧。
- 0.5.0 给可点击的插件卡加了右下切角 `clip-path`。`clip-path` 裁的是**整个元素盒子**，
  卡片外的子元素一并被裁 —— 徽章露在外面的上半截直接消失，只剩卡片内的下半截。
- 另外 Tailwind v4 的 `-translate-y-1/2` 走独立 `translate` 属性，
  只写 `transform: none` 压不住它（0.5.4 首次尝试就是因此无效）。

### 改法

- 徽章收回卡片内：`top: 0`、`transform: none`、`translate: none` 三个一起清，
  变成卡片右上（右上角不切）的内嵌角标，不再被裁。
- 卡片 `padding-top: 2.25rem`，给徽章 25px 高度让位，标题不被压住。
- 右下切角保留（切角=可点击的语法不变），只是裁不到任何跨出去的子元素了。

### 验证

- 真机量到 `badge.y = 177`、`card.y = 176`（`inside: true`），
  徽章 87×25 完整，标题 `y = 241` 不重叠。
- pytest：**76 passed**（新增 1 条：内嵌位置、`translate` 清零、顶部留白、切角保留）。
- 门禁：**PASS 3 / SKIP 0 / FAIL 0**。

## 0.5.3 (2026-11-28)

页面重载时居中的加载指示（`ThinkingIllustration`，三个点）重做。

### 现状为什么难看

真机量到的三条叠加：

1. 该组件也是 `role="status"`，被 0.5.0 的提示条规则当成 toast，套上
   「51px 深底 + 1px 细框 + 4px 左侧竖旗」——加载指示外面多了一个小黑条；
2. `.animate-bounce` 被主题统一停表（本来是给重启遮罩的装饰粒子做的），
   三点**完全不动**；
3. 圆点已被全局直角化，但三个静止方块套在框里，读不出在加载。

### 改法

- 只挑「含 `.animate-bounce` 子元素」的 `role=status` 分流：去掉外框、底色、竖旗，
  改为透明背景 + 一条 1px 基线（`::after`），像设备自检面板。
- 三个方块保持宿主尺寸，`gap: 8px → 5px` 收成一组指示灯；
  动画换成 `ef-load-step`：720ms、`steps(1, end)` 硬切三档（0.26 / 0.58 / 1），
  不弹跳、不缩放、不发光。
- 错峰用 `nth-child(2|3)` 补回 120ms / 240ms：宿主的让内联
  `animation-delay` 被 `.animate-bounce{animation:none!important}` 的**简写**清零了，
  所以新规则只写 `animation-name/duration/timing-function/iteration-count` 四个长属性，
  不用 `animation` 简写。
- 颜色：浅色用墨（10px 黄方块压白纸只有 1.1:1），深色才用强调色。
- `prefers-reduced-motion: reduce` 与 `motion=calm` 下停表，三点保持全亮。

### 验证

- pytest：**75 passed**（新增 1 条：外框摘除、steps 硬切、禁用简写、错峰延迟、双主题配色）。
- 真机 1440 深色/浅色各抓两帧：`animation-delay = 0 / 0.12 / 0.24s`，
  opacity 依次变化，确认在「一档一档亮」，不是同步闪。
- 门禁：**PASS 3 / SKIP 0 / FAIL 0**。

## 0.5.2 (2026-11-28)

深色模式下两处「主题强调色与宿主自带色叠加」的冲突。

### A. 配置页下拉：黄底上套黑块

- 配置页「选择设置页面」下拉的每行是 `.dashboard-button--outline`
  （`data-config-section-menu-row`），悬停时主题铺强调色；
  行内 Radix `menuitem` 又按自己的 focus 态铺了一层深底，
  叠加成「黄底 + 黑块 + 白字」。
- 改为：外层行承担底色，内层 `menuitem`（含 `data-highlighted`、
  `:focus-visible`）背景透明、颜色继承。
- 真机验证：悬停「记忆」行 `rowBg=rgb(255,250,0)`、`itemBg=rgba(0,0,0,0)`、
  文字 `rgb(22,22,22)`。

### B. 插件市场徽章：宿主橙色与单一强调色冲突

- 榜单徽章（`data-plugin-growth-badge`）与已安装徽章
  （`data-plugin-installed-badge`）由宿主写死 `bg-orange-700 / dark:bg-orange-400`。
- 改为：榜单走强调色填充 + 墨字，已安装走墨底反白，均为方形无投影。

### 验证

- pytest：**74 passed**（新增 2 条：下拉单层底色、徽章跟随单一强调色）。
- 反向验证：删掉 menuitem 透明规则 / 把徽章改回橙色，对应用例均失败。
- 门禁：**PASS 3 / SKIP 0 / FAIL 0**。

## 0.5.1 (2026-11-28)

在 MaiBot **1.4.8 / dashboard 1.10.8 / SDK 2.23.0** 的本地实例上装着实跑复核后的修正。
桌面深色与浅色结构成立；问题集中在一处门控缺陷和一列被放大的统计数字。

### A. 修复：注释紧邻 `@media` / `@container` 导致整块规则静默失效

- `et_stylegate.gate_css` 解析规则头时，把「前置注释 + `@media`」整段当成选择器，
  拼出 `html:not([data-dashboard-style='millennium'])… @media (max-width: 640px){…}`
  这种非法 CSS，浏览器整块丢弃。
- 全文件共 **6 处**受影响：触屏 `hover:none`、宽容器主读数、两种 `prefers-reduced-motion`、
  `max-width: 1023px` 移动端适配、`max-width: 640px` 窄屏适配。
  也就是说 0.5.0 及更早交付的「移动端适配 / 减少动效降级 / 触屏去悬停」**一直没有真正生效**。
- 修法：判断 at-rule 前先剥离前导注释，输出仍保留原注释（不影响可读性）。
- 反向验证：把 `head_code` 改回 `head.strip()`，新增用例立即失败。

### B. 统计页主读数不再被截断

- `[data-stats-kpis]` 是 `repeat(4, minmax(0,1fr))` 四列网格，宿主对
  `[data-stats-kpi] [data-board-number]` 写了 `overflow:hidden + text-overflow:ellipsis`。
- 0.5.0 把它放大到 `2.75rem` 后，真机上 `¥0.65` 显示成 `¥0....`、`58.76万` 显示成 `58....`。
- 改法：统计 KPI 回到宿主字号 `1.75rem` 并取消额外加宽（`font-stretch: 100%`）；
  放大只保留在观察首页，且限定在 `@container board (min-width: 56rem)` 宽容器内。

### C. 统计页小字键值行不再硬切

- `花费/消息数量` 曾被切成「花费/消」「总数量」两行，`50.13` 与「万」分行。
- 改为：标签过长收省略号（`text-overflow: ellipsis`），数值 `flex-shrink: 0` + `nowrap`。

### D. 窄屏（≤640px）收回装饰，把宽度让给内容

- 收起 `data-board-module-code` / `data-board-rule-code` 英文代号与资讯条 `//` 前缀，
  卡片标题只留中文。
- 主读数降到 `1.5rem`，`data-observation-hero` 与磁盘/资讯行回到 100% 字宽。
- **不改宿主布局**：原版 390px 同样把「活动」排两行、把磁盘数值省略，
  这是宿主既有表现，主题只负责别把字撑得更宽。

### E. 已知但未改（宿主结构 / 数据量所致）

- `// PERIOD`、`// CACHE`、`// MODELS` 在数据少时留白偏大；
  统计页 9 个「新增」增量标签偏吵；`// STATS` 与右侧时段切换器分居两端。
- 这些由宿主卡片高度与布局决定，强行改写会与宿主升级冲突，留给宿主。

### 验证

- pytest：**72 passed**（新增 4 条：门控注释回归、KPI 字号上限、键值行省略、窄屏收代号）。
- 反向验证 3/3：门控注释剥离、统计 KPI 字号、窄屏收代号，改回旧实现均失败，恢复后 SHA-256 一致。
- 门禁：**PASS 3 / SKIP 0 / FAIL 0**；静态检查 36 PASS / 1 预期 WARN；冒烟 OK。
- 真机复核：1440 浅色/深色、390 手机三种视口 `scrollWidth == clientWidth`，无横向溢出。

## 0.5.0 (2026-11-28)

全 WebUI 结构强化，并把新配置的默认强调色改为标准黄。方向经确认：
只加强结构、版式和真实数据层级，不靠提高荧光色或底纹浓度制造差异。

### A. 默认强调色改为标准黄

- `AppearanceConfig.accent` 默认 `lime → yellow`；`resolve()` 对非法 accent 也回退 `yellow`。
- 已有 `config.toml` 中显式保存的 accent 不被覆盖；旧实例仍显示原选择，
  README 增加对应排查项，避免把“配置优先”误判成升级失败。
- 显式选择青柠、冰蓝、琥珀仍可用，其余五个外观维度默认值不变。

### B. 全站页标题与结构基线

- 只在 `[data-dashboard-main]` 内接管标题：h1 增加 `//` 结构前缀和硬分段三色条
  （品红 / 当前强调色 / 薄荷），三色条只出现在页面开始处。
- 没有可靠英文字段时不伪造英文眉标；英文小字继续来自宿主真实
  `data-board-module-code` / `data-board-rule-code` 等字段。
- 排除宿主 404 的 `150px` 状态码（不加 `//`/三色条，也不改字号）和移动端
  `data-mobile-large-title` 的既有字号，避免通用规则压坏两个特殊情况。
- h2/h3 只统一字重、行高和字距；`time`、`[data-numeric]`、统计生成时间改用宽体等宽数字。

### C. 页框、数据屏与记录行

- `PageFrame` / `DataPanel` 统一 **1px** 细线（宿主 PageFrame 原为 2px），保持直角；
  只读面板不切角。
- `[data-dashboard-list-item]` 改成记录行：细线分隔，可点行右下小切角，
  右留白同时计入切角与 Prompt 目录的滚动条预留宽度；当前项强调色填充 + 墨字 + 粗体，
  不让“当前”只靠颜色表达。
- 统计明细按钮行纳入同一套记录行语法；桌面悬停右移 6px，减少动效时整段不生效。

### D. 可点大切角与主读数

- 插件市场 `PluginCard` 使用 `--ef-cut-panel` 大切角，仅命中真实整卡可点的
  `data-plugin-market-card`；底部 padding 与切角等高，`wide` 档也不会压到操作按钮。
- 观察首页 `data-observation-usage-big` 与统计页 `data-stats-kpi` 的真实主读数放大到
  `clamp(1.75rem, 1.35rem + 1.2vw, 2.75rem)`；普通正文和表格字号不变。
- 只读看板模块与卡片保持直角，形状语义不变。

### E. 选择器核对与测试基建

- 对照本机 MaiBot 1.4.8 / dashboard 1.10.8 源码确认：
  `[data-observation-page-bar]` 在该版本只有 CSS、没有真实 JSX 消费者，
  本次不作为结构强化支点，新规则落在真实存在的 `data-dashboard-main`、
  `data-dashboard-page-frame`、`data-dashboard-list-item`、`data-plugin-market-card`
  与统计/看板数据属性上。
- 修正旧测试的绝对导入 `import et_variants`：从工作区执行 pytest 时不稳定，
  改为与其它用例一致的包式 `import_module("endfield_theme.et_variants")`。

### 验证

- pytest：**69 passed**（新增 6 条：默认色 1 条 + 结构规则/门控 5 条；更新旧配置热更新断言）。
- 冒烟：**smoke: OK**（注入 → 幂等 → 热更新 → 停用移除 → 卸载还原）。
- 门禁：**PASS 3 / SKIP 0 / FAIL 0**；静态检查 36 PASS / 1 WARN / 0 FAIL
  （WARN = 纯注入插件无组件装饰器，属预期）。
- 反向验证 3 轮，均先确认对应用例失败，再按字节恢复文件：
  1. 删掉插件市场卡的底部切角留白 → 大切角用例 **1 failed**；
  2. 去掉当前记录行的粗体备份 → 记录行用例 **1 failed**；
  3. 默认 accent 改回 lime → 默认色用例 **1 failed**。
  每轮恢复后文件 SHA-256 与改动前一致。
- 视觉复核（**partial**）：用本机 dashboard 1.10.8 编译样式和宿主
  `observation/surfaces/board/statistics` 路由样式搭建隔离夹具，
  检查 1366×900 浅色/深色与 CDP 强制 390×844 手机视口。
  三档均为 `scrollWidth == clientWidth`（无横向溢出），未发现文字重叠、
  切角压字或主读数裁切；插件卡大切角内无控件。夹具不等于完整真机页面，
  登录态页面与真实数据密度仍需真机复核。

### 已知边界

- 已有配置的 accent 不会被改；默认值只影响新实例与非法值回退。
- 本仓库仍没有真实 dashboard 的截图基线；像素级观感需要在真机 WebUI 复核。

## 0.4.4 (2026-11-23)

按 endfield-ui skill 全量审计后的四项整治：无障碍焦点环、提示条竖旗可见性、
报错配色语义、深色装饰面对比度区间。前三项经用户逐项裁决后实施。

### A. 键盘焦点环补齐（无障碍，影响面最大）

- 根因：宿主 `index.css:7-17` 有一层
  `@layer dashboard-focus { :focus, :focus-visible { outline: none !important;
  --tw-ring-shadow: 0 0 #0000 !important } }`，**全局关掉焦点框**。
  本主题此前只给 `.dashboard-button` / `[data-observation-key]` /
  `[data-observation-period] > button` / `input,textarea` 四类补了焦点环。
- 但宿主里有 **205 处裸 `<button>`，带 `dashboard-button` 类的 0 处**
  （`routes/auth.tsx:365`、`chat/FileAttachment.tsx:23`、
  `ChatUserIdentity.tsx:55/89`、`LocalBotAvatarSettings.tsx:23` 等），
  加上 switch / checkbox / radio / tab / 链接，**键盘 Tab 过去完全没有焦点提示**。
  接管了「关焦点框」这件事却没补齐，等于把无障碍做坏了。
- 修复：新增第 2b 节兜底，覆盖
  `button / a / select / summary / input / textarea /
  [role=switch|checkbox|radio|tab|menuitem|option] / [tabindex]:not([tabindex='-1'])`
  的 `:focus-visible`，2px 实线 + `!important`，并一并压掉 `--tw-ring-shadow`。
  浅色墨 `--ef-ink`、深色 `--ef-accent`；命令栏恒深色故单独强制强调色。
- 层叠：本主题 CSS **不带 `@layer`**，无层声明优先级高于任何 `@layer`，
  因此 `!important` 能压过宿主那层。兜底块放在**所有专用焦点规则之前**，
  让按钮 `+2px` / 周期拨杆 `-2px` / 输入框 `-1px` 各自的 `outline-offset` 按顺序覆盖，
  既有观感不变。

### B. 提示条竖旗改墨（浅色下原本等于不存在）

- 根因：第 9 节 `border-left: 4px solid var(--ef-accent)` 落在
  `background: var(--ef-panel)`（浅色纯白）。这是**一条纯线，不是填充**——
  旁边没有同色底，可见性只能靠自身与纸的色差。实测四强调色 × 三纸色 12 组：
  yellow **1.11** / lime（默认）**1.21** / ice **1.44** / amber **1.79**，
  按「文字与线 ≥3:1」**全部不达标**。
- 对照：按钮 hover(`:224`)、radio(`:789`)、状态灯(`:808`)、选项指示器(`:965`)
  四处也用 accent 描边，但它们**同时声明 `background: var(--ef-accent)`**，
  边与填充同色属填充语义 ⇒ 合规，本次不动。
- 修复：浅色竖旗改 `--ef-ink`（压白板 18.1:1），深色新增 `html.dark` 分支用
  `--ef-accent`。与焦点环、状态灯「浅底用墨、深底用黄」的处理一致。
  黄色仍留在按钮 / 徽章 / 选中态等**填充**语义处。

### C. 报错提示条去掉红色（严格执行「红色只给删除」）

- 根因：旧版 `[role='status'].destructive, .toast.destructive` 保留红边，
  注释写「删除语义」。但宿主 `toast.tsx:40` 把**「删除失败」与「保存失败」
  「学习配置保存失败」等一律标成同一个 `.destructive` 类**，无额外 data 属性，
  **CSS 无法区分二者**。旧实现等于把红给了报错，违反 skill「红色只给删除」。
- 修复（用户裁决：报错一律去红）：删除该规则，所有提示条统一走 B 的墨/黄竖旗，
  错误由标题文字「XX失败」表达，不靠颜色。
- 红色保留给真正的删除控件：`.dashboard-button--destructive`(`:288`)、
  `[data-observation-card-remove]`(`:609`)。全文件 `--ef-danger` 消费者已复核为这 2 处。
- 已知代价：删除失败的提示也不再是红的，扫视时无法靠颜色区分成功/失败。

### D. 深色等高线降到 16%（落进装饰面对比度区间）

- skill `verification.md` 装饰面区间 **1.06–1.60**（有下限也有上限）。
  `--ef-contour` 此前两模式共用 `ink 18%`（0.2.0 按用户「再明显一点」从 9% 提上来）。
  浅色实测 1.453–1.469 ✅；**深色 1.670–1.712，六组合全部超上限**。
  原因：浅墨 `#EDEDED` 在深底上比墨在浅底上更「跳」，同 alpha 不等效。
- 修复：`dark_own` 新增 `--ef-contour: ink 16%`，实测 **1.570–1.590**，
  三纸色 × paper/panel 六组合全部落区间，且是合规范围内**最浓一档**，
  保留用户要的「明显」。浅色保持 18% 不变。
- 全量复核：三纸色 × 深浅 × paper/panel = **12 组，超区间 0**。

### 验证

- 用例 56 → **63**（新增 7 条）：焦点兜底覆盖面 / 深色与命令栏用强调色 /
  兜底先于专用规则（层叠顺序）/ 竖旗双模式 ≥3 含 12 组反面对照 /
  报错无红且红色只在删除选择器 / 装饰面 12 组落区间含深色 18% 反面对照 /
  新规则门控后逐分支带让位前缀。
- **三轮反向验证**（改回旧实现 → 确认对应用例 FAIL → 从备份恢复 → 全绿）：
  1. 整块移除焦点兜底 → **4 红**（三条焦点用例 + 门控用例）
  2. 竖旗退回 accent + 加回 destructive 红边 → **3 红**
  3. 移除深色 contour 覆盖（退回共用 18%）→ **1 红**
  每轮恢复后 63 passed，且 `diff` 确认与备份逐字节一致。
- 门禁 `gate.sh`：**PASS 3 / SKIP 0 / FAIL 0**；check_plugin 35 PASS / 1 WARN / 0 FAIL
  （WARN =「未发现任何组件装饰器」，纯注入式主题插件本就没有组件，属预期）。

### 本次审计已验证合规、未改动的项

reduced-motion 门控 0 条漏网（3 个 `infinite` 全在 `no-preference` 块内，
18 条 `!important` 动画逐条核验）；致产属性 `will-change`/`filter`/`container-type`/
`contain`/`perspective` 零命中；圆角零残留、阴影仅 1 处硬边 `inset 0 0 0 1px`；
切角压字逐尺寸算过 12 组全安全；墨字压四 accent 10.10–16.31 均 ≥7；
宿主 CSS 零处把 chart 色写成 `color:`；`--list-selected-*`/`--chat-outgoing-*` 成对接管；
`:713` 头像描边已核实在恒深色命令栏内（`ObservationSidebar.tsx:553`）；
字体许可 `fonts/Saira-OFL.txt` 已随附。

### 已知缺口（本次未做，待裁决）

- `endfield-fx.js` 保存反馈只认中文（`/保存/`、`indexOf('配置已保存')`），
  宿主为四语（en `Plugin configuration saved` / ja `保存しました` / ko `저장됨`），
  非中文界面下黄穿按钮 / 「已保存」替换 / 删行 FLIP 全部不触发。
  同文件深浅揭幕那段反而做了四语正则，说明是遗漏而非设计。
- `html { font-stretch: 112%; font-variant-numeric: tabular-nums }` 全局字体声明
  会泄漏到宿主嵌入的第三方内容（属行为变更，已向用户解释，等授权）。
- `--ef-cut-panel`（26px 基准）定义了但消费者 0 处，死代码。

## 0.4.3 (2026-11-22)

加载动效整治：修掉 0.4.2 遗留的**功能性回归**（加载指示几乎不可见），并按 skill 补齐机械加载语法。

- 根因：0.2.0 起第 14 节是一条无差别的
  `.animate-pulse { animation: none; background: 45°斜线纹(6.5px 周期) }`。
  但 dashboard 把 `animate-pulse` 用在**四种完全不同的东西**上，一条规则全铺纹：
  - **6px 状态小点**（`MessageList.tsx:137-151` 聊天「正在思考」三点 `h-1.5 w-1.5`
    `bg-primary/70|60|50`；`AgentWorkspace.tsx:162` 运行点 `size-1.5 bg-primary`）：
    6×6 里 45° 斜纹按几何积分只覆盖 **21.5%** 面积，纹线本身又只有 `ink 22%`，
    合成后浅色 **1.10:1** / 深色 **1.14:1**（原生分别是 6.69 / 7.66），
    远低于图形门槛 3:1 —— 等于**加载指示消失**。这是本次最严重的问题。
  - **14px SVG 图标**（`prompts.tsx:1074/1141` `CheckCircle2` / `GitCompareArrows`
    `size-3.5 + animate-pulse`）：图标底下被铺一层与它无关的斜纹。
  - **有完整内容的状态卡**（`providerStatus.tsx:10`、`ModelTable.tsx:80`、
    `ModelCardList.tsx:42`，均为 `border-amber-500 animate-pulse`）：整张卡文字被纹压住。
  - **真空骨架**（`skeleton.tsx:9` `bg-primary/10`、`CodeEditor.tsx:42`、
    `context-items.tsx:290`）：只有这一类该铺纹。
  skill `motion.md` 原文是「正在处理 → **按钮**铺斜线纹、暂停响应，不放转圈」，
  说的是按钮 busy 态，不是「所有 pulse 元素」——属实现偏离规范。
- 修复 A（按角色分流，第 14 节）：裸 `.animate-pulse` 只停原生脉冲、不再声明 background；
  斜线纹收窄到 `.bg-primary\/10` / `.bg-muted` / `.bg-muted\/20` 三个空占位特征；
  状态小点改**实心墨/黄方块 + `ef-dot-step` 步进硬亮**（900ms，`steps(1,end)`，
  复用原生 `animation-delay:150/300ms` 错峰，不改 DOM、不引入 JS）；
  SVG 图标 busy 不铺纹；状态卡改**左侧 3px 竖条**（浅墨/深黄）+ 细线边框，内容不受干扰。
  另把 `MessageList.tsx:84` 的装饰发光光晕（`blur-xl` + `-z-10`）直接 `display:none`（语法无发光）。
- 修复 B（第 11 节，此前完全漏网）：`.animate-spin.border-primary` **只命中 setup 页 1 处**
  border 环；全站数十处是 `<Loader2 className="animate-spin"/>` / `RefreshCw` / `RotateCcw`
  的 **SVG**，不带 `border-primary`，一个也没被接管。现统一给 `svg.animate-spin`
  明确颜色（浅墨 18.10:1 / 深黄 14.34:1），并把原生 linear 匀速旋转换成
  `ef-spin-step` **8 格跳格**（`steps(8,end)`，800ms），符合「短硬机械」。
- 修复 C（重启遮罩）：`restart-overlay.tsx:88/94/100` 的 `h-16 w-16` 大转圈是整屏最抢眼元素，
  按 skill「不放转圈」改成**一段黄格横走**（`ef-indeterminate-bg` 1200ms linear，
  保留原 64×64 占位不动布局，双层 background 画「轨 + 格」，图标线条置 transparent）。
  `animate-ping` 扩散圈与 `animate-bounce` 粒子继续静止。
- 修复 D（分段进度条）：用官方稳定钩子 `data-dashboard-progress` / `-indicator`
  （`progress.tsx:15/22`，非哈希类名），轨道画 **24 格**分隔线（`::after` 覆盖层压在黄格之上，
  `pointer-events:none`），Indicator 的 `translateX` 过渡改 `steps(24,end)` **按格跳**；
  `value=null`（无 `translateX`）时识别为不知进度，黄格收窄到 25%。
- 减少动效：全部新动画包在 `@media (prefers-reduced-motion: no-preference)` 内。
  该设置下小点保持 `opacity:1` 常亮、黄格静止在最左 —— **状态不丢**（旁边有文案与百分比）。
- 测试：47 → 56（+9：裸 pulse 不再铺纹、骨架限定特征、小点实心+步进+光晕关闭、
  SVG 转圈接管、状态卡与图标不铺纹、重启大指示改黄格、进度条 24 格 steps、
  加载态双模式 WCAG 复算并附「斜纹小点 1.10:1」反面对照、门控后逐分支带让位前缀）。
  **反向验证三轮**：退回无差别铺纹 → 1 红；移除 SVG 转圈接管与重启黄格 → 2 红；
  进度条退回平滑滑动 + 状态卡退回铺纹 → 2 红。每轮均从备份恢复后复跑 56 全绿。
- 门禁：PASS 3 / SKIP 0 / FAIL 0（静态 35 PASS / 1 WARN 预期）。

## 0.4.2 (2026-11-22)

热修真机反馈「浅色模式下黄色字体看不清」（麦麦观察首页 Token 消耗柱图提示框）。

- 根因：recharts `DefaultTooltipContent` 把每个系列的颜色写成 `<li>` / `<span>` 的
  **行内 `color`**（`color: entry.color`，而 `entry.color = Bar 的 fill`）。
  行内样式压过本主题给 `.recharts-default-tooltip` 容器设的 `color`，
  于是浅色下「输入」行是 `#FFFA00` 压白板 `#FFFFFF` = **1.11:1**（完全看不见）；
  「输出」行是 `--board-chart-2`（墨 45%）合成 `#969696` = **2.95:1**，同样不达 AA。
  深色下「输入」14.34:1 正常，「输出」3.88:1 也偏低——所以这不是纯浅色问题。
- 修复（CSS 第 8 节）：图表色是**填充语义**，不得当文字色。
  - `.recharts-tooltip-item` / `-name` / `-separator` / `-value` / `-unit` /
    `.recharts-tooltip-label` / `.recharts-legend-item-text` 一律 `color: var(--ef-ink)`；
  - 名称与图例文字用次要墨 `--ef-ink2`（浅 6.69:1 / 深 6.31:1）；
  - 标签加粗、数值 `tabular-nums`、名称与数值之间补 0.5rem 间距
    （原生两者紧贴，`modern.css` 只给自定义 tooltip 补过）。
  - 图例文字同类缺陷一并修（`DefaultLegendContent` 也写行内 `color`）。
- 顺藤摸出的同类：成功图标 `.text-green-500`（重启遮罩 / 表情审核「全部审核完成」/
  插件统计点赞）此前统一改强调色，但它们落在**浅底**上（白板、`bg-muted/50` 浅圆底），
  黄图标压白板 1.11:1 < 3:1 图标门槛 → 改为浅色用墨、深色才用强调色。
- 测试：43 → 47（+4：tooltip 文字不沿用系列色、修复后双模式 WCAG 复算并附修复前反面对照、
  成功图标浅色用墨、门控后 7 条选择器分支全部带让位前缀）。
  反向验证两轮：移除 tooltip 覆盖 → 2 红；成功图标退回纯强调色 → 1 红。
- 门禁：PASS 3 / SKIP 0 / FAIL 0（静态 35 PASS / 1 WARN 预期）。

## 0.4.1 (2026-11-22)

热修真机反馈「浅色时左侧变化不完全」：浅色模式侧栏会话名称整片消失。

- 根因：原生 `conversation.css` 给会话条目设 `color: var(--surface-ink)`，
  本主题 preamble 把 `--surface-ink` 压成 `--ef-ink`（浅色=墨），而侧栏恒深色
  命令栏 → 浅色模式墨字墨底，名称不可读（深色 `--surface-ink`=浅字所以正常）。
  预览「空闲」走 status 的 muted-foreground 灰，两种模式都可见，故只有名称消失。
- 修复（CSS 4f 节）：
  - 会话条目强制 `color:#EDEDED`（不跟 `--surface-ink` 走），分隔线改 `#353535`；
  - 名称 strong 继承条目浅字；非选中预览/状态用命令栏灰 `#A3A3A3`；
  - 选中态预览/状态转墨色半透明 `rgba(22,22,22,.72)`（强调色底上可读）；
  - 悬停改命令栏深灰 `#2E2E2E`（原生 `--list-hover-bg` 浅色是浅灰会翻车）。
- 折叠态（图标轨）一并修：
  - 选中/悬停条目原生 `color:var(--surface-ink)` → 强制浅字、背景透明；
  - 堆叠头像分隔边原生 `hsl(var(--background))`（浅色=白）→ 改命令栏底色。
- 测试：41 → 43（+2：浅色侧栏会话可读性反向验证、注入产物条目颜色不依赖 surface-ink）。
- 门禁：PASS 3 / SKIP 0 / FAIL 0。

## 0.4.0 (2026-11-22)

对照 endfield-ui skill 补齐三类缺口（grill 决策落定）：官方风格让位、
六维变体补全、操作反馈 JS 层。默认值 = 0.3.0 现状，升级零外观变化。

- **官方风格让位**（新增 et_stylegate.py）：
  - WebUI 界面风格选「千禧」/「未来复古」时主题 100% 失效，界面回官方原样；
    切回「现代」即时恢复，无需重启。
  - 实现：纯 CSS 选择器门控——每条规则加
    `html:not([data-dashboard-style='millennium']):not([data-dashboard-style='future-retro'])`，
    不摘注入。preamble 变量块同样门控（让位时行内 token 不再被压）。
  - 手写 CSS 扫描器：条件 at-rule 递归、keyframes/font-face 跳过、
    逗号列表逐段门控；212 条规则头全门控、232 个声明体逐字节不变（测试断言）。
- **六维变体**（et_variants.py / et_config.py）：
  - 新增 cut（tight ×0.6 / standard ×1 / wide ×1.6）：切角变量全部改缩放，
    硬编码 5px/4px 换 `--ef-cut-badge`/`--ef-cut-action`。
  - 新增 ground（contours/grid/hatch/plain）：grid=1px 网格 3rem + 径向 mask，
    hatch=`--ef-hatch` 斜线纹 + 双 linear-gradient mask，plain=隐藏底纹。
  - 新增 motion（full/calm）：calm 压掉入场动画（对话框/浮层/提示条/标签页 open），
    保留退出与回应（hover/按下/切换）。
  - ground/motion 经 `variant_attrs()` 写到 `<html>` 属性，CSS 按属性选择器消费；
    卸载/停用逐个摘除。
  - 配置页三新开关中文化齐全（label/hint/choice 双语）。
- **操作反馈 JS 层**（新增 theme/endfield-fx.js，约 9KB）：
  - flashDone：保存成功（「配置已保存」toast）→ 黄色穿按钮一次 600ms mech +
    标签「保存」临时变「已保存」1200ms（只动文本节点，不碰 React 结构）。
  - 删行补位：pointerdown/keydown 冻结兄弟行几何 → React 移除 TR 后
    FLIP translateY 200ms snap（MutationObserver 回调时布局已重算，
    几何必须提前冻结——这是关键设计点）。
  - toast 卸载兜底：Radix 受控 toast 直接卸载时克隆一份补完 160ms 擦出
    （aria-hidden + data-ef-ghost，不进读屏、不被二次识别）。
  - 深浅揭幕：统一接管三个入口（侧边栏按钮/外观页分段控件/auth 页按钮），
    click 捕获拦截 → startViewTransition 圆形揭幕 420ms MECH。
    官方侧边栏自带 500ms ease-in-out 软曲线被替代（WAAPI 优先级高于 CSS，
    无法只压曲线）；四语 aria-label 匹配（zh/en/ja/ko）。
  - 静止条件：prefers-reduced-motion / motion=calm / 千禧/复古让位 /
    no-animations / Edge / 无 View Transitions API，任一满足即全部不动。
  - 砍掉展示页语法：乱码落定/指针视差/分段圆盘不进后台。
  - CSS 配套（第 17 节）：ef-done 关键帧 + ef-is-done 黄穿 + ef-out-wipe +
    view-transition 层抑制（旧层不淡出、新层不做默认动画）。
- **plugin.py 注入闭环扩展**：
  - 新增 `<script id="endfield-theme-fx" defer src="/fonts/endfield/endfield-fx.js">`
    注入与正则清理；fx.js 随字体资产分发进 dist，卸载一并清理。
  - `<html>` 变体属性注入/摘除（限定 html 标签范围，不误伤 body 内同名属性）。
  - `_build_style` 接入 gate_preamble + gate_css；日志行带六维。
- 测试：26 → 41 用例（+15：六维默认/缩放/回退/属性、ground 四态、calm 语义、
  配置页六开关、门控无漏网/声明体不变/preamble、JS 存在/语法/注入-移除闭环、
  html 属性生命周期、CSS 反馈配套、默认外观零变化）。
- 门禁：PASS 3 / SKIP 0 / FAIL 0（静态 35 PASS 1 WARN 预期）。

## 0.3.0 (2026-11-22)

补齐「麦麦观察」首页覆盖（用户反馈「左侧的麦麦观察页没动」）。
根因：首页（ObservationHome）走独立的 `--board-*` 看板层 + `--surface-*`/`--list-*`
表面层 + 大量 `data-observation-*`/`data-board-*` 专属部件，此前主题只覆盖了
`--color-*` 与侧栏 `--obs-side/key-*`，首页整片保持官方外观。

- 变量层补齐（et_variants.py，全部 !important 压行内 token）：
  - `--board-*` 14 项：module/screen 直角零阴影、细线边框、墨色文字、
    Saira 数字/代号字体；`--board-chart-1`=强调色、chart-2=墨 45%、
    网格/轴线=细线色（图表不用红绿，随深浅两套）。
  - `--surface-*`/`--list-*` 12 项：页面框/数据屏直角零阴影零纹理、
    列表选中=强调色底+墨字、hover=浅灰。
  - `--chat-*` 6 项：气泡直角零阴影、发出=强调色底+墨字。
  - `--obs-heading-font`/`--obs-plate-font`=Saira、`--obs-edit` 浅色墨/深色强调色。
- CSS 新增五节（4b–4f，约 17KB）：
  - 4b 看板层：模块直角细线 + 顶边粗墨页签（14% → hover/focus 整条伸开，
    400ms mech）；英文代号 `display:inline` + `// ` 前缀 + 125% 宽体
    （原生 millennium/future-retro 才显示，现三风格统一显示）；
    数字 Saira 等宽；徽章方形强调色切角。
  - 4c 首页部件：hero 运行=强调色/停止=墨（去红）；key-badge/news 未读点/
    model-dot 方形；周期拨杆方形凹槽 + 墨底反白滑块 280ms mech；
    卡片操作切角 hover 强调色；编辑虚线/拖拽 45° 斜线纹；卡片库直角细线。
  - 4d 底部输入条：直角细线去双层投影；ask 模式灯与发送键由原生
    `hsl(152 55% …)` 绿改强调色+墨字；mode-tail 去 inset 白高光改细线。
  - 4e 桌宠卡片：气泡直角浅灰底、thinking 改斜线纹、footer 实线、
    todo-badge 方形强调色。
  - 4f 侧栏会话：选中=强调色底+墨字；头像直角、非 bot 统一浅灰+墨
    （消除六种彩色 tone）、bot=强调色；图标轨 `#22c55e` 绿描边改强调色；
    会话计数方形；modern 侧栏白卡改深色命令栏配套。
- 失效选择器修正（对照 dashboard 1.10.8 源码逐一核实）：
  - `data-sonner-toast` → `data-dashboard-toast`（真机无 sonner 属性）
  - `data-radix-slider-*` → `data-dashboard-slider-*`
  - `data-mobile-tab-bar` → `data-mobile-tabbar`（无连字符 tab-bar）
  - `[data-slot='card']`/`'input'`（不存在）→ `data-dashboard-card`/`-input`
  - `data-radix-select-trigger` → `data-dashboard-select-trigger`
- 其余违规点一并压掉：
  - modern 磨砂玻璃浮层/弹窗/图表提示框/卡片：去 backdrop-filter 与玻璃投影，
    实底细线；对话框遮罩改墨色 62%。
  - modern 设置页签 primary 下划线 → 墨底反白；分段选择凹槽圆角+inset 投影 →
    方形细线；管理页当前导航项透明底+2px 左线 → 强调色整块+切角。
  - 单选圆点 50% 圆形 → 方形；选项卡指示器空心圆 → 方形。
  - 移动端 `.m-glass` 玻璃 + 按压缩放弹跳 → 实底细线静止；
    功能状态灯被 modern 改回的绿圆点（--m-ok）→ 方形强调色。
  - 重启遮罩 ping 扩散圈/bounce 粒子循环装饰动画 → 静止（进度条/转圈保留）；
    成功图标 text-green-500 绿 → 强调色。
- 实测：门禁 PASS 3 / SKIP 0 / FAIL 0；pytest 26 passed（新增首页覆盖
  反向验证 4 例）；冒烟全过。版本锚点同步 0.3.0。

## 0.2.1 (2026-11-22)

修复：浅色模式强调色文字不可读（用户真机截图：「运行中 1」「当前 Bot 玲澜」
「GATEWAY 路径」呈黄字，白底对比度约 1.1:1，违反 skill「浅色主题黄色不能当线或字」）。

- 根因：preamble 把 --color-primary 设成强调色，dashboard 大量用 text-primary
  渲染文字/图标（HostDashboard 计数与 Bot 名、GATEWAY 路径、配置节标题等）。
- 修复：primary 语义改为「可读品牌色」——浅色=墨色、深色=强调色（深底上可读）；
  「选中/当前=强调色填充」的部件在 CSS 显式用 --ef-accent，不再依赖 primary token：
  - .bg-primary.text-primary-foreground（选中徽章/按钮/多选标签）→ 强调色底+墨字
  - 开关/复选框/单选选中态、进度条/滑条填充（原有规则保留）
  - 功能状态灯 enabled → 强调色（原生 hsl(--primary) 浅色下会变墨）
- 顺带纠正状态色语法（截图里可见的绿/红）：
  - 分段比例条：emerald→强调色、amber→斜线纹、destructive→墨、空闲→浅灰
  - 状态灯：方形无辉光；运行=强调色、处理中/异常=墨（红只给删除）、关闭=浅灰
  - 统计页 --stats-alert 由 destructive 红改墨
  - 加载转圈 border-primary：浅色墨/深色强调色
- 实测：门禁 PASS 3 / SKIP 0 / FAIL 0；pytest 22 passed（新增浅色 primary=墨
  四色遍历 + 强调色填充/状态色反向验证 2 例）；冒烟全过。
- 版本锚点同步 0.2.1；新增浅色预览页（复现截图场景）+ 深色预览同步重建。

## 0.2.0 (2026-11-22)

视觉强化（用户反馈「风格特征不够明显，等高线再明显一点，动画效果做了吗」）。

- 等高线底纹（此前完全缺失）：
  - 引入 endfield-ui-skill 的 contour-a/b.svg（skill 明示可自由使用），随注入分发进
    dist/fonts/endfield/，卸载/停用一并清理。
  - 铺在主区 [data-observation-shell]::before（z-index:0，内容 z-10 在其上，
    卡片不透明自然盖住，只在留白处露出）；右上/左下两角各一片，不闭合。
  - 浓度 --ef-contour = 墨色 18%（skill 基准 9%，按用户要求加倍）；跟随 --ef-ink
    自动适配明暗两套；移动端只保留右上一片（34rem）。
- 动效补齐（此前只有按钮擦入 + 对话框时长微调，原生 zoom-in-95 缩放弹出未压掉）：
  - 新增关键帧：通电 ef-power-on/off（clip-path 从上往下展开/关上）、
    擦入 ef-wipe-in/out、斜切快门 ef-shutter-in、逐行亮起 ef-come、线性淡入出。
  - 对话框/警报框：通电 280ms mech 开 / 180ms 关；移动端右抽屉改快门推入 360ms。
  - 下拉/弹出/选择浮层：通电 200/120ms；遮罩 200ms 线性淡入（不缩放）。
  - 提示条：左擦入 280ms / 右擦掉 160ms（黄旗语法不变）。
  - 标签页内容：逐行亮起 320ms snap；表格行 hover 右移 6px + 左色条落下
    （浅色=墨 / 深色=强调色，首格 ::before 实现，不依赖 tr box-shadow）。
  - 开关滑块/分段墨块/导航当前项：280ms mech 移动；主按钮按下擦入提速 100ms。
  - 全部动效包在 prefers-reduced-motion: no-preference 内，reduce 时全静止。
- 实测记录（2026-11-22）：门禁 PASS 3 / SKIP 0 / FAIL 0（静态 35 PASS / 1 WARN 属预期）；
  pytest 20 passed（新增等高线分发-清理闭环 + CSS 动效/等高线反向验证 2 例）；冒烟全过。
- 版本锚点同步 0.2.0；预览页重建（真实注入产物 + 对话框/提示条动效演示按钮）。

## 0.1.1 (2026-11-22)

修复：WebUI 配置页英文显示（用户真机反馈「配置页怎么都是英文」）。

- 根因（对照 SDK config.py 与 dashboard plugin-config.tsx 源码核实）：
  - 字段标签未声明 `json_schema_extra.label`，前端回退英文字段名 accent/paper/density；
  - 下拉选项显示名只认 `i18n["<locale>"]["choice:<枚举值>"]`，未声明时直接显示英文枚举值；
  - 字段级说明前端只渲染 `hint`，不渲染 `description`——原中文 description 根本没上页面。
- 修复：et_config.py 为 enabled/accent/paper/density 补中文 label + hint +
  zh-CN/en-US 双语 i18n（含全部 10 个选项显示名，如 lime→青柠（#B8FF3D））；
  两个配置节补 `__ui_i18n__` 与节 docstring。配置值本身保持英文枚举不变，
  et_variants.resolve 与既有 config.toml 零改动、零迁移。
- 实测记录（2026-11-22）：
  - 门禁 gate.sh：PASS 3 / SKIP 0 / FAIL 0（静态 PASS 35 / WARN 1 / FAIL 0，WARN 同 0.1.0 属预期）
  - pytest：18 passed（新增 test_config_schema_localized：直接调 SDK
    generate_plugin_config_schema 断言全部 label/hint/choice 中文，删任一声明即失败）
  - 冒烟：注入→幂等→热更新→停用移除→卸载还原 全过（版本锚点同步 0.1.1）
  - schema 直打核实：节标题「插件/外观」、字段「启用主题/强调色/纸色/密度」、
    10 个选项显示名全部中文。
- 版本锚点同步：_manifest.json / et_config.SUPPORTED_CONFIG_VERSION /
  tests 版本字符串 / README 配置表 → 0.1.1。

## 0.1.0 (2026-11-22)

首个版本：终末地风格 WebUI 主题（L2 注入式）。

- 注入机制：往 dashboard dist 的 index.html 注入受控样式块（token 覆盖 + 部件皮肤）
  与字体 link；不改 JS 构建产物；卸载/停用正则移除并还原官方 index.html。
- 三个外观开关（WebUI 插件配置页，热更新即时重注入）：
  - accent：yellow / lime / ice / amber（默认 lime）
  - paper：neutral / warm / cool（默认 neutral）
  - density：compact / standard / roomy（默认 compact）
- 设计语法：单一强调色只做填充、切角=可点击（clip-path）、圆角/阴影/毛玻璃全零、
  1px 细线分区、侧栏深色命令栏（两套主题恒 #161616）、当前导航项强调色整块+切角、
  主按钮悬停黄色擦入（触屏静止即黄底）、分段选择当前段墨底反白、红色只给删除、
  提示条黄旗不用红、短硬机械动效（snap/mech/ease）、prefers-reduced-motion 全静止。
- 明暗两套完整主题，跟随 WebUI 自身深浅色设置（html.dark）。
- 字体：Saira 可变字体（wdth 50-125 / wght 100-900，SIL OFL 1.1，许可证随附），
  自托管进 dist/fonts/endfield/；中文落 Noto Sans SC / 微软雅黑。
- 实测记录（2026-11-22）：
  - 门禁 gate.sh：PASS 3 / SKIP 0 / FAIL 0（静态 PASS 35 / WARN 1 / FAIL 0；
    WARN 为「无组件装饰器」——纯注入插件无 Command/Tool/Hook，属预期）
  - 冒烟：注入→幂等→热更新→停用移除→卸载还原 全过
  - pytest：17 passed（变体解析 4 / preamble 4 / 注入闭环 9）
  - PluginLoader 加载探针：MaiBot-host-1.4.8 源码，host 1.4.2~1.4.8 / sdk 2.23.0，
    加载成功 1 插件、instance=yes、失败 0
  - 环境：devkit .venv SDK 2.23.0（与 PyPI 官方最新一致）
  - 官方最新版已核实（2026-11-22 17:43）：MaiBot v1.4.8（2026-11-20 发布），
    max_version=1.4.8 即官方最新，无需再放宽。
  - 真机版本核实（用户截图放大 + 用户确认）：**MaiBot 1.4.8**，一键包（MaiBotOneKey）
    部署，侧栏第二行 v0.9.2 为一键包版本。与本地实测基线完全一致。
  - min_version 保守放宽至 1.4.2：1.4.2 与 1.4.3 的 plugin_runtime 71 文件
    git blob sha 逐字节一致（含 loader 依赖链）；dashboard 1.10.2 的 observation
    选择器 / dashboard-button 类名 / html.dark 切换 / 行内 token 注入 /
    get_dist_path 与 1.10.8 全部一致。反向验证：ManifestValidator(host=1.4.2)
    对 min=1.4.3 报「Host 版本不兼容」拒载，min=1.4.2 errors=0。
- 已知边界：
  - CSS 选择器基于 dashboard 1.10.8（host 1.4.8 配套）源码核对；dashboard 大版本
    升级后若类名/结构变化需跟进维护。
  - 设计规则借鉴 endfield-ui-skill（无 LICENSE，仅借鉴规则与 token 数值），
    CSS 全部自行重写；Saira 字体 SIL OFL 可自由打包。
