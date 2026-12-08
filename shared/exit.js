/* =====================================================================
   게임 나가기 · 일시정지 (shared/exit.js) — MOTION
   ---------------------------------------------------------------------
   모든 게임의 [✕ 나가기] · 일시정지 [🏠 나가기] · 결과 [🏠 나가기] 가
   같은 방식으로 동작하게 하고, 허브 상단 띠의 [⏸ 멈춤] 을 게임의
   일시정지와 연결합니다.

     · 허브 안에서 열렸을 때 (index.html 의 iframe, ?embed=1 포함)
       → ① 게임 자체 우상단 [⏸ 멈춤]·[✕ 나가기] 를 숨김 (html.mg-embed)
         ② 허브의 [⏸ 멈춤] 요청(postMessage mg-pause)을 받아 게임을 멈춤
         ③ [✕ 나가기] 는 postMessage 로 허브에 알려 목록으로 복귀
     · 게임만 따로 열었을 때
       → 우상단 버튼은 그대로 보이고, 넘겨받은 함수(fallback)로 첫 화면

   사용법:
     MGExit(function () { stopCam(); show('start'); });   // 허브면 허브로, 아니면 첫 화면
     if (MGExit()) return;                              // 허브로 나갔으면 뒤 코드는 건너뜀

   허브 ↔ 게임 일시정지 약속:
     허브 → 게임  { type: 'mg-pause' }
     게임 → 허브  { type: 'motion:pause-state', paused, play, req, applied }
       paused  지금 일시정지 창이 떠 있는지
       play    지금 일시정지가 의미 있는(플레이 중) 상태인지
       req     이 답이 허브의 [⏸ 멈춤] 요청에 대한 응답인지
       applied 그 요청이 실제로 먹혔는지 (시작·준비·결과 화면이면 false)
   ===================================================================== */
(function () {
  'use strict';

  var hosted = false;
  try { hosted = window.parent !== window; } catch (e) { hosted = true; }
  if (/[?&]embed=1(?:&|$)/.test(location.search)) hosted = true;

  window.MGHosted = hosted;

  /* '허브 안' 인지: 진짜 motion 허브(index.html)만 __MOTION_HUB__ 를 세웁니다.
     ?embed=1 은 과학 수업 슬라이드처럼 다른 페이지가 게임을 넣을 때도 쓰이므로,
     그런 곳에서는 게임 자체 우상단 [⏸ 멈춤]·[✕ 나가기] 를 그대로 둡니다
     (허브 상단 띠가 없으니 거기서는 그 버튼이 유일한 조작이기 때문). */
  var inHub = false;
  try { inHub = (window.parent !== window) && !!window.parent.__MOTION_HUB__; } catch (e) { inHub = false; }

  /* 허브 안에서는 게임 자체 우상단 버튼을 숨깁니다.
     (허브 상단 띠의 [⏸ 멈춤]·[🏠 홈] 이 그 자리를 대신함 → 게임 화면을 가리지 않음)
     실제 숨김은 shared/game-common.css 의 `html.mg-embed .gctl` 규칙. */
  if (inHub) {
    try { document.documentElement.classList.add('mg-embed'); } catch (e) {}
  }

  window.MGExit = function (fallback) {
    if (hosted) {
      try {
        window.parent.postMessage({ type: 'motion:close' }, '*');
      } catch (e) {}
      return true;
    }
    if (typeof fallback === 'function') {
      try { fallback(); } catch (e) {}
    }
    return false;
  };

  /* ==================================================================
     일시정지 (허브 [⏸ 멈춤] ↔ 게임 #btnPause)
     ================================================================== */
  function byId(id) { return document.getElementById(id); }

  /* 일시정지 창이 떠 있는가 — 게임마다 #pauseOverlay 또는 #pauseScreen */
  function pauseOpen() {
    var ov = byId('pauseOverlay');
    if (ov) return !ov.classList.contains('hidden');
    var sc = byId('pauseScreen');
    if (sc) return sc.classList.contains('show');
    return false;
  }

  /* 지금 '플레이 중'이라 일시정지가 의미 있는 상태인가
     · 게임 화면(#game)이 켜져 있고, 일시정지 말고 다른 창(시작·준비·결과)이 없을 때
     · 배구는 #game 이 캔버스라, 게임 중에만 보이는 우상단 띠(#gctl.show)로 판정
     → 시작·준비·결과 화면에서는 아무 일도 일어나지 않습니다. */
  function inPlay() {
    var game = byId('game');
    if (!game) return false;
    if (game.tagName === 'CANVAS') {
      var gc = byId('gctl');
      return !!(gc && gc.classList.contains('show'));
    }
    if (!game.classList.contains('on')) return false;
    var list = document.querySelectorAll('.overlay');
    for (var i = 0; i < list.length; i++) {
      var el = list[i];
      if (el.id === 'pauseOverlay' || el.id === 'tutoOv' || el.id === 'tutoAsk') continue;
      var cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      if (el.getClientRects().length) return false;      /* 결과·준비 창이 떠 있음 */
    }
    return true;
  }

  function sendState(req, applied) {
    if (!inHub) return;
    try {
      window.parent.postMessage({
        type: 'motion:pause-state',
        paused: pauseOpen(),
        play: inPlay(),
        req: !!req,
        applied: !!applied
      }, '*');
    } catch (e) {}
  }

  /* 허브 [⏸ 멈춤] 한 번 = 멈춤, 한 번 더 = 계속하기 (일시정지 창이 떠 있으면 계속) */
  function togglePause() {
    if (pauseOpen()) {
      var r = byId('resumeBtn') || byId('btnResume');
      if (!r) return false;
      r.click();
      return true;
    }
    if (!inPlay()) return false;
    var b = byId('btnPause');
    if (!b) return false;
    b.click();
    return true;
  }

  if (inHub) {
    window.addEventListener('message', function (e) {
      var d = e.data || {};
      if (d.type !== 'mg-pause') return;
      var ok = false;
      try { ok = togglePause(); } catch (err) { ok = false; }
      sendState(true, ok);
    });

    /* 게임 안에서 직접 [▶ 계속하기] 를 누르거나, 화면이 가려져 자동으로 멈추면
       허브 버튼 글씨도 같이 바뀌게 알려 줍니다. */
    var watch = function () {
      if (typeof MutationObserver === 'undefined') return;
      var els = [byId('pauseOverlay'), byId('pauseScreen')];
      var mo = new MutationObserver(function () { sendState(false, false); });
      for (var i = 0; i < els.length; i++) {
        if (els[i]) mo.observe(els[i], { attributes: true, attributeFilter: ['class', 'style'] });
      }
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watch);
    else watch();
  }

  /* 확인·디버깅용 (다른 게임의 window.__nag 처럼 읽기만 하는 작은 도움) */
  window.MGPause = {
    open: pauseOpen, play: inPlay, toggle: togglePause, state: function () {
      return { paused: pauseOpen(), play: inPlay() };
    }
  };
})();
