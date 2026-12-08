/* =====================================================================
   게임 나가기 (shared/exit.js) — MOTION
   ---------------------------------------------------------------------
   모든 게임의 [✕ 나가기] · 일시정지 [🏠 나가기] · 결과 [🏠 나가기] 가
   같은 방식으로 동작하게 합니다.

     · 허브 안에서 열렸을 때 (index.html 의 iframe, ?embed=1 포함)
       → postMessage 로 허브에 알려 게임 화면(stage)을 닫고 목록으로 복귀
     · 게임만 따로 열었을 때
       → 넘겨받은 함수(fallback)를 실행해 그 게임 첫 화면으로

   사용법:
     MGExit(function () { stopCam(); show('start'); });   // 허브면 허브로, 아니면 첫 화면
     if (MGExit()) return;                              // 허브로 나갔으면 뒤 코드는 건너뜀
   ===================================================================== */
(function () {
  'use strict';

  var hosted = false;
  try { hosted = window.parent !== window; } catch (e) { hosted = true; }
  if (/[?&]embed=1(?:&|$)/.test(location.search)) hosted = true;

  window.MGHosted = hosted;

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
})();
