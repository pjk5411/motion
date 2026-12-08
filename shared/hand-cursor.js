/* =====================================================================
   공중 손 커서 (shared/hand-cursor.js)
   ---------------------------------------------------------------------
   카메라·포즈가 켜져 있으면 화면에 손 커서가 따라다니고, 버튼 위에
   2.2초 동안 머물면 그 버튼을 눌러 줍니다. (선생님이 폰을 만지지 않고
   뒤로 물러서서 조작할 수 있게 — 구경만 하는데 손이 스치면 저절로 눌리지 않도록
   1.3초에서 2.2초로 늘렸습니다)

   사용법:
     var HC = HandCursor.attach({
       poses:  () => pose배열 또는 null,     // 33개 관절(정규화 좌표)
       active: () => true/false,             // 지금 커서를 보여 줄 화면인지
       target: '#goBtn, #againBtn',          // 누를 수 있는 요소 (함수도 가능)
       region: () => null 또는 {top,bottom}, // 보여 줄 세로 구간(허브 상단 띠 등)
       regionHyst: 24,                       // 띠 경계 히스테리시스(px)
       scrolling: () => true/false,          // 자동 스크롤 중인지(그동안은 누르지 않음)
       onStep: st => {},                     // 매 프레임 {x,y,rawX,rawY,t}
       dwell: 2200, gain: [1.5, 1.55]
     });

   · 거울 화면: 영상과 같은 방향으로 보이도록 좌우를 뒤집어 매핑합니다.
   · 손은 '더 높이 든 손' 하나만 씁니다. 한 번 잡은 손은 최소 500ms 잠그고,
     다른 손이 0.12(정규화 y) 이상 더 높아야만 바꿉니다 → 좌우 손이 매 프레임
     바뀌며 커서가 튀는 일이 없습니다. 다만 아래에 있던 손을 위(.35 위)로 쭉
     올리면(예: 🏠 를 고를 때) 500ms 를 기다리지 않고 바로 그 손으로 갈아탑니다.
     잡은 손이 구석에서 1~2프레임 가려져도 180ms 는 마지막 좌표를 유지해서
     반대쪽 아래 손으로 튀며 띠를 벗어나 깜박이지 않습니다.
   · 손끝 = 손목 + (검지-손목) × 1.15. 스무딩 0.13s + 3.5px 데드존이라
     손이 멈춰 있으면 원이 떨지 않고 묵직하게 머뭅니다.
   · 클릭은 대상에 '새로 들어왔을 때'부터 2.2초를 셉니다. 한 번 누른 뒤에는
     손이 그 요소를 벗어나야 다시 셉니다(연속 클릭 방지).
   · 스크롤로 버튼이 손 밑으로 들어온 경우는 누르지 않고, 스크롤이 멈춘 뒤
     같은 자리에 손을 두면 그때부터 2.2초를 다시 셉니다.
   · 허브 안 게임(iframe)은 부모가 게임 위 띠에서 🏠 커서를 보이는 동안
     스스로 숨습니다(부모가 알려 주는 __MG_HOST__.bandTipY 기준) →
     원이 화면에 두 개 동시에 뜨지 않습니다.
   ===================================================================== */
