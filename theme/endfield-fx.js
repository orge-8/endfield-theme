/* endfield-fx.js — 终末地主题的操作反馈层（L2 注入，随 <script id="endfield-theme-fx"> 进 index.html）。
 *
 * 只做「操作之后」的反馈，不做展示页语法（乱码落定/指针视差/分段圆盘一律不进后台）：
 *   1. flashDone   保存成功 → 黄色穿按钮一次 + 标签「保存」临时变「已保存」1200ms
 *   2. removeRow   表格删行 → 下方行 200ms snap 补位（FLIP，几何在 pointerdown 冻结）
 *   3. toast 增强  提示条被 React 直接卸载时，克隆一份补完向右擦出 160ms（CSS 进出已覆盖，这里兜底）
 *   4. 深浅揭幕    统一接管所有深浅切换入口（侧边栏按钮 / 外观页分段控件 / auth 页按钮），
 *                  View Transitions 圆形揭幕，机械曲线，时长按半径算（240–600ms，
 *                  恒定约 3000 像素/秒）。官方侧边栏自带的 500ms
 *                  ease-in-out 软曲线被本层替代（WAAPI 优先级高于 CSS，无法只压曲线）。
 *   5. comeRows    列表逐行亮起：只给挂载时在视口内的行打标记（data-ef-come + --i），
 *                  视口外的行直接显示（不做滚动触发入场）。CSS 只认标记，
 *                  挂载（开页 / 翻页 / 筛选）时由本层在插入 DOM 的微任务里同步判定。
 *
 * 静止条件（任一满足即全部不动）：
 *   - prefers-reduced-motion: reduce
 *   - html[data-ef-motion='calm']（动效变体：去入场，保留回应/退出——JS 反馈属入场类，一并静止）
 *   - html[data-dashboard-style] 为 millennium / future-retro（官方风格让位）
 *   - html.no-animations（官方「禁用动画」开关）
 *   - Edge 浏览器（官方已知 View Transitions 显示异常，跟随官方回退）
 *
 * 安全边界：不改 React 管理的 DOM 结构（文案替换只动文本节点并按时还原；
 * 删行补位只读几何 + WAAPI transform；toast 克隆体 aria-hidden + data-ef-ghost 不进读屏、
 * 不被本层二次识别）。
 */
