/* =====================================================================
   허브 공용 카메라 (shared/cam-host.js) — MOTION
   ---------------------------------------------------------------------
   허브(index.html)에서 카메라를 한 번만 열고, 그 카메라·몸 인식 결과를
   허브 안의 게임(iframe)이 그대로 나눠 쓰게 합니다. 게임을 열고 닫아도
   카메라가 다시 켜지지 않아 핸즈프리(손으로만 조작)가 끊기지 않습니다.

   [허브 쪽]  MGHost.init({mount})  →  window.__MG_HOST__ 가 만들어짐
       __MG_HOST__.active      카메라가 켜져 있는지
       __MG_HOST__.video       공용 <video> 요소 (게임이 drawImage 로 직접 그림)
       __MG_HOST__.latestPose  마지막 포즈 (33개 관절, 없으면 [])
       __MG_HOST__.subscribe(fn)  새 포즈가 나올 때마다 fn(pose) 호출
       __MG_HOST__.bandTipY    게임 위 띠(🏠) 경계 — 게임 커서가 이 위로 오면 숨음

   [게임 쪽]  MGSource.get()  →  같은 출처 허브면 __MG_HOST__, 아니면 null
       MGSource.video() / MGSource.poses() / MGSource.hosted()
       게임 주소를 직접 열었거나(단독 실행) 외부 ?embed=1 이면 null 이라
       게임은 예전처럼 자기 카메라를 씁니다. cross-origin 이면 접근에서 예외가
       나므로 try/catch 로 잡아 조용히 자기 카메라로 돌아갑니다.
   ===================================================================== */
