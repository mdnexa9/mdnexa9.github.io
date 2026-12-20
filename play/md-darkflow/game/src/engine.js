import { AudioEngine } from './audio.js';
import {
  DIRS,
  MAX_LEVEL,
  dailyChallengeInfo,
  generateDailyChallenge,
  utcDayKey,
  exitSteps,
  firstBlocker,
  freeArrows,
  generateLevel,
  headOf,
  keyOf,
  stageForLevel,
} from './logic.js';
import { MAX_HEARTS, MAX_HINTS, dailyStreak, loadSave, recordDailyDone, recordStars, starsForErrors, writeSave } from './progress.js';
import { applyDocument, language, onLanguageChange, setLanguage, t } from './i18n.js';

/* ------------------------------ small helpers ------------------------------ */

const clamp = (value, lo, hi) => Math.max(lo, Math.min(hi, value));
/** Smooth start, accelerate, settle — no jump in position or speed. */
const easeInOutCubic = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const smoothstep = (t) => t * t * (3 - 2 * t);
/** Launch curve: the stroke gains speed the whole way out and never
    settles — an arrow leaves the frame, it doesn't park in mid-air. */
const launchEase = (t) => Math.pow(t, 1.75);

/* Per-frame budget for the cached board layer, in device pixels (≈2400² at
   the widest). Every stage — calm, dense or the daily picture — stays under
   this, so one board's frame cost never outgrows another's on a high-DPR
   phone, where the extra supersampling used to hurt exactly the stages with
   the fattest strokes. */
const LAYER_PIXEL_BUDGET = 5_850_000;
/** Widest halo border the cached layer reserves around the board corner. */
const LAYER_MARGIN_MAX = 48;

