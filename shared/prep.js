/* =====================================================================
   준비 단계 안전장치 (shared/prep.js) — MOTION
   ---------------------------------------------------------------------
   "카메라와 몸 인식을 준비하고 있어요…" 카드에서 영원히 멈추지 않게 합니다.

   폰(특히 Android Chrome)에서는 아래 세 가지가 응답 없이 끝나지 않을 수
   있습니다. 그때 await 가 그대로 매달려 카드가 멈춘 것처럼 보였습니다.

     ① video.play()            — 자동재생이 막히거나 화면이 꺼진 상태
     ② video 의 loadedmetadata — 카메라가 첫 프레임을 못 보내는 상태
     ③ 허브 인식기(whenReady)  — 허브가 모델을 내려받는 중이라 오래 걸림

   그래서 ①② 는 정해진 시간이 지나면 그냥 넘어가고(영상은 도착하면 그림),
   ③ 은 게임 쪽에서 짧게 기다린 뒤 자기 카메라·자기 모델로 넘어갑니다.
   ===================================================================== */
(function () {
  'use strict';

  function sleep(ms) {
    return new Promise(function (r) { setTimeout(r, ms); });
  }

  var S = window.MGSafe = {
    sleep: sleep,

    /** video.play() — 재생이 거부되거나 응답이 없어도 ms 뒤에는 넘어갑니다. */
    play: function (video, ms) {
      if (!video) return sleep(0);
      var p;
      try { p = video.play(); } catch (e) { return sleep(60); }
      return Promise.race([
        Promise.resolve(p).then(function () {}, function () {}),
        sleep(ms || 6000)
      ]);
    },

    /** 첫 프레임(영상 크기) 기다리기 — 끝내 안 오면 포기하고 계속 진행합니다. */
    meta: function (video, ms) {
      if (!video || video.videoWidth) return Promise.resolve(!!(video && video.videoWidth));
      return new Promise(function (res) {
        var done = false;
        function fin() {
          if (done) return;
          done = true;
          try {
            video.removeEventListener('loadedmetadata', fin);
            video.removeEventListener('loadeddata', fin);
            video.removeEventListener('canplay', fin);
          } catch (e) {}
          res(!!video.videoWidth);
        }
        try {
          video.addEventListener('loadedmetadata', fin);
          video.addEventListener('loadeddata', fin);
          video.addEventListener('canplay', fin);
        } catch (e) {}
        setTimeout(fin, ms || 4000);
      });
    },

    /** 준비 카드 문구 바꾸기 (요소가 없으면 조용히 넘어감) */
    say: function (msg) {
      try {
        var el = document.getElementById('readyMsg');
        if (el && msg) el.textContent = msg;
      } catch (e) {}
    }
  };
})();
