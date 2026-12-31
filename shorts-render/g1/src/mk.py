import sys,json,os; os.chdir('../short6'); sys.path.insert(0,'.'); sys.path.insert(0,'../g1')
from post import P,XB; from scripts import EP
from PIL import Image,ImageDraw,ImageFont,ImageFilter
G='../g1/'
def ov(path,ls,size,top=None,bottom=None):
    f=ImageFont.truetype(XB,size); lh=size*1.22; y=top if top else bottom-lh*len(ls); im=Image.new('RGBA',(1080,1920)); L=[]
    for l in ls:
        l=P(l); tot=sum(f.getlength(t) for t,_ in l); assert tot<985,(l,tot); x=(1080-tot)/2
        for t,c in l: L.append((x,y,t,c)); x+=f.getlength(t)
        y+=lh
    d=ImageDraw.Draw(im); [d.text((x,y+3),t,font=f,fill=(0,0,0,200),stroke_width=9,stroke_fill=(0,0,0,200)) for x,y,t,c in L]; im=im.filter(ImageFilter.GaussianBlur(5)); d=ImageDraw.Draw(im)
    [d.text((x,y),t,font=f,fill=(0,0,0,255),stroke_width=7,stroke_fill=(0,0,0,255)) for x,y,t,c in L]; [d.text((x,y),t,font=f,fill=c+(255,)) for x,y,t,c in L]; im.save(path)
NOTE=dict(force6=('화살표 길이는 비교를 위해 과장함',5,6),gas3=('입자는 실제보다 크게 나타냄',4,7),heat3=('흔들림은 실제보다 크게 나타냄',2,6),life2=('비교를 위한 모형',0,6),solar7=('크기와 거리는 실제 비율이 아님',2,4),state5=('입자 크기와 부피 변화는 과장함',2,7),motion3=('힘 화살표와 크기는 이해를 돕는 모형',2,6),react6=('원자의 색과 크기는 실제와 다르게 나타냄',2,6),cloud8=('입자와 물방울은 아주 크게 나타냄',2,6),ocean7=('공은 크게, 흐름은 단순하고 빠르게 나타냄',2,6),gene9=('유전자와 세포는 모형으로 나타냄',2,6),reflex8=('신호의 길을 단순하고 느리게 나타냄',2,6),elem4=('입자의 크기, 색, 간격은 실제와 다르게 나타냄',2,7),crust6=('깊이, 크기, 시간은 실제와 다르게 나타냄',2,7),star4=('별의 색은 진하게, 크기는 다르게 나타냄',3,6),plant1=('입자 모형은 단순하고 크게 나타냄',2,6),anim6=('심장과 혈관은 단순하게 나타냄',2,7),prop3=('기포와 입자 크기는 과장함',2,7),light5=('빛은 세 가지 색으로 간단히 나타냄',2,7))
os.makedirs(G+'pkg',exist_ok=True)
for k in sys.argv[1:] or EP:
    if not os.path.exists(G+k+'/time.json'): continue
    d=json.load(open(G+k+'/time.json')); D=G+'pkg/'+k+'/text/'; os.makedirs(D,exist_ok=True); T=[]
    def add(n,ls,sz,a,b,**kw): ov(D+n+'.png',ls,sz,**kw); T.append((n,round(a,2),round(b,2)))
    S=d['S']; add('title',EP[k]['title'],108,0,S[2][0]-.35,top=235)
    for i,(c,a,b) in enumerate(d['C']): add('c%02d'%i,c.split('/'),80,a,b,bottom=1560)
    n,a,b=NOTE[k]; add('note',[n],48,S[a][0],S[b][0]-.4,top=1300 if k in('solar7',) else 1306); T.append(('logo1',0,round(S[2][0]-.35,2))); T.append(('logo2',round(S[2][0]-.35,2),d['end']))
    json.dump(dict(S=S,CAP=T,end=d['end']),open(G+'pkg/'+k+'/time.json','w')); print(k,round(d['end']+2,1))
