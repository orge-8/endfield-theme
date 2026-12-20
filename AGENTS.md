# AGENTS.md

MaiBot WebUI 主题插件（L2 注入式）：往 dashboard 的 `dist/index.html` 注入一个样式块、
一个字体 `<link>`、一个反馈层 `<script>`，以及 `<html>` 上的 `data-ef-ground` / `data-ef-motion`。
不改 JS 构建产物、不改官方资产文件名。

## 骨架

| 文件 | 职责 |
|---|---|
| `plugin.py` | 注入/摘除生命周期、正则清理、字体与 JS 拷进 `dist/fonts/endfield/` |
| `et_config.py` | 配置模型（六维开关 + 中文 label/choice），`SUPPORTED_CONFIG_VERSION` |
| `et_variants.py` | 变体取值表、`DEFAULTS`（默认值唯一出处）；`build_preamble` 懒加载再导出自 `et_preamble.py` |
| `et_preamble.py` | preamble 变量生成（0.6.3 体积整改从 `et_variants` 搬出，避免单文件超 20 KB 门禁） |
| `et_stylegate.py` | 官方风格让位门控，`GATE` 是那条 `:not(...)` 串的唯一出处 |
| `theme/parts/*.css` | 全部部件皮肤，按设计分节拆成 10 个文件（`00-shell` … `70-accent-hover`）；`plugin.load_theme_css()` 按文件名顺序拼接后过门控 |
| `theme/endfield-fx.js` | 操作反馈层（黄穿、删行补位、toast 兜底、深浅揭幕） |
| `tests/` | `fakehost.py` + `conftest.py`（夹具）+ `_util.py`（共享函数）+ 按主题拆分的 `test_*.py`；`smoke_test.py` 走完整生命周期 |

## 这个项目特有的坑

1. **注入必须可逆**。`_strip_injections` 要能摘掉自己写进去的每一块；新增注入物时同步改它和 `_DIST_ASSET_NAMES`，否则卸载后 dashboard 留垃圾。
2. **每条 CSS 规则都要过门控**。直接往 CSS 文件里加规则而不经 `gate_css`，会在「千禧 / 未来复古」风格下泄漏。测试 `*_survive_stylegate` 就是拦这个。
3. **变量覆盖必须 `!important`**。dashboard 的主题管线把 token 写在 `documentElement` 行内样式上，样式表不加 `!important` 压不住。
4. **强调色只做填充**。文字/图标走墨色或 `--color-primary`；浅色纸面上 `primary` 必须是墨色，否则 `text-primary` 变成黄字压白板。
5. **对比度有硬下限**（正文 4.5:1，装饰面 1.06~1.60）。改颜色先看 `tests/` 里对应的 `ratio()` 断言，别凭眼睛。
6. **版本号三处同步**：`_manifest.json` 的 `version`、`et_config.SUPPORTED_CONFIG_VERSION`、`plugin.py` 的断言；README 配置表里的 `config_version` 也要跟。
7. **`config.toml` 不提交，写入不能带 BOM**（BOM 会让 Runner 解析失败）。
8. 正则解析 CSS/HTML 是刻意选择（不引第三方解析器），改动 `et_stylegate` 前先读它文件头列的边界条件。
9. **覆盖式动效层要 `z-index: -1` + 父级 `isolation: isolate`**。黄穿这类绝对定位的伪元素若写 `z-index: 0`，会盖住按钮里的**裸文本节点**（不是 `<span>`，`> *` 规则管不到），真机表现是「悬停整块变色、字没了」。
10. **同一个部件只能有一份皮肤规则**。两份 `!important` 抢同一元素时，赢的是特异性高的那份，而读代码时看不出来——分段计量条就这么出现过「成功黄、失败也黄」。
11. **宿主控件自己带边框时，先量 `border` / `background-clip` 再决定描边方式**：有边框的染边框，没边框的才加内描边；`inset box-shadow` 会被满宽子元素盖住，外框要画在伪元素上。
12. **一批元素共用一个变量时，先找它们的差异再写选择器**。`[style*='--stats-series-']` 既命中 10px 图例色块，也命中 441×24 的占比条分段；后者每段都带行内 `width`——所以描边只给 `:not([style*='width'])`。一刀切的结果是整条占比条变成一排黑框。
13. **「数据取墨」这类兜底会连工具元素一起刷**。`html:not(.dark) .recharts-rectangle` 把 recharts 的悬停光标带（淡色 rect）也刷成实心墨，真机表现是「鼠标放上去柱子消失」。兜底规则要回头看一眼它覆盖了哪些非数据元素。
14. **主题色的源头在 `--color-chart-*`**。宿主的 `--stats-series-N = hsl(--color-chart-N)`，series 5–7 还是 chart-1/2/3 的 50% 版。只改页面上的 `--stats-series-*` 会漏掉第 5 个以后的系列（真机：表格里冒出一个压白纸的小黄方）。
15. **黄底上的前景用 `--ef-on-accent`，不是 `--ef-ink`**。`--ef-ink` 跟着配色走（深色 `#EDEDED`），拿它写「黄底取墨」在深色下就是白字压黄底。同样道理适用于状态灯这类「填充」和选中行左墨条；覆盖范围要包括 `<strong>`、按钮、`svg` 和灯，不能只写 `button, svg`。
16. **侧栏命令栏（两套配色恒深）里不许用随主题变的底色**。`--ef-chip` 在浅色是 `#E4E4E0`，做成悬停底就是「浅灰方块 + 浅色图标」；品牌标记的三色 token 也是同一类问题（浅色主题里彩色压在深色栏上）。命令栏内的底色/前景一律写死。