(function () {
  'use strict';

  var html = document.documentElement;
  var MECH = 'cubic-bezier(0.7, 0, 0.2, 1)';
  var SNAP = 'cubic-bezier(0.16, 1, 0.3, 1)';
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  var EDGE = /\bEdg(?:e|A|iOS)?\//.test(navigator.userAgent);

  function yielded() {
    var s = html.dataset.dashboardStyle;
    return s === 'millennium' || s === 'future-retro';
  }
  function still() {
    return reduced.matches || html.dataset.efMotion === 'calm' ||
      yielded() || html.classList.contains('no-animations');
  }
  function canReveal() {
    return !still() && !EDGE && typeof document.startViewTransition === 'function';
  }

  /* ---------- 1. 完成黄穿按钮 ---------- */

  /* 找按钮里最后一个非空文本节点（「保存」按钮 = svg + 文本节点）。
     只动文本节点，svg 图标与 React 结构不受影响。 */
  function lastTextNode(el) {
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    var last = null;
    while (walker.nextNode()) {
      if (walker.currentNode.data.trim()) last = walker.currentNode;
    }
    return last;
  }

  function flashDone(btn) {
    if (still() || !btn || btn.dataset.efDone === '1') return;
    btn.dataset.efDone = '1';
    btn.classList.remove('ef-is-done');
    void btn.offsetWidth; /* 重启动画 */
    btn.classList.add('ef-is-done');
    setTimeout(function () {
      btn.classList.remove('ef-is-done');
      delete btn.dataset.efDone;
    }, 650);
    var node = lastTextNode(btn);
    if (node && /保存/.test(node.data) && !/已保存/.test(node.data)) {
      var was = node.data;
      node.data = was.replace('保存', '已保存');
      setTimeout(function () {
        if (node.isConnected && node.data !== was) node.data = was;
      }, 1200);
    }
  }

  /* 保存成功信号 = 非 destructive 的「配置已保存」提示条出现。
     此时 handleSave 的 finally 已把 saving 置回 false，按钮已重渲染为稳定态。 */
  function onSaveToast(toast) {
    if (toast.classList.contains('destructive')) return;
    var title = toast.querySelector('[data-dashboard-toast-title="true"]');
    if (!title || title.textContent.indexOf('配置已保存') < 0) return;
    var btns = document.querySelectorAll('button.dashboard-button--default');
    for (var i = 0; i < btns.length; i++) {
      if (/保存/.test(btns[i].textContent) && !btns[i].disabled) flashDone(btns[i]);
    }
  }

  /* ---------- 2. 提示条卸载兜底：克隆擦出 ---------- */

  /* Radix 受控 toast 关闭时直接卸载，data-state='closed' 的 CSS 擦出经常来不及播。
     这里在节点被移除的瞬间克隆一份（aria-hidden + data-ef-ghost，不进读屏、
     不被本层二次识别），原位补完 160ms 擦出。
     若节点带着 closed 状态离开（CSS 已在播），不重复克隆。 */
  function ghostWipeOut(node) {
    if (still()) return;
    var parent = node.parentNode;
    if (!parent || node.dataset.state === 'closed') return;
    var rect = node.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    var ghost = node.cloneNode(true);
    ghost.removeAttribute('id');
    ghost.setAttribute('aria-hidden', 'true');
    ghost.dataset.efGhost = '1';
    ghost.style.cssText = 'position:fixed;margin:0;pointer-events:none;z-index:99;' +
      'left:' + rect.left + 'px;top:' + rect.top + 'px;' +
      'width:' + rect.width + 'px;height:' + rect.height + 'px;';
    document.body.appendChild(ghost);
    var anim = ghost.animate(
      [{ clipPath: 'inset(0 -2% 0 0)' }, { clipPath: 'inset(0 0 0 100%)' }],
      { duration: 160, easing: MECH, fill: 'forwards' }
    );
    anim.onfinish = function () { ghost.remove(); };
    setTimeout(function () { if (ghost.isConnected) ghost.remove(); }, 400);
  }

  /* ---------- 3. 删行：下方行 FLIP 补位 ---------- */

  /* React 删行是同步移除，MutationObserver 回调运行时布局已重算，
     兄弟行几何读出来已是新值——所以几何必须在删除前冻结。
     方案：pointerdown 捕获阶段，若点击落在表格行内（删除按钮所在行），
     冻结该行所有后续兄弟行的 top；删除发生后（childList 移除 TR）
     用冻结值做 FLIP：translateY(旧-新) → none，200ms snap。
     键盘激活删除按钮时 pointerdown 不触发——补 keydown(Enter/Space) 冻结。
     全程只读几何 + WAAPI transform，不碰 React 的 DOM 结构。 */
  var frozenRows = null; /* {tbody, rows: [[el, top], ...]} */

  function freezeFromRow(row) {
    if (still() || !row || !row.parentNode) return;
    var siblings = [];
    for (var n = row.nextElementSibling; n; n = n.nextElementSibling) {
      siblings.push([n, n.getBoundingClientRect().top]);
    }
    frozenRows = siblings.length ? { tbody: row.parentNode, rows: siblings } : null;
  }

  function rowOf(el) {
    var tr = el.closest && el.closest('tr');
    if (!tr) return null;
    var p = tr.parentNode;
    return (p && (p.tagName === 'TBODY' || p.tagName === 'TABLE')) ? tr : null;
  }

  document.addEventListener('pointerdown', function (e) {
    var tr = e.target && rowOf(e.target);
    if (tr) freezeFromRow(tr);
  }, { capture: true, passive: true });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    var tr = e.target && rowOf(e.target);
    if (tr) freezeFromRow(tr);
  }, { capture: true });

  function flipFrozen(tbody) {
    if (!frozenRows || frozenRows.tbody !== tbody) return;
    var rows = frozenRows.rows;
    frozenRows = null;
    if (still()) return;
    requestAnimationFrame(function () {
      for (var i = 0; i < rows.length; i++) {
        var el = rows[i][0], oldTop = rows[i][1];
        if (!el.isConnected) continue;
        var dy = oldTop - el.getBoundingClientRect().top;
        if (dy > 0.5) {
          el.animate(
            [{ transform: 'translateY(' + dy + 'px)' }, { transform: 'none' }],
            { duration: 200, easing: SNAP }
          );
        }
      }
    });
  }

  /* ---------- 4. 深浅切换揭幕（统一接管） ---------- */

  /* 三个入口：
     a. 侧边栏按钮（ObservationSidebar）：aria-label「切换到浅色/深色模式」等四语，
        官方自带 startViewTransition(500ms ease-in-out)——本层拦下原 click，
        用自己的 MECH 揭幕替代（软曲线违反机械语法），时长按半径算 240–600ms。
     b. 外观页 SegmentedControl（aria-label「主题模式」等四语）：官方裸切，补揭幕。
     c. auth 页按钮：aria-label 同 a，官方裸切，补揭幕。
     实现：click 捕获阶段拦下原事件 → startViewTransition 回调里派发替代 click
     → React 状态更新落在快照窗口内。替代 click 带 efReveal 标记，放行不二次拦截。
     静止/Edge/无 API 时放行原生流程（侧边栏回官方过渡，其余裸切）。 */

  function revealWrap(x, y, apply) {
    var r = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
    /* 时长按半径算：圆越大跑得越久，速度恒定约 3000 像素/秒，夹在 240–600ms。
       0.6.1 由固定 420ms 改为此式（skill motion.md 的 themeReveal：min 240 / max 600 /
       pxPerMs 3）。观感变化：从屏幕角落点揭幕时半径大，时长拉长到 600ms；
       从中间点则约 370ms。 */
    var dur = Math.max(240, Math.min(600, r / 3));
    html.classList.add('ef-theming');
    var t;
    try {
      t = document.startViewTransition(apply);
    } catch (e) {
      html.classList.remove('ef-theming');
      apply();
      return;
    }
    t.ready.then(function () {
      html.animate(
        { clipPath: ['circle(0px at ' + x + 'px ' + y + 'px)', 'circle(' + r + 'px at ' + x + 'px ' + y + 'px)'] },
        { duration: dur, easing: MECH, pseudoElement: '::view-transition-new(root)' }
      );
    }).catch(function () {});
    t.finished.finally(function () {
      html.classList.remove('ef-theming');
    });
  }

  /* 深浅切换按钮：aria-label 四语（header 与 auth 共用同一组文案） */
  var THEME_BTN_LABEL = /切换到(浅色|深色)模式|switch to (light|dark) mode|(ライト|ダーク)モードに切り替える|(라이트|다크) 모드로 전환/i;
  /* 主题模式分段控件：aria-label 四语 */
  var THEME_MODE_LABEL = /主题模式|theme\s*mode|テーマモード|테마\s*모드/i;

  function themeToggleOf(target) {
    if (!target || !target.closest) return null;
    /* a/c：独立按钮（侧边栏 / auth） */
    var btn = target.closest('button[aria-label]');
    if (btn && THEME_BTN_LABEL.test(btn.getAttribute('aria-label') || '')) {
      return { el: btn, kind: 'toggle' };
    }
    /* b：外观页分段控件里的选项按钮 */
    var item = target.closest('[data-dashboard-segmented-control="true"] button');
    if (item) {
      var group = item.closest('[data-dashboard-segmented-control="true"]');
      var label = (group && group.getAttribute('aria-label')) || '';
      if (THEME_MODE_LABEL.test(label)) return { el: item, kind: 'segment' };
    }
    return null;
  }

  document.addEventListener('click', function (e) {
    var hit = themeToggleOf(e.target);
    if (!hit) return;
    var item = hit.el;
    if (item.dataset.efReveal === '1') return; /* 替代 click，放行给 React */
    if (hit.kind === 'segment') {
      /* 已选中的项再点不会翻转，无需过渡。
         SegmentedControl 的 Button 带 aria-pressed；radix RadioGroup.Item
         asChild 会把 data-state / aria-checked 合并到同一 button 上。 */
      if (item.getAttribute('aria-pressed') === 'true' ||
          item.getAttribute('aria-checked') === 'true' ||
          item.dataset.state === 'checked') return;
    }
    if (!canReveal()) return; /* 静止/Edge/无 API：放行原生流程 */
    var x = e.clientX, y = e.clientY;
    if (!x && !y) { /* 键盘激活：从控件中心展开 */
      var box = item.getBoundingClientRect();
      x = box.left + box.width / 2;
      y = box.top + box.height / 2;
    }
    item.dataset.efReveal = '1';
    setTimeout(function () { delete item.dataset.efReveal; }, 600);
    e.stopPropagation(); /* 原事件不进 React（root 监听器收不到） */
    e.preventDefault();
    revealWrap(x, y, function () {
      item.dispatchEvent(new MouseEvent('click', {
        bubbles: true, cancelable: true, clientX: x, clientY: y
      }));
    });
  }, { capture: true });

  /* ---------- 5. 列表逐行亮起：只给挂载时在视口内的行 ---------- */

  /* skill motion.md：屏幕里看得见的记录行逐行亮起，看不见的不等它、滚到时直接显示。
     纯 CSS 不知道视口，之前用 :nth-child(-n+8) 近似 → 真机长列表只有前 8 条会亮。
     现在在行刚插入 DOM 的同一微任务里（尚未绘制，不会先闪一帧）量一次几何：
       - 视口内且可见尺寸（rect 非零）的行 → data-ef-come + --i，延迟 = --i * 38ms；
         同一父容器里按可见顺序 0,1,2…；第 19 条起封顶 i=17，
         末条 17*38 + 320 = 966ms ≤ sequenceMax 1000ms；
       - 视口外的行不打标记，之后滚进来也是直接显示（不做滚动触发入场）。
     静止条件（calm / 减少动效 / 让位 / no-animations）整段跳过；
     CSS 的 calm 规则仍兜底压掉已有标记。播完摘掉标记与 --i，DOM 保持干净。 */
  var COME_MAX_I = 17;

  function isListRow(el) {
    if (!el || el.nodeType !== 1) return false;
    if (el.dataset && el.dataset.dashboardListItem === 'true') return true;
    if (el.tagName === 'TR') {
      var p = el.parentNode;
      if (!p || (p.tagName !== 'TBODY' && p.tagName !== 'TABLE')) return false;
      var tbl = el.closest && el.closest('table');
      return !tbl || tbl.getAttribute('role') !== 'grid';
    }
    return false;
  }

  function collectRows(root, out) {
    if (!root || root.nodeType !== 1) return;
    if (isListRow(root)) { out.push(root); return; }
    if (!root.querySelectorAll) return;
    var list = root.querySelectorAll('tbody tr, [data-dashboard-list-item="true"]');
    for (var i = 0; i < list.length; i++) {
      if (isListRow(list[i])) out.push(list[i]);
    }
  }

  function markComeRows(roots) {
    if (still() || !roots || !roots.length) return;
    var rows = [];
    for (var r = 0; r < roots.length; r++) collectRows(roots[r], rows);
    if (!rows.length) return;
    var vw = window.innerWidth || document.documentElement.clientWidth;
    var vh = window.innerHeight || document.documentElement.clientHeight;
    /* 先批量读几何（不写样式，避免逐行强制回流） */
    var vis = [];
    var seen = new Set();
    for (var i = 0; i < rows.length; i++) {
      var el = rows[i];
      if (seen.has(el) || el.dataset.efCome === 'true') continue;
      seen.add(el);
      var b = el.getBoundingClientRect();
      if (b.width > 0 && b.height > 0 &&
          b.bottom > 0 && b.top < vh && b.right > 0 && b.left < vw) {
        vis.push(el);
      }
    }
    if (!vis.length) return;
    /* 再批量写：同一父容器内按可见顺序递增 --i */
    var counts = new Map();
    var touched = [];
    var maxI = 0;
    for (var j = 0; j < vis.length; j++) {
      var node = vis[j];
      var parent = node.parentElement;
      var n = counts.get(parent) || 0;
      counts.set(parent, n + 1);
      var idx = Math.min(n, COME_MAX_I);
      if (idx > maxI) maxI = idx;
      node.style.setProperty('--i', String(idx));
      node.dataset.efCome = 'true';
      touched.push(node);
    }
    setTimeout(function () {
      for (var t = 0; t < touched.length; t++) {
        var row = touched[t];
        if (!row.isConnected) continue;
        row.removeAttribute('data-ef-come');
        row.style.removeProperty('--i');
      }
    }, maxI * 38 + 320 + 80);
  }

  /* ---------- 总观察器：toast / 删行 / 列表逐行 ---------- */

  var bodyMO = new MutationObserver(function (muts) {
    var addedEls = [];
    for (var i = 0; i < muts.length; i++) {
      var m = muts[i];
      var added = m.addedNodes, removed = m.removedNodes;
      for (var j = 0; j < added.length; j++) {
        var a = added[j];
        if (a.nodeType !== 1 || a.dataset.efGhost === '1') continue;
        addedEls.push(a);
        if (a.matches && a.matches('[data-dashboard-toast="true"]')) onSaveToast(a);
        else if (a.querySelectorAll) {
          var ts = a.querySelectorAll('[data-dashboard-toast="true"]:not([data-ef-ghost])');
          for (var k = 0; k < ts.length; k++) onSaveToast(ts[k]);
        }
      }
      for (var j2 = 0; j2 < removed.length; j2++) {
        var r = removed[j2];
        if (r.nodeType !== 1 || r.dataset.efGhost === '1') continue;
        if (r.matches && r.matches('[data-dashboard-toast="true"]')) {
          ghostWipeOut(r);
        } else if (r.tagName === 'TR' && r.parentNode &&
                   (r.parentNode.tagName === 'TBODY' || r.parentNode.tagName === 'TABLE')) {
          flipFrozen(r.parentNode);
        }
      }
    }
    if (addedEls.length) markComeRows(addedEls);
  });

  function start() {
    bodyMO.observe(document.body, { childList: true, subtree: true });
    /* 脚本晚于首屏内容执行时，存量行也补判一次 */
    markComeRows([document.body]);
  }
  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start);

  /* 卸载钩子：整页刷新前断开观察器，避免幽灵回调 */
  window.addEventListener('pagehide', function () {
    bodyMO.disconnect();
  });
})();