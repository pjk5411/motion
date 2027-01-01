/* 팍티클(PARKTICLE) : 끌고 던지는 공 → 내리는 동안 따라 구르기 → 피스톤 속 입자 하나로 변신 */
(function () {
  'use strict';
  var intro = document.querySelector('.hero-intro');
  if (!intro) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var P = 'M37.8 -49Q35.4 -49 32.45 -45.7Q29.5 -42.4 26.5 -36.8Q23.5 -31.2 20.8 -24.1Q18.1 -17 16.3 -9.4L18.1 -20Q22.1 -31.9 25.8 -39.1Q29.5 -46.3 33.4 -49.6Q37.3 -52.9 41.6 -52.9Q46.7 -52.9 49.65 -49.25Q52.6 -45.6 52.6 -38.4Q52.6 -33.8 51.35 -28.45Q50.1 -23.1 47.65 -17.85Q45.2 -12.6 41.6 -8.2Q38 -3.8 33.4 -1.2Q28.8 1.4 23.1 1.4Q20.1 1.4 17.65 -0.2Q15.2 -1.8 14.2 -4.7L15 -6.6Q16.3 -3.6 17.95 -2.35Q19.6 -1.1 21.8 -1.1Q25 -1.1 28 -3.65Q31 -6.2 33.55 -10.5Q36.1 -14.8 38.05 -20Q40 -25.2 41 -30.5Q42 -35.8 42 -40.4Q42 -45 40.9 -47Q39.8 -49 37.8 -49ZM22.1 -66.4Q25.1 -66.6 27.9 -67Q30.7 -67.4 33.2 -68.3L11.3 8.4Q10 12.9 12.3 14.45Q14.6 16 19.3 16L18.7 18.1Q16.6 18 12.7 17.85Q8.8 17.7 4.5 17.7Q1.1 17.7 -2.4 17.85Q-5.9 18 -7.6 18.1L-7 16Q-3.4 16 -1.8 14.65Q-0.2 13.3 0.8 9.8ZM1.8 -35.5Q5.6 -39.3 8.95 -43.1Q12.3 -46.9 15.45 -52.1Q18.6 -57.3 21.8 -65.3L22.1 -63.7Q20 -56.8 17 -51.65Q14 -46.5 10.45 -42.3Q6.9 -38.1 2.9 -34.2Z';
  /* 화살표 윤곽(로고 좌표) : 몸통 높이 6, 머리 높이 19.2 */
  var ARROW = [[-10.2, -79.8], [35.6, -79.8], [35.6, -86.4], [60.6, -76.8], [35.6, -67.2], [35.6, -73.8], [-10.2, -73.8]];

  var stage = document.createElement('div');
  stage.className = 'pk-stage';
  stage.innerHTML = '<svg class="pk-logo" viewBox="-12 -88 74 108" aria-hidden="true"><path class="a" d="M' + ARROW.join('L') + 'Z"/><path class="p" stroke-width="1.6" d="' + P + '"/></svg><i class="pk-floor"></i><i class="pk-wave"></i>';
  intro.appendChild(stage);
  var logo = stage.querySelector('.pk-logo'), wave = stage.querySelector('.pk-wave');
  var root = document.createElement('div');
  root.className = 'pk';
  root.innerHTML = '<i class="pk-shadow"></i><button class="pk-ball" type="button" aria-label="팍티클. 끌어서 던질 수 있어요. 누르면 통 튀어요"><canvas></canvas><img class="pk-role" alt="" draggable="false"></button><p class="pk-say" role="status"></p>';
  stage.appendChild(root);
  var ball = root.querySelector('.pk-ball'), cv = root.querySelector('canvas'), sayEl = root.querySelector('.pk-say'), shadow = root.querySelector('.pk-shadow');

  /* ---------- 공 그리기 : 진짜 구를 계산해서 그린다 ---------- */
  var draw = (function () {
    var S = 360; cv.width = cv.height = S;
    var tx = document.createElement('canvas'); tx.width = tx.height = 512;
    var c = tx.getContext('2d');
    c.fillStyle = '#000'; c.fillRect(0, 0, 512, 512);
    c.fillStyle = c.strokeStyle = '#fff'; c.lineJoin = 'round';
    c.translate(256, 256); c.scale(3.15, 3.15); c.translate(-25, 34);
    c.fill(new Path2D(P)); c.lineWidth = 2.4; c.stroke(new Path2D(P));
    c.fill(new Path2D('M' + ARROW.join('L') + 'Z'));
    var gl = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false });
    var flat = function () {               // WebGL이 없을 때 : 납작한 그림으로 대신
      var k = cv.getContext('2d'); if (!k) return function () {};
      return function (R) {
        k.setTransform(1, 0, 0, 1, 0, 0); k.clearRect(0, 0, S, S);
        var g = k.createRadialGradient(S * .36, S * .3, 6, S / 2, S / 2, S / 2);
        g.addColorStop(0, '#FFB07C'); g.addColorStop(.35, '#FF7A2B'); g.addColorStop(1, '#8A2F00');
        k.fillStyle = g; k.beginPath(); k.arc(S / 2, S / 2, S * .48, 0, 7); k.fill();
        k.translate(S / 2, S / 2); k.rotate(Math.atan2(R[3], R[0])); k.scale(2.1, 2.1); k.translate(-25, 34);
        k.fillStyle = '#FFF4EA'; k.fill(new Path2D(P)); k.fill(new Path2D('M' + ARROW.join('L') + 'Z'));
      };
    };
    if (!gl) return flat();
    var vs = 'attribute vec2 a;varying vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}';
    var fs = 'precision highp float;varying vec2 v;uniform mat3 R;uniform sampler2D T;' +
      'float mk(vec3 l){if(abs(l.z)<.12)return 0.;vec2 u=vec2(l.z>0.?l.x:-l.x,-l.y)*.5+.5;return texture2D(T,u).r;}' +
      'void main(){vec2 p=v*1.05;float d=length(p);if(d>1.03){gl_FragColor=vec4(0.);return;}' +
      'float e=1.-smoothstep(.985,1.,d);vec3 n=vec3(p,sqrt(max(0.,1.-d*d)));vec3 l=n*R;' +      // n*R = 회전 되돌리기
      'float m=mk(l);float h=.012;vec3 ax=vec3(R[0][0],R[1][0],R[2][0]),ay=vec3(R[0][1],R[1][1],R[2][1]);' +
      'vec2 g=vec2(mk(normalize(l+ax*h))-mk(normalize(l-ax*h)),mk(normalize(l+ay*h))-mk(normalize(l-ay*h)));' +
      'float s=abs(dot(l,normalize(vec3(.18,.56,.81))));float b=(1.-smoothstep(.026,.036,s))*(1.-step(0.,l.z*0.+l.y+.35));' +
      'vec3 q=normalize(n+vec3(g,0.)*.55);float k=max(m,b);' +
      'vec3 base=mix(vec3(1.,.25,.025),vec3(1.,.93,.86),k);' +
      'vec3 L=normalize(vec3(-.5,.75,.62)),F=normalize(vec3(.8,.15,.5));' +
      'float df=max(dot(q,L),0.),fl=max(dot(q,F),0.);' +
      'vec3 c=base*(.13+1.02*df+.22*fl*vec3(1.,.9,.85));c*=.62+.38*smoothstep(-1.,.5,n.y);' +
      'vec3 H=normalize(L+vec3(0.,0.,1.));float sp=pow(max(dot(q,H),0.),90.)*.95+pow(max(dot(q,H),0.),14.)*.13;' +
      'float fr=pow(1.-n.z,3.2);c+=sp;c+=vec3(.16,.5,1.)*fr*.75*smoothstep(-.3,.9,n.x);c+=vec3(1.,.5,.2)*fr*.28;' +
      'vec2 w=(n.xy-vec2(.5,.36))/vec2(.10,.15);c+=vec3(.75,.85,1.)*.3*(1.-smoothstep(.6,1.,length(w)));' +
      'c=pow(clamp(c,0.,1.),vec3(.4545));gl_FragColor=vec4(c*e,e);}';
    function sh(t, src) { var o = gl.createShader(t); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; }
    var pr = gl.createProgram();
    try { gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(pr); }
    catch (err) { if (window.console) console.error('팍티클 그리기', err); var n = cv.cloneNode(); cv.replaceWith(n); cv = n; cv.width = cv.height = S; return flat(); }
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a');
    gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tx);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    var uR = gl.getUniformLocation(pr, 'R');
    return function (R) {                  // R : 행 우선 3x3
      gl.viewport(0, 0, S, S); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniformMatrix3fv(uR, false, [R[0], R[3], R[6], R[1], R[4], R[7], R[2], R[5], R[8]]);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
  })();

  /* ---------- 변신 : 반 바퀴 휙 돌면 다른 모습 ---------- */
  var roleEl = root.querySelector('.pk-role'), role = '', want = '', flip = 1, wantT = 0;
  var ROLES = [['cell', '세포'], ['bottle', '페트병'], ['weight', '추'], ['moon', '달'], ['elec', '전자'], ['ion', '이온'], ['balloon', '풍선'], ['heart', '심장'], ['beaker', '비커'], ['cloud', '비구름'], ['', ''], ['eye', '눈']];
  function become(k, wait) { if (k !== want) { want = k; wantT = wait || 0; } }
  /* 그림을 다 받은 모습으로만 변신한다(아직이면 공 그대로). 말과 모습이 어긋나지 않게 */
  var got = {}, asked = false;
  function fetchRoles() {
    if (asked) return; asked = true;
    ROLES.forEach(function (q) { if (!q[0]) return; var im = new Image(); im.onload = function () { got[q[0]] = im; }; im.src = 'parkticle/' + q[0] + '.webp'; });
  }
  function roleStep(dt) {
    var to = got[want] ? want : '';
    if (to !== role && flip >= 1 && (wantT -= dt) <= 0) { flip = 0; sqV += 5; }
    if (flip < 1) {
      var was = flip; flip = Math.min(1, flip + dt / (still ? .01 : .36));
      if (was < .5 && flip >= .5) {
        role = to; root.classList.toggle('role', !!role);
        if (role) roleEl.src = 'parkticle/' + role + '.webp';
        if (!still && roleEl.animate) { var w = document.createElement('i'); w.className = 'pk-burst'; root.appendChild(w); w.animate([{ transform: 'scale(.6)', opacity: .9 }, { transform: 'scale(1.9)', opacity: 0 }], { duration: 480, easing: 'ease-out' }).onfinish = function () { w.remove(); }; w.style.width = w.style.height = 2 * r + 'px'; w.style.left = w.style.top = -r + 'px'; }
      }
    }
  }

  /* ---------- 회전 ---------- */
  var Q = [1, 0, 0, 0];
  function spin(ax, ay, az) {              // 화면 기준 축(오른쪽, 위, 앞)으로 돌리기
    var a = Math.hypot(ax, ay, az); if (a < 1e-6) return;
    var s = Math.sin(a / 2) / a, b = [Math.cos(a / 2), ax * s, ay * s, az * s], q = Q;
    Q = [b[0]*q[0]-b[1]*q[1]-b[2]*q[2]-b[3]*q[3], b[0]*q[1]+b[1]*q[0]+b[2]*q[3]-b[3]*q[2], b[0]*q[2]-b[1]*q[3]+b[2]*q[0]+b[3]*q[1], b[0]*q[3]+b[1]*q[2]-b[2]*q[1]+b[3]*q[0]];
  }
  function upright(k) {                    // 쉬고 있으면 p가 앞을 보게
    var s = Q[0] < 0 ? -1 : 1; Q = [Q[0] + (s - Q[0]) * k, Q[1] * (1 - k), Q[2] * (1 - k), Q[3] * (1 - k)]; norm();
  }
  function norm() { var l = Math.hypot(Q[0], Q[1], Q[2], Q[3]); for (var i = 0; i < 4; i++) Q[i] /= l; }
  function mat() {
    var w = Q[0], x = Q[1], y = Q[2], z = Q[3];
    return [1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y), 2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x), 2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)];
  }

  /* ---------- 말풍선 : 한 번에 한 줄 ---------- */
  var said = '', sayT = 0;
  function say(t, ms) {
    clearTimeout(sayT);
    if (!t) { sayEl.classList.remove('on'); said = ''; return; }
    if (t !== said) { said = t; sayEl.textContent = t; }
    sayEl.classList.add('on');
    if (ms) sayT = setTimeout(function () { say(''); }, ms);
  }

  /* ---------- 무대 크기, 화살표 ---------- */
  var W = 0, H = 0, R = 42, poly = [], path = null, VW = 0, VH = 0;
  function route(poly, R) {
    /* 구르는 길 : 몸통 위 → 머리 모서리를 타고 넘기 → 빗면 */
    var a = poly[0], c = poly[2], t = poly[3];
    var yS = a[1] - R, dx = Math.sqrt(Math.max(0, R * R - Math.pow(c[1] - yS, 2)));
    var n = [t[1] - c[1], -(t[0] - c[0])], nl = Math.hypot(n[0], n[1]); n = [n[0] / nl, n[1] / nl];
    var path = [[a[0] + R * .15, yS], [c[0] - dx, yS]];
    var a0 = Math.atan2(yS - c[1], -dx), a1 = Math.atan2(n[1], n[0]);
    for (var i = 1; i <= 14; i++) { var q = a0 + (a1 - a0) * i / 14; path.push([c[0] + R * Math.cos(q), c[1] + R * Math.sin(q)]); }
    path.push([t[0] + n[0] * R, t[1] + n[1] * R]);
    var acc = 0; path.forEach(function (p, j) { if (j) acc += Math.hypot(p[0] - path[j - 1][0], p[1] - path[j - 1][1]); p[2] = acc; });
    return path;
  }
  function measure() {
    VW = innerWidth; VH = innerHeight;
    W = stage.clientWidth; H = stage.clientHeight;
    R = W >= 700 ? 46 : VH < 740 ? 28 : 34;
    var foot = intro.querySelector('.hero-foot').getBoundingClientRect(), st = stage.getBoundingClientRect();
    var textBottom = foot.bottom - st.top, s, x0, y0;
    if (W < 900) {                         // 휴대폰 : 글 아래 오른쪽
      var room = H - textBottom;
      s = clamp((room - 2 * R - 14) / 108, .7, W < 700 ? 2.2 : 3.6);
      x0 = W - 74 * s - (2 * R + 18); y0 = H - 108 * s;
    } else {
      s = clamp(H * .56 / 108, 2.2, 4.6);
      x0 = Math.min(W * .76 - 37 * s, W - 74 * s - 3 * R); y0 = H - 108 * s;
    }
    logo.style.width = 74 * s + 'px'; logo.style.height = 108 * s + 'px';
    logo.style.left = x0 + 'px'; logo.style.top = y0 + 'px';
    var X = function (p) { return [x0 + (p[0] + 12) * s, y0 + (p[1] + 88) * s]; };
    poly = ARROW.map(X);
    path = route(poly, R);
  }

  /* ---------- 상태 ---------- */
  var mode = 'ride', x = 0, y = 0, vx = 0, vy = 0, ride = 0, rideV = 0, wait = .9, r = 42, sq = 0, sqV = 0;
  var hold = null, throws = 0, rest = 0, hinted = false, leaning = 0;
  var lastY = scrollY, sv = 0, stopT = 0, tipStop = -1, off = 0;
  var fly = null, cyl = null, nameEl = null;

  function bump(power) {
    if (power < 90) return;
    sqV -= clamp(power / 1000, .1, 1) * 9;
    if (still) return;
    wave.style.left = x + 'px';
    if (wave.animate) wave.animate([{ transform: 'scale(1)', opacity: .9 }, { transform: 'scale(' + (3 + power / 260) + ',.9)', opacity: 0 }], { duration: 520, easing: 'ease-out' });
  }
  function collide() {
    var hit = 0;
    for (var i = 0; i < poly.length; i++) {
      var a = poly[i], b = poly[(i + 1) % poly.length], ex = b[0] - a[0], ey = b[1] - a[1];
      var t = clamp(((x - a[0]) * ex + (y - a[1]) * ey) / (ex * ex + ey * ey), 0, 1);
      var dx = x - a[0] - ex * t, dy = y - a[1] - ey * t, d = Math.hypot(dx, dy);
      if (d < R && d > .001) {
        dx /= d; dy /= d; x += dx * (R - d); y += dy * (R - d);
        var vn = vx * dx + vy * dy;
        if (vn < 0) {
          var k = vn < -60 ? 1.55 : 1; vx -= k * vn * dx; vy -= k * vn * dy; hit = Math.max(hit, -vn);
          var vt = vx * -dy + vy * dx; leaning = vt;
        }
        if (dy < -.3) rest += 1;
      }
    }
    return hit;
  }
  function physics(dt) {
    var n = Math.max(1, Math.ceil(Math.max(Math.hypot(vx, vy) * dt / (R * .25), 3))), h = dt / n, ground = false;
    rest = 0;
    for (var i = 0; i < n; i++) {
      if (hold) {
        vx = clamp((hold.x - x) * 22, -3800, 3800); vy = clamp((hold.y - y) * 22, -3800, 3800);
      } else vy += 2300 * h;
      x += vx * h; y += vy * h;
      var c = collide(); 
      if (x < R) { x = R; if (vx < 0) vx *= -.68; }
      if (x > W - R) { x = W - R; if (vx > 0) vx *= -.68; }
      if (y < R) { y = R; if (vy < 0) vy *= -.5; }
      if (y > H - R) { y = H - R; ground = true; if (vy > 0) { bump(vy); vy = vy > 130 ? -vy * .62 : 0; } }
    }
    if (ground && !hold) { vx *= Math.exp(-dt * 1.5); settle += dt; }
    stuck = !hold && !ground && Math.hypot(vx, vy) < 40 ? stuck + dt : 0;
    if (stuck > .6) { vx = -260; vy = -520; stuck = 0; }   // 어디에 걸치면 스스로 통 튀어 내려오기
    if (hold) spin(vy * dt / R * .55, vx * dt / R * .55, 0);
    else if (ground || rest) spin(0, 0, -(ground ? vx : vx) * dt / R);
    else spin(0, 0, -vx * dt / R * .8);
    if (!hold && ground && Math.abs(vx) < 14 && Math.abs(vy) < 20) { upright(1 - Math.exp(-dt * 4)); idle += dt; } else idle = 0;
  }
  var idle = 0, settle = 0, stuck = 0;

  function heroStep(dt) {
    if (mode === 'ride') {
      wait -= dt;
      if (wait < 0) {
        var k = 0; while (k < path.length - 2 && path[k + 1][2] <= ride) k++;
        var p = path[k], q = path[k + 1], L = q[2] - p[2] || 1, u = (ride - p[2]) / L;
        var climb = (q[1] - p[1]) / L;
        rideV += (climb * 900 + (rideV < 210 ? 620 : 0)) * dt; rideV = clamp(rideV, 46, 520);
        ride += rideV * dt; spin(0, 0, -rideV * dt / R);
        x = p[0] + (q[0] - p[0]) * u; y = p[1] + (q[1] - p[1]) * u;
        if (ride >= path[path.length - 1][2]) { mode = 'free'; vx = rideV * (q[0] - p[0]) / L; vy = rideV * (q[1] - p[1]) / L; x = q[0]; y = q[1]; }
      } else { x = path[0][0]; y = path[0][1]; }
    } else {
      physics(dt);
      if (!hinted && settle > .5) { hinted = true; say('나를 잡고 던져 봐!'); }
    }
  }

  /* ---------- 끌고 던지기 ---------- */
  var down = null;
  function local(e) { var b = stage.getBoundingClientRect(); return { x: e.clientX - b.left, y: e.clientY - b.top, t: performance.now() }; }
  ball.addEventListener('pointerdown', function (e) {
    if (e.button > 0) return;
    down = { x: e.clientX, y: e.clientY, moved: false };
    if (mode === 'follow') return;
    e.preventDefault(); mode = 'free'; hinted = true;
    hold = local(e); hold.log = [hold]; say('');
    try { ball.setPointerCapture(e.pointerId); } catch (err) {}
  });
  ball.addEventListener('pointermove', function (e) {
    if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8) down.moved = true;
    if (!hold) return;
    var p = local(e), log = hold.log; log.push(p); if (log.length > 8) log.shift();
    hold = { x: p.x, y: p.y, log: log };
  });
  function release() {
    if (!hold) return;
    var a = hold.log, b = a[a.length - 1], now = performance.now(), i = a.length - 1;
    while (i > 0 && b.t - a[i].t < 70) i--;
    var t = Math.max(.016, (b.t - a[i].t) / 1000), fresh = now - b.t < 90;
    vx = fresh ? clamp((b.x - a[i].x) / t, -2600, 2600) : 0; vy = fresh ? clamp((b.y - a[i].y) / t, -2600, 2600) : 0;
    hold = null; idle = 0;
    if (down && !down.moved) return;
    throws++;
    if (throws === 1) setTimeout(function () { say('오! 한 번 더!', 2200); }, 700);
    if (throws === 3) setTimeout(function () { say('이제 같이 내려가 볼까?', 4000); }, 900);
  }
  ball.addEventListener('pointerup', release);
  ball.addEventListener('pointercancel', release);
  ball.addEventListener('click', function () {
    if (down && down.moved) { down = null; return; }
    down = null;
    if (mode === 'follow') { if (zone === 'show') { var nx = $('#jcNext'); if (nx) nx.click(); } else if (zone === 'end') endReset(); else nextStop(); return; }
    if (mode === 'ride') mode = 'free';
    vy = -900; vx += (Math.random() - .5) * 260; hinted = true; say('통!', 900);
  });

  /* ---------- 내리는 동안 : 옆에서 같이 구르고, 멈추면 한마디 ---------- */
  var $ = function (s) { return document.querySelector(s); };
  var STOPS = [
    [$('.film'), '영상에서도 나를 찾아봐!'], [$('.hero .compare-track') || $('.hero .compare'), '글로만 보면 어렵지?'],
    [$('#boyle'), '피스톤 속으로 들어갈게!'], [$('#bridge'), '나 찾았어?'], [$('#showcase'), '옆으로 휙 돌려 봐!'],
    [$('#worksheets'), '빈칸은 네가 채우는 거야'], [$('#what'), '마음에 드는 걸로 골라!'], [$('#grades'), '몇 학년이야?'], [$('#about'), '여기까지 왔네! 멋지다']
  ].filter(function (s) { return s[0]; });
  function stopNow() { var a = -1; STOPS.forEach(function (s, i) { if (s[0].getBoundingClientRect().top <= VH * .55) a = i; }); return a; }
  function nextStop() { var s = STOPS[Math.min(STOPS.length - 1, stopNow() + 1)]; s[0].scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' }); }
  function seat() { var k = VW < 700; return { x: k ? 34 : 54, y: VH - (k ? 40 : 58), r: k ? 23 : 32 }; }

  /* ---------- 돌려 보는 12장면 : 맨 앞 장면 위에 앉아서 그 수업의 주인공으로 변신 ---------- */
  var zone = 'rail', cardIdx = -1;
  function perch() {
    var box = $('#jcStage'), c = $('.jc-card.is-front'); if (!box || !c) return null;
    var b = box.getBoundingClientRect(), m = b.top + b.height / 2; if (m < VH * .12 || m > VH * .9) return null;
    var k = VW < 700, rr = k ? 31 : 42, h = c.offsetHeight, w = c.offsetWidth, i = [].indexOf.call(c.parentNode.children, c);
    var d = c.getBoundingClientRect();
    return { x: Math.min(b.left + b.width / 2 + w * .5 - rr * .5, VW - rr - 10), y: d.top - rr * .96, r: rr, i: i };
  }
  /* ---------- 맨 아래 : 화살표를 타고 내려와 타일을 친다 ---------- */
  var endBox = null, E = null;
  (function () {
    var cta = $('.end-cta'); if (!cta) return;
    endBox = document.createElement('div'); endBox.className = 'pk-end'; endBox.setAttribute('aria-hidden', 'true');
    endBox.innerHTML = '<svg class="pk-logo" viewBox="-12 -88 74 108"><path class="a" d="M' + ARROW.join('L') + 'Z"/><path class="p" stroke-width="1.6" d="' + P + '"/></svg><div class="pk-tiles">' +
      'JAEVERSE'.split('').map(function (c, i) { return '<div class="pk-tile"><i></i><b' + (i > 2 ? ' class="v"' : '') + '>' + c + '</b></div>'; }).join('') + '</div>';
    cta.insertBefore(endBox, cta.firstChild);
    if (still) endBox.classList.add('done');
  })();
  function endGeo() {
    var W = endBox.clientWidth, H = endBox.clientHeight, t = endBox.querySelector('.pk-tiles'), rr = W < 600 ? 27 : 40;
    var floor = t.offsetTop + t.offsetHeight * .1 + 4, s = clamp((floor - 2 * rr - 16) / 108, 1, W < 600 ? 2.1 : 3.1), g = endBox.querySelector('.pk-logo');
    var x0 = Math.max(rr + 6, W * .24 - 37 * s), y0 = floor - 108 * s + 6;
    g.style.width = 74 * s + 'px'; g.style.height = 108 * s + 'px'; g.style.left = x0 + 'px'; g.style.top = y0 + 'px';
    var pl = ARROW.map(function (p) { return [x0 + (p[0] + 12) * s, y0 + (p[1] + 88) * s]; });
    return { W: W, H: H, r: rr, floor: floor - rr, path: route(pl, rr), poly: pl };
  }
  function endReset() { if (!E || !E.hit) return; endBox.classList.remove('done'); E = null; say(''); }
  function flipTiles(px) {
    var ts = endBox.querySelectorAll('.pk-tile'), b = endBox.getBoundingClientRect();
    [].forEach.call(ts, function (t) { var q = t.getBoundingClientRect(); t.style.transitionDelay = (Math.abs(q.left + q.width / 2 - b.left - px) / b.width * .9).toFixed(2) + 's'; });
    endBox.classList.add('done');
  }
  function endStep(dt) {                   // 돌려주는 값 : 이 장면을 맡았는가
    if (!endBox || still) return false;
    var b = endBox.getBoundingClientRect(), m = b.top + b.height / 2;
    if (m < VH * .05 || m > VH * .8) { if (E) { if (!E.hit) { E = null; } else if (b.top > VH * 1.1) { endBox.classList.remove('done'); E = null; } } return !!(E && E.hit && b.top < VH); }
    if (!E) { var g = endGeo(); E = g; g.ph = 'go'; g.t = 0; g.fx = x - b.left; g.fy = y - b.top; g.fr = r; g.ride = 0; g.v = 0; say(''); }
    if (E.ph === 'go') {
      E.t = Math.min(1, E.t + dt / .8); var u = E.t * E.t * (3 - 2 * E.t), a = E.path[0];
      E.x = E.fx + (a[0] - E.fx) * u; E.y = E.fy + (a[1] - E.fy) * u - Math.sin(Math.PI * u) * 46; r = E.fr + (E.r - E.fr) * u; spin(0, 0, -dt * 5);
      if (E.t >= 1) { E.ph = 'ride'; E.v = 60; }
    } else if (E.ph === 'ride') {
      var k = 0, p = E.path; while (k < p.length - 2 && p[k + 1][2] <= E.ride) k++;
      var q = p[k], n = p[k + 1], L = n[2] - q[2] || 1, c = (n[1] - q[1]) / L;
      E.v = clamp(E.v + (c * 800 + (E.v < 170 ? 420 : 0)) * dt, 34, 420); E.ride += E.v * dt; spin(0, 0, -E.v * dt / r); upright(0);
      var f = clamp((E.ride - q[2]) / L, 0, 1); E.x = q[0] + (n[0] - q[0]) * f; E.y = q[1] + (n[1] - q[1]) * f;
      if (E.ride >= p[p.length - 1][2]) { E.ph = 'fall'; E.vx = Math.min(150, E.v); E.vy = E.v * .35; }
    } else {
      E.vy += 2000 * dt; E.x += E.vx * dt; E.y += E.vy * dt; spin(0, 0, -E.vx * dt / r);
      for (var w = 0; w < E.poly.length; w++) {      // 떨어지면서도 화살표를 파고들지 않기
        var A = E.poly[w], B = E.poly[(w + 1) % E.poly.length], ex = B[0] - A[0], ey = B[1] - A[1], tt = clamp(((E.x - A[0]) * ex + (E.y - A[1]) * ey) / (ex * ex + ey * ey), 0, 1);
        var ux = E.x - A[0] - ex * tt, uy = E.y - A[1] - ey * tt, ud = Math.hypot(ux, uy);
        if (ud < E.r && ud > .001) { ux /= ud; uy /= ud; E.x += ux * (E.r - ud); E.y += uy * (E.r - ud); var vn = E.vx * ux + E.vy * uy; if (vn < 0) { E.vx -= vn * ux; E.vy -= vn * uy; } }
      }
      if (E.y > E.floor) {
        E.y = E.floor; sqV -= clamp(E.vy / 900, 0, 1) * 8;
        if (!E.hit) { E.hit = true; flipTiles(E.x); setTimeout(function () { if (E && E.hit) say('이제 수업하러 가 볼까?', 5000); }, 1700); }
        E.vy = E.vy > 120 ? -E.vy * .58 : 0; if (!E.vy) { E.vx *= Math.exp(-dt * 2.2); if (Math.abs(E.vx) < 12) upright(1 - Math.exp(-dt * 4)); }
      }
      if (E.x > E.W - E.r - 6) { E.x = E.W - E.r - 6; E.vx *= -.6; }
    }
    x = b.left + E.x; y = b.top + E.y; r = E.ph === 'go' ? r : E.r;
    return true;
  }

  function setMode(m) {
    if (m === mode) return;
    if (m === 'free') {                    // 첫 화면으로 돌아오면 공을 무대에 내려놓기
      var b = stage.getBoundingClientRect(); x = clamp(x - b.left, R, W - R); y = clamp(y - b.top, R, H - R); vx = 120; vy = 0;
      root.classList.remove('follow'); stage.appendChild(root); tipStop = -1;
    } else if (!root.classList.contains('follow')) {
      var s = stage.getBoundingClientRect(); x += s.left; y += s.top; hold = null;
      root.classList.add('follow'); document.body.appendChild(root); fetchRoles();
    }
    say(''); mode = m; zone = 'rail'; become('');
  }
  function simSpot() {
    cyl = cyl || (window.__pkCyl && window.__pkCyl());
    if (!cyl) return null;
    var b = cyl.svg.getBoundingClientRect(), m = b.top + b.height / 2;
    var d = cyl.parts[0].el.getBoundingClientRect();
    return { on: m > VH * .14 && m < VH * .8 && b.width > 0, x: d.left + d.width / 2, y: d.top + d.height / 2 };
  }
  function followStep(dt) {
    var dy = scrollY - lastY; lastY = scrollY;
    sv += ((dt ? dy / dt : 0) - sv) * Math.min(1, dt * 12);
    var spot = simSpot(), s = seat(), inside = mode === 'inside';
    if (spot && spot.on !== inside && !fly) {
      fly = { t: 0, x: inside ? spot.x : x, y: inside ? spot.y : y, r: inside ? 5 : r, to: !inside };
      root.classList.remove('in'); mode = spot.on ? 'inside' : 'follow'; say('');
      if (cyl) cyl.svg.classList.toggle('pk-has', false);
      tipStop = -1;
    }
    if (fly) {
      fly.t = Math.min(1, fly.t + dt / (still ? .01 : .75));
      var u = fly.t * fly.t * (3 - 2 * fly.t), g = fly.to ? { x: spot.x, y: spot.y, r: 5 } : s;
      x = fly.x + (g.x - fly.x) * u; y = fly.y + (g.y - fly.y) * u - Math.sin(Math.PI * u) * 90; r = fly.r + (g.r - fly.r) * u;
      spin(0, 0, -dt * 9);
      if (fly.t >= 1) { if (fly.to) root.classList.add('in'); fly = null; }
      return;
    }
    if (mode === 'inside') { x = spot.x; y = spot.y; become(''); return; }
    var pc = perch(), z = pc ? 'show' : 'rail';
    if (!pc && endStep(dt)) { zone = 'end'; become(''); tipStop = STOPS.length; return; }
    if (z !== zone) { zone = z; cardIdx = -1; if (z === 'rail') become(''); }
    if (pc) {
      y -= dy; var kk = 1 - Math.exp(-dt * 9);
      x += (pc.x - x) * kk; y += (pc.y - y) * kk; r += (pc.r - r) * kk;
      if (!role && flip >= 1) spin(0, 0, -dt * 1.2);
      if (pc.i !== cardIdx) {
        var first = cardIdx < 0; cardIdx = pc.i; say(''); become(ROLES[pc.i][0], .22); tipStop = 4;
        var nm = ROLES[pc.i][1];
        setTimeout(function () { if (zone === 'show' && cardIdx === pc.i) say(first || role !== want || flip < .5 ? '옆으로 휙 돌려 봐!' : nm ? '변신! ' + nm : '이번엔 그냥 나!', 2200); }, first ? 700 : 560);
      }
      return;
    }
    off += (clamp(sv * .05, -VH * .3, VH * .3) - off) * Math.min(1, dt * 7);   // 빨리 내리면 앞서 구르기
    x += (s.x - x) * Math.min(1, dt * 9); y = y + (s.y - Math.abs(off) - y) * Math.min(1, dt * 10); r += (s.r - r) * Math.min(1, dt * 9);
    spin(clamp(dy / s.r, -1.2, 1.2), 0, 0);
    if (Math.abs(sv) > 60) { stopT = 0; if (Math.abs(sv) > 500) say(''); }
    else {
      stopT += dt; upright(1 - Math.exp(-dt * 5));
      var i = stopNow();
      if (stopT > .35 && i !== tipStop && i >= 0) { tipStop = i; say(STOPS[i][1], 3200); sqV -= 3; }
    }
  }

  /* ---------- 기체 속 이름표 ---------- */
  function label() {
    if (!cyl) return;
    if (!nameEl) { nameEl = document.createElementNS('http://www.w3.org/2000/svg', 'text'); nameEl.setAttribute('class', 'pk-name'); nameEl.textContent = '팍티클'; cyl.parts[0].el.parentNode.appendChild(nameEl); }
    var p = cyl.parts[0], left = p.x > 185;
    nameEl.setAttribute('x', (p.x + (left ? -7 : 7)).toFixed(1)); nameEl.setAttribute('y', (p.y + 3.6).toFixed(1));
    nameEl.setAttribute('text-anchor', left ? 'end' : 'start'); nameEl.style.opacity = mode === 'inside' && !fly ? 1 : 0;
  }

  /* 공 밑에 단추나 링크가 있으면 공이 비켜 준다 : 흐려지고, 누르면 밑의 단추가 눌린다 */
  var thruT = 0;
  function giveWay(dt) {
    if ((thruT -= dt) > 0) return; thruT = .1;
    var on = false;
    if (mode === 'follow' && !fly && zone === 'rail') [[0, 0], [-.7, 0], [.7, 0], [0, -.7], [0, .7]].forEach(function (d) {
      on = on || document.elementsFromPoint(x + d[0] * r, y + d[1] * r).some(function (n) { return !root.contains(n) && n.closest('a,button,input'); });
    });
    root.classList.toggle('thru', on);
  }

  function paint() {
    var fixed = root.classList.contains('follow'), rr = fixed ? r : R, k = rr * 1.05 / 60;
    var turn = flip < 1 ? Math.max(.04, Math.abs(Math.cos(Math.PI * flip))) : 1;
    root.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
    ball.style.transform = 'translateY(' + (-sq * rr).toFixed(1) + 'px) scale(' + (k * (1 - sq * .7) * turn).toFixed(4) + ',' + (k * (1 + sq)).toFixed(4) + ')';
    var h = fixed ? 0 : H - R - y, a = fixed ? 0 : clamp(1 - h / 260, 0, 1);
    shadow.style.opacity = a.toFixed(2); shadow.style.width = (rr * 1.9).toFixed(0) + 'px'; shadow.style.left = (-rr * .95).toFixed(0) + 'px'; shadow.style.top = (rr + h - 6).toFixed(1) + 'px';
    if (said) {
      var w = sayEl.offsetWidth, sh = sayEl.offsetHeight, vw = VW, px, py;
      if (fixed && zone === 'end') { px = clamp(-w / 2, 12 - x, vw - 12 - w - x); py = -rr - sh - 12; }
      else if (fixed) { px = x + rr + 18 + w > vw ? -rr - 10 - w : rr + 10; py = -sh / 2; } else { px = clamp(-w / 2, 12 - x, vw - 12 - w - x); py = -rr - sh - 12; }
      sayEl.style.left = px.toFixed(0) + 'px'; sayEl.style.top = py.toFixed(0) + 'px';
    }
    if (!root.classList.contains('in')) { norm(); draw(mat()); }
  }

  /* ---------- 시작 ---------- */
  var last = 0;
  function tick(now) {
    var dt = Math.min(.034, (now - last) / 1000 || 0); last = now;
    var b = stage.getBoundingClientRect(), home = b.bottom > VH * .5;
    if (home && (mode === 'follow' || mode === 'inside') && !fly) { root.classList.remove('in'); setMode('free'); }
    else if (!home && (mode === 'free' || mode === 'ride')) { r = R; lastY = scrollY; setMode('follow'); }
    sqV += (-sq * 320 - sqV * 13) * dt; sq = clamp(sq + sqV * dt, -.3, .22);
    if (mode === 'free' || mode === 'ride') { lastY = scrollY; heroStep(dt); } else followStep(dt);
    roleStep(dt); label(); paint(); giveWay(dt);
    requestAnimationFrame(tick);
  }
  function start() {
    measure(); x = path[0][0]; y = path[0][1]; r = R;
    if (still) { mode = 'free'; x = W * .5; y = H - R; }
    window.__pk = { get s() { return { mode: mode, x: x, y: y, vx: vx, vy: vy, R: R, r: r, W: W, H: H, said: said, zone: zone, role: role, end: E && { ph: E.ph, x: E.x, y: E.y, hit: !!E.hit, r: E.r, poly: E.poly }, poly: poly, throws: throws }; } };
    requestAnimationFrame(function (t) { last = t; tick(t); });
  }
  var lastW = innerWidth;
  addEventListener('resize', function () { var w = innerWidth; if (w === lastW && Math.abs(innerHeight - VH) < 130) { VH = innerHeight; return; } lastW = w; measure(); E = null; if (mode === 'free') { x = clamp(x, R, W - R); y = clamp(y, R, H - R); } });
  (document.fonts && document.fonts.ready ? Promise.race([document.fonts.ready, new Promise(function (k) { setTimeout(k, 1200); })]) : Promise.resolve()).then(start);
})();