17. **「跟着鼠标走的方块」先找 `[data-modern-glide-highlight]`，别急着改行的背景**。宿主 modern 会在列表/菜单里插一层绝对定位的滑动高亮（`hsl(var(--accent)/0.11)`，深色压 #222 = `#383838`），它是**行的兄弟节点**，只覆盖被悬停元素的**内层**（例：分区菜单 96×18，整行 142×36）。写「行的悬停底色」永远碰不到它。判定方法：`getComputedStyle` 里查不到这个颜色 → 说明不是背景，去菜单容器里找 `data-modern-glide-*`。
18. **改了没反应，第一步是数节点，不是加规则**。0.5.6 分区菜单那条把属性名写成 `data-config-section-menu`（真名 `-row`），静默失效两轮；单测因为断言里写了同一个错词而照旧绿。凡新增选择器，先在真机 `document.querySelectorAll(选择器).length` 确认 > 0。
19. **选择器层级多一层就命中 0，单测照样绿**。0.6.3 实测：`.recharts-bar-rectangles > .recharts-bar-rectangle path` 在真机 9 根柱子上命中 **0**（recharts 在容器与柱之间还套一层 `g.recharts-layer`），浅色三条柱图规则从来没生效过——而断言里写的是同一个错误选择器，所以单测一路绿。教训：柱图这类第三方 DOM 的断言要同时锁「真机命中」的 DOM 形状（链是 `path` ← `g.recharts-layer.recharts-bar-rectangle` ← `g.recharts-layer` ← `g.recharts-layer.recharts-bar-rectangles`）；能用变体 token 解决就别写结构化选择器。
20. **`--board-chart-*` 必须是完整颜色值，不是裸 HSL 三元组**。宿主把 `--board-chart-1` 直接当颜色用（`fill="var(--board-chart-1)"`、`background: var(--board-chart-1)`）；写成 `0.0 0.0% 8.6%` 对 SVG `fill` 不合法，浏览器静默回退成纯黑（真机 computed fill = `rgb(0,0,0)`）。`--color-chart-*` 才是要裸三元组的（宿主用 `hsl(var(--color-chart-N))` 包）。两者格式不能互换。
21. **`html:not(.dark)` 门控会在深色写得像「漏做」**。深色是另一套完整主题，但**结构件**（编号块、斜线纹带这类与配色无关的）不该缺席；0.6.3 前它们整段只写浅色，深色下 counter 不递增、`::before` 不生成。判断标准：问「这件东西换成反色后还成立吗」，成立就是结构件，两套都写；描边、16%/18% 这类**浓度**才是按底色分档的。

21. **分区下拉的悬停是「整行强调色」，不是细线**。用户 12-02 明确要求整行变黄：行 `background: var(--ef-accent)`，行内 `svg/span/✓` 全部 `--ef-on-accent`（恒 `#161616`，不许 `--ef-ink`）。宿主的 `[data-modern-glide-highlight]` 在这个菜单里恒 `display:none`——它是 96×18 的文字区，留着会在整行黄上盖一块灰、露出半行。

## 改完怎么验

```bash
# 门禁（唯一入口）
bash <devkit>/gate.sh <本插件目录>
# 单测（devkit venv 里有 pytest，每次换 basetemp）
<devkit>/.venv/Scripts/python.exe -m pytest tests -q --basetemp=<临时新目录>
```

## 规矩表

| 规矩 | 由什么拦住 |
|---|---|
| 同一条皮肤规矩只留一处 | `test_no_edge_regressions...` 断言旧的「emerald→强调色」映射已删除 |
| 页签图标跟文字同色、黄穿在文字之下 | `test_no_edge_regressions...` 的 4 条断言，逐条做过变异验证 |
| 徽章不一刀切描边 | 同上（`[data-dashboard-badge]` 不得出现在描边清单里） |
| 强调色填充必须有边（浅色） | `test_accent_fills_have_edge_in_light` |
| 交差前跑门禁 + 附真机截图 | `gate.sh`；观感类问题机器判不了，只能交截图 |

## 两条规矩

- 提交被 `[pre-commit]` 体积钩子拒了（单文件 > 5000 token ≈ 20 KB），照报错把它按功能拆成几个文件，再 `git add` 重新提交；不要用 `--no-verify` 绕过。
- 写新函数、新规则、新常量之前，先在项目里搜有没有现成的（`et_variants.py` / `et_stylegate.py` 里大概率已经有）。

## 去哪看细节

- `docs/plugin-page-adaptation.md` —— 别人的插件页面怎么适配本主题（责任边界、两条路线、自检清单）。
- `docs/check_page_adaptation.py` —— 零依赖自检脚本，改适配判定逻辑先读它头部注释。
- `docs/examples/` —— 可抄的完整样例与守护用例模板。
- `CHANGELOG.md` —— 版本流水与每次修复的实测依据。
