/* =====================================================================
   화면 비율 통일 (shared/scale.js) — MOTION
   ---------------------------------------------------------------------
   게임들은 폰 390×844 에서 크기를 맞춰 두었습니다. 그 값을 그대로 px 로
   쓰면 태블릿(768×1024)에서는 화면이 2배인데 공·타겟·판정 원은 그대로라
   훨씬 작고 어렵게 느껴집니다. 그래서 화면의 '짧은 변'을 기준으로
   같은 비율이 되게 곱해 씁니다.

       MGScale.px(36)   → 폰에서 36px, 화면이 2배면 72px (같은 비율)
       MGScale.ratio(90, .1, .2) → 어깨너비 등 몸 크기(px)를 비율로 맞추되
                                   화면 짧은 변의 10~20% 안으로 제한

   · 폰(390×844): U = 1  → 지금까지 해 온 감각 그대로
   · 태블릿(768×1024): U ≈ 1.97 → 공·타겟·판정 원이 2배로 커져 같은 비율
   · 가로 화면(1024×768 / 1920×1080): 짧은 변(높이) 기준이라 세로 화면과
     같은 비율을 유지합니다.
   ===================================================================== */
(function () {
  'use strict';
  var BASE = 390;                       /* 폰 기준 짧은 변 (390×844) */

  function minSide() {
    var a = window.innerWidth || 1, b = window.innerHeight || 1;
    return Math.min(a, b);
  }

  var S = window.MGScale = {
    BASE: BASE,
    minSide: minSide,
    /** 폰 기준 px → 지금 화면의 같은 비율 px */
    U: function () { return minSide() / BASE; },
    px: function (n) { return n * S.U(); },
    /**
     * 몸에서 잰 길이(어깨너비 등, px)를 화면 비율로 제한해 돌려줍니다.
     * swPx 가 없으면 ref 값(폰 기준 px)을 씁니다.
     */
    fit: function (swPx, refPx, loRatio, hiRatio) {
      var m = minSide() || BASE;
      var lo = m * (loRatio == null ? .07 : loRatio);
      var hi = m * (hiRatio == null ? .18 : hiRatio);
      var v = (isFinite(swPx) && swPx > 0) ? swPx : S.px(refPx == null ? (lo + hi) / 2 : refPx);
      return v < lo ? lo : v > hi ? hi : v;
    },
    /** 폰 기준 px 값을 비율 제한 안에서 */
    clampPx: function (n, loRatio, hiRatio) { return S.fit(null, n, loRatio, hiRatio); }
  };
})();