/** Time at which an eased flight reaches `ratio` of its distance. */
function timeAtRatio(ratio, ease = easeInOutCubic) {
  let lo = 0;
  let hi = 1;
  for (let i = 0; i < 24; i += 1) {
    const mid = (lo + hi) / 2;
    if (ease(mid) < ratio) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}

const easeOutBack = (t) => {
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};

/** Point at a given arc length along a polyline. */
function pointAtArc(path, segs, arc) {
  const last = segs.length - 1;
  const target = clamp(arc, 0, segs[last]);
  let lo = 0;
  let hi = last;
  while (lo < hi - 1) {
    const mid = (lo + hi) >> 1;
    if (segs[mid] <= target) lo = mid;
    else hi = mid;
  }
  const span = segs[lo + 1] - segs[lo] || 1;
  const f = clamp((target - segs[lo]) / span, 0, 1);
  return {
    x: path[lo].x + (path[lo + 1].x - path[lo].x) * f,
    y: path[lo].y + (path[lo + 1].y - path[lo].y) * f,
  };
}

/**
 * The visible slice of a flight path: a stroke of `bodyLen` whose tail sits
 * at arc `origin + travel`, so the shape keeps its exact length while it
 * slides along its own bends.
 */
function windowPoints(path, segs, origin, bodyLen, travel) {
  const from = origin + travel;
  const to = from + bodyLen;
  const points = [pointAtArc(path, segs, from)];
  for (let i = 0; i < path.length; i += 1) {
    if (segs[i] > from && segs[i] < to) points.push(path[i]);
  }
  if (to > from) points.push(pointAtArc(path, segs, to));
  return points;
}

const HEART_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.6c-.3 0-.6-.1-.8-.3C8.1 17.7 3 13.8 3 9.7 3 6.8 5.2 4.6 8 4.6c1.6 0 3.1.8 4 2 1-1.2 2.5-2 4-2 2.9 0 5 2.2 5 5.1 0 4.1-5.1 8-8.2 10.6-.2.2-.5.3-.8.3z" fill="currentColor"/></svg>';

/** Neon colours: cyan and electric blue dominate, with ice white and one
    rare violet accent, exactly like the reference board. */
const PALETTE = [
  { glow: '#0891b2', main: '#22d3ee', core: '#dffcff', spark: ['#a5f3fc', '#e0fbff', '#22d3ee'] },
  { glow: '#1d4ed8', main: '#3b82f6', core: '#e6efff', spark: ['#bfdbfe', '#eef4ff', '#3b82f6'] },
  { glow: '#0ea5e9', main: '#38bdf8', core: '#e8f8ff', spark: ['#bae6fd', '#e0f2fe', '#38bdf8'] },
  { glow: '#2563eb', main: '#60a5fa', core: '#f2f7ff', spark: ['#dbeafe', '#eff6ff', '#60a5fa'] },
  { glow: '#6d8ab8', main: '#cbd9f2', core: '#ffffff', spark: ['#e2e8f0', '#ffffff', '#cbd5e1'] },
  { glow: '#7c3aed', main: '#a855f7', core: '#f3e8ff', spark: ['#e9d5ff', '#f3e8ff', '#a855f7'] },
];

const COLOR_ORDER = [0, 1, 0, 2, 0, 3, 1, 0, 2, 4, 0, 1, 0, 3, 0, 2, 1, 5, 0, 2, 0, 4, 1, 0];

const AD_SECONDS = 5;
/* Interstitial cadence: an ad may appear between levels only once both the
   90-second gap and the three-level gap have passed, so it never interrupts
   a run of levels back to back. */
const INTERSTITIAL_GAP_MS = 90_000;
const INTERSTITIAL_LEVELS = 3;
const INTERSTITIAL_SECONDS = 4;
/* Forgiving input: a tap just outside an arrow still counts as that arrow,
   because the dense late boards make exact cell hits unfair on a phone. */
const TAP_TOLERANCE_CELLS = 0.6;
/* The first levels teach the bounce without charging for it, so a first tap on
   a dense board can never end a run before the rule is understood. */
const GRACE_LEVELS = 5;
/* Refunds per level: enough to rescue a real mis-tap, not enough to turn the
   puzzle into trial and error. */
const UNDOS_PER_LEVEL = 2;
/* The daily is the challenge board, so it is played under tighter rules than
   the campaign: two hearts and no free hints (a rewarded video still gives
   one back). */
const DAILY_HEARTS = 2;
const DAILY_HINTS = 0;
/** A board can shed a lot of bursts; a hard ceiling keeps the frame cost flat. */
const MAX_PARTICLES = 160;

const STAR_PATH =
  'M12 2.6l2.94 5.96 6.56.96-4.75 4.63 1.12 6.54L12 17.62l-5.87 3.07 1.12-6.54L2.5 9.52l6.56-.96z';

/* ---------------------------------- game ---------------------------------- */

export class SahmGame {
  constructor() {
    const $ = (id) => document.getElementById(id);
    this.dom = {
      stage: $('stage'),
      canvas: $('board'),
      hearts: $('hearts'),
      stageLabel: $('stageLabel'),
      levelValue: $('levelValue'),
      backBtn: $('backBtn'),
      restartBtn: $('restartBtn'),
      hintBtn: $('hintBtn'),
      hintBadge: $('hintBadge'),
      zoomBtn: $('zoomBtn'),
      undoBtn: $('undoBtn'),
      undoBadge: $('undoBadge'),
      progressValue: $('progressValue'),
      progressFill: $('progressFill'),
      stars: $('stars'),
      soundToggle: $('soundToggle'),
      soundState: $('soundState'),
      rainToggle: $('rainToggle'),
      rainState: $('rainState'),
      adStatus: $('adStatus'),
      toast: $('toast'),
      banner: $('banner'),
      bannerTitle: $('bannerTitle'),
      bannerSub: $('bannerSub'),
      startOverlay: $('startOverlay'),
      startBtn: $('startBtn'),
      startMenuBtn: $('startMenuBtn'),
      startMeta: $('startMeta'),
      startBest: $('startBest'),
      dailyBtn: $('dailyBtn'),
      dailyShapeIcon: $('dailyShapeIcon'),
      dailyShapeMeta: $('dailyShapeMeta'),
      dailyTimer: $('dailyTimer'),
      dailyResultOverlay: $('dailyResultOverlay'),
      dailyResultDate: $('dailyResultDate'),
      dailyResultIcon: $('dailyResultIcon'),
      dailyResultTitle: $('dailyResultTitle'),
      dailyResultShape: $('dailyResultShape'),
      dailyResultStars: $('dailyResultStars'),
      dailyResultTime: $('dailyResultTime'),
      dailyResultRecord: $('dailyResultRecord'),
      dailyShareBtn: $('dailyShareBtn'),
      dailyImageBtn: $('dailyImageBtn'),
      dailyAgainBtn: $('dailyAgainBtn'),
      dailyMenuBtn: $('dailyMenuBtn'),
      shareBtn: $('shareBtn'),
      pauseOverlay: $('pauseOverlay'),
      pauseMeta: $('pauseMeta'),
      resumeBtn: $('resumeBtn'),
      pauseRestartBtn: $('pauseRestartBtn'),
      pauseOptionsBtn: $('pauseOptionsBtn'),
      pauseShareBtn: $('pauseShareBtn'),
      pauseMenuBtn: $('pauseMenuBtn'),
      menuOverlay: $('menuOverlay'),
      menuCloseBtn: $('menuCloseBtn'),
      menuStage: $('menuStage'),
      menuLevel: $('menuLevel'),
      menuMeter: $('menuMeter'),
      langRow: $('langRow'),
      overOverlay: $('overOverlay'),
      overBody: $('overBody'),
      overReviveBtn: $('overReviveBtn'),
      overRestartBtn: $('overRestartBtn'),
      overMenuBtn: $('overMenuBtn'),
      overAdNote: $('overAdNote'),
      hintOverlay: $('hintOverlay'),
      hintAdBtn: $('hintAdBtn'),
      hintCancelBtn: $('hintCancelBtn'),
      adOverlay: $('adOverlay'),
      adFill: $('adFill'),
      adCountdown: $('adCountdown'),
      adRewardLabel: $('adRewardLabel'),
      reminderToggle: $('reminderToggle'),
      reminderState: $('reminderState'),
      levelsBtn: $('levelsBtn'),
      pauseLevelsBtn: $('pauseLevelsBtn'),
      levelsOverlay: $('levelsOverlay'),
      levelsGrid: $('levelsGrid'),
      levelsCloseBtn: $('levelsCloseBtn'),
      levelsSummary: $('levelsSummary'),
      streakLine: $('streakLine'),
    };

    this.ctx = this.dom.canvas.getContext('2d');
    this.audio = new AudioEngine();
    this.save = loadSave();
    applyDocument();

    this.level = this.save.level;
    this.stage = stageForLevel(this.level);
    this.best = this.save.best;
    this.hints = this.save.hints;
    this.score = 0;
    this.hearts = MAX_HEARTS;
    this.combo = 1;

    this.view = { w: 0, h: 0, dpr: 1, cell: 0, ox: 0, oy: 0, bw: 0, bh: 0, zoom: 1, zoomX: 0, zoomY: 0 };
    this.cols = 3;
    this.rows = 3;
    this.dailyPuzzle = false;
    this.dailyShape = null;
    this.dailyDate = null;
    this.dailyElapsedMs = 0;
    this.dailyTimerStartedAt = 0;
    this.dailyRunErrors = 0;
    this.dailyComplete = false;
    this.dailyOverlayReturnState = 'menu';
    this.dailyTimerInterval = 0;
    this.dailyBestTimeMs = 0;
    this.dailyBestStars = 0;

    this.state = 'menu';
    this.locked = true;
    this.bounceActive = false;
    this.elapsed = 0;
    this.lastTime = performance.now();
    this.shake = 0;
    this.flash = 0;
    this.hover = null;
    this.hint = null;
    this.pendingReward = null;
    this.menuReturn = 'menu';
    this.interstitialDone = null;
    this.levelsSinceInterstitial = 0;
    this.lastInterstitialAt = 0;

    /* Undo state: the last bounce that cost something, and the refunds left
       for this level. */
    this.lastMistake = null;
    this.undosLeft = UNDOS_PER_LEVEL;
    this.levelsFrom = 'menu';

    /* The resting board is painted into an offscreen canvas and only rebuilt
       when the board, the layout or the hover actually changes. */
    this.layerCache = null;
    this.frameDirty = true;
    this.boardRevision = 0;

    this.arrows = [];
    this.occ = new Set();
    this.cellMap = new Map();
    this.flights = [];
    this.particles = [];
    this.rings = [];
    this.floats = [];
    this.wobbles = new Map();

    /* One attempt per level: mistakes drive the star rating and cost hearts. */
    this.errors = 0;
    this.totalArrows = 0;
    this.pointers = new Map();
    this.pinch = null;
    this.drag = null;

    /* Android bridge: a real AdMob banner sits under the WebView and a real
       rewarded ad replaces the demo clip. */
    this.nativeAds = window.AndroidAds || null;
    if (this.nativeAds) {
      document.body.classList.add('has-native-banner');
      if (this.dom.overAdNote) this.dom.overAdNote.hidden = true;
      /* Keep the Android reminder in step with the saved preference. */
      if (typeof this.nativeAds.setDailyReminder === 'function') {
        try {
          this.nativeAds.setDailyReminder(this.save.reminder !== false);
        } catch {
          /* older shell without the bridge method */
        }
      }
    }

    this.buildHearts();
    this.renderHearts();
    this.renderHints();
    this.syncSound();
    this.syncRain();
    this.syncReminder();
    this.adStates = {};
    this.renderAdStatus();
    this.updateStart();
    this.refreshDailyButton();

    this.resize();
    this.startLevel(this.level);
    this.state = 'menu';
    this.locked = true;

    this.bindEvents();

    this.observer = new ResizeObserver(() => this.resize());
    this.observer.observe(this.dom.stage);

    this.raf = 0;
    this.loop = this.loop.bind(this);
    requestAnimationFrame(this.loop);
  }

  /* ------------------------------- UI pieces ------------------------------- */

  buildHearts() {
    this.dom.hearts.innerHTML = Array.from({ length: MAX_HEARTS }, () => `<span class="heart">${HEART_SVG}</span>`).join('');
  }

  boardViewport() {
    return { width: this.view.w, height: this.view.h };
  }

  /**
   * The version in the key retires boards from an older generator: saved arrow
   * ids do not exist on the current board, and resuming one would draw a
   * half-empty puzzle instead of today's harder one.
   */
  dailySaveKey(date = this.dailyDate || utcDayKey()) {
    return `darkflow:daily:v3:${date}`;
  }

  readDailySave(date = this.dailyDate || utcDayKey()) {
    try {
      const saved = JSON.parse(localStorage.getItem(this.dailySaveKey(date)) || 'null');
      if (!saved || saved.date !== date) return null;
      return {
        elapsedMs: Math.max(0, Number(saved.elapsedMs) || 0),
        errors: Math.max(0, Math.floor(Number(saved.errors) || 0)),
        completed: Boolean(saved.completed),
        hearts: clamp(Math.floor(Number.isFinite(Number(saved.hearts)) ? Number(saved.hearts) : DAILY_HEARTS), 0, DAILY_HEARTS),
        hints: clamp(Math.floor(Number(saved.hints) || 0), 0, MAX_HINTS),
        stars: Math.max(0, Math.min(3, Math.floor(Number(saved.stars) || 0))),
        bestTimeMs: Math.max(0, Number(saved.bestTimeMs) || 0),
        bestStars: Math.max(0, Math.min(3, Math.floor(Number(saved.bestStars) || 0))),
        remainingIds: Array.isArray(saved.remainingIds) ? saved.remainingIds : null,
        shape: saved.shape || null,
        shapeName: saved.shapeName || null,
        shapeIcon: saved.shapeIcon || null,
      };
    } catch {
      return null;
    }
  }

  writeDailySave(extra = {}) {
    if (!this.dailyPuzzle || !this.dailyDate) return;
    const elapsedMs = this.dailyElapsedMs + (this.dailyTimerStartedAt ? performance.now() - this.dailyTimerStartedAt : 0);
    try {
      localStorage.setItem(this.dailySaveKey(), JSON.stringify({
        date: this.dailyDate,
        elapsedMs: Math.max(0, Math.floor(elapsedMs)),
        errors: this.dailyRunErrors,
        completed: this.dailyComplete,
        hearts: this.hearts,
        hints: this.hints,
        stars: this.dailyComplete ? starsForErrors(this.dailyRunErrors) : 0,
        bestTimeMs: this.dailyBestTimeMs || 0,
        bestStars: this.dailyBestStars || 0,
        remainingIds: this.arrows.map((arrow) => arrow.id),
        shape: this.dailyShape?.id,
        shapeName: this.dailyShape?.name,
        shapeIcon: this.dailyShape?.icon,
        ...extra,
      }));
    } catch {
      /* Daily records are a convenience; the puzzle remains playable if storage is blocked. */
    }
  }

  dailyRecord(date = this.dailyDate || utcDayKey()) {
    try {
      const record = JSON.parse(localStorage.getItem(this.dailySaveKey(date)) || 'null');
      return record?.completed ? record : null;
    } catch {
      return null;
    }
  }

  /** Stage name in the current language (Easy / Normal / Hard / Daily). */
  stageLabel() {
    const id = this.stage?.id || 'easy';
    const key = `stage.${id}`;
    const translated = t(key);
    return translated === key ? this.stage?.name || translated : translated;
  }

  /** Daily shape name in the current language; accepts the id or the shape. */
  shapeLabel(shape = this.dailyShape) {
    const id = typeof shape === 'string' ? shape : shape?.id;
    if (!id) return '';
    const key = `shape.${id}`;
    const translated = t(key);
    if (translated !== key) return translated;
    return typeof shape === 'string' ? id : shape?.name || id;
  }

  /** Re-render every label that carries words after a language switch. */
  applyLanguage() {
    this.syncLanguage();
    this.syncSound();
    this.syncRain();
    this.syncReminder();
    this.renderHints();
    this.renderHearts();
    this.renderStars();
    this.updateProgress();
    this.updateStart();
    this.renderAdStatus();
    this.renderStreak();
    this.renderUndo();
    this.syncReminder();
    if (this.dom.overBody && this.hearts === 0 && this.state === 'over') {
      this.dom.overBody.textContent = t('overBody', { level: t('levelN', { n: this.level }) });
    }
    if (this.dom.pauseOverlay.classList.contains('is-open')) {
      this.dom.pauseMeta.textContent = this.dailyPuzzle
        ? `${this.shapeLabel()} · ${this.dailyDate}`
        : `${this.stageLabel()} · ${t('levelN', { n: this.level })}`;
    }
    if (this.dom.dailyResultOverlay.classList.contains('is-open')) this.showDailyResult(this.dailyRecord());
  }

  syncLanguage() {
    const selected = language();
    this.dom.reminderToggle.addEventListener('click', () => this.toggleReminder());

    [...this.dom.langRow.querySelectorAll('[data-lang]')].forEach((button) => {
      button.classList.toggle('is-on', button.dataset.lang === selected);
    });
  }

  renderHearts(animateLoss = false) {
    [...this.dom.hearts.children].forEach((el, index) => {
      const lost = index >= this.hearts;
      if (lost && animateLoss && !el.classList.contains('is-lost')) {
        el.animate(
          [
            { transform: 'scale(1) rotate(0deg)', opacity: 1 },
            { transform: 'scale(1.35) rotate(-12deg)', opacity: 0.85, offset: 0.35 },
            { transform: 'scale(0.7) rotate(8deg)', opacity: 0.25 },
          ],
          { duration: 440, easing: 'cubic-bezier(.2,.9,.3,1)' },
        );
      }
      el.classList.toggle('is-lost', lost);
    });
    this.dom.hearts.setAttribute('aria-label', t('heartsLeft', { n: this.hearts }));
  }

  renderHints() {
    const badge = this.dom.hintBadge;
    badge.textContent = String(this.hints);
    badge.classList.toggle('is-empty', this.hints <= 0);
    this.dom.hintBtn.setAttribute(
      'aria-label',
      this.hints > 0 ? t('hintAria1', { n: this.hints }) : t('hintAria2'),
    );
  }

  /** Live star rating: three until the first mistake, then two, then one. */
  renderStars() {
    const earned = starsForErrors(this.errors);
    this.dom.stars.innerHTML = [0, 1, 2]
      .map(
        (index) =>
          `<svg viewBox="0 0 24 24" class="${index < earned ? 'star--on' : 'star--off'}" aria-hidden="true"><path d="${STAR_PATH}" fill="currentColor" /></svg>`,
      )
      .join('');
    this.dom.stars.setAttribute('aria-label', t('starsAria', { n: earned }));
  }

  /** The undo orb: how many refunds are left, and whether one is usable now. */
  renderUndo() {
    const badge = this.dom.undoBadge;
    const button = this.dom.undoBtn;
    if (!badge || !button) return;
    const left = Math.max(0, this.undosLeft);
    badge.textContent = String(left);
    badge.classList.toggle('is-empty', left <= 0);
    button.classList.toggle('is-off', left <= 0 || !this.lastMistake);
    button.setAttribute('aria-label', left > 0 ? t('undoAria1', { n: left }) : t('undoAria0'));
  }

  /** Consecutive days of the daily challenge, kept alive until midnight. */
  renderStreak() {
    const el = this.dom.streakLine;
    if (!el) return;
    const today = utcDayKey();
    const streak = dailyStreak(this.save, today);
    const doneToday = this.save.daily?.last === today;
    el.textContent = streak > 0
      ? t(doneToday ? 'streakToday' : 'streakLine', { n: streak })
      : t('streakNone');
    el.dataset.on = streak > 0 ? '1' : '0';
  }

  refreshDailyButton() {
    const info = dailyChallengeInfo();
    this.dom.dailyShapeIcon.textContent = info.icon;
    const result = this.readDailySave(info.date);
    const name = this.shapeLabel(info);
    this.dom.dailyShapeMeta.textContent = result?.completed
      ? `${name} · ${info.date} · ${this.formatDuration(result.elapsedMs)} · ${'★'.repeat(result.stars || 0)}`
      : result
        ? `${name} · ${info.date} · ${t('inProgress')} · ${'★'.repeat(starsForErrors(result.errors))}`
        : `${name} · ${info.date} · ${t('sharedToday')}`;
  }

  updateDailyClock() {
    if (!this.dailyPuzzle || !this.dailyTimerStartedAt || this.dailyComplete) return;
    const current = this.dailyElapsedMs + performance.now() - this.dailyTimerStartedAt;
    this.dom.dailyTimer.textContent = this.formatDuration(current);
  }

  pauseDailyClock() {
    if (!this.dailyPuzzle || !this.dailyTimerStartedAt) return;
    this.dailyElapsedMs += performance.now() - this.dailyTimerStartedAt;
    this.dailyTimerStartedAt = 0;
    clearInterval(this.dailyTimerInterval);
    this.dailyTimerInterval = 0;
    this.writeDailySave();
  }

  resumeDailyClock() {
    if (!this.dailyPuzzle || this.dailyComplete || this.dailyTimerStartedAt || this.state !== 'playing') return;
    this.dailyTimerStartedAt = performance.now();
    this.updateDailyClock();
    clearInterval(this.dailyTimerInterval);
    this.dailyTimerInterval = setInterval(() => this.updateDailyClock(), 250);
  }

  stopDailyClock() {
    clearInterval(this.dailyTimerInterval);
    this.dailyTimerInterval = 0;
    this.dailyTimerStartedAt = 0;
  }

  formatDuration(milliseconds) {
    const totalSeconds = Math.floor(Math.max(0, milliseconds) / 1000);
    const hours = Math.floor(totalSeconds / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const seconds = totalSeconds % 60;
    return hours > 0
      ? `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
      : `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
  }

  updateProgress() {
    const total = this.totalArrows;
    const done = clamp(total - this.arrows.length, 0, total);
    this.dom.progressValue.textContent = `${done} / ${total}`;
    this.dom.progressFill.style.width = `${total ? Math.round((done / total) * 100) : 0}%`;
  }

  /** Light haptic tick for a line that just left the board. */
  vibrate(pattern) {
    if (this.audio.isMuted) return;
    if (typeof navigator === 'undefined' || !navigator.vibrate) return;
    try {
      navigator.vibrate(pattern);
    } catch {
      /* vibration is optional */
    }
  }

  syncSound() {
    const muted = this.audio.isMuted;
    this.dom.soundToggle.classList.toggle('is-muted', muted);
    this.dom.soundToggle.setAttribute('aria-pressed', String(muted));
    this.dom.soundState.textContent = muted ? t('off') : t('on');
  }

  /** The rain bed has its own switch, independent of the effect sounds. */
  syncRain() {
    const on = this.audio.isRainOn;
    this.dom.rainToggle.classList.toggle('is-muted', !on);
    this.dom.rainToggle.setAttribute('aria-pressed', String(on));
    this.dom.rainState.textContent = on ? t('on') : t('off');
  }

  /** Daily reminder switch: the Android shell owns the notification itself. */
  syncReminder() {
    const el = this.dom.reminderToggle;
    if (!el) return;
    const on = this.save.reminder !== false;
    el.classList.toggle('is-muted', !on);
    el.setAttribute('aria-pressed', String(on));
    if (this.dom.reminderState) this.dom.reminderState.textContent = on ? t('on') : t('off');
  }

  toggleReminder() {
    const on = this.save.reminder === false;
    this.save = writeSave({ ...this.save, reminder: on });
    this.syncReminder();
    this.audio.unlock();
    this.audio.ui();
    const bridge = this.nativeBridge();
    if (bridge && typeof bridge.setDailyReminder === 'function') {
      try {
        bridge.setDailyReminder(on);
      } catch {
        /* a shell without notifications */
      }
    }
    this.toast(on ? t('reminderOn') : t('reminderOff'));
  }

  updateStart() {
    if (!this.dailyPuzzle) this.stage = stageForLevel(this.level);    const savedStars = Number(this.save.stars?.[String(this.level)]) || 0;
    const label = this.dailyPuzzle ? this.shapeLabel() : this.stageLabel();
    this.dom.stageLabel.textContent = label;
    this.dom.startMeta.textContent = `${label} · ${t('levelN', { n: this.level })}${savedStars ? ` · ${'★'.repeat(savedStars)}` : ''}`;
    this.dom.pauseMeta.textContent = `${label} · ${this.dailyPuzzle ? this.dailyDate : t('levelN', { n: this.level })}`;
    this.dom.startBest.textContent = String(this.best);
    this.dom.levelValue.textContent = this.dailyPuzzle ? t('daily') : String(this.level);
    this.refreshDailyButton();
    this.dom.menuStage.textContent = this.stageLabel();
    this.dom.menuLevel.textContent = t('levelOf', { n: this.level, max: MAX_LEVEL });
    this.dom.menuMeter.style.width = `${Math.round((this.level / MAX_LEVEL) * 100)}%`;
    this.renderStreak();
  }

  toast(message) {
    const el = this.dom.toast;
    el.textContent = message;
    el.classList.add('is-on');
    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => el.classList.remove('is-on'), 1500);
  }

  banner(title, sub = '') {
    this.dom.bannerTitle.textContent = title;
    this.dom.bannerSub.textContent = sub;
    this.dom.banner.classList.add('is-on');
    clearTimeout(this.bannerTimer);
    this.bannerTimer = setTimeout(() => this.dom.banner.classList.remove('is-on'), 1250);
  }

  openOverlay(el) {
    el.classList.add('is-open');
    el.setAttribute('aria-hidden', 'false');
  }

  closeOverlay(el) {
    el.classList.remove('is-open');
    el.setAttribute('aria-hidden', 'true');
  }

  closeAllOverlays() {
    [
      this.dom.startOverlay,
      this.dom.pauseOverlay,
      this.dom.menuOverlay,
      this.dom.overOverlay,
      this.dom.hintOverlay,
      this.dom.adOverlay,
      this.dom.dailyResultOverlay,
      this.dom.levelsOverlay,
    ].forEach((el) => this.closeOverlay(el));
  }

  /* ------------------------------- persistence ------------------------------ */

  persist() {
    /* Selecting an earlier level never rewinds the furthest one reached. */
    this.save.level = Math.max(this.save.level, this.level);
    this.save.best = Math.max(this.save.best, this.score);
    this.save.hints = this.hints;
    this.save = writeSave(this.save);
    this.best = this.save.best;
    this.updateStart();
  }

  /* -------------------------------- events -------------------------------- */

  bindEvents() {
    const unlock = () => this.audio.unlock();
    document.addEventListener('pointerdown', unlock, { once: true });
    document.addEventListener('keydown', unlock, { once: true });

    this.dom.startBtn.addEventListener('click', () => this.play());
    this.dom.dailyBtn.addEventListener('click', () => this.playDaily());
    this.dom.dailyShareBtn.addEventListener('click', () => this.shareDailyResult());
    this.dom.dailyImageBtn.addEventListener('click', () => this.downloadDailyResultImage());
    this.dom.dailyAgainBtn.addEventListener('click', () => this.playDaily(true));
    this.dom.dailyMenuBtn.addEventListener('click', () => this.closeDailyResult('menu'));
    this.dom.startMenuBtn.addEventListener('click', () => this.openMenu('menu'));
    this.dom.shareBtn.addEventListener('click', () => this.shareResult());
    this.dom.backBtn.addEventListener('click', () => this.pause());
    this.dom.restartBtn.addEventListener('click', () => this.restartLevel());
    this.dom.hintBtn.addEventListener('click', () => this.useHint());
    this.dom.zoomBtn.addEventListener('click', () => this.toggleZoom());
    this.dom.undoBtn.addEventListener('click', () => this.undoMistake());
    this.dom.levelsBtn.addEventListener('click', () => this.openLevels('menu'));
    this.dom.pauseLevelsBtn.addEventListener('click', () => this.openLevels('paused'));
    this.dom.levelsCloseBtn.addEventListener('click', () => this.closeLevels());

    this.dom.resumeBtn.addEventListener('click', () => this.resume());
    this.dom.pauseRestartBtn.addEventListener('click', () => this.restartLevel());
    this.dom.pauseOptionsBtn.addEventListener('click', () => this.openMenu('paused'));
    this.dom.pauseShareBtn.addEventListener('click', () => this.shareResult());
    this.dom.pauseMenuBtn.addEventListener('click', () => this.quitToMenu());

    this.dom.menuCloseBtn.addEventListener('click', () => this.closeMenu());
    this.dom.soundToggle.addEventListener('click', () => {
      this.audio.unlock();
      this.audio.toggleMuted();
      this.syncSound();
      if (!this.audio.isMuted) this.audio.ui();
    });

    this.dom.rainToggle.addEventListener('click', () => {
      this.audio.unlock();
      this.audio.toggleRain();
      this.syncRain();
      if (!this.audio.isMuted) this.audio.ui();
    });

    [...this.dom.langRow.querySelectorAll('[data-lang]')].forEach((button) => {
      button.addEventListener('click', () => {
        this.audio.unlock();
        setLanguage(button.dataset.lang);
        this.audio.ui();
      });
    });
    onLanguageChange(() => this.applyLanguage());

    this.dom.overReviveBtn.addEventListener('click', () => this.requestReward('heart'));
    this.dom.overRestartBtn.addEventListener('click', () => this.restartLevel());
    this.dom.overMenuBtn.addEventListener('click', () => this.quitToMenu());

    this.dom.hintAdBtn.addEventListener('click', () => this.requestReward('hint'));
    this.dom.hintCancelBtn.addEventListener('click', () => this.cancelHint());

    const canvas = this.dom.canvas;
    canvas.addEventListener('pointerdown', (event) => this.onPointerDown(event));
    canvas.addEventListener('pointermove', (event) => this.onPointerMove(event));
    canvas.addEventListener('pointerup', (event) => this.onPointerUp(event));
    canvas.addEventListener('pointercancel', (event) => this.onPointerCancel(event));
    canvas.addEventListener('pointerleave', () => {
      if (!this.drag && this.hover !== null) {
        this.hover = null;
        this.layerCache = null;
        this.frameDirty = true;
      }
    });

    window.addEventListener('resize', () => this.resize());
    document.addEventListener('visibilitychange', () => {
      this.lastTime = performance.now();
      if (document.hidden && this.state === 'playing') {
        this.pauseDailyClock();
        this.pause();
      } else if (!document.hidden && this.state === 'playing' && this.dailyPuzzle) {
        this.resumeDailyClock();
      }
    });
  }

  /* -------------------------------- screens ------------------------------- */

  play() {
    this.dailyPuzzle = false;
    this.dailyComplete = false;
    this.stopDailyClock();
    this.dom.dailyTimer.hidden = true;
    this.audio.unlock();
    this.audio.ui();
    this.closeAllOverlays();
    this.score = 0;
    this.level = clamp(this.save.level, 1, MAX_LEVEL);
    this.startLevel(this.level);
    this.state = 'playing';
    this.unlockSoon();
    this.banner(`${this.stageLabel()} · ${t('levelN', { n: this.level })}`, t('bannerTap'));
  }

  playDaily(restart = false) {
    const date = utcDayKey();
    const info = dailyChallengeInfo(date);
    const saved = this.readDailySave(date);
    if (saved?.completed && !restart) {
      this.dailyShape = { id: saved.shape, name: saved.shapeName, icon: saved.shapeIcon };
      this.dailyDate = date;
      this.showDailyResult(saved);
      return;
    }

    this.audio.unlock();
    this.audio.ui();
    this.stopDailyClock();
    this.closeAllOverlays();
    const board = generateDailyChallenge(date, this.boardViewport());
    this.state = 'playing';
    this.dailyElapsedMs = restart ? 0 : saved?.elapsedMs || 0;
    this.dailyRunErrors = restart ? 0 : saved?.errors || 0;
    this.dailyBestTimeMs = restart ? saved?.bestTimeMs || 0 : saved?.bestTimeMs || 0;
    this.dailyBestStars = restart ? saved?.bestStars || 0 : saved?.bestStars || 0;
    if (!restart && saved?.remainingIds) {
      const remaining = new Set(saved.remainingIds);
      board.arrows = board.arrows.filter((arrow) => remaining.has(arrow.id));
      board.target = board.arrows.length;
    }
    this.startLevel(1, board, info);
    this.errors = this.dailyRunErrors;
    this.hearts = restart ? DAILY_HEARTS : saved?.hearts ?? DAILY_HEARTS;
    this.hints = restart ? DAILY_HINTS : saved?.hints ?? DAILY_HINTS;
    this.renderHearts();
    this.renderHints();
    this.renderStars();
    this.updateStart();
    this.resumeDailyClock();
    this.writeDailySave();
    this.unlockSoon();
    this.banner(
      t('dailyBanner', { icon: info.icon, name: this.shapeLabel(info) }),
      `${date} · ${t('dailyRules', { hearts: DAILY_HEARTS })}`,
    );
  }

  restartLevel() {
    if (this.state === 'ad') return;
    if (this.dailyPuzzle) {
      this.playDaily(true);
      return;
    }
    this.audio.unlock();
    this.audio.ui();
    this.closeAllOverlays();
    this.startLevel(this.level);
    this.state = 'playing';
    this.unlockSoon();
    this.banner(t('levelN', { n: this.level }), t('restarted'));
  }

  pause() {
    if (this.state !== 'playing') return;
    this.pauseDailyClock();
    this.audio.ui();
    this.state = 'paused';
    this.closeAllOverlays();
    this.dom.pauseMeta.textContent = this.dailyPuzzle
      ? `${this.dailyShape.name} · ${this.dailyDate} · ${this.formatDuration(this.dailyElapsedMs)}`
      : `${this.stage.name} · Level ${this.level}`;
    this.openOverlay(this.dom.pauseOverlay);
  }

  resume() {
    this.audio.ui();
    this.closeAllOverlays();
    this.state = 'playing';
    this.lastTime = performance.now();
    this.resumeDailyClock();
    this.unlockSoon(0);
  }

  quitToMenu() {
    this.pauseDailyClock();
    this.audio.ui();
    clearTimeout(this.nextTimer);
    clearTimeout(this.overTimer);
    this.state = 'menu';
    this.pendingReward = null;
    this.closeAllOverlays();
    this.updateStart();
    this.openOverlay(this.dom.startOverlay);
  }

  openMenu(returnState) {
    this.audio.unlock();
    this.audio.ui();
    this.menuReturn = returnState === 'menu' ? 'menu' : this.state === 'playing' ? 'playing' : 'paused';
    if (this.state === 'playing') this.state = 'paused';
    this.updateStart();
    this.closeOverlay(this.dom.startOverlay);
    this.closeOverlay(this.dom.pauseOverlay);
    this.openOverlay(this.dom.menuOverlay);
  }

  closeMenu() {
    this.closeOverlay(this.dom.menuOverlay);
    if (this.menuReturn === 'menu') {
      this.state = 'menu';
      this.openOverlay(this.dom.startOverlay);
      this.updateStart();
    } else if (this.menuReturn === 'paused') {
      this.state = 'paused';
      this.openOverlay(this.dom.pauseOverlay);
    } else {
      this.state = 'playing';
      this.lastTime = performance.now();
      this.unlockSoon(0);
    }
  }

  /* -------------------------------- levels -------------------------------- */

  startLevel(level, boardOverride = null, dailyInfo = null) {
    this.dailyPuzzle = Boolean(dailyInfo);
    this.dailyComplete = false;
    this.dom.dailyTimer.hidden = !this.dailyPuzzle;
    const lv = clamp(Math.round(Number(level)) || 1, 1, MAX_LEVEL);
    /* The board is generated for the screen it is drawn on, so the grid stays
       square, dense and readable on any phone. */
    const board = boardOverride || generateLevel(lv, Math.random, this.boardViewport());
    const previousStage = this.stage?.id;

    this.level = lv;
    this.dailyShape = dailyInfo || null;
    this.dailyDate = dailyInfo?.date || null;
    this.stage = this.dailyPuzzle ? { id: 'daily', name: 'Daily' } : stageForLevel(lv);
    this.cols = board.cols;
    this.rows = board.rows;
    /* The daily puzzle is cut to a silhouette, so the board keeps it and
       paints it faintly under the arrows: the picture stays readable even
       while a few of its cells are still waiting to be cleared. */
    this.silhouette = board.allowedCells || null;
    this.arrows = board.arrows.map((arrow, index) => ({
      ...arrow,
      color: COLOR_ORDER[(arrow.id + lv) % COLOR_ORDER.length],
      spawnAt: this.elapsed + 0.04 + index * 0.03,
    }));
    this.reindex();
    this.flights = [];
    this.particles = [];
    this.rings = [];
    this.floats = [];
    this.wobbles.clear();
    this.hint = null;
    this.hover = null;
    this.bounceActive = false;
    this.hearts = this.dailyPuzzle ? DAILY_HEARTS : MAX_HEARTS;
    this.undosLeft = UNDOS_PER_LEVEL;
    this.lastMistake = null;
    /* A fresh attempt starts with three hearts and no star-rating errors. */
    this.errors = 0;
    if (!this.dailyPuzzle) {
      this.dailyRunErrors = 0;
      this.dailyElapsedMs = 0;
      this.dailyTimerStartedAt = 0;
    }
    this.totalArrows = this.arrows.length;
    this.setZoom(1);
    /* Three hints refill at the start of every level; the daily gets none. */
    this.hints = this.dailyPuzzle ? DAILY_HINTS : MAX_HINTS;
    this.combo = 1;
    this.renderHearts();
    this.renderHints();
    this.renderStars();
    this.renderUndo();
    this.updateProgress();
    this.layout();
    this.locked = true;
    if (!this.dailyPuzzle) this.persist();
    else this.updateStart();
    this.unlockSoon();

    if (!this.dailyPuzzle && previousStage && previousStage !== this.stage.id && lv > 1) {
      this.banner(t('stageStage', { stage: this.stageLabel() }), t('levelN', { n: lv }));
    }
  }

  reindex() {
    this.boardRevision += 1;
    this.layerCache = null;
    this.frameDirty = true;
    this.occ = new Set();
    this.cellMap = new Map();
    for (const arrow of this.arrows) {
      const keys = new Set();
      for (const cell of arrow.cells) {
        const key = keyOf(cell.r, cell.c);
        this.occ.add(key);
        this.cellMap.set(key, arrow);
        keys.add(key);
      }
      arrow.keys = keys;
    }
  }

  unlockSoon(extra = 0) {
    clearTimeout(this.unlockTimer);
    const delay = extra + 220 + this.arrows.length * 45;
    this.unlockTimer = setTimeout(() => {
      if (this.state === 'playing') this.locked = false;
    }, delay);
  }

  finishDailyChallenge() {
    if (!this.dailyPuzzle || this.dailyComplete) return;
    this.pauseDailyClock();
    this.dailyComplete = true;
    this.state = 'clearing';
    this.audio.levelClear();
    const stars = starsForErrors(this.dailyRunErrors);
    const elapsedMs = this.dailyElapsedMs;
    const nextBestTime = this.dailyBestTimeMs ? Math.min(this.dailyBestTimeMs, elapsedMs) : elapsedMs;
    const nextBestStars = Math.max(this.dailyBestStars, stars);
    this.dailyBestTimeMs = nextBestTime;
    this.dailyBestStars = nextBestStars;
    /* Finishing the daily keeps the streak alive; a missed day resets it. */
    this.save = writeSave(recordDailyDone(this.save, this.dailyDate));
    this.best = this.save.best;
    this.renderStreak();
    const bridge = this.nativeBridge();
    if (bridge && typeof bridge.markDailyDone === 'function') {
      try {
        bridge.markDailyDone(this.dailyDate);
      } catch {
        /* notifications are optional */
      }
    }
    this.writeDailySave({ completed: true, elapsedMs, stars, bestTimeMs: nextBestTime, bestStars: nextBestStars, remainingIds: [] });
    this.showDailyResult({ date: this.dailyDate, shape: this.dailyShape.id, shapeName: this.dailyShape.name, shapeIcon: this.dailyShape.icon, elapsedMs, stars, bestTimeMs: nextBestTime, bestStars: nextBestStars, completed: true });
    this.state = 'daily-result';
  }

  showDailyResult(record = this.dailyRecord()) {
    const info = dailyChallengeInfo(record?.date || utcDayKey());
    const stars = record?.stars || record?.bestStars || 0;
    const elapsed = record?.elapsedMs || record?.bestTimeMs || 0;
    this.dom.dailyResultDate.textContent = record?.date || info.date;
    this.dom.dailyResultIcon.textContent = record?.shapeIcon || info.icon;
    this.dom.dailyResultTitle.textContent = t('dailyComplete');
    this.dom.dailyResultShape.textContent = t('puzzleOf', {
      name: this.shapeLabel(record?.shape || info),
    });
    this.dom.dailyResultStars.textContent = `${'★'.repeat(stars)}${'☆'.repeat(3 - stars)}`;
    this.dom.dailyResultStars.setAttribute('aria-label', t('starsOf3', { n: stars }));
    this.dom.dailyResultTime.textContent = this.formatDuration(elapsed);
    const isBest = !record?.bestTimeMs || elapsed <= record.bestTimeMs;
    this.dom.dailyResultRecord.textContent = record?.bestStars || record?.bestTimeMs
      ? t('bestLine', {
          time: record.bestTimeMs ? this.formatDuration(record.bestTimeMs) : this.formatDuration(elapsed),
          stars: '★'.repeat(record.bestStars || stars),
        }) + (isBest ? ` · ${t('newBest')}` : '')
      : '';
    this.dailyDate = record?.date || info.date;
    this.dailyShape = record?.shape || info.id;
    this.dailyResultOverlayData = { date: this.dom.dailyResultDate.textContent, shape: this.dom.dailyResultShape.textContent, time: this.dom.dailyResultTime.textContent, stars };

    this.openOverlay(this.dom.dailyResultOverlay);
  }

  closeDailyResult(destination = 'menu') {
    this.closeOverlay(this.dom.dailyResultOverlay);
    if (destination === 'again') {
      this.playDaily(true);
      return;
    }
    this.dailyPuzzle = false;
    this.stopDailyClock();
    this.state = 'menu';
    this.updateStart();
    this.openOverlay(this.dom.startOverlay);
  }

  dailyResultText() {
    const record = this.dailyRecord(this.dailyDate) || {};
    const stars = record.stars || starsForErrors(this.dailyRunErrors);
    const elapsed = this.formatDuration(record.elapsedMs ?? this.dailyElapsedMs);
    const label = this.shapeLabel(record.shape || this.dailyShape) || 'Puzzle';
    return `MD Darkflow ${t('daily')} ${record.date || this.dailyDate}\n${record.shapeIcon || this.dailyShape?.icon || ''} ${label} · ${elapsed} · ${'★'.repeat(stars)}${'☆'.repeat(3 - stars)}\n${t('beatMyTime')}`;
  }

  /** The Android shell exposes share/save through this bridge (WebView has no
      navigator.share and ignores blob downloads). */
  nativeBridge() {
    const bridge = typeof window !== 'undefined' ? window.AndroidAds : null;
    return bridge && typeof bridge === 'object' ? bridge : null;
  }

  /* Clipboard API is blocked in some WebViews and needs a secure context, so
     fall back to the old execCommand path before giving up. */
  async copyText(text) {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch {
      /* fall through to the legacy path */
    }
    try {
      const area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.cssText = 'position:fixed;top:-1000px;left:-1000px;opacity:0';
      document.body.appendChild(area);
      area.select();
      area.setSelectionRange(0, text.length);
      const ok = document.execCommand('copy');
      document.body.removeChild(area);
      return ok;
    } catch {
      return false;
    }
  }

  /** Resolves to 'share', 'copy' or false so the caller can word the toast. */
  async shareText(text, title) {
    const bridge = this.nativeBridge();
    if (bridge?.shareText) {
      try {
        if (bridge.shareText(text, title)) return 'share';
      } catch {
        /* bridge missing or refusing: try the web paths */
      }
    }
    if (typeof navigator !== 'undefined' && navigator.share) {
      try {
        await navigator.share({ title, text });
        return 'share';
      } catch (error) {
        if (error?.name === 'AbortError') return 'share';
      }
    }
    return (await this.copyText(text)) ? 'copy' : false;
  }

  async shareDailyResult() {
    const result = await this.shareText(this.dailyResultText(), 'MD Darkflow Daily');
    if (result === 'copy') this.toast(t('dailyCopied'));
    else if (!result) this.toast(t('shareUnavailable'));
  }

  async downloadDailyResultImage() {
    const record = this.dailyRecord(this.dailyDate) || {};
    const info = dailyChallengeInfo(record.date || this.dailyDate || utcDayKey());
    const canvas = document.createElement('canvas');
    canvas.width = 1080;
    canvas.height = 1350;
    const ctx = canvas.getContext('2d');
    const bg = ctx.createLinearGradient(0, 0, 1080, 1350);
    bg.addColorStop(0, '#101a50');
    bg.addColorStop(1, '#05081f');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1080, 1350);
    ctx.textAlign = 'center';
    ctx.fillStyle = '#9fb8ff';
    ctx.font = '700 42px system-ui, sans-serif';
    ctx.fillText(`MD DARKFLOW · ${t('dailyEyebrow')}`, 540, 170);
    ctx.fillStyle = '#eaf1ff';
    ctx.font = '900 76px system-ui, sans-serif';
    ctx.fillText(`${record.shapeIcon || info.icon}  ${this.shapeLabel(record.shape || info)}`, 540, 360);
    ctx.fillStyle = '#ffc53d';
    ctx.font = '900 120px system-ui, sans-serif';
    ctx.fillText(`${'★'.repeat(record.stars || 0)}${'☆'.repeat(3 - (record.stars || 0))}`, 540, 590);
    ctx.fillStyle = '#eaf1ff';
    ctx.font = '900 96px system-ui, sans-serif';
    ctx.fillText(this.formatDuration(record.elapsedMs || 0), 540, 770);
    ctx.fillStyle = '#9fb8ff';
    ctx.font = '600 42px system-ui, sans-serif';
    ctx.fillText(record.date || info.date, 540, 900);
    ctx.fillText(t('beatMyTime'), 540, 1090);
    ctx.fillText(t('playMd'), 540, 1180);
    const name = `darkflow-daily-${record.date || info.date}.png`;
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));
    if (!blob) { this.toast(t('imgFail')); return; }

    /* Inside the Android app the WebView cannot download a blob, so hand the
       PNG to the shell and let it insert it into the Gallery. */
    const bridge = this.nativeBridge();
    if (bridge?.saveImage) {
      try {
        const dataUrl = canvas.toDataURL('image/png');
        const base64 = dataUrl.slice(dataUrl.indexOf(',') + 1);
        /* The shell reports success, failure and the storage prompt itself. */
        if (bridge.saveImage(base64, name)) this.toast(t('savedGallery'));
        return;
      } catch {
        /* fall back to the share sheet below */
      }
    }

    const file = new File([blob], name, { type: 'image/png' });
    if (navigator.canShare?.({ files: [file] }) && navigator.share) {
      try { await navigator.share({ files: [file], title: 'MD Darkflow Daily', text: this.dailyResultText() }); return; } catch (error) { if (error?.name === 'AbortError') return; }
    }
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = name;
    link.rel = 'noopener';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    this.toast(t('imgSaved'));
  }

  checkLevelClear() {
    if (this.state !== 'playing') return;
    if (this.bounceActive || this.arrows.length > 0) return;
    if (this.dailyPuzzle && this.flights.length > 0) return;

    if (this.dailyPuzzle) {
      this.finishDailyChallenge();
      return;
    }

    this.state = 'clearing';
    const cleared = this.level;
    const bonus = 25 + cleared * 5;
    this.score += bonus;
    this.audio.levelClear();

    /* Stars are the replay reason: they are rated by the mistakes made on
       this attempt and only ever improve in the save. */
    const earned = starsForErrors(this.errors);
    this.save = recordStars(this.save, cleared, earned);
    const glyphs = `${'★'.repeat(earned)}${'☆'.repeat(3 - earned)}`;

    if (cleared < MAX_LEVEL) {
      this.save.level = Math.max(this.save.level, cleared + 1);
      this.persist();
      this.banner(t('levelCleared', { n: cleared }), t('bonusLine', { stars: glyphs, bonus }));
      clearTimeout(this.nextTimer);
      this.nextTimer = setTimeout(() => {
        if (this.state !== 'clearing') return;
        this.beginNextLevel(cleared + 1);
      }, 1150);
      return;
    }

    this.save.level = MAX_LEVEL;
    this.persist();
    this.audio.victory();
    this.banner(t('allCleared'), t('allClearedSub', { stars: glyphs }));
    clearTimeout(this.nextTimer);
    this.nextTimer = setTimeout(() => {
      this.state = 'menu';
      this.closeAllOverlays();
      this.updateStart();
      this.openOverlay(this.dom.startOverlay);
    }, 1800);
  }

  /** Advance to the next level, with a spaced interstitial in front when due. */
  beginNextLevel(level) {
    this.levelsSinceInterstitial += 1;
    if (this.showInterstitial(() => this.enterLevel(level))) return;
    this.enterLevel(level);
  }

  enterLevel(level) {
    this.startLevel(level);
    this.state = 'playing';
    this.unlockSoon();
    this.banner(t('levelN', { n: level }), t('arrowsStage', { n: this.arrows.length, stage: this.stageLabel() }));
  }

  /** Both gaps must have passed: at most one ad per 90s and per 3 levels. */
  interstitialDue() {
    if (this.dailyPuzzle) return false;
    if (this.nativeAds && typeof this.nativeAds.showInterstitial !== 'function') return false;
    return (
      this.levelsSinceInterstitial >= INTERSTITIAL_LEVELS &&
      Date.now() - this.lastInterstitialAt >= INTERSTITIAL_GAP_MS
    );
  }

  /** Shows the interstitial when it is due and returns whether it took over. */
  showInterstitial(done) {
    if (!this.interstitialDue()) return false;
    this.interstitialDone = done;
    this.levelsSinceInterstitial = 0;
    this.lastInterstitialAt = Date.now();
    this.state = 'ad';

    /* Android: the shell owns the ad and reports back. */
    if (this.nativeAds) {
      try {
        this.nativeAds.showInterstitial();
      } catch {
        this.finishInterstitial();
        return true;
      }
      /* Never strand the player if the ad layer stays silent. */
      clearTimeout(this.interstitialGuard);
      this.interstitialGuard = setTimeout(() => this.finishInterstitial(), 20_000);
      return true;
    }

    /* Browser build: the same demo card, shown once between levels. */
    this.openOverlay(this.dom.adOverlay);
    this.dom.adRewardLabel.textContent = t('adProDesc');
    const fill = this.dom.adFill;
    fill.style.transition = 'none';
    fill.style.width = '0%';
    void fill.offsetWidth;
    fill.style.transition = `width ${INTERSTITIAL_SECONDS}s linear`;
    fill.style.width = '100%';

    let remaining = INTERSTITIAL_SECONDS;
    this.dom.adCountdown.textContent = String(remaining);
    clearInterval(this.interstitialTimer);
    this.interstitialTimer = setInterval(() => {
      remaining = Math.max(remaining - 1, 0);
      this.dom.adCountdown.textContent = String(remaining);
      if (remaining === 0) clearInterval(this.interstitialTimer);
    }, 1000);

    clearTimeout(this.interstitialGuard);
    this.interstitialGuard = setTimeout(() => this.finishInterstitial(), INTERSTITIAL_SECONDS * 1000 + 220);
    return true;
  }

  /** Called by the Android layer when the interstitial was closed or missing. */
  onInterstitialClosed() {
    this.finishInterstitial();
  }

  /**
   * Ad state reported by the Android layer (banner:ready, banner:error:3…).
   * It is shown in the menu, so a missing ad has a readable reason on screen
   * instead of living only in adb.
   */
  onAdStatus(status) {
    const [unit, kind, code] = String(status).split(':');
    if (!unit) return;
    this.adStates = this.adStates || {};
    this.adStates[unit] = kind === 'error' ? { ok: false, code: code || '?' } : { ok: true };
    this.renderAdStatus();
  }

  renderAdStatus() {
    const el = this.dom.adStatus;
    if (!el) return;
    el.hidden = false;

    /* Browser build: there is no native ad layer here at all. */
    if (!this.nativeAds) {
      el.textContent = t('adWebNote');
      el.dataset.tone = 'dim';
      return;
    }

    const states = this.adStates || {};
    el.textContent = ['banner', 'interstitial', 'rewarded'].map((unit) => {
      const label = t(`${unit}Label`);
      const info = states[unit];
      if (!info) return `${label} · ${t('adWaiting')}`;
      return info.ok ? `${label} · ${t('adReady')}` : `${label} · ${t('adNoFill', { code: info.code })}`;
    }).join('\n');
    el.dataset.tone = Object.values(states).some((info) => info.ok) ? 'ok' : 'warn';
  }

  finishInterstitial() {
    clearTimeout(this.interstitialGuard);
    clearInterval(this.interstitialTimer);
    const done = this.interstitialDone;
    this.interstitialDone = null;
    this.closeOverlay(this.dom.adOverlay);
    if (done) done();
  }

  updateBest() {
    if (this.score > this.save.best) {
      this.save.best = this.score;
      this.best = this.score;
    }
  }

  /* --------------------------------- input -------------------------------- */

  localPoint(event) {
    const rect = this.dom.canvas.getBoundingClientRect();
    return { x: event.clientX - rect.left, y: event.clientY - rect.top };
  }

  cellAt(x, y) {
    const { ox, oy, cell, bw, bh } = this.view;
    const point = this.screenToBoard(x, y);
    if (!cell || point.x < ox || point.y < oy || point.x >= ox + bw || point.y >= oy + bh) return null;
    return {
      r: Math.floor((point.y - oy) / cell),
      c: Math.floor((point.x - ox) / cell),
    };
  }

  cellCenter(r, c) {
    return {
      x: this.view.ox + (c + 0.5) * this.view.cell,
      y: this.view.oy + (r + 0.5) * this.view.cell,
    };
  }

  arrowAt(r, c) {
    return this.cellMap.get(keyOf(r, c)) || null;
  }

  /** Nearest arrow to a board point, so a slightly-off tap still lands. */
  closestArrow(x, y, tolerance = TAP_TOLERANCE_CELLS) {
    const { ox, oy, cell } = this.view;
    if (!cell || !this.arrows.length) return null;
    const point = this.screenToBoard(x, y);
    const r0 = Math.floor((point.y - oy) / cell);
    const c0 = Math.floor((point.x - ox) / cell);
    const span = Math.ceil(tolerance) + 1;
    let best = null;
    let bestDistance = Infinity;
    for (let r = r0 - span; r <= r0 + span; r += 1) {
      for (let c = c0 - span; c <= c0 + span; c += 1) {
        const arrow = this.arrowAt(r, c);
        if (!arrow) continue;
        const left = ox + c * cell;
        const top = oy + r * cell;
        const dx = Math.max(left - point.x, 0, point.x - (left + cell));
        const dy = Math.max(top - point.y, 0, point.y - (top + cell));
        const distance = Math.hypot(dx, dy);
        if (distance < bestDistance) {
          bestDistance = distance;
          best = arrow;
        }
      }
    }
    return bestDistance <= tolerance * cell ? best : null;
  }

  /** Tap resolution: the exact cell first, then the closest arrow in reach. */
  pickArrow(x, y) {
    const cell = this.cellAt(x, y);
    const direct = cell ? this.arrowAt(cell.r, cell.c) : null;
    return direct || this.closestArrow(x, y);
  }

  /** Refund the heart (and the star) lost on the most recent bounce. */
  undoMistake() {
    if (this.state !== 'playing' && this.state !== 'over') return;
    if (!this.lastMistake || this.undosLeft <= 0) {
      this.toast(t('undoNone'));
      return;
    }
    const mistake = this.lastMistake;
    this.lastMistake = null;
    this.undosLeft -= 1;
    this.errors = Math.max(0, this.errors - 1);
    if (this.dailyPuzzle) this.dailyRunErrors = Math.max(0, this.dailyRunErrors - 1);
    if (mistake.refund && this.hearts < MAX_HEARTS) {
      this.hearts += 1;
      this.renderHearts();
      if (this.dailyPuzzle) this.writeDailySave();
    }
    this.renderStars();
    this.renderUndo();
    this.updateBest();
    if (this.state === 'over') {
      clearTimeout(this.overTimer);
      this.closeOverlay(this.dom.overOverlay);
      this.state = 'playing';
      this.lastTime = performance.now();
      this.resumeDailyClock();
      this.unlockSoon(0);
    }
    this.audio.ui();
    this.toast(t('undoDone'));
  }

  /* ------------------------------- level map ------------------------------- */

  openLevels(from = 'menu') {
    this.audio.unlock();
    this.audio.ui();
    this.levelsFrom = from;
    if (this.state === 'playing') {
      this.pauseDailyClock();
      this.state = 'paused';
    }
    this.buildLevelMap();
    this.closeOverlay(this.dom.startOverlay);
    this.closeOverlay(this.dom.pauseOverlay);
    this.openOverlay(this.dom.levelsOverlay);
  }

  closeLevels() {
    this.closeOverlay(this.dom.levelsOverlay);
    if (this.levelsFrom === 'paused') {
      this.state = 'playing';
      this.lastTime = performance.now();
      this.resumeDailyClock();
      this.unlockSoon(0);
      return;
    }
    this.state = 'menu';
    this.updateStart();
    this.openOverlay(this.dom.startOverlay);
  }

  /** One hundred tiles: stars already earned, and everything past the
      furthest level reached stays locked. */
  buildLevelMap() {
    const grid = this.dom.levelsGrid;
    if (!grid) return;
    const unlockedTo = clamp(this.save.level, 1, MAX_LEVEL);
    const stars = this.save.stars || {};
    let cleared = 0;
    let earned = 0;
    const frag = document.createDocumentFragment();
    grid.innerHTML = '';
    for (let level = 1; level <= MAX_LEVEL; level += 1) {
      const got = Number(stars[String(level)]) || 0;
      if (got > 0) {
        cleared += 1;
        earned += got;
      }
      const locked = level > unlockedTo;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'lvl';
      button.classList.toggle('is-locked', locked);
      button.classList.toggle('is-current', level === unlockedTo);
      button.classList.toggle('is-perfect', got === 3);
      button.disabled = locked;
      button.setAttribute('aria-label', `${t('playLevel', { n: level })} · ${t('starsOnLevel', { n: got })}`);
      button.innerHTML = `<span class="lvl__n">${level}</span><span class="lvl__s">${locked ? '🔒' : `${'★'.repeat(got)}${'☆'.repeat(3 - got)}`}</span>`;
      button.addEventListener('click', () => this.startLevelFromMap(level));
      frag.appendChild(button);
    }
    grid.appendChild(frag);
    this.dom.levelsSummary.textContent = t('levelsSummary', {
      done: cleared,
      total: MAX_LEVEL,
      stars: earned,
    });
  }

  startLevelFromMap(level) {
    const target = clamp(Math.round(Number(level)) || 1, 1, MAX_LEVEL);
    this.audio.unlock();
    this.audio.ui();
    this.closeAllOverlays();
    this.dailyPuzzle = false;
    this.dailyComplete = false;
    this.stopDailyClock();
    this.dom.dailyTimer.hidden = true;
    this.score = 0;
    this.level = target;
    this.startLevel(target);
    this.state = 'playing';
    this.unlockSoon();
    this.banner(`${this.stageLabel()} · ${t('levelN', { n: target })}`, t('bannerTap'));
  }

  onPointerDown(event) {
    if (event.pointerType === 'mouse' && event.preventDefault) event.preventDefault();
    if (this.state !== 'playing' || this.locked) return;
    try {
      this.dom.canvas.setPointerCapture(event.pointerId);
    } catch {
      /* pointer capture is optional */
    }
    this.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    this.audio.unlock();

    /* Two fingers start a pinch: the board zooms around their midpoint. */
    if (this.pointers.size === 2) {
      const [a, b] = [...this.pointers.values()];
      const rect = this.dom.canvas.getBoundingClientRect();
      const mid = { x: (a.x + b.x) / 2 - rect.left, y: (a.y + b.y) / 2 - rect.top };
      this.pinch = {
        dist: Math.hypot(a.x - b.x, a.y - b.y) || 1,
        zoom: this.view.zoom,
        anchor: this.screenToBoard(mid.x, mid.y),
      };
      this.drag = null;
      return;
    }
    if (this.pointers.size > 2) return;

    const point = this.localPoint(event);
    this.drag = {
      id: event.pointerId,
      x: point.x,
      y: point.y,
      moved: false,
      panX: this.view.zoomX,
      panY: this.view.zoomY,
    };
  }

  onPointerMove(event) {
    if (this.pointers.has(event.pointerId)) {
      this.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    }

    if (this.pinch && this.pointers.size >= 2) {
      const [a, b] = [...this.pointers.values()];
      const rect = this.dom.canvas.getBoundingClientRect();
      const mid = { x: (a.x + b.x) / 2 - rect.left, y: (a.y + b.y) / 2 - rect.top };
      const ratio = (Math.hypot(a.x - b.x, a.y - b.y) || 1) / this.pinch.dist;
      this.setZoom(this.pinch.zoom * ratio, this.pinch.anchor, mid);
      return;
    }

    if (this.drag && this.drag.id === event.pointerId) {
      const point = this.localPoint(event);
      const dx = point.x - this.drag.x;
      const dy = point.y - this.drag.y;
      if (Math.hypot(dx, dy) > 9) {
        this.drag.moved = true;
        if (this.view.zoom > 1) {
          this.setZoom(this.view.zoom, null, null, this.drag.panX + dx, this.drag.panY + dy);
        }
      }
      return;
    }

    if (event.pointerType !== 'mouse') return;
    const point = this.localPoint(event);
    if (this.state !== 'playing') {
      this.hover = null;
      return;
    }
    const arrow = this.pickArrow(point.x, point.y);
    const next = arrow ? arrow.id : null;
    if (next !== this.hover) {
      this.hover = next;
      this.layerCache = null;
      this.frameDirty = true;
    }
  }

  /** The tap lands on release, so a pinch or a pan never fires an arrow. */
  onPointerUp(event) {
    const wasPinching = Boolean(this.pinch);
    this.pointers.delete(event.pointerId);
    if (this.pinch && this.pointers.size < 2) this.pinch = null;

    const drag = this.drag;
    this.drag = null;
    if (wasPinching || this.pointers.size > 0 || !drag || drag.id !== event.pointerId) return;
    if (drag.moved) return;
    if (this.state !== 'playing' || this.locked) return;

    const point = this.localPoint(event);
    const arrow = this.pickArrow(point.x, point.y);
    if (!arrow) return;
    this.audio.unlock();
    this.fire(arrow);
  }

  onPointerCancel(event) {
    this.pointers.delete(event.pointerId);
    if (this.pinch && this.pointers.size < 2) this.pinch = null;
    this.drag = null;
  }

  /** Board centre in stage coordinates — the anchor of the zoom transform. */
  boardCenter() {
    return { x: this.view.ox + this.view.bw / 2, y: this.view.oy + this.view.bh / 2 };
  }

  /** Invert the zoom transform: screen point → board point. */
  screenToBoard(x, y) {
    const c = this.boardCenter();
    const z = this.view.zoom || 1;
    return { x: (x - c.x - this.view.zoomX) / z + c.x, y: (y - c.y - this.view.zoomY) / z + c.y };
  }

  /** screen = (board − centre) × zoom + centre + pan. */
  setZoom(next, anchor = null, screen = null, panX = null, panY = null) {
    const c = this.boardCenter();
    const zoom = clamp(next, 1, 2.6);
    if (panX === null) {
      const a = anchor || c;
      const s = screen || c;
      this.view.zoomX = s.x - c.x - (a.x - c.x) * zoom;
      this.view.zoomY = s.y - c.y - (a.y - c.y) * zoom;
    } else {
      this.view.zoomX = panX;
      this.view.zoomY = panY;
    }
    this.view.zoom = zoom;

    /* Never pan past the board's own edges: the play square keeps covering
       its original footprint, so zooming leaves no empty gaps. */
    const slackX = (this.view.bw * (zoom - 1)) / 2 + 12;
    const slackY = (this.view.bh * (zoom - 1)) / 2 + 12;
    this.view.zoomX = clamp(this.view.zoomX, -slackX, slackX);
    this.view.zoomY = clamp(this.view.zoomY, -slackY, slackY);
    if (zoom <= 1.001) this.dom.zoomBtn.classList.remove('is-on');
    /* Panning and pinch-zoom only move the transform: repaint, never rebuild. */
    this.frameDirty = true;
  }

  toggleZoom() {
    this.audio.unlock();
    this.audio.ui();
    if (this.view.zoom > 1) {
      this.setZoom(1);
      this.toast(t('zoomReset'));
      return;
    }
    this.setZoom(1.75);
    this.dom.zoomBtn.classList.add('is-on');
    this.toast(t('zoomOn'));
  }

  /* -------------------------------- gameplay ------------------------------- */

  fire(arrow) {
    const head = headOf(arrow);
    const blocker = firstBlocker(this.occ, this.cols, this.rows, head.r, head.c, arrow.dir, arrow.keys);
    const from = this.cellCenter(head.r, head.c);
    const pal = PALETTE[arrow.color];
    this.arrows = this.arrows.filter((candidate) => candidate.id !== arrow.id);
    this.boardRevision += 1;
    this.layerCache = null;
    this.frameDirty = true;
    for (const key of arrow.keys) {
      this.occ.delete(key);
      this.cellMap.delete(key);
    }
    this.hover = null;
    if (this.hint && arrow.keys.has(this.hint.key)) this.hint = null;

    if (!blocker) {
      const steps = exitSteps(this.cols, this.rows, head.r, head.c, arrow.dir);
      const { dr, dc } = DIRS[arrow.dir];
      const cell = this.view.cell;
      const body = arrow.cells.map((pos) => this.cellCenter(pos.r, pos.c));
      const bodyLen = (body.length - 1) * cell;
      /* The stroke never snaps straight: it slides out along its own shape,
         like a rope pulled through a pipe — the motion every arrow-escape
         game uses. The path continues past the head along the exit ray, so
         the whole body flows out of the frame following the exact line it
         drew on the board. */
      const margin = 1.6;
      const dist = bodyLen + (steps + margin) * cell;
      const tip = body[body.length - 1];
      const path = body.slice();
      const rayCells = body.length - 1 + steps + Math.ceil(margin);
      for (let k = 1; k <= rayCells; k += 1) {
        path.push({ x: tip.x + dc * k * cell, y: tip.y + dr * k * cell });
      }
      const segs = [0];
      for (let i = 1; i < path.length; i += 1) {
        segs.push(segs[i - 1] + Math.hypot(path[i].x - path[i - 1].x, path[i].y - path[i - 1].y));
      }
      const moveDur = 0.34 + body.length * 0.008 + steps * 0.004;
      /* From the moment the tail clears the edge the arrow is outside the
         frame and only dissolves: a short light fade that stays visible
         whichever way the arrow leaves. */
      const fadeDur = 0.15;
      const fadeAt = timeAtRatio(clamp((bodyLen + (steps - 1.2) * cell) / dist, 0.2, 0.97), launchEase) * moveDur;
      this.flights.push({
        kind: 'out',
        arrow,
        dir: arrow.dir,
        color: arrow.color,
        path,
        segs,
        body: bodyLen,
        t: 0,
        moveDur,
        fadeAt,
        fadeDur,
        dur: Math.max(moveDur, fadeAt + fadeDur),
        dx: dc,
        dy: dr,
        dist,
      });

      this.lastMistake = null;
      this.renderUndo();
      this.combo = Math.min(this.combo + 1, 5);
      const points = 10 * this.combo * Math.max(1, Math.ceil(arrow.cells.length / 2));
      this.addScore(points, from, pal.core);
      this.audio.launch(arrow.dir);
      this.audio.score(this.combo);
      this.vibrate(12);
      this.spawnBurst(from.x, from.y, pal.spark, 8, 130);
    this.updateProgress();
    if (this.dailyPuzzle) this.writeDailySave();
    this.checkLevelClear();
      return;
    }

    /* Blocked: the stroke rides out along its own path with the head
       leading — exactly the motion of a successful exit — strikes the
       blocker, then springs back into its resting shape. */
    const { dr, dc } = DIRS[arrow.dir];
    const cell = this.view.cell;
    const body = arrow.cells.map((pos) => this.cellCenter(pos.r, pos.c));
    const bodyLen = (body.length - 1) * cell;
    const tip = body[body.length - 1];
    const travel = Math.max(blocker.steps - 0.7, 0.15) * cell;

    /* Extra room behind the tail lets the spring-back overshoot a little
       before it settles; the ray in front runs up to the blocker. */
    const backCells = Math.ceil((travel * 0.18) / cell) + 1;
    const rayCells = blocker.steps + 3;
    const tailStep = { x: body[1].x - body[0].x, y: body[1].y - body[0].y };
    const path = [];
    for (let k = backCells; k >= 1; k -= 1) {
      path.push({ x: body[0].x - tailStep.x * k, y: body[0].y - tailStep.y * k });
    }
    body.forEach((point) => path.push(point));
    for (let k = 1; k <= rayCells; k += 1) {
      path.push({ x: tip.x + dc * k * cell, y: tip.y + dr * k * cell });
    }
    const segs = [0];
    for (let i = 1; i < path.length; i += 1) {
      segs.push(segs[i - 1] + Math.hypot(path[i].x - path[i - 1].x, path[i].y - path[i - 1].y));
    }
    const hit = { x: tip.x + dc * travel, y: tip.y + dr * travel };

    this.bounceActive = true;
    this.locked = true;
    this.flights.push({
      kind: 'bounce',
      arrow,
      dir: arrow.dir,
      color: arrow.color,
      path,
      segs,
      body: bodyLen,
      origin: backCells * cell,
      t: 0,
      phase: 'out',
      out: 0.15 + Math.min(blocker.steps, 6) * 0.014,
      back: 0.38,
      hit,
      travel,
      blockKey: keyOf(blocker.r, blocker.c),
      pal,
    });
    this.audio.launch(arrow.dir);
  }

  addScore(points, at, color) {
    this.score += points;
    this.floats.push({ x: at.x, y: at.y - 8, text: `+${points}`, life: 0, dur: 0.9, color });
    if (this.score > this.best) this.best = this.score;
  }

  onBlockImpact(flight) {
    this.audio.bounce();
    this.shake = Math.max(this.shake, 9);
    this.flash = 0.6;
    this.spawnBurst(flight.hit.x, flight.hit.y, [...flight.pal.spark, '#fecdd3'], 18, 250);
    this.spawnRing(flight.hit.x, flight.hit.y, '#ff9db0', this.view.cell * 0.7);
    this.wobbles.set(flight.blockKey, { t: 0, mag: 7 });
    this.combo = 1;
    this.errors += 1;
    if (this.dailyPuzzle) {
      this.dailyRunErrors += 1;
      this.writeDailySave();
    }
    this.renderStars();
    /* Levels 1-5 take the bounce but not the heart: the rule gets taught
       before it can end a run. */
    const grace = !this.dailyPuzzle && this.level <= GRACE_LEVELS;
    if (!grace) this.loseHeart();
    this.lastMistake = { grace, refund: grace ? 0 : 1 };
    this.renderUndo();
    this.toast(grace ? t('blockedGrace') : t('blocked'));
  }

  restoreArrow(flight) {
    this.arrows.push(flight.arrow);
    this.reindex();
    flight.arrow.spawnAt = this.elapsed - 1;
    this.bounceActive = false;
    if (this.state === 'playing') this.locked = false;
  }

  loseHeart() {
    if (this.hearts <= 0) return;
    this.hearts -= 1;
    this.renderHearts(true);
    if (this.dailyPuzzle) this.writeDailySave();
    this.audio.hurt();
    this.updateBest();

    if (this.hearts === 0) {
      if (this.dailyPuzzle) this.pauseDailyClock();
      this.state = 'over';
      this.audio.fail();
      clearTimeout(this.overTimer);
      this.overTimer = setTimeout(() => {
        if (this.hearts > 0 || this.state !== 'over') return;
        this.dom.overBody.textContent = t('overBody', { level: t('levelN', { n: this.level }) });
        this.openOverlay(this.dom.overOverlay);
      }, 900);
    }
  }

  /* -------------------------------- sharing -------------------------------- */

  shareResult() {
    this.audio.unlock();
    this.audio.ui();
    if (this.dailyPuzzle) {
      this.shareDailyResult();
      return;
    }
    const earned = starsForErrors(this.errors);
    const glyphs = `${'★'.repeat(earned)}${'☆'.repeat(3 - earned)}`;
    const text =
      `MD Darkflow — ${this.stageLabel()} · ${t('levelN', { n: this.level })}\n` +
      `${glyphs} · ${t('bestScore')} ${this.best}\n` +
      `${t('shareIntro')}`;

    this.shareText(text, 'MD Darkflow').then((result) => {
      if (result === 'copy') this.toast(t('resultCopied'));
    });
  }

  /* --------------------------------- hints --------------------------------- */

  useHint() {
    if (this.state !== 'playing' || this.locked) return;
    this.audio.unlock();
    if (this.hints <= 0) {
      this.state = 'paused';
      this.audio.ui();
      this.openOverlay(this.dom.hintOverlay);
      return;
    }
    const free = freeArrows(this.arrows, this.cols, this.rows);
    const target = free[0];
    if (!target) {
      this.toast(t('noFreeArrow'));
      return;
    }
    this.hints -= 1;
    this.renderHints();
    if (this.dailyPuzzle) this.writeDailySave();
    else this.persist();
    this.hint = { key: keyOf(headOf(target).r, headOf(target).c), until: this.elapsed + 6 };
    this.audio.hint();
    this.toast(t('hintToast'));
  }

  cancelHint() {
    this.closeOverlay(this.dom.hintOverlay);
    if (this.state === 'paused') this.state = 'playing';
    this.lastTime = performance.now();
    this.resumeDailyClock();
    this.unlockSoon(0);
  }

  /* --------------------------------- ads ----------------------------------- */

  requestReward(purpose) {
    this.audio.unlock();
    this.audio.ui();
    this.pendingReward = purpose;
    this.closeOverlay(this.dom.overOverlay);
    this.closeOverlay(this.dom.hintOverlay);
    this.closeOverlay(this.dom.pauseOverlay);

    if (this.nativeAds) {
      this.state = 'ad';
      this.dom.overReviveBtn.disabled = true;
      this.dom.hintAdBtn.disabled = true;
      try {
        this.nativeAds.showRewarded();
      } catch {
        this.finishReward(false);
      }
      return;
    }

    this.state = 'ad';
    this.openOverlay(this.dom.adOverlay);
    this.dom.adRewardLabel.textContent =
      purpose === 'heart' ? t('adRewardHeart') : t('adRewardHint');

    const fill = this.dom.adFill;
    fill.style.transition = 'none';
    fill.style.width = '0%';
    void fill.offsetWidth;
    fill.style.transition = `width ${AD_SECONDS}s linear`;
    fill.style.width = '100%';

    let remaining = AD_SECONDS;
    this.dom.adCountdown.textContent = String(remaining);
    clearInterval(this.adTimer);
    this.adTimer = setInterval(() => {
      remaining = Math.max(remaining - 1, 0);
      this.dom.adCountdown.textContent = String(remaining);
      if (remaining === 0) clearInterval(this.adTimer);
    }, 1000);

    clearTimeout(this.reviveTimer);
    this.reviveTimer = setTimeout(() => this.finishReward(true), AD_SECONDS * 1000 + 220);
  }

  /** Called by the Android layer when the rewarded video was completed. */
  onRewardEarned() {
    this.finishReward(true);
  }

  /** Called by the Android layer when no ad could be shown. */
  onRewardUnavailable() {
    this.finishReward(false);
  }

  finishReward(success) {
    clearTimeout(this.reviveTimer);
    clearInterval(this.adTimer);
    this.dom.overReviveBtn.disabled = false;
    this.dom.hintAdBtn.disabled = false;

    const purpose = this.pendingReward;
    this.pendingReward = null;
    if (!purpose) {
      this.closeOverlay(this.dom.adOverlay);
      return;
    }

    if (!success) {
      if (purpose === 'heart') {
        this.state = 'over';
        this.openOverlay(this.dom.overOverlay);
      } else {
        this.state = 'paused';
        this.openOverlay(this.dom.hintOverlay);
      }
      this.toast(t('noVideo'));
      return;
    }

    this.closeOverlay(this.dom.adOverlay);
    this.audio.reward();

    if (purpose === 'heart') {
      this.hearts = Math.min(MAX_HEARTS, this.hearts + 1);
      this.renderHearts();
      this.state = 'playing';
      this.lastTime = performance.now();
      this.resumeDailyClock();
      this.writeDailySave();
      this.unlockSoon(0);
      this.banner(t('heartRestored'), t('keepGoing'));
    } else {
      this.hints = Math.min(MAX_HINTS, this.hints + 1);
      this.renderHints();
      if (this.dailyPuzzle) this.writeDailySave();
      else this.persist();
      this.state = 'playing';
      this.lastTime = performance.now();
      this.resumeDailyClock();
      this.unlockSoon(0);
      this.toast(t('hintAdded'));
    }
  }

  /* ---------------------------------- view --------------------------------- */

  resize() {
    const rect = this.dom.stage.getBoundingClientRect();
    const w = Math.max(1, Math.round(rect.width));
    const h = Math.max(1, Math.round(rect.height));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.dom.canvas.width = Math.round(w * dpr);
    this.dom.canvas.height = Math.round(h * dpr);
    this.view.w = w;
    this.view.h = h;
    this.view.dpr = dpr;
    this.layout();
  }

  layout() {
    const { w, h } = this.view;
    if (w < 2 || h < 2) return;
    /* Geometry changed: the cached board no longer lines up with the view. */
    this.layerCache = null;
    this.frameDirty = true;
    /* Keep clear space between outer arrow heads and the framed edge. */
    const padX = 28;
    const padTop = 20;
    const padBottom = 20;
    const availW = Math.max(60, w - padX * 2);
    const availH = Math.max(60, h - padTop - padBottom);
    const raw = Math.min(availW / this.cols, availH / this.rows);
    /* Never enlarge the cell past what fits: the whole board must stay on
       screen, so large grids simply use finer lanes. */
    const cell = Math.max(8, Math.floor(raw));
    this.view.cell = cell;
    this.view.bw = cell * this.cols;
    this.view.bh = cell * this.rows;
    this.view.ox = Math.round((w - this.view.bw) / 2);
    /* Bias the board toward the progress/tools row to reduce the empty gap
       below it while keeping the entire board vertically centered as a whole. */
    this.view.oy = Math.round(padTop + (availH - this.view.bh) * 0.68);
  }

  /* ---------------------------------- loop --------------------------------- */

  loop(now) {
    const dt = clamp((now - this.lastTime) / 1000, 0, 0.05);
    this.lastTime = now;
    this.update(dt);
    this.render();
    this.raf = requestAnimationFrame(this.loop);
  }

  update(dt) {
    this.elapsed += dt;

    if (this.hint && this.elapsed > this.hint.until) {
      this.hint = null;
      this.frameDirty = true;
    }

    for (const flight of this.flights) {
      flight.t += dt;
      if (flight.kind === 'out') {
        if (flight.t >= flight.dur) flight.done = true;
        continue;
      }
      if (flight.phase === 'out') {
        if (flight.t >= flight.out) {
          flight.phase = 'back';
          flight.t = 0;
          this.onBlockImpact(flight);
        }
      } else if (flight.t >= flight.back) {
        flight.done = true;
        this.restoreArrow(flight);
      }
    }
    if (this.flights.some((flight) => flight.done)) {
      this.flights = this.flights.filter((flight) => !flight.done);
    }
    if (this.dailyPuzzle && this.state === 'playing' && this.arrows.length === 0 && this.flights.length === 0) {
      this.checkLevelClear();
    }

    for (const [key, wobble] of this.wobbles) {
      wobble.t += dt;
      if (wobble.t > 0.9) {
        this.wobbles.delete(key);
        this.frameDirty = true;
      }
    }

    const drag = Math.pow(0.12, dt);
    for (const particle of this.particles) {
      particle.life += dt;
      particle.vx *= drag;
      particle.vy *= drag;
      particle.vy += 190 * dt;
      particle.x += particle.vx * dt;
      particle.y += particle.vy * dt;
    }
    this.particles = this.particles.filter((particle) => particle.life < particle.dur);

    for (const ring of this.rings) ring.t += dt;
    this.rings = this.rings.filter((ring) => ring.t < ring.dur);

    for (const float of this.floats) {
      float.life += dt;
      float.y -= 30 * dt;
    }
    this.floats = this.floats.filter((float) => float.life < float.dur);

    this.shake = Math.max(0, this.shake - dt * 30);
    this.flash = Math.max(0, this.flash - dt * 2.4);
  }

  /* --------------------------------- render -------------------------------- */

  /** Identity of the resting board: geometry, hover and the moving arrows. */
  layerKey() {
    const { view } = this;
    return [
      view.w,
      view.h,
      view.dpr,
      view.ox,
      view.oy,
      view.bw,
      view.bh,
      view.cell,
      this.boardRevision,
      this.hover ?? -1,
      this.wobbles.size,
    ].join(':');
  }

  /**
   * The resting board — silhouette plus every arrow that is not moving —
   * painted once into an offscreen canvas. A frame then costs one blit
   * instead of sixty glowing strokes, which is what keeps the arrows and a
   * zoomed pan smooth on a phone. Supersampled so the neon stays sharp when
   * the player pinches in.
   */
  boardLayer() {
    const { view } = this;
    const key = this.layerKey();
    if (this.layerCache && this.layerCache.key === key) return this.layerCache;

    /* The halo needs breathing room around the board, but a stage with fat
       cells must not pay a wider border than a dense one: the frame then
       costs the same everywhere instead of growing with the cell size. */
    const margin = Math.min(Math.ceil(view.cell * 1.6 + 16), LAYER_MARGIN_MAX);
    const x = view.ox - margin;
    const y = view.oy - margin;
    const w = view.bw + margin * 2;
    const h = view.bh + margin * 2;
    /* Budget the backing store in *device* pixels. The blit and the rebuild
       both scale with it, and leaving the device ratio out of the budget is
       what made a calm board allocate a canvas larger than the daily
       challenge's on a 3x screen — the one place the two modes drifted
       apart. Now every board stays under the same per-frame budget, so the
       daily challenge's smoothness carries over unchanged. */
    const quality = Math.min(2, Math.sqrt(LAYER_PIXEL_BUDGET / Math.max(1, w * h * view.dpr * view.dpr)));
    const scale = view.dpr * quality;
    const canvas = (this.layerCache && this.layerCache.canvas) || document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(w * scale));
    canvas.height = Math.max(1, Math.round(h * scale));

    const main = this.ctx;
    this.ctx = canvas.getContext('2d');
    this.ctx.setTransform(scale, 0, 0, scale, -x * scale, -y * scale);
    this.ctx.clearRect(x, y, w, h);
    this.drawSilhouette();
    for (const arrow of this.arrows) {
      const wobble = this.wobbleOffset(arrow);
      if (wobble.x || wobble.y) continue; /* a wobbling arrow is drawn per frame */
      this.drawArrow(arrow);
    }
    this.ctx = main;

    this.layerCache = { canvas, key, x, y, w, h };
    return this.layerCache;
  }

  render() {
    const { ctx, view } = this;
    if (!view.cell) return;

    const moving =
      this.flights.length > 0 ||
      this.particles.length > 0 ||
      this.rings.length > 0 ||
      this.floats.length > 0 ||
      this.wobbles.size > 0 ||
      Boolean(this.hint) ||
      this.shake > 0.25 ||
      this.flash > 0.01;

    /* A still board repaints nothing at all — the biggest win of all. */
    if (!moving && !this.frameDirty) return;

    ctx.setTransform(view.dpr, 0, 0, view.dpr, 0, 0);
    ctx.clearRect(0, 0, view.w, view.h);

    ctx.save();
    if (this.shake > 0.25) {
      ctx.translate((Math.random() * 2 - 1) * this.shake, (Math.random() * 2 - 1) * this.shake);
    }
    /* Zoom transform: the whole play square scales around its centre. */
    const centre = this.boardCenter();
    ctx.translate(centre.x + view.zoomX, centre.y + view.zoomY);
    ctx.scale(view.zoom, view.zoom);
    ctx.translate(-centre.x, -centre.y);
    this.drawArena();
    const layer = this.boardLayer();
    ctx.drawImage(layer.canvas, layer.x, layer.y, layer.w, layer.h);
    if (this.wobbles.size > 0) {
      for (const arrow of this.arrows) {
        const wobble = this.wobbleOffset(arrow);
        if (wobble.x || wobble.y) this.drawArrow(arrow);
      }
    }
    this.drawHint();
    this.drawFlights();
    this.drawRings();
    this.drawParticles();
    this.drawFloats();
    ctx.restore();

    if (this.flash > 0.01) {
      ctx.fillStyle = `rgba(244, 63, 94, ${this.flash * 0.22})`;
      ctx.fillRect(0, 0, view.w, view.h);
    }
    this.frameDirty = false;
  }

  /** Deep navy backdrop with a soft pool of light behind the arrows and a
      framed glass square that gives the play area a defined edge. */
  drawArena() {
    const { ctx, view } = this;
    const cx = view.ox + view.bw / 2;
    const cy = view.oy + view.bh / 2;
    const radius = Math.max(view.bw, view.bh) * 0.78;

    /* Page vignette: sink the edges so the board sits in a pool of dark. */
    const vignette = ctx.createRadialGradient(
      view.w / 2,
      view.h * 0.42,
      Math.min(view.w, view.h) * 0.32,
      view.w / 2,
      view.h * 0.42,
      Math.max(view.w, view.h) * 0.72,
    );
    vignette.addColorStop(0, 'rgba(3, 5, 18, 0)');
    vignette.addColorStop(1, 'rgba(3, 5, 18, 0.55)');
    ctx.fillStyle = vignette;
    ctx.fillRect(0, 0, view.w, view.h);

    /* The vignette used to run straight into the bottom edge, where the
       "Arrows cleared" row sits — the label ended up on a black smear.
       Lift that band back to the page colour so the text stays clean. */
    const liftH = Math.min(120, view.h * 0.18);
    const lift = ctx.createLinearGradient(0, view.h - liftH, 0, view.h);
    lift.addColorStop(0, 'rgba(5, 8, 31, 0)');
    lift.addColorStop(1, 'rgba(5, 8, 31, 0.9)');
    ctx.fillStyle = lift;
    ctx.fillRect(0, view.h - liftH, view.w, liftH);

    const glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
    glow.addColorStop(0, 'rgba(30, 62, 165, 0.12)');
    glow.addColorStop(0.5, 'rgba(20, 40, 116, 0.06)');
    glow.addColorStop(1, 'rgba(10, 16, 48, 0)');
    ctx.fillStyle = glow;
    ctx.fillRect(cx - radius, cy - radius, radius * 2, radius * 2);

    /* The play square: a slightly darker glass panel with a hairline edge,
       inset a few pixels so the strokes never touch the frame. */
    const inset = Math.max(6, view.cell * 0.3);
    const x = view.ox - inset;
    const y = view.oy - inset;
    const w = view.bw + inset * 2;
    const h = view.bh + inset * 2;
    const r = Math.max(10, view.cell * 0.55);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
    ctx.fillStyle = 'rgba(6, 10, 34, 0.4)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(110, 150, 255, 0.13)';
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  /**
   * The daily silhouette, painted as a dim pane with a crisp edge on the
   * shape's contour. It reads as the picture (dog, heart, skull…) while the
   * arrows sit on top of it, and it disappears behind them as the board fills.
   */
  drawSilhouette() {
    if (!this.silhouette) return;
    const { ctx, view } = this;
    const cell = view.cell;
    if (!cell) return;

    ctx.save();
    /* Depth instead of a flat wash: the picture reads even under dense arrows. */
    const wash = ctx.createLinearGradient(0, view.oy, 0, view.oy + view.bh);
    wash.addColorStop(0, 'rgba(104, 158, 255, 0.24)');
    wash.addColorStop(1, 'rgba(38, 74, 190, 0.11)');
    ctx.fillStyle = wash;
    for (const key of this.silhouette) {
      const [r, c] = key.split(':').map(Number);
      ctx.fillRect(view.ox + c * cell, view.oy + r * cell, cell, cell);
    }

    /* Only the contour: each cell edge that faces empty space. */
    ctx.beginPath();
    for (const key of this.silhouette) {
      const [r, c] = key.split(':').map(Number);
      const x = view.ox + c * cell;
      const y = view.oy + r * cell;
      if (!this.silhouette.has(keyOf(r - 1, c))) {
        ctx.moveTo(x, y);
        ctx.lineTo(x + cell, y);
      }
      if (!this.silhouette.has(keyOf(r + 1, c))) {
        ctx.moveTo(x, y + cell);
        ctx.lineTo(x + cell, y + cell);
      }
      if (!this.silhouette.has(keyOf(r, c - 1))) {
        ctx.moveTo(x, y);
        ctx.lineTo(x, y + cell);
      }
      if (!this.silhouette.has(keyOf(r, c + 1))) {
        ctx.moveTo(x + cell, y);
        ctx.lineTo(x + cell, y + cell);
      }
    }
    /* A soft neon halo first, then a crisp line: the edge stays readable
       whatever is stacked on top of the picture. */
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.strokeStyle = 'rgba(96, 200, 255, 0.34)';
    ctx.lineWidth = Math.max(1.5, cell * 0.14);
    ctx.shadowColor = 'rgba(88, 190, 255, 0.8)';
    ctx.shadowBlur = cell * 0.5;
    ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = 'rgba(200, 238, 255, 0.5)';
    ctx.lineWidth = Math.max(1, cell * 0.05);
    ctx.stroke();
    ctx.restore();
  }

  drawHint() {
    if (!this.hint) return;
    const [r, c] = this.hint.key.split(':').map(Number);
    const arrow = this.arrowAt(r, c);
    if (!arrow) return;
    const { ctx, view } = this;
    const pulse = 0.5 + 0.5 * Math.sin(this.elapsed * 6);
    const points = arrow.cells.map((cell) => this.cellCenter(cell.r, cell.c));
    const head = headOf(arrow);
    const center = this.cellCenter(head.r, head.c);

    ctx.save();
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#b9f7ff';
    ctx.shadowColor = '#59d7ff';
    ctx.shadowBlur = 22;
    ctx.globalAlpha = 0.25 + pulse * 0.3;
    ctx.lineWidth = view.cell * (0.3 + pulse * 0.08);
    ctx.beginPath();
    points.forEach((point, index) => {
      if (index === 0) ctx.moveTo(point.x, point.y);
      else ctx.lineTo(point.x, point.y);
    });
    ctx.stroke();

    const { dr, dc } = DIRS[arrow.dir];
    const far = view.cell * (Math.max(this.cols, this.rows) + 1);
    ctx.setLineDash([5, 8]);
    ctx.lineWidth = 2;
    ctx.lineCap = 'butt';
    ctx.globalAlpha = 0.3 + pulse * 0.25;
    ctx.beginPath();
    ctx.moveTo(center.x + dc * view.cell * 0.5, center.y + dr * view.cell * 0.5);
    ctx.lineTo(center.x + dc * far, center.y + dr * far);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }

  wobbleOffset(arrow) {
    for (const key of arrow.keys) {
      const wobble = this.wobbles.get(key);
      if (wobble) {
        const damp = Math.exp(-wobble.t * 5);
        const offset = Math.sin(wobble.t * 44) * wobble.mag * damp;
        if (DIRS[arrow.dir].dr === 0) return { x: 0, y: offset };
        return { x: offset, y: 0 };
      }
    }
    return { x: 0, y: 0 };
  }

  /**
   * One arrow: a neon line that brightens towards its head, a soft halo
   * that stays proportional to the cell, and a sharp solid head. `glow`
   * widens the halo while an arrow dissolves. `blur` turns off every shadow
   * pass, which is what makes speed streaks and other throwaway copies
   * cheap: a blurred stroke costs several times an unblurred one.
   */
  drawPath(points, dir, color, alpha = 1, hovered = false, glow = 1, blur = true) {
    const { ctx, view } = this;
    const s = view.cell;
    const head = points[points.length - 1];
    const pal = PALETTE[color];
    const forward = DIRS[dir];
    const tip = { x: head.x + forward.dc * s * 0.14, y: head.y + forward.dr * s * 0.14 };
    const line = points.slice(0, -1).concat(tip);
    const tail = line[0];
    const soft = blur ? glow : 0;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';

    const trace = () => {
      ctx.beginPath();
      line.forEach((point, index) => {
        if (index === 0) ctx.moveTo(point.x, point.y);
        else ctx.lineTo(point.x, point.y);
      });
      ctx.stroke();
    };

    /* Wide, soft halo. */
    ctx.strokeStyle = pal.glow;
    ctx.shadowColor = pal.glow;
    ctx.shadowBlur = s * 0.55 * soft;
    ctx.globalAlpha = alpha * (hovered ? 0.4 : blur ? 0.24 : 0.3);
    ctx.lineWidth = s * 0.44;
    trace();

    /* Body: a solid neon line running from colour to bright core. */
    const body = ctx.createLinearGradient(tail.x, tail.y, tip.x, tip.y);
    body.addColorStop(0, pal.main);
    body.addColorStop(1, pal.core);
    ctx.globalAlpha = alpha;
    ctx.shadowBlur = s * 0.24 * soft;
    ctx.strokeStyle = body;
    ctx.lineWidth = s * 0.24;
    trace();

    /* Thin bright core keeps the stroke crisp. */
    ctx.shadowBlur = 0;
    ctx.globalAlpha = alpha * 0.7;
    ctx.strokeStyle = pal.core;
    ctx.lineWidth = s * 0.05;
    trace();

    /* Sharp solid head, clearly wider than the line — the reference look. */
    ctx.translate(tip.x, tip.y);
    ctx.rotate(DIRS[dir].angle);
    ctx.globalAlpha = alpha;
    const half = s * 0.26;
    const depth = s * 0.4;
    const headPath = () => {
      ctx.beginPath();
      ctx.moveTo(depth, 0);
      ctx.lineTo(-half, half * 0.95);
      ctx.lineTo(-half * 0.28, 0);
      ctx.lineTo(-half, -half * 0.95);
      ctx.closePath();
    };

    /* Soft halo pass: colour glow behind the head. */
    ctx.fillStyle = pal.glow;
    ctx.shadowColor = pal.glow;
    ctx.shadowBlur = s * 0.34 * soft;
    headPath();
    ctx.fill();

    /* Crisp pass: gradient from the stroke hue at the base to a white-hot
       tip, drawn with no blur so the point stays razor sharp. */
    ctx.shadowBlur = 0;
    const grad = ctx.createLinearGradient(-half, 0, depth, 0);
    grad.addColorStop(0, pal.main);
    grad.addColorStop(0.55, pal.core);
    grad.addColorStop(1, '#ffffff');
    ctx.fillStyle = grad;
    headPath();
    ctx.fill();

    ctx.restore();
  }

  drawArrow(arrow, { alpha = 1, offsetX = 0, offsetY = 0 } = {}) {
    const wobble = this.wobbleOffset(arrow);
    const points = arrow.cells.map((cell) => {
      const point = this.cellCenter(cell.r, cell.c);
      return {
        x: point.x + offsetX + wobble.x,
        y: point.y + offsetY + wobble.y,
      };
    });
    this.drawPath(points, arrow.dir, arrow.color, alpha, this.hover === arrow.id);
  }

  /**
   * Leaving arrow: the stroke slides out along its own shape — the head
   * rides the exit ray out of the frame while the body follows the exact
   * bends it drew on the board, like a rope pulled through a pipe. Nothing
   * snaps or straightens: the visible window [travel, travel + body] walks
   * the precomputed path, so position is continuous from the tapped frame.
   */
  flightPoints(flight) {
    const cell = this.view.cell;
    const { path, segs, body } = flight;
    const progress = clamp(flight.t / flight.moveDur, 0, 1);
    const travel = flight.dist * launchEase(progress);
    /* Speed in cells/second (normalized): drives the motion streak. */
    const speed = (1.75 * Math.pow(Math.max(progress, 0.001), 0.75) * flight.dist) / (flight.moveDur * cell);

    const points = windowPoints(path, segs, 0, body, travel);

    /* Solid until the tail has left the board, then a light dissolve. */
    const past = clamp((flight.t - flight.fadeAt) / flight.fadeDur, 0, 1);
    return { points, progress, speed, alpha: 1 - smoothstep(past), glow: 1 + past * 1.5 };
  }

  /** Ghost copies of a fast stroke — the classic speed streak: dimmer and
      longer the faster the arrow flies. One unblurred copy is enough to read
      as speed, and it costs a fraction of the blurred ones it replaced. */
  drawStreak(points, dir, color, alpha, speed) {
    const strength = clamp((speed - 2.5) / 7, 0, 1);
    if (strength <= 0.02 || alpha < 0.25) return;
    const { dr, dc } = DIRS[dir];
    const cell = this.view.cell;
    const reach = cell * (0.5 + strength * 1.6);
    const tail = points[0];
    const ghost = [
      { x: tail.x - dc * reach, y: tail.y - dr * reach },
      ...points,
    ];
    this.drawPath(ghost, dir, color, alpha * 0.26 * strength, false, 1.4, false);
  }

  drawFlights() {
    const cell = this.view.cell;
    for (const flight of this.flights) {
      if (flight.kind === 'out') {
        const { points, speed, alpha, glow } = this.flightPoints(flight);
        if (alpha > 0.02) this.drawStreak(points, flight.dir, flight.color, alpha, speed);
        this.drawPath(points, flight.dir, flight.color, alpha, false, glow);
        continue;
      }

      /* Blocked stroke: it rides its own path out with the head leading,
         strikes the blocker, then springs back into its resting shape. */
      const forward = flight.phase === 'out';
      const progress = clamp(flight.t / (forward ? flight.out : flight.back), 0, 1);
      const travel = forward
        ? flight.travel * launchEase(progress)
        : flight.travel * (1 - easeOutBack(progress));
      const points = windowPoints(flight.path, flight.segs, flight.origin, flight.body, travel);
      if (forward) {
        const speed =
          ((flight.travel / cell) * 1.75 * Math.pow(Math.max(progress, 0.001), 0.75)) / flight.out;
        if (speed > 2.5) this.drawStreak(points, flight.dir, flight.color, 1, speed);
      }
      this.drawPath(points, flight.dir, flight.color, 1, false, 1);
    }
  }

  drawParticles() {
    const { ctx } = this;
    for (const particle of this.particles) {
      const alpha = clamp(1 - particle.life / particle.dur, 0, 1);
      ctx.globalAlpha = alpha;
      ctx.fillStyle = particle.color;
      ctx.beginPath();
      ctx.arc(particle.x, particle.y, particle.size * (0.5 + alpha * 0.5), 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  drawRings() {
    const { ctx } = this;
    for (const ring of this.rings) {
      const progress = clamp(ring.t / ring.dur, 0, 1);
      ctx.globalAlpha = 1 - progress;
      ctx.strokeStyle = ring.color;
      ctx.lineWidth = 2.4 * (1 - progress) + 0.4;
      ctx.beginPath();
      ctx.arc(ring.x, ring.y, ring.max * (0.25 + progress), 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
  }

  drawFloats() {
    const { ctx } = this;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (const float of this.floats) {
      const progress = clamp(float.life / float.dur, 0, 1);
      ctx.globalAlpha = 1 - progress * progress;
      ctx.font = '800 18px system-ui, sans-serif';
      ctx.fillStyle = float.color;
      ctx.shadowColor = 'rgba(0, 0, 0, 0.55)';
      ctx.shadowBlur = 8;
      ctx.fillText(float.text, float.x, float.y);
    }
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
  }

  /* -------------------------------- effects -------------------------------- */

  spawnBurst(x, y, colors, count, speed) {
    const room = MAX_PARTICLES - this.particles.length;
    if (room <= 0) return;
    for (let i = 0; i < Math.min(count, room); i += 1) {
      const angle = Math.random() * Math.PI * 2;
      const force = speed * (0.35 + Math.random() * 0.85);
      this.particles.push({
        x,
        y,
        vx: Math.cos(angle) * force,
        vy: Math.sin(angle) * force,
        life: 0,
        dur: 0.4 + Math.random() * 0.35,
        size: 1.6 + Math.random() * 2.6,
        color: colors[i % colors.length],
      });
    }
  }

  spawnRing(x, y, color, max = 40) {
    this.rings.push({ x, y, color, max, t: 0, dur: 0.45 });
  }
}