(function () {
  'use strict';

  /* ==================================================================
     화면 안 꺼짐 (Screen Wake Lock)
     ------------------------------------------------------------------
     몸으로만 노는 게임은 화면을 터치하지 않아서 폰이 '사용 안 함'으로 보고
     화면을 꺼 버립니다. 핸즈프리 카메라가 켜져 있는 동안('hf'), 게임을
     플레이하는 동안('game')에는 화면이 꺼지지 않게 잡아 둡니다.

       ScreenWake.on('hf') / ScreenWake.off('hf')
       ScreenWake.held()   → 지금 잡혀 있는지

     · 여러 곳에서 함께 잡아도(on 여러 번) 한 번만 요청하고, 모두 off 일 때 풉니다.
     · 미지원 브라우저·거부·권한 없음은 try/catch 로 조용히 넘어갑니다(예외 없음).
     · 화면이 가려지면 브라우저가 자동으로 풀므로, 다시 보일 때(visibilitychange)
       스스로 다시 잡습니다.
     ================================================================== */
  var WAKE = window.ScreenWake = window.ScreenWake || (function () {
    var nav = window.navigator || {};
    var api = nav.wakeLock || null;
    var supported = !!(api && typeof api.request === 'function');
    var owners = {}, sentinel = null, pending = false;

    function want() {
      for (var k in owners) { if (owners.hasOwnProperty(k)) return true; }
      return false;
    }
    function visible() { return document.visibilityState !== 'hidden'; }

    function grab() {
      if (!supported || !want() || sentinel || pending || !visible()) return;
      pending = true;
      var p;
      try { p = api.request('screen'); } catch (e) { pending = false; return; }
      if (!p || typeof p.then !== 'function') { pending = false; return; }
      p.then(function (s) {
        pending = false;
        if (!s || typeof s.release !== 'function') return;
        if (!want() || !visible()) { try { s.release(); } catch (e) {} return; }
        sentinel = s;
        try {
          s.addEventListener('release', function () {
            if (sentinel === s) sentinel = null;      /* 화면 가림 등으로 풀림 → 다시 보일 때 재요청 */
          });
        } catch (e) {}
      }).catch(function () { pending = false; });      /* 미지원·거부 — 조용히 */
    }

    function drop() {
      var s = sentinel; sentinel = null;
      if (!s) return;
      try { s.release(); } catch (e) {}
    }

    try {
      document.addEventListener('visibilitychange', function () {
        if (want() && visible()) grab();
      });
    } catch (e) {}

    return {
      supported: supported,
      on: function (owner) { owners[owner || 'default'] = 1; grab(); },
      off: function (owner) { delete owners[owner || 'default']; if (!want()) drop(); },
      held: function () { return !!sentinel; },
      wanted: want
    };
  })();

  var VISION = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/+esm';
  var WASM = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm';
  var MODEL = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task';

  /* ==================================================================
     게임 쪽 도우미
     ================================================================== */
  var SRC = window.MGSource = {
    _h: null,          /* 한 번 찾은 허브 호스트 */
    _off: false,       /* cross-origin 이라 아예 못 쓰는 경우 */

    /** 같은 출처 허브의 공용 카메라를 돌려줍니다. 없으면 null. */
    get: function () {
      if (SRC._off) return null;
      if (window.parent === window) return null;        /* 게임 단독 실행 */
      if (SRC._h) {
        try {
          if (SRC._h.active && SRC._h.video) return SRC._h;
          SRC._h = null;
        } catch (e) { SRC._off = true; SRC._h = null; return null; }
      }
      try {
        var h = window.parent.__MG_HOST__;
        if (!h || !h.active || !h.video) return null;
        SRC._h = h;                                     /* 접근 가능한지 여기서 확인됨 */
        return h;
      } catch (e) {
        SRC._off = true;                                /* cross-origin → 각자 카메라 */
        return null;
      }
    },
    video: function () { var h = SRC.get(); return h ? h.video : null; },
    /**
     * 카메라 열기 — 모든 게임의 단독 카메라가 이걸 씁니다.
     * ① 고해상도(1280×720) → ② facingMode 만 → ③ 아무 카메라
     * 일부 폰·인앱 브라우저·전면 카메라가 1280×720 요청을 거절해
     * "카메라와 인식 모델을 준비하고 있어요…"에서 멈추던 문제를 막습니다.
     */
    camera: function (opt) {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        return Promise.reject(new Error('이 브라우저에서는 카메라를 쓸 수 없어요'));
      }
      var face = (opt && opt.facing) || 'user';
      var tries = [
        { video: { facingMode: face, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false },
        { video: { facingMode: face }, audio: false },
        { video: true, audio: false }
      ];
      var i = 0;
      function next() {
        return navigator.mediaDevices.getUserMedia(tries[i]).catch(function (e) {
          /* 권한 거부·장치 없음은 제약을 바꿔도 같으니 바로 실패로 */
          if (e && (e.name === 'NotAllowedError' || e.name === 'SecurityError' || e.name === 'NotFoundError')) throw e;
          i++;
          if (i >= tries.length) throw e;
          return next();
        });
      }
      return next();
    },
    /** 카메라·모델 오류를 그대로 보여 주기 좋은 한국어 문장으로 */
    errText: function (e) {
      var n = e && e.name;
      if (n === 'NotAllowedError' || n === 'SecurityError') return '카메라 권한이 거부됐어요. 브라우저 주소창의 자물쇠에서 카메라를 허용해 주세요.';
      if (n === 'NotFoundError') return '이 기기에서 카메라를 찾지 못했어요.';
      if (n === 'NotReadableError') return '카메라를 다른 앱이 쓰고 있어요. 그 앱을 닫고 다시 시도해 주세요.';
      if (n === 'OverconstrainedError') return '이 기기의 카메라 설정으로는 열 수 없어요. 다시 시도해 주세요.';
      return (e && e.message) || '카메라나 인식 모델을 불러오지 못했어요. 카메라 권한과 인터넷 연결을 확인해 주세요.';
    },
    /** 준비가 너무 오래 걸리면 실패로 처리 — '준비 중'에서 안 멈춤 */
    timeout: function (p, ms, msg) {
      return new Promise(function (res, rej) {
        var t = setTimeout(function () { rej(new Error(msg || '준비가 너무 오래 걸려요')); }, ms || 30000);
        Promise.resolve(p).then(function (v) { clearTimeout(t); res(v); }, function (e) { clearTimeout(t); rej(e); });
      });
    },
    /** 새로 감지하지 않고 허브가 마지막으로 읽은 포즈를 그대로 */
    poses: function () {
      var h = SRC._h || SRC.get();
      if (!h) return null;
      try { return h.latestPose || null; } catch (e) { SRC._off = true; SRC._h = null; return null; }
    },
    hosted: function () { return !!SRC.get(); }
  };

  /* ==================================================================
     허브 쪽 호스트
     ================================================================== */
  var subs = [];
  var HOST = window.__MG_HOST__ = {
    active: false,
    video: null,
    latestPose: [],
    frame: 0,
    poseFrame: 0,
    poseAt: 0,
    firstPoseAt: 0,
    detectorReady: false,
    error: null,
    ready: null,
    /** 허브 몸 인식기가 준비될 때까지 ms 만 기다립니다(게임이 무한정 기다리지 않게). 준비되면 true */
    whenReady: function (ms) {
      if (HOST.detectorReady && HOST.active) return Promise.resolve(true);
      if (!HOST.ready) return Promise.resolve(false);
      return new Promise(function (res) {
        var done = false;
        var t = setTimeout(function () { if (!done) { done = true; res(!!HOST.detectorReady); } }, ms || 36000);
        HOST.ready.then(function () { if (!done) { done = true; clearTimeout(t); res(true); } },
                        function () { if (!done) { done = true; clearTimeout(t); res(false); } });
      });
    },
    bandTipY: 0,        /* 허브가 알려 주는 '게임 위 띠' 경계 (손 y) */
    /** 새 포즈마다 fn(pose) — 해제 함수를 돌려줍니다 */
    subscribe: function (fn) {
      if (typeof fn !== 'function') return function () {};
      subs.push(fn);
      return function () { var i = subs.indexOf(fn); if (i >= 0) subs.splice(i, 1); };
    }
  };

  var stream = null, landmarker = null, raf = 0, lastVT = -1, lastDetect = 0, starting = null, mountEl = null;

  function lostContext() {
    /* 게임이 <video> 를 직접 그리므로 캔버스가 오염되지 않도록 같은 출처만 허용 */
    return !HOST.video;
  }

  function stopAll() {
    if (raf) { cancelAnimationFrame(raf); raf = 0; }
    landmarker = null;
    HOST.detectorReady = false;
    if (stream) { try { stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {} stream = null; }
    if (HOST.video) {
      try { HOST.video.pause(); } catch (e) {}
      try { HOST.video.srcObject = null; } catch (e) {}
      try { if (HOST.video.parentNode) HOST.video.parentNode.removeChild(HOST.video); } catch (e) {}
    }
    HOST.video = null;
    HOST.active = false;
    HOST.latestPose = [];
    lastVT = -1;
    try { WAKE.off('hf'); } catch (e) {}             /* 핸즈프리 해제 → 화면 안 꺼짐도 해제 */
  }

  function tick() {
    raf = requestAnimationFrame(tick);
    var v = HOST.video;
    if (!v) return;
    HOST.frame++;
    if (!landmarker || v.readyState < 2) return;
    var now = performance.now();
    if (now - lastDetect < 26) return;                 /* 30fps 정도면 충분 */
    if (v.currentTime === lastVT) return;
    lastVT = v.currentTime; lastDetect = now;
    var res = null;
    try { res = landmarker.detectForVideo(v, now); } catch (e) { return; }
    var pose = (res && res.landmarks && res.landmarks.length) ? res.landmarks : [];
    HOST.latestPose = pose;
    HOST.poseFrame++;
    HOST.poseAt = now;
    if (pose.length && !HOST.firstPoseAt) HOST.firstPoseAt = now;
    for (var i = 0; i < subs.length; i++) {
      try { subs[i](pose, HOST); } catch (e) {}
    }
  }

  async function loadDetector() {
    var mod = await import(VISION);
    var FilesetResolver = mod.FilesetResolver, PoseLandmarker = mod.PoseLandmarker;
    var vision = await FilesetResolver.forVisionTasks(WASM);
    var opts = {
      runningMode: 'VIDEO', numPoses: 1,
      minPoseDetectionConfidence: .5, minPosePresenceConfidence: .5, minTrackingConfidence: .5
    };
    try {
      landmarker = await PoseLandmarker.createFromOptions(vision, Object.assign({}, opts, { baseOptions: { modelAssetPath: MODEL, delegate: 'GPU' } }));
    } catch (e) {
      landmarker = await PoseLandmarker.createFromOptions(vision, Object.assign({}, opts, { baseOptions: { modelAssetPath: MODEL, delegate: 'CPU' } }));
    }
    return landmarker;
  }

  async function boot(opt) {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      throw new Error('이 브라우저에서는 카메라를 쓸 수 없어요');
    }
    var v = document.createElement('video');
    v.id = 'mgHostVideo';
    v.setAttribute('playsinline', '');
    v.muted = true;
    v.autoplay = true;
    v.setAttribute('aria-hidden', 'true');
    if (mountEl) {
      v.style.cssText = 'width:100%;height:100%;object-fit:cover;display:block;transform:scaleX(-1);background:#060911';
      while (mountEl.firstChild) mountEl.removeChild(mountEl.firstChild);
      mountEl.appendChild(v);
    } else {
      v.style.cssText = 'position:fixed;left:-9999px;top:0;width:2px;height:2px;opacity:0;pointer-events:none';
      document.body.appendChild(v);
    }

    stream = await SRC.camera({ facing: 'user' });
    v.srcObject = stream;
    try { await v.play(); } catch (e) {}
    if (!v.videoWidth) {
      await new Promise(function (r) {
        var done = false, go = function () { if (done) return; done = true; r(); };
        v.addEventListener('loadedmetadata', go, { once: true });
        v.addEventListener('canplay', go, { once: true });
        setTimeout(go, 2500);
      });
    }

    HOST.video = v;
    HOST.active = true;                                 /* 영상부터 바로 공유 (게임은 첫 프레임부터 그림) */
    try { WAKE.on('hf'); } catch (e) {}                  /* 카메라가 켜져 있는 동안 화면 안 꺼짐 */
    raf = requestAnimationFrame(tick);

    try {
      /* 인식기 불러오기가 멈춰도 허브 전체가 멈추지 않게 45초 제한 */
      await SRC.timeout(loadDetector(), 45000, '몸 인식기를 불러오지 못했어요');
      HOST.detectorReady = true;
    } catch (e) {
      /* 몸 인식기를 못 불러오면 게임이 자기 카메라로 갈 수 있게 깔끔히 정리 */
      HOST.error = (e && e.message) || String(e);
      stopAll();
      throw e;
    }
    return HOST;
  }

  var MGHost = window.MGHost = {
    init: function (opt) {
      opt = opt || {};
      if (opt.mount) mountEl = opt.mount;
      if (HOST.active && HOST.detectorReady) return Promise.resolve(HOST);
      if (starting) return starting;
      HOST.error = null;
      starting = boot(opt).then(function (h) { starting = null; return h; }, function (e) {
        starting = null; throw e;
      });
      HOST.ready = starting;
      return starting;
    },
    stop: function () { stopAll(); starting = null; HOST.ready = null; },
    isActive: function () { return !!HOST.active; },
    host: HOST,
    /* 테스트·디버깅용 */
    _lostContext: lostContext
  };
})();
