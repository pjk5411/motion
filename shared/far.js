/* 멀리서 보기: 게임을 시작한 뒤(첫 화면과 결과 화면이 아닐 때)에는 글자와 숫자를 크게 보여 줍니다.
   폰을 세워 두고 뒤로 물러서서 해도 시원시원하게 읽히도록 html 에 class="far" 를 붙였다 뗍니다.
   결과 화면은 한 화면에 다 보이도록 크게 키우지 않고, 그래도 넘치면 통째로 줄여서 맞춥니다.
   플레이 중(html.far)에는 화면이 꺼지지 않게 ScreenWake 로 화면을 잡아 둡니다. */
(function () {
  var st = document.createElement('style');
  st.textContent =
    'html.far{font-size:clamp(26px, calc(min(100vw,100vh) * .04 * var(--ui)), 40px) !important}' +
    'html.far .hud-box{min-width:0;padding:.14rem .6rem}' +
    'html.far .hud-box b{font-size:1.9rem}' +
    'html.far .hud-box small{font-size:.8rem;letter-spacing:.08em}' +
    /* 긴 안내 문구는 잘리지 않고 줄바꿈 */
    'html.far .guide, html.far #hud .guide{white-space:normal;overflow:visible;text-overflow:clip;line-height:1.25;font-size:.9rem;text-align:center}' +
    'html.far #banner{top:auto;bottom:calc(6.2rem + var(--sab));left:4vw;right:4vw;transform:none;width:auto;white-space:normal;font-size:1.1rem;line-height:1.3}' +
    'html.far #msg{max-width:92vw}' +
    /* 오른쪽 아래 버튼은 작게 모아 왼쪽 아래 홈 버튼과 겹치지 않게 */
    'html.far .corner{right:.45rem;gap:.25rem;bottom:calc(.45rem + var(--sab))}' +
    'html.far .ibtn{width:1.7rem;height:1.7rem;opacity:.6}' +
    'html.far .ibtn:has(.cap){width:2.2rem;height:2.4rem}' +
    'html.far .ibtn .cap{font-size:.5rem}';
  document.head.appendChild(st);

  function shown(el) {
    if (!el) return false;
    var cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return false;
    if (el.classList.contains('screen')) return el.classList.contains('on') || el.classList.contains('show');
    return true;
  }
  function sync() {
    var onStart = shown(document.getElementById('start')) || !document.getElementById('start');
    var onResult = ['result', 'overScreen', 'turnScreen'].some(function (id) { return shown(document.getElementById(id)); });
    var far = !onStart && !onResult;
    document.documentElement.classList.toggle('far', far);
    wake(far);
  }
  /* 플레이 중에는 화면이 꺼지지 않게 (공용 ScreenWake — 없으면 그냥 넘어감) */
  var wasFar = null;
  function wake(on) {
    if (on === wasFar) return;
    wasFar = on;
    var w = window.ScreenWake;
    if (!w) return;
    try { on ? w.on('game') : w.off('game'); } catch (e) {}
  }
  /* 결과 패널이 화면보다 크면 통째로 줄여서 한 화면에 다 보이게 */
  function fit() {
    var avail = window.innerHeight * .94;
    Array.prototype.forEach.call(document.querySelectorAll('.panel'), function (p) {
      if (!p.getClientRects().length) { p.style.zoom = ''; return; }
      p.style.zoom = ''; p.style.maxHeight = 'none'; p.style.overflow = 'visible';
      var h = p.getBoundingClientRect().height;
      if (h > avail) p.style.zoom = Math.max(.45, avail / h).toFixed(3);
    });
  }
  var raf = 0, mo = null, OPT = { attributes: true, childList: true, subtree: true, attributeFilter: ['class', 'style'] };
  function later() {
    if (raf) return;
    raf = requestAnimationFrame(function () {
      raf = 0;
      if (mo) mo.disconnect();                 /* 우리가 바꾸는 값 때문에 다시 호출되지 않게 잠시 끔 */
      sync(); fit();
      if (mo) mo.observe(document.body, OPT);
    });
  }
  document.addEventListener('DOMContentLoaded', function () {
    if (window.MutationObserver) { mo = new MutationObserver(later); mo.observe(document.body, OPT); }
    window.addEventListener('resize', later);
    sync();
  });
})();

/* 안내 문구를 ' · ' 또는 쉼표 단위로 묶어서, 줄이 넘어가도 묶음 중간에서 끊기지 않게 */
(function () {
  function wrap() {
    document.querySelectorAll('.guide,.sub,.howto').forEach(function (el) {
      if (el.children.length || el.dataset.seg) return;
      var t = el.textContent.trim(), sep = t.indexOf(' · ') >= 0 ? ' · ' : (t.indexOf(', ') >= 0 ? ', ' : null);
      el.dataset.seg = '1';
      if (!sep) return;
      var parts = t.split(sep), glue = sep === ', ' ? ',' : ' ·';
      el.innerHTML = parts.map(function (p, i) {
        return '<span style="white-space:nowrap">' + p.replace(/</g, '&lt;') + (i < parts.length - 1 ? glue : '') + '</span>';
      }).join(' ');
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wrap); else wrap();
})();
