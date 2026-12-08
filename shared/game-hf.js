/* =====================================================================
   게임 안 핸즈프리 손 커서 (shared/game-hf.js) — MOTION
   ---------------------------------------------------------------------
   허브에서 핸즈프리 카메라를 켜 둔 채 게임을 열면, 게임 화면에서도 손으로
   버튼을 누를 수 있게 합니다. 허브(shared/cam-host.js)가 읽은 포즈를 그대로
   받아 쓰므로 게임이 카메라를 따로 켜지 않습니다.

   · 커서는 '멈춰서 고를 수 있는 화면'에서만 보입니다
     (시작 화면 · 준비 카드 · 연습 안내 · 일시정지 · 결과). 플레이 중에는
     손이 게임 조작에 쓰이므로 커서를 끕니다.
   · 게임 위 띠(🏠)에 손이 올라가면 허브 커서가 대신 나오고, 이 커서는
     스스로 숨습니다(hand-cursor.js 의 bandTipY) → 원은 항상 1개.
   · 허브 없이 게임만 직접 열었을 때는 카메라를 게임이 직접 쓰므로 이
     커서를 붙이지 않습니다(예전 그대로).
   ===================================================================== */
(function () {
  'use strict';
  if (!window.HandCursor || !window.MGSource) return;

  function hosted() {
    try { return !!window.MGSource.get(); } catch (e) { return false; }
  }

  function visible(el) {
    if (!el || !el.getClientRects().length) return false;
    var cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && cs.opacity !== '0';
  }

  /* 시작·준비·연습·일시정지·결과처럼 '고르는 화면'이 떠 있는지 */
  function uiOpen() {
    if (!hosted()) return false;
    if (document.querySelector('#tutoOv.on, #tutoAsk.on')) return true;
    var list = document.querySelectorAll('.screen, .overlay');
    for (var i = 0; i < list.length; i++) {
      var el = list[i];
      if (el.id === 'game') continue;                 /* 플레이 화면은 제외 */
      if (el.classList.contains('hidden')) continue;
      if (visible(el)) return true;
    }
    return false;
  }

  window.HandCursor.attach({
    poses: function () { return hosted() ? window.MGSource.poses() : null; },
    active: uiOpen,
    target: 'button, a.btn, [data-feedback]',
    gain: [1.5, 1.55],
    dwell: 2200
  });
})();
