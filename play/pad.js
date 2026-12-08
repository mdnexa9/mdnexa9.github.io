/* Touch pad for games that were written for a keyboard.
 *
 *     <script src="/play/pad.js" data-keys="ArrowLeft,ArrowRight,Space"></script>
 *
 * It only appears on touch screens. It sends the same keydown/keyup events the
 * game already listens for, into the game's own document (the play page's
 * iframe) or into this page for the games that draw inline. Nothing in the game
 * is changed, and the pad can be folded away with the handle at its edge.
 */
(function () {
  'use strict';

  var tag = document.currentScript;
  var keys = (tag && tag.getAttribute('data-keys') || '').split(',')
    .map(function (s) { return s.trim(); }).filter(Boolean);
  if (!keys.length) return;

  var coarse = ('ontouchstart' in window) ||
    (window.matchMedia && window.matchMedia('(pointer:coarse)').matches);
  if (!coarse) return;

  var MAP = {
    up: ['ArrowUp', 38], down: ['ArrowDown', 40], left: ['ArrowLeft', 37], right: ['ArrowRight', 39],
    ArrowUp: ['ArrowUp', 38], ArrowDown: ['ArrowDown', 40], ArrowLeft: ['ArrowLeft', 37], ArrowRight: ['ArrowRight', 39],
    Space: [' ', 32], Enter: ['Enter', 13],
    a: ['a', 65], d: ['d', 68], w: ['w', 87], s: ['s', 83],
    '1': ['1', 49], '2': ['2', 50], '3': ['3', 51], '4': ['4', 52]
  };

  function gameWindow() {
    var f = document.querySelector('.pstage iframe');
    try { if (f && f.contentWindow && f.contentDocument) return f.contentWindow; } catch (e) {}
    return window;
  }

  function fire(kind, name) {
    var m = MAP[name] || [name, name.length === 1 ? name.toUpperCase().charCodeAt(0) : 0];
    var w = gameWindow();
    try {
      var d = w.document || document;
      var ev = new KeyboardEvent(kind, {
        key: m[0], code: name === 'Space' ? 'Space' : undefined,
        keyCode: m[1], which: m[1], bubbles: true, cancelable: true
      });
      try { Object.defineProperty(ev, 'keyCode', { get: function () { return m[1]; } }); } catch (e) {}
      (d.activeElement || d.body || d).dispatchEvent(ev);
      if (w !== window) w.dispatchEvent(ev);
    } catch (e) {}
  }

  var root = document.createElement('div');
  root.setAttribute('aria-hidden', 'false');
  root.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:9999;display:flex;' +
    'justify-content:space-between;align-items:flex-end;padding:8px 10px calc(8px + env(safe-area-inset-bottom));' +
    'pointer-events:none;font:0/0 a';

  function key(name, label) {
    var b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', name);
    b.textContent = label || '';
    b.style.cssText = 'pointer-events:auto;width:52px;height:52px;border-radius:14px;margin:3px;' +
      'border:1px solid rgba(255,255,255,.22);background:rgba(12,12,26,.55);color:#fff;' +
      'font:700 19px/1 system-ui,sans-serif;display:flex;align-items:center;justify-content:center;' +
      '-webkit-tap-highlight-color:transparent;touch-action:none;user-select:none;backdrop-filter:blur(4px)';
    function down(e) { e.preventDefault(); fire('keydown', name); b.style.background = 'rgba(120,140,255,.55)'; }
    function up(e) { if (e) e.preventDefault(); fire('keyup', name); b.style.background = 'rgba(12,12,26,.55)'; }
    b.addEventListener('touchstart', down, { passive: false });
    b.addEventListener('touchend', up, { passive: false });
    b.addEventListener('touchcancel', up, { passive: false });
    b.addEventListener('mousedown', down);
    b.addEventListener('mouseup', up);
    b.addEventListener('mouseleave', function () { up(); });
    return b;
  }

  var has = function (k) { return keys.indexOf(k) !== -1; };
  var dpad = document.createElement('div');
  dpad.style.cssText = 'display:grid;grid-template-columns:repeat(3,58px);grid-template-rows:repeat(3,58px);pointer-events:none';
  function put(row, col, node) {
    var c = document.createElement('div');
    c.style.cssText = 'grid-row:' + row + ';grid-column:' + col + ';display:flex;align-items:center;justify-content:center';
    if (node) c.appendChild(node);
    dpad.appendChild(c);
  }
  if (has('up') || has('ArrowUp')) put(1, 2, key('ArrowUp', '▲'));
  if (has('left') || has('ArrowLeft')) put(2, 1, key('ArrowLeft', '◀'));
  if (has('down') || has('ArrowDown')) put(2, 2, key('ArrowDown', '▼'));
  if (has('right') || has('ArrowRight')) put(2, 3, key('ArrowRight', '▶'));
  if (has('w')) put(1, 2, key('w', 'W'));
  if (has('a')) put(2, 1, key('a', 'A'));
  if (has('s')) put(2, 2, key('s', 'S'));
  if (has('d')) put(2, 3, key('d', 'D'));

  var acts = document.createElement('div');
  acts.style.cssText = 'display:flex;align-items:flex-end;gap:2px;pointer-events:none';
  ['Space', 'Enter', '1', '2', '3', '4'].forEach(function (k) {
    if (has(k)) acts.appendChild(key(k, k === 'Space' ? '⤒' : k));
  });

  root.appendChild(dpad);
  root.appendChild(acts);
  document.body.appendChild(root);
})();
