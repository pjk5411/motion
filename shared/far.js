/* 멀리서 보기: 게임을 시작한 뒤(첫 화면이 아닐 때)에는 글자와 숫자를 크게 보여 줍니다.
   폰을 세워 두고 뒤로 물러서서 해도 시원시원하게 읽히도록 html 에 class="far" 를 붙였다 뗍니다. */
(function () {
  var st = document.createElement('style');
  st.textContent =
    'html.far{font-size:clamp(26px, calc(min(100vw,100vh) * .04 * var(--ui)), 40px) !important}' +
    'html.far .hud-box{min-width:4.2rem;padding:.3rem .55rem}' +
    'html.far .hud-box b{font-size:1.8rem}' +
    'html.far .hud-box small{font-size:.8rem;letter-spacing:.08em}';
  document.head.appendChild(st);
  function sync() {
    var s = document.getElementById('start');
    var onStart = !s || s.classList.contains('on') || s.classList.contains('show');
    document.documentElement.classList.toggle('far', !onStart);
  }
  document.addEventListener('DOMContentLoaded', function () {
    var s = document.getElementById('start');
    if (s && window.MutationObserver) new MutationObserver(sync).observe(s, { attributes: true, attributeFilter: ['class'] });
    sync();
  });
})();