(function () {
  'use strict';
  if (window.HandCursor) return;

  var C = 263.894;                    /* r=42 원 둘레 (2πr) */
  var CSS =
    '#hc{position:fixed;left:0;top:0;width:88px;height:88px;margin:-44px 0 0 -44px;pointer-events:none;' +
    'z-index:2147483000;will-change:transform;opacity:0;transition:opacity .16s}' +
    '#hc.on{opacity:1}' +
    '#hc svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible;' +
    'filter:drop-shadow(0 0 6px rgba(56,189,248,.55))}' +
    '#hc .hc-bg{fill:rgba(6,12,24,.28);stroke:rgba(191,230,255,.55);stroke-width:2.4}' +
    '#hc .hc-pg{fill:none;stroke:#fbbf24;stroke-width:6.5;stroke-linecap:round;' +
    'stroke-dasharray:' + C + ';stroke-dashoffset:' + C + ';transform:rotate(-90deg);transform-origin:50px 50px}' +
    '#hc.lock .hc-pg{stroke:#34d399}' +
    '#hc .hc-dot{position:absolute;left:50%;top:50%;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;' +
    'background:#e0f2fe;box-shadow:0 0 10px #38bdf8,0 0 22px rgba(56,189,248,.8)}' +
    '#hc .hc-tip{position:absolute;left:50%;top:100%;transform:translateX(-50%);margin-top:1px;white-space:nowrap;' +
    'font:900 12px -apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:#e0f2fe;' +
    'background:rgba(6,12,24,.88);border:1px solid rgba(148,163,184,.5);border-radius:999px;padding:2px 9px;' +
    'opacity:0;transition:opacity .15s}' +
    '#hc.tgt .hc-tip{opacity:1}' +
    '.hc-hot{outline:3px solid #fbbf24 !important;outline-offset:3px;' +
    'box-shadow:0 0 18px rgba(251,191,36,.55) !important}';

  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };

  /* 허브(부모) 안 게임이면 부모가 알려 주는 '띠 경계(손 좌표)'를 읽습니다. */
  var inFrame = (window.parent && window.parent !== window);
  function parentBandTip() {
    if (!inFrame) return 0;
    try {
      var h = window.parent.__MG_HOST__;
      if (!h) return 0;
      var v = h.bandTipY;
      return (typeof v === 'number' && v > 0) ? v : 0;
    } catch (e) {
      inFrame = false;          /* cross-origin 이면 다시 묻지 않음 */
      return 0;
    }
  }

  function attach(o) {
    o = o || {};
    var dwell = o.dwell || 2200;
    var smooth = o.smooth == null ? .13 : o.smooth;        /* 스무딩 시정수(초) */
    var dead = o.deadZone == null ? 3.5 : o.deadZone;      /* 데드존(px) */
    var holdMs = o.holdMs == null ? 500 : o.holdMs;        /* 손 잠금(ms) */
    var switchDy = o.switchDy == null ? .12 : o.switchDy;  /* 다른 손이 이만큼 더 높아야 교체 */
    var graceMs = o.graceMs == null ? 180 : o.graceMs;     /* 잡은 손이 잠깐 안 잡혀도 버티는 시간(ms) */
    var fastLow = o.fastLowY == null ? .45 : o.fastLowY;   /* 이보다 아래에 있던 손이면 */
    var fastHigh = o.fastHighY == null ? .35 : o.fastHighY;/* 다른 손을 이만큼 위로 들면 즉시 교체 */
    var tipGain = o.tipGain == null ? 1.15 : o.tipGain;    /* 손목→검지 외삽 배수 */
    var regionHyst = o.regionHyst == null ? 0 : o.regionHyst;
    var ARM_DELAY = 420;                                   /* 스크롤 멈춘 뒤 다시 세기까지(ms) */

    /* gain: [좌우, 상하] 화면 끝까지 닿게 조금 넓혀서 매핑. 함수로 화면마다 바꿀 수 있음 */
    function gainOf() {
      var g = (typeof o.gain === 'function') ? o.gain() : o.gain;
      return [ (g && g[0]) || 1.5, (g && g[1]) || 1.55 ];
    }

    var el = null, pg = null, tip = null;
    var target = null, hot = null, t0 = 0, locked = false;
    var seen = false;       /* 이번에 커서가 나타난 뒤로 이미 보였는지 */
    var armed = false;      /* 새로 '들어온' 대상일 때만 2.2초를 셈 */
    var hist = [];          /* 최근 위치 (손이 실제로 움직였는지 판단) */
    var x = 0, y = 0, first = true, lastT = 0, shown = false;
    var inRegion = false;
    var picked = null, pickedAt = 0;        /* 'L' / 'R' 손 전환 잠금 */
    var lastHand = null, lostAt = 0;        /* 잡은 손의 마지막 좌표 / 안 잡히기 시작한 시각 */
    var scrollAt = 0, scrollTgt = null;     /* 스크롤로 들어온 대상 */
    var hidPos = null;                      /* 숨기기 직전 커서 위치(다시 나타날 때 '손이 크게 움직였는지') */

    function build() {
      if (el) return;
      var st = document.createElement('style'); st.id = 'hc-style';
      st.textContent = CSS; document.head.appendChild(st);
      el = document.createElement('div');
      el.id = 'hc'; el.setAttribute('aria-hidden', 'true');
      el.innerHTML = '<svg viewBox="0 0 100 100"><circle class="hc-bg" cx="50" cy="50" r="42"/>' +
        '<circle class="hc-pg" cx="50" cy="50" r="42"/></svg><i class="hc-dot"></i><span class="hc-tip"></span>';
      document.body.appendChild(el);
      pg = el.querySelector('.hc-pg'); tip = el.querySelector('.hc-tip');
    }

    /* ---------- 손 고르기 (더 높이 든 손 + 전환 잠금) ---------- */
    function pickHand(L) {
      var vis = function (i) {
        var q = L[i]; if (!q) return null;
        var v = (q.visibility == null) ? 1 : q.visibility;
        return v >= .3 ? q : null;
      };
      var lw = vis(15), li = vis(19), rw = vis(16), ri = vis(20);
      var hand = {};
      if (lw) hand.L = { w: lw, f: li || lw };
      if (rw) hand.R = { w: rw, f: ri || rw };
      var now = performance.now();
      if (!hand.L && !hand.R) { picked = null; lastHand = null; lostAt = 0; return null; }

      var cur = (picked && hand[picked]) ? hand[picked] : null;
      if (picked && cur) { lastHand = cur; lostAt = 0; }
      else if (picked) { if (!lostAt) lostAt = now; }

      /* 잡은 손이 잠깐(180ms 이내) 안 잡혀도 곧바로 반대쪽(아래) 손으로 점프하지 않고
         마지막 좌표를 잠깐 유지 → 구석에서 1~2프레임 가려질 때 커서가 튀며
         띠(region)를 벗어나 hide() 되는 깜박임·버벅임 방지 */
      if (!cur && picked && lastHand && lostAt && now - lostAt <= graceMs) {
        return { w: lastHand.w, f: lastHand.f };
      }

      if (!cur) {
        /* 새로 고르기: 화면 위쪽(=카메라 앞에서 더 높이 든) 손 */
        var best = null, bk = null;
        for (var k in hand) {
          if (!hand.hasOwnProperty(k)) continue;
          if (!best || hand[k].f.y < best.f.y) { best = hand[k]; bk = k; }
        }
        picked = bk; pickedAt = now; lastHand = best; lostAt = 0;
        return best;
      }
      var other = hand[picked === 'L' ? 'R' : 'L'];
      /* 손을 위로 쭉 들었을 때(예: 허브 위 🏠 를 고르려고)는 500ms 를 기다리지 않고
         바로 그 손으로 — 아래에 있던 손(.45 아래)이 위로 올라온 손(.35 위)으로 교체 */
      var top = !!other && cur.f.y > fastLow && other.f.y < fastHigh;
      /* 잡은 손을 유지하다가, 잠금 시간이 지나고 다른 손이 확실히(0.12) 더 높을 때만 교체 */
      if (other && (top || now - pickedAt >= holdMs) && other.f.y < cur.f.y - switchDy) {
        picked = picked === 'L' ? 'R' : 'L'; pickedAt = now; lastHand = other; lostAt = 0;
        return other;
      }
      return cur;
    }

    /* ---------- 손끝 추정 (거울 좌표) ---------- */
    function tipPoint() {
      var p = null;
      try { p = o.poses ? o.poses() : null; } catch (e) { p = null; }
      if (!p || !p.length) return null;
      var L = p[0];
      if (!L) return null;
      var h = pickHand(L);
      if (!h) return null;
      var w = h.w, f = h.f;
      /* 손목→검지 1.15배: 예전 1.7배보다 증폭이 작아 손떨림이 그대로 커지지 않음 */
      return { x: w.x + (f.x - w.x) * tipGain, y: w.y + (f.y - w.y) * tipGain };
    }

    function setHot(n) {
      if (hot === n) return;
      if (hot && hot.classList) hot.classList.remove('hc-hot');
      hot = n;
      if (hot && hot.classList) hot.classList.add('hc-hot');
    }

    function hide() {
      if (el && shown) { el.classList.remove('on'); shown = false; hidPos = { x: x, y: y }; }
      setHot(null); target = null; locked = false; armed = false; seen = false; hist = [];
      scrollAt = 0; scrollTgt = null;
      inRegion = false;
      picked = null;                                 /* 다시 나타날 때 그 순간 가장 높은 손으로 새로 고름 */
      lastHand = null; lostAt = 0;
      first = true;                                  /* 다시 나타날 때 손 위치로 바로 */
      lastT = 0;
    }

    function hitTest(px, py) {
      var e = document.elementFromPoint(px, py);
      if (!e) return null;
      var sel = (typeof o.target === 'function') ? o.target() : o.target;
      if (!sel) return null;
      var n = e.closest ? e.closest(sel) : null;
      if (!n) return null;
      if (n.disabled || n.getAttribute('aria-disabled') === 'true') return null;
      var cs = getComputedStyle(n);
      if (cs.display === 'none' || cs.visibility === 'hidden' || cs.pointerEvents === 'none') return null;
      return n;
    }

    function label(n) {
      var t = n.getAttribute('aria-label') || n.textContent || '';
      return (t || '').replace(/\s+/g, ' ').trim().slice(0, 12);
    }

    function fire(n, now) {
      locked = true; t0 = now;
      try { n.click(); } catch (e) {}
      if (o.onClick) { try { o.onClick(n); } catch (e) {} }
    }

    function step(ts) {
      var on = true;
      try { on = o.active ? !!o.active() : true; } catch (e) { on = false; }
      if (!on) { if (el) hide(); return; }
      build();

      var t = tipPoint();
      if (!t) { hide(); return; }

      /* 허브 안 게임: 부모가 게임 위 띠에서 🏠 커서를 보이는 손 높이면 숨김 (원 2개 방지) */
      var btip = parentBandTip();
      if (btip && t.y < btip) { hide(); return; }

      /* 거울 + 화면 밖까지 닿도록 살짝 넓혀서 매핑 */
      var gg = gainOf();
      var rawSx = clamp(.5 + ((1 - t.x) - .5) * gg[0], 0, 1);
      var rawSy = clamp(.5 + (t.y - .5) * gg[1], 0, 1);
      var tx = rawSx * window.innerWidth, ty = rawSy * window.innerHeight;

      /* 보여 줄 구간(허브 상단 띠 등) — 원본 좌표로 판정하고 경계엔 히스테리시스 */
      var r = null;
      try { r = o.region ? o.region() : null; } catch (e) { r = null; }
      if (r) {
        if (ty <= r.bottom && ty >= r.top - regionHyst) inRegion = true;
        else if (ty > r.bottom + regionHyst || ty < r.top - regionHyst) inRegion = false;
        if (!inRegion) { hide(); return; }
      } else inRegion = false;

      /* 스무딩(0.13s) + 데드존(3.5px) — 손이 멈춰 있으면 원이 떨지 않음 */
      var dt = lastT ? Math.min(.12, (ts - lastT) / 1000) : .016;
      if (first) { x = tx; y = ty; first = false; }
      else {
        var ddx = tx - x, ddy = ty - y;
        if (ddx * ddx + ddy * ddy > dead * dead) {
          var k = 1 - Math.exp(-dt / smooth);
          x += ddx * k; y += ddy * k;
        }
      }
      lastT = ts;

      if (!shown) { el.classList.add('on'); shown = true; }
      if (el.getAttribute('data-hand') !== (picked || '')) el.setAttribute('data-hand', picked || '');
      el.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';

      /* 숨겠다가 다시 나타난 경우: 손이 멀리서 왔으면 '움직여 들어온' 것으로 봄 */
      var fresh = !seen;
      var jump = hidPos ? Math.hypot(x - hidPos.x, y - hidPos.y) : 0;

      /* 손이 실제로 움직였는지 — 화면이 스크롤되어 버튼이 손 밑으로 들어온 경우는 누르지 않음 */
      hist.push({ t: ts, x: x, y: y });
      while (hist.length > 1 && ts - hist[0].t > 600) hist.shift();
      var moved = false;
      for (var hi = 0; hi < hist.length; hi++) {
        if (Math.hypot(hist[hi].x - x, hist[hi].y - y) > 8) { moved = true; break; }
      }

      var scr = false;
      try { scr = o.scrolling ? !!o.scrolling() : false; } catch (e) { scr = false; }

      var n = hitTest(x, y);
      if (n !== target) {
        /* 커서가 새로 나타난 바로 그 자리에 버튼이 있어도 저절로 눌리지 않게:
           바깥에 있다가 '손을 움직여' 들어온 대상만 2.2초를 셈. 스크롤 중이면 제외.
           다만 숨은 뒤 손을 크게 옮겨 와 다시 나타났으면 움직여 들어온 것으로 인정. */
        var came = moved || (fresh && jump > 36);
        var entering = !!n && came && !scr && (!fresh || jump > 36);
        if (n && scr) { scrollAt = ts; scrollTgt = n; }
        else { scrollAt = 0; scrollTgt = null; }
        target = n; t0 = ts; locked = false; armed = entering;
      } else if (n && !armed && !locked && scrollAt && !scr && n === scrollTgt && ts - scrollAt > ARM_DELAY) {
        /* 자동 스크롤이 멈춘 뒤 같은 자리에 손을 두고 있으면 그때부터 다시 2.2초를 셈 */
        armed = true; t0 = ts;
      }
      seen = true;
      hidPos = null;
      setHot(target);

      if (target && armed && !locked) {
        var p = clamp((ts - t0) / dwell, 0, 1);
        pg.style.strokeDashoffset = (C * (1 - p)).toFixed(1);
        if (p >= 1) { el.classList.add('lock'); fire(target, ts); }
        else el.classList.remove('lock');
      } else if (!target) {
        pg.style.strokeDashoffset = C;
        el.classList.remove('lock');
      }

      var on2 = !!target;
      el.classList.toggle('tgt', on2);
      if (on2) {
        var lb = label(target);
        if (tip.textContent !== lb) tip.textContent = lb;
      }

      if (o.onStep) { try { o.onStep({ x: x, y: y, rawX: tx, rawY: ty, sx: rawSx, sy: rawSy, t: t }); } catch (e) {} }
    }

    function loop(ts) {
      raf = requestAnimationFrame(loop);
      step(ts);
    }
    var raf = requestAnimationFrame(loop);

    return {
      refresh: function () { lastT = 0; first = true; },
      hide: function () { if (el) hide(); },
      reset: function () { target = null; locked = false; if (el) { pg.style.strokeDashoffset = C; el.classList.remove('lock'); } },
      pos: function () { return { x: x, y: y, on: shown, hand: picked }; },
      hand: function () { return picked; }
    };
  }

  window.HandCursor = { attach: attach, DWELL: 2200 };
})();
