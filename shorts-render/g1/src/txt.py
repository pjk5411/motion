# 자막·제목 그림과 시간표를 편 폴더에 만든다. 사용 : python txt.py <편> <작업 폴더> (say.py 다음)
import sys,os,json,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from scripts import EP
G=H+'/../'; XB=G+'font/WantedSans-ExtraBold.ttf'; k,W=sys.argv[1:3]
NOTE=dict(sea5=('염류 알갱이는 아주 크게 나타냄',2,6),air7=('수증기 입자는 아주 크게, 수는 줄여서 나타냄',3,6),react5=('불 실험, 따라 하지 말기! · 숫자는 예로 든 값',0,6),work4=('일정한 속력으로 움직이는 모습을 단순하게 나타냄',2,6),elem6=('위험한 반응, 따라 하지 말기! · 모형으로 나타냄',0,6),crust9=('실제 기록 · 점과 움직임은 크게 나타냄',2,6),star5=('모양과 거리는 단순하게 나타냄',2,6),plant3=('입자와 변화는 크게 나타냄',2,6),anim2=('이해를 돕는 모형으로 나타냄',2,6),prop1=('물체의 크기는 실제와 다르게 나타냄',2,6),light7=('물결과 흔들림은 크게 나타냄',2,6),elec2=('전자의 수와 이동은 크게 나타냄',2,6),gas5=('입자는 크게, 수는 적게 나타냄',2,6),heat7=('늘어남과 흔들림은 크게 과장함',0,6),life6=('크기는 실제와 다르게 나타냄',2,6),solar8=('크기와 거리는 실제 비율이 아님',2,6),state2=('입자는 크게, 시간은 빠르게 나타냄',2,6),force7=('마찰을 빼고 단순하게 나타냄',2,6))        # (고지, 시작 대목, 끝 대목)
P=lambda l:[(x,(255,214,10) if i%2 else (255,255,255)) for i,x in enumerate(l.split('*')) if x]
src=open(H+'/mk.py').read(); exec(src[src.index('def ov('):src.index('NOTE=')])
def fixed(ls):                                               # 줄을 넘는 *..* 도 노랑으로
    o=[];on=False
    for l in ls: o.append(('*' if on else '')+l); on^=l.count('*')%2==1; o[-1]+='*' if on else ''
    return o
d=json.load(open(W+'/'+k+'/time.json')); D=G+k+'/text/'; os.makedirs(D,exist_ok=True); T=[]; S=d['S']
def add(n,ls,sz,a,b,**kw): ov(D+n+'.png',fixed(ls),sz,**kw); T.append((n,round(a,2),round(b,2)))
add('title',EP[k]['title'],108,0,S[2][0]-.35,top=235)
for i,(c,a,b) in enumerate(d['C']): add('c%02d'%i,c.split('/'),80,a,b,bottom=1560)
n,a,b=NOTE[k]; add('note',[n],48,S[a][0],S[b][0]-.4,top=1306); T+=[('logo1',0,round(S[2][0]-.35,2)),('logo2',round(S[2][0]-.35,2),d['end'])]
json.dump(dict(S=S,CAP=T,end=d['end'],C=d['C']),open(G+k+'/time.json','w'),ensure_ascii=False); print(k,round(d['end']+5.2,2),'초',round((d['end']+5.2)*24),'장')
