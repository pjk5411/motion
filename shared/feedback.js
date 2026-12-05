/* 의견 보내기 링크(a[data-feedback])를 눌렀을 때 새 탭으로 여는 공용 스크립트.
   새 창이 막히면 같은 화면에서 폼을 연다. */
(function () {
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-feedback]') : null;
    if (!a) return;
    e.preventDefault();
    var url = a.href;
    var w = window.open(url, '_blank', 'noopener');
    if (!w) {
      try { (window.top || window).location.href = url; } catch (err) { window.location.href = url; }
    }
  }, true);
})();
