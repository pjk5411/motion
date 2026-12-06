/* 처음 한 번 하는 연습 안내: 움직이는 시범 그림을 보여 주고, "연습 해보기"를 누르면 연습 판을 한 번 하게 합니다.
   사용법: Tutorial.needs('키') → true 이면 Tutorial.show({title, steps:[{demo, name, text}], onGo, onSkip})
           연습을 마치거나 건너뛰면 Tutorial.done('키') 를 불러 다음부터는 나오지 않게 합니다. */
(function () {
  var T = window.Tutorial = {};
  T.needs = function (k) { try { return !localStorage.getItem('tuto-' + k); } catch (e) { return false; } };
  T.done = function (k) { try { localStorage.setItem('tuto-' + k, '1'); } catch (e) {} };

  /* ---------- 막대 사람 시범 ---------- */
  var CY = '#3fd6ff', YEL = '#ffd23f', RED = '#ff4d6d';
  function base() {
    return { head: [0, -2.05], ls: [-.45, -1.55], rs: [.45, -1.55], le: [-.7, -1.0], re: [.7, -1.0], lw: [-.75, -.45], rw: [.75, -.45],
             lh: [-.28, 0], rh: [.28, 0], lk: [-.3, .95], rk: [.3, .95], la: [-.3, 1.9], ra: [.3, 1.9] };
  }
  function shift(j, dx, dy) { for (var k in j) { j[k] = [j[k][0] + dx, j[k][1] + (dy || 0)]; } }
  var sm = function (x) { return x * x * (3 - 2 * x); };
  var bump = function (p, c, w) { var d = (p - c) / w; return Math.exp(-d * d); };

  /* 장작 패기 시범 몸짓: 손 올리기(up) → 앉으며 내리치기(dn) → 일어서기(back) */
  function chopPose(t, c, kind, twice) {
    var p = (t * (twice ? .22 : .4)) % 1, cyc = twice ? (p * 2) % 1 : p, n = twice ? Math.floor(p * 2) : 1, j = base();
    var up = sm(Math.min(1, cyc / .3)), dn = sm(Math.min(1, Math.max(0, (cyc - .45) / .15))), back = sm(Math.min(1, Math.max(0, (cyc - .85) / .15)));
    var sq = dn * (1 - back), wu = up * (1 - dn), ws = dn * (1 - back), wr = Math.max(0, 1 - wu - ws), dy = .8 * sq;
    ['head', 'ls', 'rs', 'le', 're', 'lh', 'rh'].forEach(function (k) { j[k] = [j[k][0], j[k][1] + dy]; });
    j.lk = [-.3 - .55 * sq, .95 + .05 * sq]; j.rk = [.3 + .55 * sq, .95 + .05 * sq];
    [[-1, 'l'], [1, 'r']].forEach(function (a) {
      var s = a[0], k = a[1];
      j[k + 'w'] = [s * (.75 * wr + .12 * wu + .15 * ws), (-.45 + dy) * wr - 2.75 * wu + (-.2 + dy) * ws];
      j[k + 'e'] = [s * (.7 * wr + .5 * wu + .5 * ws), (-1.0 + dy) * wr - 2.05 * wu + (-1.0 + dy) * ws];
    });
    var hit = dn > .9 && back < .5;
    c.log = { x: 0, y: 1.3, kind: kind, split: (hit && n === (twice ? 1 : 1)) ? Math.min(1, (cyc - .6) / .2) : 0, crack: twice && n === 0 && cyc > .6 };
    c.check = hit && (!twice || n === 1);
    return j;
  }

  /* 종류별로 관절 위치와 곁다리 그림을 만듦. t: 초 */
  var DEMOS = {
    side: function (t, c) {                          /* 돌이 떨어지는 곳(빨간 원)에서 옆으로 비킴 */
      var p = (t * .45) % 1, j = base(), away = sm(Math.min(1, Math.max(0, (p - .15) / .3))) * (p < .8 ? 1 : 1 - sm((p - .8) / .2));
      shift(j, -away * 2.1, 0);
      c.ring = { x: 0, y: .3, r: 1.0, p: p };
      c.rock = { x: 0, y: -3.2 + 3.5 * Math.min(1, p / .6), on: p < .62 };
      c.arrow = away > .1 ? { x: -.9, y: -2.9, d: -1 } : null;
      return j;
    },
    duck: function (t, c) {                           /* 눈덩이가 머리 높이로 지나갈 때 숙임 */
      var p = (t * .4) % 1, q = bump(p, .5, .14), j = base();
      j.head = [0, -2.05 + 1.0 * q]; j.ls = [-.45, -1.55 + .95 * q]; j.rs = [.45, -1.55 + .95 * q];
      j.le = [-.75 - .1 * q, -1.0 + .8 * q]; j.re = [.75 + .1 * q, -1.0 + .8 * q];
      j.lw = [-.8, -.45 + .55 * q]; j.rw = [.8, -.45 + .55 * q];
      j.lh = [-.28, .0 + .7 * q]; j.rh = [.28, .0 + .7 * q];
      j.lk = [-.3 - .5 * q, .95 - .05 * q]; j.rk = [.3 + .5 * q, .95 - .05 * q];
      c.ball = { x: -4 + 8 * p, y: -2.1, r: .5 };
      return j;
    },
    shield: function (t, c) {                         /* 번개가 칠 때 양팔을 벌려 방어막 */
      var p = (t * .4) % 1, q = sm(Math.min(1, Math.max(0, (p - .1) / .2))) * (p < .85 ? 1 : 1 - sm((p - .85) / .15)), j = base();
      j.le = [-.7 - .5 * q, -1.55 + .55 * q]; j.re = [.7 + .5 * q, -1.55 + .55 * q];
      j.lw = [-.75 - 1.15 * q, -.45 - 1.1 * q]; j.rw = [.75 + 1.15 * q, -.45 - 1.1 * q];
      c.dome = q;
      c.bolt = (p > .45 && p < .65) ? { x: 0, y0: -4.2, y1: -2.9 } : null;
      return j;
    },
    run: function (t, c) {                            /* 제자리 달리기: 무릎을 번갈아 높이 */
      var s = Math.sin(t * 7), j = base(), a = Math.max(0, s), b = Math.max(0, -s);
      j.lk = [-.3, .95 - .75 * a]; j.la = [-.3, 1.9 - 1.2 * a - .25 * a];
      j.rk = [.3, .95 - .75 * b]; j.ra = [.3, 1.9 - 1.2 * b - .25 * b];
      j.le = [-.8, -1.0]; j.re = [.8, -1.0];
      j.lw = [-.7 + .5 * s, -.7 - .25 * Math.abs(s)]; j.rw = [.7 - .5 * s, -.7 - .25 * Math.abs(s)];
      shift(j, 0, -.12 * Math.abs(s));
      c.wall = .5 + .35 * Math.sin(t * 1.3);
      return j;
    },
    receive: function (t, c) {                        /* 두 손을 모아 낮게, 공을 받음 */
      var p = (t * .5) % 1, j = base();
      j.le = [-.45, -.85]; j.re = [.45, -.85]; j.lw = [-.12, -.25]; j.rw = [.12, -.25];
      j.lk = [-.35, .95]; j.rk = [.35, .95];
      c.ring = { x: 0, y: -.1, r: .75, p: p };
      c.ball = { x: .0, y: -3.4 + 3.1 * Math.min(1, p / .6) - (p > .6 ? 1.1 * Math.sin((p - .6) / .4 * Math.PI) : 0), r: .45 };
      return j;
    },
    spike: function (t, c) {                          /* 손을 위로 올렸다가 아래로 내려침 */
      var p = (t * .5) % 1, j = base(), up = sm(Math.min(1, p / .4)), dn = sm(Math.min(1, Math.max(0, (p - .5) / .15)));
      var h = up * (1 - dn);
      j.re = [.7 + .25 * h, -1.0 - .8 * h - .0 * dn]; j.rw = [.75 + .15 * h, -.45 - 2.1 * h + .3 * dn];
      c.ring = { x: 1.0, y: -2.3, r: .8, p: p };
      c.ball = { x: 1.0, y: -2.3 + (p > .55 ? 2.6 * Math.min(1, (p - .55) / .2) : 0), r: .42, fade: p > .75 };
      return j;
    },
    catchbug: function (t, c) {                       /* 두 손목을 모아 벌레를 잡음 */
      var bx = Math.sin(t * 1.4) * 1.1, by = -1.6 + Math.cos(t * 2.1) * .5, j = base();
      var lag = function (v, k) { return v; };
      j.lw = [bx - .12, by]; j.rw = [bx + .12, by];
      j.le = [-.75 + bx * .35, -1.1 + (by + 1.0) * .4]; j.re = [.75 + bx * .35, -1.1 + (by + 1.0) * .4];
      c.bug = { x: bx, y: by };
      return j;
    },
    mole: function (t, c) {                           /* 두더지가 나온 쪽 바닥으로 발을 옮겨 밟음 */
      var p = (t * .4) % 1, side = Math.floor(t * .4 / 1) % 2 ? -1 : 1, step = sm(Math.min(1, Math.max(0, (p - .3) / .25))) * (p < .85 ? 1 : 0), j = base();
      j.ra = [side > 0 ? .3 + 1.9 * step : .3, 1.9 - .5 * Math.sin(step * Math.PI)]; j.rk = [side > 0 ? .3 + .9 * step : .3, .95];
      j.la = [side < 0 ? -.3 - 1.9 * step : -.3, 1.9 - .5 * Math.sin(step * Math.PI)]; j.lk = [side < 0 ? -.3 - .9 * step : -.3, .95];
      c.mole = { x: side * 2.2, y: 1.9, up: p > .08 && p < .85, side: side };
      return j;
    },
    slack: function (t, c) {                          /* 감시자는 등 돌림: 팔 흔들기 → 만세 → 몸 흔들기 */
      var p = (t * .3) % 1, j = base(), w = Math.sin(t * 9);
      if (p < .34) { j.le = [-.9, -1.5 + .2 * w]; j.lw = [-1.1 + .3 * w, -1.7 + .4 * w]; j.re = [.9, -1.5 - .2 * w]; j.rw = [1.1 - .3 * w, -1.7 - .4 * w]; }
      else if (p < .67) { j.le = [-.8, -2.0]; j.lw = [-.75, -2.7 + .15 * w]; j.re = [.8, -2.0]; j.rw = [.75, -2.7 - .15 * w]; }
      else { var s = Math.sin(t * 5) * .5; shift(j, s, 0); j.head = [s * 1.4, -2.05]; }
      c.watch = { front: false, x: -2.6, y: -2.6 };
      return j;
    },
    freeze: function (t, c) {                         /* 빨간 테두리 경고 → 감시자가 돌아봄 → 손 내리고 딱 멈춤 */
      var p = (t * .3) % 1, j = base();
      if (p < .3) { j.le = [-.8, -1.9]; j.lw = [-.75, -2.6 + .2 * Math.sin(t * 9)]; j.re = [.8, -1.9]; j.rw = [.75, -2.6 - .2 * Math.sin(t * 9)]; c.flash = true; }
      c.watch = { front: p >= .3, x: -2.6, y: -2.6 };
      c.check = p > .6;
      return j;
    },
    nagswat: function (t, c) {                        /* 날아오는 잔소리 말풍선을 손으로 휘둘러 깨뜨림 */
      var p = (t * .5) % 1, j = base(), sw = sm(Math.min(1, Math.max(0, (p - .25) / .2))) * (p < .6 ? 1 : 1 - sm((p - .6) / .2));
      var bx = 3.4 - 2.2 * Math.min(1, p / .45);
      j.re = [.7 + .5 * sw, -1.1 - .3 * sw]; j.rw = [.75 + 1.0 * sw, -.45 - 1.0 * sw];
      c.bub = { x: bx, y: -1.5, w: 1.9, h: .9, col: '#ff6a3d', broken: p > .45 ? Math.min(1, (p - .45) / .35) : null, lines: 2 };
      c.arrow = null;
      return j;
    },
    nagkeep: function (t, c) {                        /* 초록 행복 말풍선은 치지 않고 가운데로 받음 */
      var p = (t * .4) % 1, j = base();
      c.bub = { x: -3.4 + 3.4 * Math.min(1, p / .6), y: -2.0, w: 1.9, h: .9, col: '#6bf178', broken: p > .66 ? Math.min(1, (p - .66) / .3) : null, lines: 2, soft: true };
      c.check = p > .7;
      return j;
    },
    nagboss: function (t, c) {                        /* 큰 보라색 보스 잔소리: 양손으로 3번 */
      var p = (t * .3) % 1, j = base(), n = p < .35 ? 0 : p < .5 ? 1 : p < .65 ? 2 : 3;
      var ph = (p - .35) / .15, a = n >= 1 && n <= 3 ? Math.max(0, Math.sin(((p - .35) % .15) / .15 * Math.PI)) : 0, left = n === 2;
      if (n >= 1 && n <= 3) {
        var useL = n === 2;
        if (useL) { j.le = [-.7 - .5 * a, -1.1 - .3 * a]; j.lw = [-.75 - 1.0 * a, -.45 - 1.0 * a]; }
        else { j.re = [.7 + .5 * a, -1.1 - .3 * a]; j.rw = [.75 + 1.0 * a, -.45 - 1.0 * a]; }
      }
      c.bub = { x: 3.0 - 1.8 * Math.min(1, p / .35), y: -1.5, w: 2.5, h: 1.3, col: '#a06bff', broken: p > .66 ? Math.min(1, (p - .66) / .3) : null, lines: 3, hits: Math.min(3, n) };
      return j;
    },
    /* 장작 패기: 두 손 위로 → 앉으면서 아래로. twice 이면 황금 통나무(2번) */
    woodchop: function (t, c) { return chopPose(t, c, 'normal', false); },
    woodgold: function (t, c) { return chopPose(t, c, 'gold', true); },
    woodhold: function (t, c) {                       /* 바위·다람쥐 통나무: 빨간 경고 → 치지 않고 가만히 */
      var p = (t * .3) % 1, j = base();
      c.log = { x: 0, y: 1.3, kind: 'rock', split: 0 };
      c.flash = p < .6; c.check = p > .65;
      return j;
    },
    martup: function (t, c) {                         /* 위 칸 세일 상품: 그 줄로 옮겨 가서 한 손 번쩍 */
      var p = (t * .3) % 1, j = base(), mv = sm(Math.min(1, Math.max(0, (p - .1) / .25))), h = sm(Math.min(1, Math.max(0, (p - .45) / .15)));
      j.re = [.7 + .25 * h, -1.0 - .8 * h]; j.rw = [.75 + .15 * h, -.45 - 2.1 * h];
      shift(j, 2.4 * mv, 0);
      c.cols = true; c.card = { x: 3.15, y: -2.95, col: 'sale', txt: '50%', a: p > .75 ? Math.max(0, 1 - (p - .75) / .2) : 1 };
      c.check = p > .62 && p < .95;
      return j;
    },
    martdown: function (t, c) {                       /* 아래 칸 세일 상품: 그 줄로 옮겨 가서 앉기 */
      var p = (t * .3) % 1, j = base(), mv = sm(Math.min(1, Math.max(0, (p - .1) / .25))), q = sm(Math.min(1, Math.max(0, (p - .45) / .15)));
      j.head = [0, -2.05 + 1.0 * q]; j.ls = [-.45, -1.55 + .95 * q]; j.rs = [.45, -1.55 + .95 * q];
      j.le = [-.75 - .1 * q, -1.0 + .8 * q]; j.re = [.75 + .1 * q, -1.0 + .8 * q];
      j.lw = [-.8, -.45 + .55 * q]; j.rw = [.8, -.45 + .55 * q];
      j.lh = [-.28, .0 + .7 * q]; j.rh = [.28, .0 + .7 * q];
      j.lk = [-.3 - .5 * q, .95 - .05 * q]; j.rk = [.3 + .5 * q, .95 - .05 * q];
      shift(j, -2.2 * mv, 0);
      c.cols = true; c.card = { x: -3.85, y: 1.2, col: 'sale', txt: '50%', a: p > .75 ? Math.max(0, 1 - (p - .75) / .2) : 1 };
      c.check = p > .62 && p < .95;
      return j;
    },
    martpass: function (t, c) {                       /* 빨간 정가 상품: 손도 앉기도 하지 않고 그냥 넘김 */
      var p = (t * .3) % 1, j = base();
      c.cols = true; c.card = { x: 0, y: -2.95, col: 'full', txt: '정가', a: p > .7 ? Math.max(0, 1 - (p - .7) / .25) : 1 };
      c.check = p > .6 && p < .95;
      return j;
    },
    pose: function (t, c) {                           /* 화면 속 포즈를 똑같이 따라 함 */
      var p = (t * .35) % 1, q = sm(Math.min(1, Math.max(0, (p - .3) / .3))), j = base();
      j.le = [-.7 - .8 * q, -1.55 + .55 * q]; j.re = [.7 + .8 * q, -1.55 + .55 * q];
      j.lw = [-.75 - 1.4 * q, -.45 - 1.1 * q]; j.rw = [.75 + 1.4 * q, -.45 - 1.1 * q];
      c.check = q > .9;
      return j;
    },
    climb: function (t, c) {                          /* 빌딩 오르기: 왼손·오른손을 번갈아 머리 위로 쭉 뻗음 */
      var s = Math.sin(t * 4.2), a = sm(Math.max(0, s)), b = sm(Math.max(0, -s)), j = base();
      j.le = [-.6, -1.55 - .85 * a]; j.lw = [-.5, -.45 - 2.6 * a];
      j.re = [.6, -1.55 - .85 * b]; j.rw = [.5, -.45 - 2.6 * b];
      shift(j, 0, .06 * Math.abs(s));
      c.bricks = t; c.web = [a > .5 ? { x: j.lw[0], y: j.lw[1] } : null, b > .5 ? { x: j.rw[0], y: j.rw[1] } : null];
      return j;
    },
    kneeup: function (t, c) {                         /* 빌딩 오르기: 무릎을 번갈아 높이 들어 올림 */
      var s = Math.sin(t * 5), j = base(), a = sm(Math.max(0, s)), b = sm(Math.max(0, -s));
      j.lk = [-.3, .95 - .8 * a]; j.la = [-.3, 1.9 - 1.15 * a - .25 * a];
      j.rk = [.3, .95 - .8 * b]; j.ra = [.3, 1.9 - 1.15 * b - .25 * b];
      j.le = [-.8, -1.0]; j.re = [.8, -1.0];
      shift(j, 0, -.1 * Math.abs(s));
      c.bricks = t * .8;
      return j;
    },
    /* BODY CHAOS: 양손 번쩍 / 문어 팔 / 오리 스쿼트 / 좌우 휘청 / 흔들기 / 만세 후 웅크리기 / 장난 지령 */
    chaosup: function (t, c) {
      var p = (t * .5) % 1, q = sm(Math.min(1, p / .3)) * (p < .8 ? 1 : 1 - sm((p - .8) / .2)), w = Math.sin(t * 9) * .12, j = base();
      j.le = [-.7 - .1 * q, -1.0 - 1.0 * q]; j.re = [.7 + .1 * q, -1.0 - 1.0 * q];
      j.lw = [-.75 + .05 * q - w * q, -.45 - 2.3 * q]; j.rw = [.75 - .05 * q + w * q, -.45 - 2.3 * q];
      c.check = q > .9; return j;
    },
    chaosoct: function (t, c) {
      var p = (t * .5) % 1, q = sm(Math.min(1, p / .3)) * (p < .8 ? 1 : 1 - sm((p - .8) / .2)), w = Math.sin(t * 9) * .12, j = base();
      j.le = [-.7 - .5 * q, -1.0 - .5 * q]; j.re = [.7 + .5 * q, -1.0 - .5 * q];
      j.lw = [-.75 - 1.35 * q, -.45 - 1.1 * q + w * q]; j.rw = [.75 + 1.35 * q, -.45 - 1.1 * q - w * q];
      c.check = q > .9; return j;
    },
    chaossquat: function (t, c) {
      var p = (t * .4) % 1, q = bump(p, .5, .16), j = base();
      ['head', 'ls', 'rs', 'le', 're', 'lh', 'rh'].forEach(function (k) { j[k] = [j[k][0], j[k][1] + .8 * q]; });
      j.lw = [-.8, -.45 + .8 * q]; j.rw = [.8, -.45 + .8 * q];
      j.lk = [-.3 - .55 * q, .95 + .05 * q]; j.rk = [.3 + .55 * q, .95 + .05 * q];
      c.check = q > .8; return j;
    },
    chaoslean: function (t, c) {                      /* 윗몸만 왼쪽·오른쪽으로 기울임 (발·엉덩이는 그대로) */
      var q = Math.sin(t * 1.5), j = base(), f = {head: 1, ls: .75, rs: .75, le: .8, re: .8, lw: .75, rw: .75};
      for (var k in f) j[k] = [j[k][0] + q * f[k], j[k][1]];
      c.check = Math.abs(q) > .85; return j;
    },
    chaossway: function (t, c) {
      var q = Math.sin(t * 3.4) * .8, j = base(), f = {head: 1, ls: .75, rs: .75, le: .8, re: .8, lw: .75, rw: .75};
      for (var k in f) j[k] = [j[k][0] + q * f[k], j[k][1]];
      return j;
    },
    chaoscombo: function (t, c) {                     /* 먼저 만세, 그다음 앉아서 웅크림 */
      var p = (t * .3) % 1, j = base(), up = sm(Math.min(1, p / .2)) * (p < .45 ? 1 : 1 - sm(Math.min(1, (p - .45) / .1))), sq = sm(Math.min(1, Math.max(0, (p - .5) / .15))) * (p < .9 ? 1 : 0);
      ['head', 'ls', 'rs', 'le', 're', 'lh', 'rh'].forEach(function (k) { j[k] = [j[k][0], j[k][1] + .8 * sq]; });
      j.le = [-.7 - .05 * up, -1.0 - 1.0 * up + .8 * sq * (1 - up)]; j.re = [.7 + .05 * up, -1.0 - 1.0 * up + .8 * sq * (1 - up)];
      j.lw = [-.75 + .05 * up, -.45 - 2.3 * up + .8 * sq * (1 - up)]; j.rw = [.75 - .05 * up, -.45 - 2.3 * up + .8 * sq * (1 - up)];
      j.lk = [-.3 - .55 * sq, .95 + .05 * sq]; j.rk = [.3 + .55 * sq, .95 + .05 * sq];
      c.check = sq > .8; return j;
    },
    chaosprank: function (t, c) {                     /* 말풍선은 "왼쪽!"(가짜)이지만 진짜 미션은 오른쪽으로 기울이기 */
      var p = (t * .35) % 1, q = sm(Math.min(1, Math.max(0, (p - .3) / .25))), j = base(), f = {head: 1, ls: .75, rs: .75, le: .8, re: .8, lw: .75, rw: .75};
      for (var k in f) j[k] = [j[k][0] + q * f[k], j[k][1]];
      c.bub = {x: -2.6, y: -2.4, w: 1.9, h: .9, col: '#a06bff', broken: null, lines: 1, soft: false};
      c.check = q > .9; return j;
    },
    lean: function (t, c) {                           /* 위에서 물건이 떨어질 때 몸을 왼쪽·오른쪽으로 기울여 피함 */
      var q = Math.sin(t * 1.3), j = base(), p2 = (t * .55) % 1;
      var mv = function (k, f) { j[k] = [j[k][0] + q * f, j[k][1]]; };
      mv('head', .95); mv('ls', .7); mv('rs', .7); mv('le', .75); mv('re', .75); mv('lw', .7); mv('rw', .7); mv('lh', .12); mv('rh', .12);
      c.bricks = 0;
      c.pot = { x: 0, y: -3.3 + 3.3 * Math.min(1, p2 / .8) * Math.min(1, p2 / .8), on: p2 > .3 && p2 < .85 };
      c.redArrow = p2 <= .3 ? { x: 0, y: -2.9 } : null;
      return j;
    },
    /* 쌍성 궤도: 두 손을 모을수록 중력이 세져 구체가 가운데 코어로 빨려 들어감 */
    orbit_pull: function (t, c) {
      var p = (t * .32) % 1, j = base();
      var close = sm(Math.min(1, Math.max(0, (p - .12) / .42)));          /* 0=넓게 벌림 → 1=모음 */
      var k = 1.45 - .5 * close;                                          /* 두 손의 벌어짐 */
      j.lw = [-k, -1.15]; j.rw = [k, -1.15];
      j.le = [-k * 1.22, -.92]; j.re = [k * 1.22, -.92];
      var ox = 3.4 - 3.05 * sm(Math.min(1, Math.max(0, (p - .26) / .46)));
      c.corev = { x: 0, y: -1.15, r: .44, power: close, pop: p > .78 && p < .9 };
      c.sat = [{ x: j.lw[0], y: j.lw[1], col: '#7ce8ff' }, { x: j.rw[0], y: j.rw[1], col: '#ff8adf' }];
      c.orbs2 = [{ x: ox, y: -1.15 + .32 * Math.sin(p * 12), r: .18 }];
      c.tether = close;
      c.check = p > .78 && p < .9;
      return j;
    },
    /* 쌍성 궤도: 두 손이 부딪힐 만큼 가까워지면 위성 충돌 — 하트를 잃음 */
    orbit_guard: function (t, c) {
      var p = (t * .26) % 1, j = base();
      var close = sm(Math.min(1, Math.max(0, (p - .18) / .4)));
      var k = Math.max(.08, 1.15 - .95 * close);
      j.lw = [-k, -1.15]; j.rw = [k, -1.15];
      j.le = [-Math.max(.12, k * 1.3), -.92]; j.re = [Math.max(.12, k * 1.3), -.92];
      c.corev = { x: 0, y: -1.15, r: .44, power: close, pop: false };
      c.sat = [{ x: j.lw[0], y: j.lw[1], col: '#7ce8ff' }, { x: j.rw[0], y: j.rw[1], col: '#ff8adf' }];
      c.warn = close > .6;
      return j;
    }
  };

  function drawDemo(cv, kind, t) {
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height, S = H / 6.2, cx = W / 2, cy = H * .56;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, H);
    var g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0e1a2c'); g.addColorStop(1, '#060a1c');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(63,214,255,.08)'; ctx.lineWidth = 1;
    for (var x = 0; x < W; x += 24) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (var y = 0; y < H; y += 24) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    var c = {}, j = DEMOS[kind] ? DEMOS[kind](t, c) : base();
    var X = function (p) { return cx + p[0] * S; }, Y = function (p) { return cy + p[1] * S; };
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    /* 바닥 */
    ctx.strokeStyle = 'rgba(255,255,255,.25)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(10, cy + 1.95 * S); ctx.lineTo(W - 10, cy + 1.95 * S); ctx.stroke();
    /* 뒤쪽 곁다리 */
    if (c.ring) {
      var rr = c.ring.r * S * (.85 + .15 * Math.sin(t * 6));
      ctx.setLineDash([8, 6]); ctx.lineWidth = 3; ctx.strokeStyle = kind === 'side' ? RED : YEL;
      ctx.beginPath(); ctx.arc(cx + c.ring.x * S, cy + c.ring.y * S, rr, 0, 7); ctx.stroke(); ctx.setLineDash([]);
    }
    if (c.cols) {                                      /* 진열대 3열 구분선 */
      ctx.setLineDash([6, 6]); ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(63,214,255,.45)';
      [-1.55, 1.55].forEach(function (gx) { ctx.beginPath(); ctx.moveTo(cx + gx * S, 6); ctx.lineTo(cx + gx * S, H - 6); ctx.stroke(); });
      ctx.setLineDash([]);
    }
    if (c.card) {                                      /* 상품 카드: 노란색 세일 / 빨간색 정가 */
      var cd = c.card, kx = cx + cd.x * S, ky = cy + cd.y * S, kw = 1.4 * S, kh = 1.0 * S, sale = cd.col === 'sale';
      ctx.globalAlpha = cd.a == null ? 1 : cd.a;
      ctx.fillStyle = sale ? '#14233a' : '#3a0f1a'; ctx.strokeStyle = sale ? YEL : RED; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(kx - kw / 2 + 10, ky - kh / 2); ctx.arcTo(kx + kw / 2, ky - kh / 2, kx + kw / 2, ky + kh / 2, 10); ctx.arcTo(kx + kw / 2, ky + kh / 2, kx - kw / 2, ky + kh / 2, 10);
      ctx.arcTo(kx - kw / 2, ky + kh / 2, kx - kw / 2, ky - kh / 2, 10); ctx.arcTo(kx - kw / 2, ky - kh / 2, kx + kw / 2, ky - kh / 2, 10); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = sale ? YEL : RED; ctx.font = '900 ' + Math.round(S * .55) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(cd.txt, kx, ky); ctx.textBaseline = 'alphabetic'; ctx.globalAlpha = 1;
    }
    if (c.bricks != null) {                            /* 빌딩 벽: 올라갈수록 벽돌이 아래로 흘러감 */
      ctx.fillStyle = 'rgba(122,78,58,.55)'; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = 'rgba(255,255,255,.12)'; ctx.lineWidth = 2;
      var off = (c.bricks * S * .9) % (S * .6);
      for (var by2 = -S * .6; by2 < H + S; by2 += S * .6) {
        var yy2 = by2 + off; ctx.beginPath(); ctx.moveTo(0, yy2); ctx.lineTo(W, yy2); ctx.stroke();
        var sh = (Math.round((by2 + S) / (S * .6)) % 2) * S * .5;
        for (var bx2 = -S + sh; bx2 < W; bx2 += S) { ctx.beginPath(); ctx.moveTo(bx2, yy2); ctx.lineTo(bx2, yy2 + S * .6); ctx.stroke(); }
      }
    }
    if (c.wall != null) {
      ctx.fillStyle = 'rgba(110,76,44,.9)'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(cx - 2.3 * S + c.wall * 1.1 * S, 0);
      for (var yy = 0; yy <= H; yy += H / 8) ctx.lineTo(cx - 2.3 * S + c.wall * 1.1 * S + Math.sin(yy * .08 + t * 5) * 6, yy);
      ctx.lineTo(0, H); ctx.fill();
    }
    if (c.mole) {
      var mx = cx + c.mole.x * S, my = cy + c.mole.y * S;
      ctx.setLineDash([8, 6]); ctx.lineWidth = 3; ctx.strokeStyle = c.mole.up ? YEL : 'rgba(63,214,255,.7)';
      ctx.strokeRect(mx - .8 * S, cy - 1.2 * S, 1.6 * S, 3.15 * S); ctx.setLineDash([]);
      ctx.fillStyle = '#05071a'; ctx.beginPath(); ctx.ellipse(mx, my, .55 * S, .2 * S, 0, 0, 7); ctx.fill();
      if (c.mole.up) { ctx.fillStyle = '#b17a45'; ctx.beginPath(); ctx.arc(mx, my - .35 * S, .4 * S, Math.PI, 0); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(mx - .15 * S, my - .45 * S, .07 * S, 0, 7); ctx.arc(mx + .15 * S, my - .45 * S, .07 * S, 0, 7); ctx.fill(); }
    }
    /* 사람 */
    var seg = function (a, b) { ctx.moveTo(X(j[a]), Y(j[a])); ctx.lineTo(X(j[b]), Y(j[b])); };
    ctx.strokeStyle = CY; ctx.lineWidth = Math.max(4, S * .13); ctx.beginPath();
    seg('ls', 'rs'); seg('ls', 'le'); seg('le', 'lw'); seg('rs', 're'); seg('re', 'rw'); seg('ls', 'lh'); seg('rs', 'rh'); seg('lh', 'rh');
    seg('lh', 'lk'); seg('lk', 'la'); seg('rh', 'rk'); seg('rk', 'ra'); ctx.stroke();
    ctx.beginPath(); ctx.arc(X(j.head), Y(j.head), S * .36, 0, 7); ctx.lineWidth = Math.max(4, S * .1); ctx.stroke();
    ctx.fillStyle = '#fff';
    ['ls', 'rs', 'le', 're', 'lh', 'rh', 'lk', 'rk'].forEach(function (k) { ctx.beginPath(); ctx.arc(X(j[k]), Y(j[k]), S * .08, 0, 7); ctx.fill(); });
    ['lw', 'rw'].forEach(function (k) { ctx.fillStyle = YEL; ctx.beginPath(); ctx.arc(X(j[k]), Y(j[k]), S * .13, 0, 7); ctx.fill(); });
    ['la', 'ra'].forEach(function (k) { ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(X(j[k]), Y(j[k]), S * .12, 0, 7); ctx.fill(); });
    /* 앞쪽 곁다리 */
    if (c.web) {                                       /* 거미줄: 뻗은 손에서 위로 */
      ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = 3;
      c.web.forEach(function (w) { if (!w) return; ctx.beginPath(); ctx.moveTo(cx + w.x * S, cy + w.y * S); ctx.lineTo(cx + w.x * S + 6, 0); ctx.stroke(); });
    }
    if (c.redArrow) {                                  /* 위쪽 빨간 경고 화살표 */
      var ax = cx + c.redArrow.x * S, ay = cy + c.redArrow.y * S, ak = S * .5 * (1 + .12 * Math.sin(t * 14));
      ctx.fillStyle = RED; ctx.strokeStyle = '#05071a'; ctx.lineWidth = 4; ctx.beginPath();
      ctx.moveTo(ax - ak * .6, ay - ak); ctx.lineTo(ax + ak * .6, ay - ak); ctx.lineTo(ax + ak * .6, ay); ctx.lineTo(ax + ak * 1.1, ay); ctx.lineTo(ax, ay + ak * 1.1); ctx.lineTo(ax - ak * 1.1, ay); ctx.lineTo(ax - ak * .6, ay); ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    if (c.pot && c.pot.on) {                           /* 떨어지는 화분 */
      var px = cx + c.pot.x * S, py = cy + c.pot.y * S;
      ctx.fillStyle = '#c8643c'; ctx.strokeStyle = '#4a2410'; ctx.lineWidth = 3; ctx.beginPath();
      ctx.moveTo(px - .5 * S, py - .2 * S); ctx.lineTo(px + .5 * S, py - .2 * S); ctx.lineTo(px + .35 * S, py + .4 * S); ctx.lineTo(px - .35 * S, py + .4 * S); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#4fbf5a'; ctx.beginPath(); ctx.arc(px, py - .38 * S, .3 * S, 0, 7); ctx.fill();
    }
    if (c.rock && c.rock.on) { ctx.fillStyle = '#8a847b'; ctx.strokeStyle = '#2a2724'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx + c.rock.x * S, cy + c.rock.y * S, .6 * S, 0, 7); ctx.fill(); ctx.stroke(); }
    if (c.log) {                                       /* 통나무 (황금·바위 포함) */
      var L = c.log, lx = cx + L.x * S, ly = cy + L.y * S, lw = 1.15 * S, lh = 1.2 * S;
      var body = L.kind === 'gold' ? '#ffd23f' : L.kind === 'rock' ? '#8a847b' : '#a8693a', top = L.kind === 'gold' ? '#fff0a0' : L.kind === 'rock' ? '#b9b4ab' : '#e0b27a';
      var half = function (sx, off, rot) {
        ctx.save(); ctx.translate(lx + sx * (lw / 4 + off), ly); ctx.rotate(rot);
        ctx.fillStyle = body; ctx.strokeStyle = '#2a1608'; ctx.lineWidth = 3; ctx.fillRect(-lw / 4, -lh / 2, lw / 2, lh); ctx.strokeRect(-lw / 4, -lh / 2, lw / 2, lh);
        ctx.fillStyle = top; ctx.fillRect(-lw / 4, -lh / 2, lw / 2, lh * .16);
        ctx.restore();
      };
      if (L.split > 0) { half(-1, L.split * .5 * S, -L.split * .35); half(1, L.split * .5 * S, L.split * .35); }
      else {
        half(-1, 0, 0); half(1, 0, 0);
        if (L.crack) { ctx.strokeStyle = '#05071a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(lx, ly - lh / 2); ctx.lineTo(lx - 6, ly - lh / 6); ctx.lineTo(lx + 6, ly + lh / 6); ctx.stroke(); }
        if (L.kind === 'rock') { ctx.fillStyle = '#6f6a63'; ctx.beginPath(); ctx.arc(lx, ly - lh * .5, lw * .32, Math.PI, 0); ctx.fill(); }
      }
    }
    if (c.ball) {
      ctx.globalAlpha = c.ball.fade ? .35 : 1;
      ctx.fillStyle = kind === 'duck' ? '#eaf4ff' : '#fff'; ctx.strokeStyle = kind === 'duck' ? '#8fb2cf' : '#3fd6ff'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(cx + c.ball.x * S, cy + c.ball.y * S, c.ball.r * S, 0, 7); ctx.fill(); ctx.stroke(); ctx.globalAlpha = 1;
    }
    if (c.dome) {
      ctx.beginPath(); ctx.ellipse(cx, cy - .3 * S, 2.1 * S, 2.3 * S, 0, 0, 7);
      ctx.fillStyle = 'rgba(63,214,255,' + (.22 * c.dome) + ')'; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(160,240,255,' + c.dome + ')'; ctx.stroke();
    }
    if (c.bolt) {
      ctx.strokeStyle = '#fffbd0'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(cx, 0); ctx.lineTo(cx + 14, H * .14); ctx.lineTo(cx - 12, H * .22); ctx.lineTo(cx + 4, cy - 2.2 * S); ctx.stroke();
    }
    if (c.bug) {
      var bx = cx + c.bug.x * S, by = cy + c.bug.y * S;
      ctx.fillStyle = 'rgba(225,238,255,.7)'; ctx.beginPath(); ctx.ellipse(bx - .25 * S, by - .1 * S, .3 * S, .14 * S, -.5, 0, 7); ctx.ellipse(bx + .25 * S, by - .1 * S, .3 * S, .14 * S, .5, 0, 7); ctx.fill();
      ctx.fillStyle = '#7a6a58'; ctx.beginPath(); ctx.ellipse(bx, by, .14 * S, .35 * S, 0, 0, 7); ctx.fill();
    }
    if (c.bub) {                                       /* 말풍선 (시범용: 글자 대신 줄무늬) */
      var bb = c.bub, bbx = cx + bb.x * S, bby = cy + bb.y * S, bw = bb.w * S, bh = bb.h * S;
      if (bb.broken != null) {
        ctx.fillStyle = bb.col;
        for (var q = 0; q < 10; q++) { var aa = q / 10 * 6.283 + .3, dd = (.2 + bb.broken * 1.3) * S; ctx.globalAlpha = Math.max(0, 1 - bb.broken); ctx.fillRect(bbx + Math.cos(aa) * dd - 5, bby + Math.sin(aa) * dd - 5, 11, 11); }
        ctx.globalAlpha = 1;
      } else {
        var rr2 = Math.min(bh * .4, 14), x0 = bbx - bw / 2, y0 = bby - bh / 2;
        ctx.beginPath(); ctx.moveTo(x0 + rr2, y0); ctx.arcTo(x0 + bw, y0, x0 + bw, y0 + bh, rr2); ctx.arcTo(x0 + bw, y0 + bh, x0, y0 + bh, rr2);
        ctx.arcTo(x0, y0 + bh, x0, y0, rr2); ctx.arcTo(x0, y0, x0 + bw, y0, rr2); ctx.closePath();
        ctx.fillStyle = bb.col; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = '#05071a'; ctx.stroke();
        ctx.strokeStyle = bb.soft ? '#05071a' : '#fff'; ctx.lineWidth = 3;
        for (var ln = 0; ln < bb.lines; ln++) { var ly = bby + (ln - (bb.lines - 1) / 2) * bh * .26; ctx.beginPath(); ctx.moveTo(bbx - bw * .32, ly); ctx.lineTo(bbx + bw * (ln % 2 ? .18 : .32), ly); ctx.stroke(); }
        if (bb.hits != null) { ctx.fillStyle = '#ffd23f'; ctx.font = '900 ' + Math.round(S * .5) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.fillText('● '.repeat(bb.hits).trim() + ' ○'.repeat(3 - bb.hits), bbx, y0 - 6); }
      }
    }
    if (c.corev) {                                     /* 쌍성 궤도: 가운데 코어 + 두 위성(손) + 인력선 */
      var K = c.corev, kx = cx + K.x * S, ky = cy + K.y * S, kr = K.r * S;
      (c.sat || []).forEach(function (h) {
        var hx = cx + h.x * S, hy = cy + h.y * S, R2 = .4 * S;
        if (c.tether) {
          ctx.strokeStyle = h.col; ctx.globalAlpha = .16 + .5 * c.tether; ctx.lineWidth = 3; ctx.setLineDash([7, 9]);
          ctx.lineDashOffset = -(t * 70) % 16;
          ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(kx, ky); ctx.stroke();
          ctx.setLineDash([]); ctx.lineDashOffset = 0; ctx.globalAlpha = 1;
        }
        ctx.strokeStyle = h.col; ctx.globalAlpha = .85; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.ellipse(hx, hy, R2, R2 * .45, t * 1.4, 0, 7); ctx.stroke();
        ctx.globalAlpha = 1;
        ctx.fillStyle = h.col; ctx.beginPath(); ctx.arc(hx, hy, .1 * S, 0, 7); ctx.fill();
      });
      var fgr = ctx.createRadialGradient(kx, ky, kr * .2, kx, ky, kr * (2.3 + 1.5 * K.power));
      fgr.addColorStop(0, 'rgba(120,240,255,' + (.3 + .3 * K.power).toFixed(2) + ')');
      fgr.addColorStop(1, 'rgba(60,180,255,0)');
      ctx.fillStyle = fgr; ctx.beginPath(); ctx.arc(kx, ky, kr * (2.3 + 1.5 * K.power), 0, 7); ctx.fill();
      ctx.strokeStyle = CY; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.ellipse(kx, ky, kr * 1.5, kr * .5, t * .8, 0, 7); ctx.stroke();
      ctx.fillStyle = '#05071a'; ctx.beginPath(); ctx.arc(kx, ky, kr, 0, 7); ctx.fill();
      ctx.strokeStyle = '#bff6ff'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.arc(kx, ky, kr * 1.06, 0, 7); ctx.stroke();
      (c.orbs2 || []).forEach(function (o) {
        var bx = cx + o.x * S, by = cy + o.y * S, br = o.r * S;
        var og = ctx.createRadialGradient(bx - br * .3, by - br * .35, br * .15, bx, by, br);
        og.addColorStop(0, '#fff6d0'); og.addColorStop(.6, '#ffd166'); og.addColorStop(1, '#c8841a');
        ctx.fillStyle = og; ctx.beginPath(); ctx.arc(bx, by, br, 0, 7); ctx.fill();
      });
      if (K.pop) { ctx.globalAlpha = .85; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(kx, ky, kr * 1.8, 0, 7); ctx.fill(); ctx.globalAlpha = 1; }
      if (c.warn) {
        ctx.save();
        ctx.globalAlpha = .55 + .45 * Math.abs(Math.sin(t * 7));
        ctx.strokeStyle = RED; ctx.lineWidth = 4; ctx.setLineDash([7, 7]); ctx.lineDashOffset = -t * 40;
        ctx.beginPath(); ctx.arc(kx, ky, kr * 1.4, 0, 7); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = RED; ctx.font = '900 ' + Math.round(S * .85) + 'px sans-serif';
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('!', kx + 1.55 * S, ky - 1.0 * S);
        ctx.restore();
      }
    }
    if (c.arrow) { ctx.fillStyle = YEL; ctx.font = '900 ' + Math.round(S * .8) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.fillText('◀', cx + c.arrow.x * S - .6 * S, cy - .4 * S); }
    if (c.watch) {
      var wx = cx + c.watch.x * S, wy = cy + c.watch.y * S;
      ctx.fillStyle = '#3b4a6b'; ctx.fillRect(wx - .5 * S, wy + .35 * S, S, .6 * S);
      ctx.fillStyle = c.watch.front ? '#f2c8a0' : '#2b2b33'; ctx.beginPath(); ctx.arc(wx, wy, .42 * S, 0, 7); ctx.fill();
      if (c.watch.front) { ctx.fillStyle = '#222'; ctx.beginPath(); ctx.arc(wx - .14 * S, wy - .03 * S, .05 * S, 0, 7); ctx.arc(wx + .14 * S, wy - .03 * S, .05 * S, 0, 7); ctx.fill(); }
    }
    if (c.flash && Math.floor(t * 7) % 2 === 0) { ctx.strokeStyle = RED; ctx.lineWidth = 8; ctx.strokeRect(4, 4, W - 8, H - 8); }
    if (c.check) { ctx.fillStyle = '#6bf178'; ctx.font = '900 ' + Math.round(S * 1.0) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.fillText('✔', cx + 2.4 * S, cy - 1.4 * S); }
  }

  /* ---------- 안내 창 ---------- */
  var css = document.createElement('style');
  css.textContent =
    '#tutoOv{position:fixed;inset:0;z-index:60;display:none;align-items:center;justify-content:center;padding:10px;background:rgba(4,6,15,.82);font-size:17px}' +
    '#tutoOv.on{display:flex}' +
    '#tutoOv .tp{width:min(94vw,30em);max-height:96vh;overflow:auto;padding:.8em;display:flex;flex-direction:column;align-items:center;gap:.55em}' +
    '#tutoOv h2{font-size:1.35em;line-height:1.2;color:#fff;text-align:center}' +
    '#tutoOv canvas{width:100%;aspect-ratio:3/2;border-radius:.7em;border:2px solid #3fd6ff;display:block}' +
    '#tutoOv .tabs{display:flex;gap:.4em;flex-wrap:wrap;justify-content:center}' +
    '#tutoOv .tab{font:inherit;font-weight:900;font-size:.95em;padding:.25em .7em;border-radius:.6em;border:1.5px solid #3fd6ff;background:rgba(63,214,255,.06);color:#3fd6ff;cursor:pointer}' +
    '#tutoOv .tab.on{background:#3fd6ff;color:#031018}' +
    '#tutoOv .ts{width:100%;padding:.5em .7em;border-radius:.7em;border:1.5px solid #ffd23f;background:rgba(255,210,63,.08);text-align:left;font-size:1em;line-height:1.35;color:#fff;min-height:5.2em}' +
    '#tutoOv .ts b{display:block;color:#ffd23f;font-size:1.1em;margin-bottom:.1em}' +
    '#tutoOv .row{display:flex;gap:.5em;flex-wrap:wrap;justify-content:center}' +
    '#tutoOv .btn{font-size:1.25em !important;padding:.5em 1.6em !important}' +
    '#tutoOv .chip{font-size:1em !important}';
  document.head.appendChild(css);

  /* 연습 중에 언제든 누를 수 있는 "건너뛰고 게임 시작" 버튼 */
  var sk = document.createElement('style');
  sk.textContent = '#tutoBar{display:none;position:fixed;left:50%;transform:translateX(-50%);bottom:calc(98px + env(safe-area-inset-bottom));z-index:50;width:min(94vw,26rem);flex-direction:row;align-items:center;justify-content:center;gap:.4rem;pointer-events:none}#tutoBar.on{display:flex}#tutoBar>*{pointer-events:auto}#tutoSkipBtn{font-size:13px !important;padding:5px 10px !important;background:rgba(6,12,22,.92) !important;white-space:nowrap;flex:none}';
  document.head.appendChild(sk);
  function bar() {
    var d = document.getElementById('tutoBar');
    if (!d) { d = document.createElement('div'); d.id = 'tutoBar'; document.body.appendChild(d); }
    return d;
  }
  T.skip = function (fn) {
    var d = bar(), b = document.getElementById('tutoSkipBtn');
    if (!b) { b = document.createElement('button'); b.id = 'tutoSkipBtn'; b.className = 'chip ghost'; d.appendChild(b); }
    b.textContent = '연습 건너뛰기'; d.classList.add('on');
    b.onclick = function () { T.unskip(); fn(); };
  };
  T.unskip = function () { var d = document.getElementById('tutoBar'); if (d) d.classList.remove('on'); };
  /* 연습 진행 표시 (예: 성공 3/5) */
  var pg = document.createElement('style');
  pg.textContent = '#tutoProg{padding:5px 8px;border-radius:12px;background:rgba(6,12,22,.92);border:1.5px solid #ffd23f;color:#ffd23f;font-weight:900;font-size:13px;line-height:1.2;text-align:center;flex:1 1 auto;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'  +
    '#tutoAsk{position:fixed;inset:0;z-index:70;display:none;align-items:center;justify-content:center;padding:10px;background:rgba(4,6,15,.82);font-size:17px}#tutoAsk.on{display:flex}' +
    '#tutoAsk .tp{width:min(90vw,24em);padding:1em;display:flex;flex-direction:column;align-items:center;gap:.7em;text-align:center}#tutoAsk h2{font-size:1.5em;color:#fff}#tutoAsk p{color:#cfe8ff;line-height:1.4}' +
    '#tutoAsk .row{display:flex;gap:.5em;flex-wrap:wrap;justify-content:center}#tutoAsk .btn{font-size:1.25em !important;padding:.5em 1.4em !important}';
  document.head.appendChild(pg);
  T.prog = function (txt) {
    var d = bar(), p = document.getElementById('tutoProg');
    if (!p) { p = document.createElement('div'); p.id = 'tutoProg'; d.insertBefore(p, d.firstChild); }
    p.textContent = txt; d.classList.add('on');
  };
  /* 연습이 충분히 됐을 때 "진짜 게임으로 갈까요?" 하고 물어봄 */
  T.ask = function (o) {
    var ov = document.getElementById('tutoAsk');
    if (!ov) { ov = document.createElement('div'); ov.id = 'tutoAsk'; document.body.appendChild(ov); }
    ov.innerHTML = '<div class="tp glass"><h2>연습 잘했어요! 👏</h2><p>이제 진짜 게임으로 가볼까요?</p>' +
      '<div class="row"><button class="btn" id="askGo">네, 시작해요</button><button class="chip ghost" id="askMore">조금 더 연습</button></div></div>';
    ov.classList.add('on');
    ov.querySelector('#askGo').onclick = function () { ov.classList.remove('on'); o.onGo(); };
    ov.querySelector('#askMore').onclick = function () { ov.classList.remove('on'); o.onMore(); };
    try { if (window.GS && GS.say) GS.say('연습 잘했어요! 이제 진짜 게임으로 가볼까요?'); } catch (e) {}
  };

  var raf = 0, idx = 0, t0 = 0, last = 0, cur = null;
  function loop(now) {
    var ov = document.getElementById('tutoOv'); if (!ov || !ov.classList.contains('on')) { raf = 0; return; }
    var t = (now - t0) / 1000, step = cur.steps[idx], cv = ov.querySelector('canvas');
    drawDemo(cv, step.demo, t);
    if (cur.steps.length > 1 && now - last > 4200) { last = now; idx = (idx + 1) % cur.steps.length; t0 = now; paint(); }
    raf = requestAnimationFrame(loop);
  }
  function paint() {
    var ov = document.getElementById('tutoOv'), st = cur.steps[idx];
    Array.prototype.forEach.call(ov.querySelectorAll('.tab'), function (e, i) { e.classList.toggle('on', i === idx); });
    ov.querySelector('.ts').innerHTML = '<b>' + (idx + 1) + '. ' + st.name + '</b>' + st.text;
  }
  T.show = function (o) {
    cur = o; idx = 0;
    var ov = document.getElementById('tutoOv');
    if (!ov) { ov = document.createElement('div'); ov.id = 'tutoOv'; document.body.appendChild(ov); }
    ov.innerHTML = '<div class="tp glass"><h2>' + (o.title || '연습 먼저 해 봐요') + '</h2>' +
      '<canvas width="480" height="320"></canvas>' +
      (o.steps.length > 1 ? '<div class="tabs">' + o.steps.map(function (s, i) { return '<button class="tab" data-i="' + i + '">' + (i + 1) + '. ' + s.name + '</button>'; }).join('') + '</div>' : '') +
      '<div class="ts"></div>' +
      '<div class="row"><button class="btn" id="tutoGo">연습 해보기</button><button class="chip ghost" id="tutoSkip">건너뛰기</button></div></div>';
    ov.classList.add('on');
    Array.prototype.forEach.call(ov.querySelectorAll('.tab'), function (e) {
      e.addEventListener('click', function () { idx = +e.getAttribute('data-i'); t0 = performance.now(); last = t0; paint(); });
    });
    var close = function (cb) { ov.classList.remove('on'); if (cb) cb(); };
    ov.querySelector('#tutoGo').onclick = function () { close(o.onGo); };
    ov.querySelector('#tutoSkip').onclick = function () { close(o.onSkip); };
    t0 = last = performance.now(); paint();
    if (!raf) raf = requestAnimationFrame(loop);
    try { if (window.GS && GS.say) GS.say('먼저 연습해 봐요! 움직임을 보고 따라 해요'); } catch (e) {}
  };

  /* 시작 화면: 연습을 이미 마쳤어도 다시 해 볼 수 있는 버튼 */
  var KEYS = {'volleyball': 'volley', 'pose-catch': 'pose', 'mole-foot': 'mole', 'bug-catch': 'bug', 'disaster-escape': 'disaster', 'slack-time': 'slack', 'nag-smash': 'nag', 'wood-chop': 'woodchop', 'mart-sale': 'mart', 'spider-climb': 'spider', 'body-chaos': 'chaos', 'binary-orbit': 'orbit'};
  var gk = null; for (var k in KEYS) if (location.pathname.indexOf(k) >= 0) gk = KEYS[k];
  function addRedo() {
    var go = document.getElementById('goBtn');
    if (!gk || !go || document.getElementById('tutoRedo')) return;
    var b = document.createElement('button'); b.id = 'tutoRedo'; b.className = 'chip ghost'; b.textContent = '🎓 연습 모드로 시작';
    b.style.marginTop = '.6rem';
    b.onclick = function () { try { localStorage.removeItem('tuto-' + gk); } catch (e) {} go.click(); };
    go.parentNode.insertBefore(b, go.nextSibling);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addRedo); else addRedo();
})();
