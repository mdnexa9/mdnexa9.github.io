(function () {
  'use strict';

  var wordEl = document.getElementById('word');
  var hintEl = document.getElementById('hint');
  var keysEl = document.getElementById('keys');
  var msgEl = document.getElementById('msg');
  var scoreEl = document.getElementById('score');
  var livesEl = document.getElementById('lives');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovTitle = document.getElementById('ovTitle');
  var ovScore = document.getElementById('ovScore');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:kalima';
  var MAX_LIVES = 6;

  var WORDS = [
    { w: '\u0645\u0643\u062a\u0628\u0629', h: '\u0645\u0643\u0627\u0646 \u0645\u0644\u064a\u0621 \u0628\u0627\u0644\u0643\u062a\u0628' },
    { w: '\u0645\u062f\u0631\u0633\u0629', h: '\u0645\u0643\u0627\u0646 \u064a\u062a\u0639\u0644\u0645 \u0641\u064a\u0647 \u0627\u0644\u0623\u0637\u0641\u0627\u0644' },
    { w: '\u062d\u0627\u0633\u0648\u0628', h: '\u0622\u0644\u0629 \u0646\u0633\u062a\u062e\u062f\u0645\u0647\u0627 \u0644\u0644\u0639\u0645\u0644 \u0648\u0627\u0644\u0644\u0639\u0628' },
    { w: '\u0645\u0641\u062a\u0627\u062d', h: '\u0646\u0641\u062a\u062d \u0628\u0647 \u0627\u0644\u0623\u0628\u0648\u0627\u0628' },
    { w: '\u0642\u0637\u0627\u0631', h: '\u064a\u0633\u064a\u0631 \u0639\u0644\u0649 \u0627\u0644\u0642\u0636\u0628\u0627\u0646' },
    { w: '\u0635\u062d\u0631\u0627\u0621', h: '\u0631\u0645\u0627\u0644 \u0648\u0627\u0633\u0639\u0629 \u0648\u0642\u0644\u064a\u0644\u0629 \u0627\u0644\u0645\u0627\u0621' },
    { w: '\u0646\u062c\u0645\u0629', h: '\u062a\u0644\u0645\u0639 \u0641\u064a \u0633\u0645\u0627\u0621 \u0627\u0644\u0644\u064a\u0644' },
    { w: '\u0643\u062a\u0627\u0628', h: '\u0646\u0642\u0631\u0623 \u0641\u064a\u0647' },
    { w: '\u0647\u0627\u062a\u0641', h: '\u0646\u062a\u0643\u0644\u0645 \u0628\u0647 \u0639\u0646 \u0628\u0639\u062f' },
    { w: '\u0645\u0637\u0628\u062e', h: '\u0646\u0637\u0628\u062e \u0641\u064a\u0647' },
    { w: '\u0633\u064a\u0627\u0631\u0629', h: '\u062a\u0633\u064a\u0631 \u0639\u0644\u0649 \u0627\u0644\u0637\u0631\u064a\u0642' },
    { w: '\u0645\u0637\u0631', h: '\u064a\u0646\u0632\u0644 \u0645\u0646 \u0627\u0644\u0633\u062d\u0627\u0628' },
    { w: '\u062c\u0628\u0644', h: '\u0645\u0631\u062a\u0641\u0639 \u062c\u062f\u064b\u0627 \u0645\u0646 \u0627\u0644\u0623\u0631\u0636' },
    { w: '\u0639\u0633\u0644', h: '\u062d\u0644\u0648 \u064a\u0646\u062a\u062c\u0647 \u0627\u0644\u0646\u062d\u0644' },
    { w: '\u0641\u064a\u0644', h: '\u062d\u064a\u0648\u0627\u0646 \u0636\u062e\u0645 \u0644\u0647 \u062e\u0631\u0637\u0648\u0645' },
    { w: '\u0642\u0644\u0645', h: '\u0646\u0643\u062a\u0628 \u0628\u0647' },
    { w: '\u0628\u062d\u0631', h: '\u0645\u0627\u0621 \u0648\u0627\u0633\u0639 \u0645\u0627\u0644\u062d' },
    { w: '\u0642\u0645\u0631', h: '\u064a\u0636\u064a\u0621 \u0641\u064a \u0627\u0644\u0644\u064a\u0644' },
    { w: '\u0645\u0644\u0639\u0628', h: '\u0645\u0643\u0627\u0646 \u0644\u0645\u0645\u0627\u0631\u0633\u0629 \u0627\u0644\u0631\u064a\u0627\u0636\u0629' },
    { w: '\u062a\u0641\u0627\u062d\u0629', h: '\u0641\u0627\u0643\u0647\u0629 \u062d\u0645\u0631\u0627\u0621' }
  ];

  var LETTERS = '\u0627\u0628\u062a\u062b\u062c\u062d\u062e\u062f\u0630\u0631\u0632\u0633\u0634\u0635\u0636\u0637\u0638\u0639\u063a\u0641\u0642\u0643\u0644\u0645\u0646\u0647\u0648\u064a\u0629'.split('');

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var pool = [], cur = null, guessed = {}, lives = MAX_LIVES, score = 0, locked = false;

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = (Math.random() * (i + 1)) | 0;
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function buildKeys() {
    keysEl.innerHTML = '';
    LETTERS.forEach(function (ch) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'kkey';
      b.textContent = ch;
      b.setAttribute('data-ch', ch);
      b.addEventListener('click', function () { guess(ch); });
      keysEl.appendChild(b);
    });
  }

  function paintKeys() {
    [].slice.call(keysEl.children).forEach(function (b) {
      var ch = b.getAttribute('data-ch');
      b.classList.toggle('used', !!guessed[ch]);
      b.classList.toggle('bad', guessed[ch] === 2);
    });
  }

  function paintWord() {
    wordEl.innerHTML = '';
    for (var i = 0; i < cur.w.length; i++) {
      var ch = cur.w[i];
      var d = document.createElement('span');
      d.className = 'wcell';
      var known = guessed[ch] === 1;
      d.textContent = known ? ch : '\u2022';
      if (known) d.classList.add('on');
      wordEl.appendChild(d);
    }
  }

  function nextWord() {
    if (!pool.length) pool = shuffle(WORDS.slice());
    cur = pool.pop();
    guessed = {};
    locked = false;
    hintEl.textContent = cur.h;
    msgEl.textContent = '\u0627\u062e\u062a\u0631 \u062d\u0631\u0641\u064b\u0627 \u0648\u0627\u062d\u062f\u064b\u0627. \u0639\u0646\u062f\u0643 ' + lives + ' \u0645\u062d\u0627\u0648\u0644\u0627\u062a \u062e\u0627\u0637\u0626\u0629.';
    paintWord();
    paintKeys();
  }

  function guess(ch) {
    if (locked || guessed[ch]) return;
    if (cur.w.indexOf(ch) >= 0) {
      guessed[ch] = 1;
      paintWord();
      paintKeys();
      if (cur.w.split('').every(function (c) { return guessed[c] === 1; })) {
        var gained = 10 + lives * 2;
        score += gained;
        scoreEl.textContent = score;
        msgEl.textContent = '\u0623\u062d\u0633\u0646\u062a! \u0627\u0644\u0643\u0644\u0645\u0629: ' + cur.w + ' (+' + gained + ')';
        locked = true;
        setTimeout(nextWord, 1200);
      }
    } else {
      guessed[ch] = 2;
      lives -= 1;
      livesEl.textContent = lives;
      paintKeys();
      if (lives <= 0) return lose();
      msgEl.textContent = '\u0644\u0627 \u064a\u0648\u062c\u062f \u062d\u0631\u0641 \u00ab' + ch + '\u00bb \u2014 \u0628\u0642\u064a \u0644\u0643 ' + lives + ' \u0645\u062d\u0627\u0648\u0644\u0627\u062a.';
    }
  }

  function lose() {
    locked = true;
    ovTitle.textContent = '\u0627\u0646\u062a\u0647\u062a \u0627\u0644\u0644\u0639\u0628\u0629';
    ovScore.textContent = score;
    ovNote.textContent = '\u0639\u062f\u062f \u0627\u0644\u0643\u0644\u0645\u0627\u062a: ' + Math.floor(score / 10);
    ov.classList.remove('hide');
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
  }

  function reset() {
    lives = MAX_LIVES;
    score = 0;
    livesEl.textContent = lives;
    scoreEl.textContent = '0';
    ov.classList.add('hide');
    pool = shuffle(WORDS.slice());
    nextWord();
  }

  again.addEventListener('click', reset);
  buildKeys();
  reset();
})();
