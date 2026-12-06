/* Tap Keys - an on-screen pad for games that were written for a keyboard.
 *
 * The importer drops this file into a game folder and adds one script tag to the
 * game's page with a data-keys attribute, for example:
 *
 *     <script src="tap-keys.js" data-keys="Space,Enter,1"></script>
 *
 * It only appears on touch screens, and all it does is send the same keydown and
 * keyup events the game already listens for. Nothing in the game is changed.
 */
(function () {
  'use strict';

  var tag = document.currentScript;
  var extra = tag && tag.getAttribute('data-keys');
  extra = extra ? extra.split(',').map(function (s) { return s.trim(); }) : [];

  var touch = ('ontouchstart' in window) ||
    (window.matchMedia && window.matchMedia('(pointer:coarse)').matches);
  if (!touch) return;

  var CODES = {
    up: [38, 'ArrowUp'], down: [40, 'ArrowDown'],
    left: [37, 'ArrowLeft'], right: [39, 'ArrowRight'],
    Space: [32, ' '], Enter: [13, 'Enter'],
    '1': [49, '1'], '2': [50, '2'], '3': [51, '3'], '4': [52, '4'],
    '5': [53, '5'], '6': [54, '6'], '7': [55, '7'], '8': [56, '8'],
    '9': [57, '9'], '0': [48, '0'],
    a: [65, 'a'], d: [68, 'd'], w: [87, 'w'], s: [83, 's'],
    p: [80, 'p'], l: [76, 'l'],
    q: [81, 'q'], e: [69, 'e'], z: [90, 'z'], x: [88, 'x']
  };

  var root = document.createElement('div');
  root.setAttribute('aria-hidden', 'false');
  root.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:99999;' +
    'display:flex;justify-content:space-between;align-items:flex-end;' +
    'padding:10px 12px calc(10px + env(safe-area-inset-bottom));pointer-events:none';

  function button(label, key, size) {
    var b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', key);
    b.textContent = label;
    var px = size || 54;
    b.style.cssText = 'pointer-events:auto;width:' + px + 'px;height:' + px + 'px;' +
      'border-radius:16px;color:#0b0d12;font:700 20px/1 system-ui,sans-serif;' +
      'border:1px solid rgba(0,0,0,.15);box-shadow:0 4px 14px rgba(0,0,0,.28);' +
      'background:rgba(255,255,255,.82);-webkit-tap-highlight-color:transparent;' +
      'touch-action:none;user-select:none;display:flex;align-items:center;justify-content:center';
    var code = CODES[key] || [0, key];
    var held = false;

    function send(kind) {
      var ev = new KeyboardEvent(kind, {
        key: code[1], code: key === 'Space' ? 'Space' : undefined,
        keyCode: code[0], which: code[0], bubbles: true, cancelable: true
      });
      // keyCode is read-only on a real KeyboardEvent; the games in this arcade all
      // read it, so it is defined on the event instance as well.
      try {
        Object.defineProperty(ev, 'keyCode', { get: function () { return code[0]; } });
        Object.defineProperty(ev, 'which', { get: function () { return code[0]; } });
      } catch (e) {}
      (document.activeElement && document.activeElement.blur) &&
        document.activeElement.blur();
      window.dispatchEvent(ev);
      document.dispatchEvent(ev);
    }

    function down(ev) {
      ev.preventDefault();
      if (held) return;
      held = true;
      b.style.background = 'rgba(140,220,255,.92)';
      send('keydown');
    }
    function up(ev) {
      ev.preventDefault();
      if (!held) return;
      held = false;
      b.style.background = 'rgba(255,255,255,.82)';
      send('keyup');
    }

    b.addEventListener('touchstart', down, { passive: false });
    b.addEventListener('touchend', up, { passive: false });
    b.addEventListener('touchcancel', up, { passive: false });
    b.addEventListener('mousedown', down);
    b.addEventListener('mouseup', up);
    b.addEventListener('mouseleave', function () { if (held) up({ preventDefault: function () {} }); });
    return b;
  }

  var pad = document.createElement('div');
  pad.style.cssText = 'display:grid;grid-template-columns:repeat(3,' +
    'var(--tk,54px));grid-template-rows:repeat(2,var(--tk,54px));gap:6px;pointer-events:none';
  pad.innerHTML = '';
  var empty = document.createElement('span');
  pad.appendChild(empty);
  pad.appendChild(button('\u25b2', 'up'));
  pad.appendChild(document.createElement('span'));
  pad.appendChild(button('\u25c0', 'left'));
  pad.appendChild(button('\u25bc', 'down'));
  pad.appendChild(button('\u25b6', 'right'));

  var act = document.createElement('div');
  act.style.cssText = 'display:flex;gap:8px;align-items:flex-end;pointer-events:none';
  var labels = { Space: 'FIRE', Enter: 'START', '1': '1', '2': '2', '3': '3', '4': '4' };
  extra.forEach(function (k) {
    act.appendChild(button(labels[k] || k.toUpperCase(), k, k === 'Space' ? 66 : 54));
  });

  root.appendChild(pad);
  root.appendChild(act);
  document.body.appendChild(root);

  // The pad sits over the bottom of the game; the game's own page gets a little
  // space back by scrolling its frame instead of hiding the last rows of play.
  var style = document.createElement('style');
  style.textContent = '@media (pointer:coarse){canvas{max-height:calc(100dvh - 132px)!important}}';
  document.head.appendChild(style);

  // Phone fit: the pad must never be wider than the screen.
  (function () {
    var fit = document.createElement('style');
    fit.textContent = [
      '@media (max-width: 460px) {',
      '  div[style*="z-index:99999"] { padding: 6px 8px calc(8px + env(safe-area-inset-bottom)) !important; }',
      '  div[style*="z-index:99999"] > div:last-child { flex-wrap: wrap; justify-content: flex-end; gap: 6px !important; max-width: 100vw; }',
      '  div[style*="z-index:99999"] button { width: 46px !important; height: 46px !important; font-size: 17px !important; }',
      '  div[style*="z-index:99999"] button[aria-label="Space"] { width: 58px !important; }',
      '}',
      '@media (pointer:coarse) { canvas { max-height: calc(100dvh - 150px) !important; } }'
    ].join('\n');
    document.head.appendChild(fit);
  })();
})();
