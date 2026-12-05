/* 허브(index.html) 안에서 게임이 열렸을 때만 동작:
   게임의 전체화면 버튼이 허브 페이지의 전체화면을 켜고 끄게 연결합니다.
   (허브가 전체화면이면 게임을 바꿔도 전체화면이 유지됨)
   게임 주소를 직접 열었을 때는 아무 일도 하지 않습니다. */
(function () {
  if (window.parent === window) return;
  var P;
  try { P = window.parent.document; void P.documentElement; } catch (e) { return; }
  var pel = P.documentElement;
  var cur = function () { return P.fullscreenElement || P.webkitFullscreenElement ? document.documentElement : null; };
  ['fullscreenElement', 'webkitFullscreenElement'].forEach(function (k) {
    try { Object.defineProperty(document, k, { get: cur, configurable: true }); } catch (e) {}
  });
  var req = function () {
    var f = pel.requestFullscreen || pel.webkitRequestFullscreen;
    return f ? f.call(pel) : Promise.reject(new Error('no fullscreen'));
  };
  var ex = function () {
    var f = P.exitFullscreen || P.webkitExitFullscreen;
    return f ? f.call(P) : Promise.resolve();
  };
  Element.prototype.requestFullscreen = req;
  Element.prototype.webkitRequestFullscreen = req;
  document.exitFullscreen = ex;
  document.webkitExitFullscreen = ex;
  var fire = function () {
    document.dispatchEvent(new Event('fullscreenchange'));
    document.dispatchEvent(new Event('webkitfullscreenchange'));
  };
  P.addEventListener('fullscreenchange', fire);
  P.addEventListener('webkitfullscreenchange', fire);
})();
