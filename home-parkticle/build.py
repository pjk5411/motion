# 지금 홈페이지(index.html)에 팍티클을 얹는다.  python3 build.py <science 폴더> <나갈 폴더> [trial]
import sys,os,shutil,re
src,out=sys.argv[1:3]; trial=len(sys.argv)>3; here=os.path.dirname(os.path.abspath(__file__))
s=open(src+'/index.html',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
if 'parkticle.js' not in s:      # 이미 올라간 판에는 건너뛴다
    # 첫 화면 글은 내리지 않아도 바로 보이게
    R("if (hero && track && intro) hero.classList.add('pin');","")
    # 팍티클 입자 : 벽에 닿을 때마다 주황 물결
    R("if (hx !== null && (force || Math.random() < 0.4)) this.spawnRipple(hx, hy, force);","if (hx !== null && (i === 0 || force || Math.random() < 0.4)) this.spawnRipple(hx, hy, force || i === 0, i === 0);")
    R("Cyl.prototype.spawnRipple = function (x, y, force) {","Cyl.prototype.spawnRipple = function (x, y, force, pk) {")
    R("    r.age = 0; r.x = x; r.y = y;\n","    r.age = 0; r.x = x; r.y = y; r.el.style.stroke = pk ? '#FF8A3D' : '';\n")
    R("테두리 친 입자 하나를 따라가 보세요","주황색 팍티클을 따라가 보세요")
    R("      simCyl = new Cyl(panel, { interactive: true, V: 1.0 });","      simCyl = new Cyl(panel, { interactive: true, V: 1.0 }); window.__pkCyl = function () { return simCyl; };")
    R("화면을 원통에 세웠습니다. 끌어서 돌리거나,","화면을 빙 둘러 세웠습니다. 옆으로 밀어 돌리거나,")
    R('aria-roledescription="3D 원통 쇼케이스" aria-label="실제 시뮬레이션 12장면 원통. 좌우로 끌거나','aria-roledescription="돌려 보는 화면" aria-label="실제 시뮬레이션 12장면. 좌우로 끌거나')
    R("12장면 원통으로 내려가기","12장면으로 내려가기"); R("영역별로 원통 돌리기","영역별로 돌리기")
    R("1분 과학 쇼츠 · 준비 중","1분 과학 쇼츠")
    R("</head>",'<link rel="stylesheet" href="parkticle.css">\n</head>')
    i=s.rindex("</body>"); s=s[:i]+'<script src="parkticle.js"></script>\n'+s[i:]
# 교과서 비교 : 내린 만큼이 아니라 보이면 저절로 재생. 붙잡는 길이 화면 2.4개 → 0.5개
R("        var q = clamp01c((stickTop - rail.getBoundingClientRect().top) / runway);",
"""        var top = rail.getBoundingClientRect().top, vhq = window.innerHeight || document.documentElement.clientHeight;
        if (!playT && top < stickTop + vhq * 0.35) { playT = performance.now(); requestAnimationFrame(play); }
        var q = playT ? clamp01c((performance.now() - playT) / 4200) : 0;""")
R("      var follow = function () {\n        if (input.dataset.touched) return;",
"""      var playT = 0;
      var play = function () {
        if (input.dataset.touched) return;
        follow();
        if (performance.now() - playT < 4400) requestAnimationFrame(play);
      };
      var follow = function () {
        if (input.dataset.touched) return;""")
R("runway = Math.round(vh * 2.4);","runway = Math.round(vh * 0.5);")
# 세계관 : 붙잡는 길이 화면 2개 → 1.1개 (휴대폰 1.7개 → 1개)
R(".world-track{position:relative;height:300vh}",".world-track{position:relative;height:210vh}")
R("  .world-track{height:270vh}","  .world-track{height:200vh}")
# 교과서 비교 : 무엇을 비교하는지 먼저 알려 주고, 지금 보이는 쪽 이름을 밝힌다
R("""      <div class="compare">
        <div class="compare-bar">""","""      <div class="cmp-head">
        <h2>같은 보일 법칙,<br>이렇게 다르게 배웁니다.</h2>
        <p>교과서는 <b>글로 설명</b>하고, JAEVERSE는 <b>눌러 보며 이해</b>합니다. 잠시 보고 있으면 저절로 바뀝니다.</p>
      </div>
      <div class="compare">
        <div class="compare-bar">""")
R("<i></i>교과서 줄글 설명</span>","<i></i>교과서 · 글로 읽기</span>"); R("<i></i>JAEVERSE · 궁금 → 이해 → 내 것</span>","<i></i>JAEVERSE · 눌러 보며 이해</span>")
# 피스톤 : 글을 줄이고, 휴대폰에서는 피스톤과 계기·그래프를 한 화면에
R("문장 셋을 누르면,<br>그림의 어디인지 이어집니다.","피스톤을 누르면,<br>압력이 커집니다.")
R("번호를 누르고, 피스톤을 위아래로 끌어 보세요. 온도와 입자 수는 그대로 둔 채 부피만 바꿉니다.","피스톤을 끌면 압력계와 그래프가 함께 움직입니다.")
R("""          <p class="lab-hint">번호를 누르면 오른쪽 그림의 어디인지 곡선으로 이어집니다. 피스톤을 누르면 연결된 점도 함께 움직입니다.</p>\n""","")
R("'<b>입자 수와 온도는 그대로</b> — 피스톤을 눌러도 입자의 개수와 운동 속도는 변하지 않습니다.'","'<b>입자 수와 빠르기는 그대로</b>입니다.'")
R("'<b>부피가 줄면 입자가 벽과 피스톤을 더 자주 때립니다</b> — 좁아진 공간을 같은 속도로 오갑니다.'","'좁아지면 입자가 벽에 <b>더 자주 부딪칩니다.</b>'")
R("'<b>그래서 압력이 커집니다</b> — 온도가 일정할 때 P × V 는 늘 1.00 L·atm 입니다.'","'그래서 <b>압력이 커집니다.</b> 온도가 일정하면 P × V는 늘 같습니다.'")
# 아래쪽 화살촉의 오른쪽이 잘려 있던 것
R("' L155.6 ' + ytb.toFixed(1) + ' V' + CY + ' Z'","' L155.6 ' + ytb.toFixed(1) + ' H151.7 V' + CY + ' Z'")
R("      sheet.style.setProperty('--x', v + '%');\n","      sheet.style.setProperty('--x', v + '%'); sheet.closest('.compare').dataset.side = v > 50 ? 'a' : 'b';\n")
os.makedirs(out,exist_ok=True)
if trial:   # 시험판에서만 : 바깥으로 나가는 주소와 영상 그림
    s=re.sub(r'<title>.*?</title>','<title>팍티클 홈페이지 시험판</title>\n<meta name="claude:search" content="JAEVERSE 과학 홈페이지 첫 화면의 시험판. 주황색 공 팍티클을 끌어서 던지고, 아래로 내리면 공이 따라 구르다가 피스톤 속 기체 입자가 된다. 어두운 배경에 파란 화살표와 주황 공.">',s,1)
    s=s.replace('href="lessons.html','href="https://jaeverse.com/lessons.html').replace('https://i.ytimg.com/vi/XCzujGcWMQ8/maxresdefault.jpg','film.jpg')
    s=re.sub(r"<script>\s*\(function \(\) \{\s*var a = document\.querySelector\('#film \.film-box'\);.*?</script>",'',s,1,re.S)
    for p in ('assets/showcase','assets/fonts'): shutil.copytree(src+'/'+p,out+'/'+p,dirs_exist_ok=True)
    os.makedirs(out+'/insert/notes/gas-3',exist_ok=True)
    for f in [f for f in os.listdir(src+'/insert/notes/gas-3') if f.endswith('-1.jpg')]: shutil.copy(src+'/insert/notes/gas-3/'+f,out+'/insert/notes/gas-3/')
open(out+'/index.html','w',encoding='utf-8').write(s)
shutil.copytree(here+'/parkticle',out+'/parkticle',dirs_exist_ok=True)
for f in ('parkticle.js','parkticle.css'): shutil.copy(here+'/'+f,out)
