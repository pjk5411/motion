/* 공용 소리: 효과음(성공·실패 등)과 배경 음악. 소리 파일 없이 브라우저가 직접 만듭니다.
   - 모든 게임의 AudioContext를 가로채서 (1) 첫 터치에 깨우고 (2) 음량을 키우고 (3) 아이폰 무음 스위치에서도 나게 합니다.
   - 게임에서는 GS.success() / GS.fail() / GS.music('테마', 단계) / GS.stopMusic() / GS.setEnabled(true|false) 를 부릅니다. */
(function () {
  var Orig = window.AudioContext || window.webkitAudioContext;
  var GS = window.GS = {};
  if (!Orig) { ['tone','noise','success','fail','miss','stage','win','over','music','stopMusic','setEnabled','say'].forEach(function (k) { GS[k] = function () {}; }); return; }

  var ctxs = [], enabled = true, shared = null, musicBus = null, wanted = null, timer = 0;
  var IOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);

  /* 게임이 만드는 AudioContext를 모두 등록하고, 출력에 음량 키움 + 리미터를 끼움 */
  function Patched(opt) {
    var c = new Orig(opt);
    try {
      var real = c.destination, master = c.createGain(), comp = c.createDynamicsCompressor();
      master.gain.value = 1.8;
      master.connect(comp); comp.connect(real);
      Object.defineProperty(c, 'destination', { get: function () { return master; }, configurable: true });
    } catch (e) {}
    ctxs.push(c);
    return c;
  }
  Patched.prototype = Orig.prototype;
  window.AudioContext = Patched; window.webkitAudioContext = Patched;

  function wake() {
    ctxs.forEach(function (c) { if (c.state !== 'running') { try { c.resume(); } catch (e) {} } });
  }
  var silentOn = false;
  function silentLoop() {      /* 아이폰: 무음 스위치가 켜져 있어도 웹 소리가 나게 함 */
    if (silentOn) return; silentOn = true;
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}
    if (!IOS) return;
    try {
      var n = 800, b = new Uint8Array(44 + n), v = new DataView(b.buffer);
      var w = function (o, s) { for (var i = 0; i < s.length; i++) b[o + i] = s.charCodeAt(i); };
      w(0, 'RIFF'); v.setUint32(4, 36 + n, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true);
      v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true);
      w(36, 'data'); v.setUint32(40, n, true); for (var i = 0; i < n; i++) b[44 + i] = 128;
      var s = ''; for (i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
      var a = new Audio('data:audio/wav;base64,' + btoa(s));
      a.loop = true; a.setAttribute('playsinline', ''); a.volume = .01;
      var p = a.play(); if (p && p.catch) p.catch(function () { silentOn = false; });
    } catch (e) {}
  }
  var speechOk = false;
  function unlock() {
    silentLoop(); GS.ctx(); wake();
    if (!speechOk && window.speechSynthesis) {          /* 아이폰·크롬: 첫 터치 때 음성도 깨워 둠 */
      speechOk = true;
      try { var u = new SpeechSynthesisUtterance(' '); u.volume = 0; speechSynthesis.speak(u); } catch (e) {}
    }
  }
  ['pointerdown', 'touchstart', 'touchend', 'click', 'keydown'].forEach(function (e) { window.addEventListener(e, unlock, true); });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) wake(); });
  setInterval(function () { if (!document.hidden) wake(); }, 1500);

  GS.ctx = function () {
    if (!shared) { shared = new Patched(); musicBus = shared.createGain(); musicBus.gain.value = .55; musicBus.connect(shared.destination); }
    return shared;
  };

  /* ---------- 짧은 음성 안내 (브라우저 음성 합성, 한국어) ---------- */
  var lastSay = {};
  GS.say = function (text, o) {
    if (!enabled || !window.speechSynthesis || !text) return;
    o = o || {};
    var now = Date.now();
    if (lastSay[text] && now - lastSay[text] < (o.gap == null ? 1500 : o.gap)) return;
    lastSay[text] = now;
    try {
      if (o.queue !== true) speechSynthesis.cancel();       /* 새 안내가 오래된 안내를 덮어씀 */
      var u = new SpeechSynthesisUtterance(text);
      u.lang = 'ko-KR'; u.rate = 1.12; u.pitch = 1.1; u.volume = 1;
      var vs = speechSynthesis.getVoices(), v = null;
      for (var i = 0; i < vs.length; i++) if (/^ko/i.test(vs[i].lang)) { v = vs[i]; break; }
      if (v) u.voice = v;
      speechSynthesis.speak(u);
    } catch (e) {}
  };
  /* 준비 화면 안내 문구(#readyMsg)가 바뀌면 그대로 읽어 줌 (숫자만 바뀌는 카운트다운은 한 번만) */
  document.addEventListener('DOMContentLoaded', function () {
    var el = document.getElementById('readyMsg'); if (!el || !window.MutationObserver) return;
    var last = '';
    new MutationObserver(function () {
      var t = (el.textContent || '').trim(), key = t.replace(/[0-9]+/g, '#');
      if (!t || key === last || /준비하고 있어요/.test(t)) return;
      last = key;
      var scr = el.closest('.screen'); if (scr && !(scr.classList.contains('on') || scr.classList.contains('show'))) return;
      GS.say(t, { gap: 6000 });
    }).observe(el, { childList: true, characterData: true, subtree: true });
  });

  /* ---------- 효과음 ---------- */
  var noiseBuf = null;
  GS.tone = function (o) {
    if (!enabled) return;
    try {
      var c = GS.ctx(), t0 = c.currentTime + (o.delay || 0), dur = o.dur || .15, vol = o.vol == null ? .3 : o.vol;
      var osc = c.createOscillator(), g = c.createGain();
      osc.type = o.type || 'sine'; osc.frequency.setValueAtTime(o.f || 440, t0);
      if (o.f2) osc.frequency.exponentialRampToValueAtTime(o.f2, t0 + dur);
      g.gain.setValueAtTime(.0001, t0); g.gain.exponentialRampToValueAtTime(vol, t0 + .012); g.gain.exponentialRampToValueAtTime(.0001, t0 + dur);
      osc.connect(g); g.connect(c.destination); osc.start(t0); osc.stop(t0 + dur + .03);
    } catch (e) {}
  };
  GS.noise = function (o) {
    if (!enabled) return;
    try {
      var c = GS.ctx();
      if (!noiseBuf) { noiseBuf = c.createBuffer(1, c.sampleRate, c.sampleRate); var d = noiseBuf.getChannelData(0); for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
      var t0 = c.currentTime + (o.delay || 0), dur = o.dur || .1;
      var s = c.createBufferSource(); s.buffer = noiseBuf;
      var f = c.createBiquadFilter(); f.type = o.hp ? 'highpass' : 'bandpass'; f.frequency.value = o.freq || 1500;
      var g = c.createGain(); g.gain.setValueAtTime(o.vol || .2, t0); g.gain.exponentialRampToValueAtTime(.0001, t0 + dur);
      s.connect(f); f.connect(g); g.connect(c.destination); s.start(t0); s.stop(t0 + dur + .03);
    } catch (e) {}
  };
  /* 성공: 밝게 올라가는 소리 (n이 클수록 높아짐: 콤보 등) */
  GS.success = function (n) {
    var up = Math.min(n || 0, 8) * 45;
    GS.tone({ f: 660 + up, dur: .11, type: 'triangle', vol: .34 });
    GS.tone({ f: 880 + up, dur: .11, type: 'triangle', vol: .32, delay: .07 });
    GS.tone({ f: 1320 + up, dur: .2, type: 'triangle', vol: .3, delay: .14 });
    GS.tone({ f: 1760 + up, dur: .12, type: 'sine', vol: .12, delay: .2 });
  };
  /* 실패: 낮고 거친 내려가는 소리 */
  GS.fail = function () {
    GS.tone({ f: 260, f2: 80, dur: .38, type: 'sawtooth', vol: .3 });
    GS.tone({ f: 130, f2: 50, dur: .3, type: 'square', vol: .22, delay: .04 });
    GS.noise({ dur: .18, vol: .22, freq: 400 });
  };
  GS.miss = function () { GS.tone({ f: 330, f2: 150, dur: .22, type: 'triangle', vol: .22 }); };
  GS.stage = function () { GS.tone({ f: 520, dur: .12, type: 'triangle', vol: .3 }); GS.tone({ f: 780, dur: .12, type: 'triangle', vol: .3, delay: .12 }); GS.tone({ f: 1040, dur: .25, type: 'triangle', vol: .3, delay: .24 }); };
  GS.win = function () { [523, 659, 784, 1047, 784, 1047, 1319].forEach(function (f, i) { GS.tone({ f: f, dur: .22, type: 'triangle', vol: .32, delay: i * .11 }); }); };
  GS.over = function () { [523, 440, 349, 262].forEach(function (f, i) { GS.tone({ f: f, dur: .3, type: 'triangle', vol: .3, delay: i * .16 }); }); };

  /* ---------- 배경 음악 (게임마다 다른 곡이 반복) ---------- */
  var MAJ = [0, 2, 4, 5, 7, 9, 11], MIN = [0, 2, 3, 5, 7, 8, 10];
  var THEMES = {
    volleyball: { bpm: 126, root: 262, sc: MAJ, prog: [0, 4, 5, 3], wave: 'square',   seed: 11 },
    mole:       { bpm: 116, root: 294, sc: MAJ, prog: [0, 3, 4, 0], wave: 'triangle', seed: 23 },
    pose:       { bpm: 108, root: 247, sc: MAJ, prog: [0, 5, 3, 4], wave: 'triangle', seed: 37 },
    bug:        { bpm: 122, root: 277, sc: MAJ, prog: [0, 5, 4, 3], wave: 'square',   seed: 41 },
    disaster:   { bpm: 138, root: 220, sc: MIN, prog: [0, 5, 3, 6], wave: 'sawtooth', seed: 53 },
    slack:      { bpm: 112, root: 233, sc: MIN, prog: [0, 3, 5, 4], wave: 'triangle', seed: 67 },
    nag:        { bpm: 128, root: 233, sc: MIN, prog: [0, 3, 5, 4], wave: 'square',   seed: 71, perStage: true },  /* 잔소리 쳐내기: 단계마다 멜로디가 바뀜 */
    wood:       { bpm: 120, root: 196, sc: MAJ, prog: [0, 3, 4, 0], wave: 'square',   seed: 83, perStage: true },   /* 장작 패기: 단계마다 멜로디가 바뀜 */
    mart:       { bpm: 132, root: 262, sc: MAJ, prog: [0, 4, 5, 3], wave: 'square',   seed: 89, perStage: true }   /* 마트 마감 50% 쟁탈전: 밝은 세일 음악, 단계마다 멜로디가 바뀜 */,
    spider:     { bpm: 124, root: 330, sc: MAJ, prog: [0, 4, 5, 3], wave: 'square',   seed: 97, perStage: true },  /* 스파이더맨: 배경 단계마다 멜로디·템포가 바뀜 */
    chaos:      { bpm: 134, root: 311, sc: MAJ, prog: [0, 5, 3, 4], wave: 'square',   seed: 101, perStage: true }  /* BODY CHAOS: 우스꽝스러운 우주 아케이드. 단계가 오르면 템포(GS.music 두 번째 값)와 멜로디가 바뀜 */,
    'binary-orbit': { bpm: 98, root: 175, sc: MIN, prog: [0, 3, 5, 6], wave: 'triangle', seed: 107, perStage: true } /* 쌍성 궤도: 넓게 떠 있는 우주 음악. 단계가 오르면 템포와 멜로디가 바뀜 */
  };
  function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  var M = null;
  function hz(T, deg, oct) { var o = Math.floor(deg / 7), d = ((deg % 7) + 7) % 7; return T.root * Math.pow(2, (T.sc[d] + 12 * (o + oct)) / 12); }
  function buildMelody(T, stage) {
    var r = rng(T.seed + (T.perStage ? (stage || 0) * 977 : 0)), mel = [];
    for (var bar = 0; bar < 4; bar++) {
      var ch = T.prog[bar], tones = [ch, ch + 2, ch + 4, ch + 7], prev = ch + 2;
      for (var s = 0; s < 8; s++) {
        var x = r();
        if (x < .28 && s % 4 !== 0) { mel.push(null); continue; }
        var d = x < .72 ? tones[Math.floor(r() * 4)] : prev + (r() < .5 ? 1 : -1);
        mel.push(prev = d);
      }
    }
    return mel;
  }
  function sched(step, t) {
    var T = M.T, c = shared, bar = Math.floor(step / 8) % 4, s = step % 8, ch = T.prog[bar], dur = 60 / M.bpm / 2;
    function note(f, type, vol, len, at) {
      var o = c.createOscillator(), g = c.createGain();
      o.type = type; o.frequency.value = f;
      g.gain.setValueAtTime(.0001, at); g.gain.exponentialRampToValueAtTime(vol, at + .01); g.gain.exponentialRampToValueAtTime(.0001, at + len);
      o.connect(g); g.connect(musicBus); o.start(at); o.stop(at + len + .02);
    }
    if (s % 4 === 0) note(hz(T, ch, -2), 'triangle', .16, dur * 3.6, t);
    else if (s === 2 || s === 6) note(hz(T, ch + 4, -2), 'triangle', .09, dur * 1.6, t);
    if (s % 4 === 0) { var k = c.createOscillator(), kg = c.createGain(); k.frequency.setValueAtTime(150, t); k.frequency.exponentialRampToValueAtTime(40, t + .12); kg.gain.setValueAtTime(.2, t); kg.gain.exponentialRampToValueAtTime(.0001, t + .16); k.connect(kg); kg.connect(musicBus); k.start(t); k.stop(t + .18); }
    if (s % 2 === 1) hat(c, t, s === 3 || s === 7 ? .05 : .025);
    var m = M.mel[(bar * 8 + s) % 32];
    if (m != null) note(hz(T, m, 0), T.wave, T.wave === 'triangle' ? .1 : .045, dur * .9, t);
  }
  function hat(c, t, vol) {
    if (!noiseBuf) { noiseBuf = c.createBuffer(1, c.sampleRate, c.sampleRate); var d = noiseBuf.getChannelData(0); for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    var s = c.createBufferSource(); s.buffer = noiseBuf;
    var f = c.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 6500;
    var g = c.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + .05);
    s.connect(f); f.connect(g); g.connect(musicBus); s.start(t); s.stop(t + .06);
  }
  function runMusic() {
    clearInterval(timer);
    if (!wanted || !enabled) return;
    var T = THEMES[wanted.theme] || THEMES.mole, c = GS.ctx();
    M = { T: T, mel: buildMelody(T, wanted.stage), bpm: T.bpm * (1 + Math.min(wanted.stage || 0, 8) * .05), step: 0, next: c.currentTime + .1 };
    musicBus.gain.cancelScheduledValues(c.currentTime); musicBus.gain.setValueAtTime(.55, c.currentTime);
    timer = setInterval(function () {
      if (!M || shared.state !== 'running') return;
      if (M.next < shared.currentTime - .5) M.next = shared.currentTime + .05;
      while (M.next < shared.currentTime + .2) { sched(M.step, M.next); M.next += 60 / M.bpm / 2; M.step++; }
    }, 40);
  }
  GS.music = function (theme, stage) { wanted = { theme: theme, stage: stage }; runMusic(); };
  GS.stopMusic = function () {
    wanted = null; clearInterval(timer); M = null;
    if (musicBus) { var t = shared.currentTime; musicBus.gain.cancelScheduledValues(t); musicBus.gain.setValueAtTime(musicBus.gain.value, t); musicBus.gain.linearRampToValueAtTime(.0001, t + .15); }
  };
  GS.setEnabled = function (on) {
    enabled = !!on;
    if (!enabled) { clearInterval(timer); M = null; if (musicBus) musicBus.gain.value = 0; try { speechSynthesis.cancel(); } catch (e) {} }
    else if (wanted) { if (musicBus) musicBus.gain.value = .55; runMusic(); }
  };
})();
