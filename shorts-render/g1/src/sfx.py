# 배경음악과 효과음, 목소리 섞기. 사용 : python sfx.py <편> <작업 폴더> (txt.py 다음)
# 효과음은 모든 편이 똑같아야 한다 (재국 확정) : music4.py 가 원래 music2.py 를 그대로 읽는다.
import sys,os,json,subprocess
H=os.path.dirname(os.path.abspath(__file__)); G=H+'/../'; k,W=sys.argv[1:3]; W=os.path.abspath(W)
M2=H+'/music2.py'                                          # 1~20편과 똑같은 효과음. 비슷하게 새로 만들지 않는다
if not os.path.exists(M2): sys.exit('원래 효과음 파일 g1/src/music2.py 가 없어요. 1~20편을 만든 방에서 가져오세요.')
d=json.load(open(G+k+'/time.json')); s=[x[0] for x in d['S']]; E=d['end']; c={a:b for a,b,_ in d['C']}; C=lambda p:next(b for a,b in c.items() if a.startswith(p))
CUT=dict(force7=lambda:[s[2]-.2,s[3]-.3,s[4]-.3,C('*관람차*')-.1,s[5]-.3,s[6]-.3],elec2=lambda:[s[2]-.2,s[3]-.2,s[5]-.25,s[6]-.3],state2=lambda:[s[2]-.2,s[3]-.25,s[4]-.25,s[5]-.25,s[6]-.3],solar8=lambda:[s[2]-.2,s[3]-.2,s[4]-.25,s[5]-.3,s[6]-.3],life6=lambda:[s[2]-.2,s[3]-.2,s[4]-.25,C('*곰팡이*')-.1,s[5]-.25,s[6]-.3],heat7=lambda:[s[2]-.2,s[4]-.2,s[5]-.25,s[6]-.25],gas5=lambda:[s[2]-.2,s[3]-.2,s[4]-.25,s[5]-.25,s[6]-.3])[k]()
EVT=dict(force7=lambda:[[.42,'click',.25],[.62,'pop',.35],[.82,'pop',.4],[1.45,'pop',.2],[2.42,'pop',.25],[s[1]-.06,'click',.5],[s[1]-.02,'pop',.65],[s[1]+1.03,'ding',.18],
  [s[2]+.15,'pop',.25],[s[2]+.55,'pop',.5],[C('거기에'),'pop',.25],[C('*비스듬히* 가는')+.2,'ding',.18],[s[3]+.15,'whoosh',.10],[C('점점 *빨라')-.05,'pop',.3],[C('반대')-.1,'whoosh',.10],[C('점점 *느려')-.05,'pop',.3],
  [s[4]+.5,'pop',.25],[C('속력은'),'pop',.3],[C('운동 *방향만*'),'ding',.18],[s[5],'whoosh',.14],[C('속력과'),'ding',.18],[C('*힘*이'),'ding',.15]],
 elec2=lambda:[[.42,'click',.25],[.62,'pop',.3],[.84,'pop',.45],[1.0,'pop',.25],[C('풍선한테')+.05,'whoosh',.14],[C('풍선한테')+.5,'pop',.35],[C('손도 안')+.75,'ding',.15],[s[2]+.1,'whoosh',.10],[s[2]+.6,'whoosh',.10],[s[2]+1.1,'whoosh',.10],[C('*(−)전기*')+.1,'pop',.4],
  [s[3]+.35,'pop',.25],[C('캔 속 *전자')+.1,'whoosh',.11],[C('캔 속 *전자')+.25,'pop',.3],[C('원자핵은')+.05,'pop',.4],[s[4]+.35,'pop',.35],[C('먼 쪽은 *(')+.1,'pop',.35],[C('이게 *정'),'ding',.2],[s[5]+.05,'pop',.3],[C('먼 쪽을 미는'),'pop',.25],[C('먼 쪽을 미는')+.75,'ding',.15],[C('캔이 *끌')+.1,'pop',.4],[C('*어떻게* 해야')+.2,'ding',.15]],
 state2=lambda:[[.42,'click',.25],[.62,'pop',.3],[.90,'pop',.6],[.92,'whoosh',.18],[C('*바람도')+.15,'pop',.25],[C('*바람도')+1.57,'pop',.45],[C('*스스로*')+.05,'pop',.35],[C('공기 입자와')+.35,'pop',.35],[C('*사방으로*'),'whoosh',.10],[C('*사방으로*'),'pop',.3],[C('이게 *확산')+.05,'ding',.2]]
  +[[s[4]+.40+.20*i,'pop',.22] for i in range(11)]+[[s[5]+.15,'pop',.3],[C('잉크를')+.73,'pop',.45],[C('*젓지')+.1,'ding',.18],[C('가만히')+.35,'ding',.15]],
 solar8=lambda:[[.42,'click',.25],[.62,'pop',.3],[.82,'pop',.4],[.9,'whoosh',.12],[C('*꿀꺽*')+.12,'pop',.45],[C('*꿀꺽*')+.90,'ding',.15],[C('어떻게 태양을'),'pop',.3],[C('태양은 달')+.75,'pop',.3],[C('약 *400배* 멀')+.15,'pop',.3],[C('그래서 크기')+.1,'whoosh',.10],[C('그래서 크기')+.7,'ding',.18],
  [s[3]+.05,'pop',.28],[s[3]+.38,'pop',.28],[s[3]+.71,'pop',.28],[C('달이 태양을 가')-.3,'whoosh',.10],[C('이게 *일식'),'ding',.2],[C('*좁은 곳*'),'pop',.35],[C('반대로')+.55,'pop',.28],[C('반대로')+.88,'pop',.28],[C('반대로')+1.21,'pop',.28],[C('달이 지구 그림자'),'whoosh',.10],[C('이건 *월식'),'ding',.2],[C('달이 *붉'),'pop',.3],[C('태양계는')+.5,'ding',.15]],
 life6=lambda:[[.42,'click',.25],[.62,'pop',.3],[.86,'pop',.5],[1.35,'pop',.3],[C('버섯은/')+.55,'pop',.4],[s[1]+.35,'ding',.15],[s[2]+.05,'pop',.25],[C('*스스로*')+.35,'pop',.35],[C('바로 *광'),'ding',.18],[C('그런데')+.9,'pop',.35],[C('죽은 나무')-.15,'whoosh',.10],[C('죽은 나무')+.55,'pop',.35],[C('양분을 *흡'),'ding',.15],
  [C('실처럼')+.55,'pop',.35],[C('그래서 둘')+.55,'ding',.2],[C('*원핵'),'pop',.3],[C('*원핵')+.85,'pop',.3],[C('*균계,'),'pop',.3],[C('*균계,')+.55,'pop',.3],[C('*균계,')+1.05,'pop',.3],[C('한 종류가')+.45,'pop',.45],[C('한 종류가')+.75,'ding',.15]],
 heat7=lambda:[[.25,'pop',.25],[.42,'click',.25],[.62,'pop',.3],[.90,'pop',.45],[1.35,'whoosh',.14],[C('겨울보다')+.45,'pop',.4],[s[1]+.9,'ding',.15],[C('온도가')+.1,'pop',.3],[C('그러면서')+.1,'whoosh',.10],[C('그러면서')+.75,'pop',.35],[C('입자가 커진')+.1,'ding',.18],
  [C('사이가')+.1,'whoosh',.09],[C('전체가')+.15,'pop',.35],[C('이게 *열'),'ding',.2],[C('톱니')+.1,'pop',.35],[C('늘어날')+.15,'pop',.3],[C('늘어날')+1.1,'ding',.18],[s[6]+.9,'pop',.2],[C('어떻게 하면')+.5,'ding',.15]],
 gas5=lambda:[[.42,'click',.25],[.62,'pop',.3],[.90,'pop',.45],[1.02,'pop',.3],[C('*뜨거운 물*')+.10,'whoosh',.10],[C('*뜨거운 물*')+1.12,'pop',.45],[C('*뜨거운 물*')+1.12,'whoosh',.16],
  [C('인형 속 공기')+.9,'pop',.3]]+[[C('일부가')+.15+.42*i,'pop',.16] for i in range(6)]+[[s[3]+.1,'pop',.45],[C('공기의 부피가/*줄')+.55,'pop',.3],[C('*물이*')-.1,'pop',.3],[C('꺼내서')+.75,'whoosh',.10],[C('공기의 부피가/다시')+.10,'pop',.4],[C('물을 *밀어'),'ding',.18],
  [s[5]+.2,'pop',.25],[C('더 *빨라')+.15,'pop',.35],[C('기체는')+.1,'ding',.18]]+[[C('다음 시간')+.75+.55*i,'click',.3] for i in range(3)]+[[C('부피는 *얼마')+.1,'ding',.15]])[k]()
V=[[max(0,x-.12),'whoosh',.14] for x in CUT]+EVT+[[E+.14,'click',.30],[E+.76,'click',.22],[E+1.30,'click',.10],[E+2.25,'whoosh',.10],[E+2.80,'pop',.60],[E+3.26,'pop',.22]]+[[E+2.92+.06*i,'click',.22] for i in range(6)]
D=W+'/'+k; json.dump(sorted(V),open(D+'/ev.json','w')); m=open(H+'/music4.py').read(); open(D+'/m.py','w').write(m.replace("'../short6/music2.py'",repr(M2)))
subprocess.run([sys.executable,D+'/m.py','4',str(E),D+'/ev.json',D+'/bg.wav','0'],check=True)
f="[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=7,asplit[v][k];[1:a]volume=-8dB[m];[m][k]sidechaincompress=threshold=.04:ratio=4:attack=15:release=350[d];[v][d]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[o]"
subprocess.run(['ffmpeg','-v','error','-y','-i',D+'/voice.wav','-i',D+'/bg.wav','-filter_complex',f,'-map','[o]','-ar','48000','-t',str(E+5.2),'-b:a','192k',G+k+'/sound.mp3'],check=True); print(k,round(E+5.2,2))
