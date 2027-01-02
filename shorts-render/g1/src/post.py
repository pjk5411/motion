# 빛 번짐 + 제목/자막 (지침 규격: 제목 108px, 자막 80px 아래끝 1560px 이내)
import sys
from PIL import Image,ImageFilter,ImageDraw,ImageFont,ImageChops
import glob
XB=glob.glob('f/**/ttf/WantedSans-ExtraBold.ttf',recursive=True)[0]
Y=(255,214,10); Wt=(255,255,255)
def bloom(im):
    w=im.width; hi=im.point(lambda v:max(0,int((v-150)*1.5)))
    out=im
    for r,k in((w*.008,.35),(w*.03,.30),(w*.08,.22)): out=ImageChops.add(out,hi.filter(ImageFilter.GaussianBlur(r)).point(lambda v,k=k:int(v*k)))
    return out
def lines(im,ls,size,top=None,bottom=None,gap=1.22):
    k=im.width/1080; f=ImageFont.truetype(XB,round(size*k)); lh=size*gap*k
    y=top*k if top else bottom*k-lh*len(ls)
    sh=Image.new('RGBA',im.size); d=ImageDraw.Draw(sh); d2l=[]
    for l in ls:
        tot=sum(f.getlength(t) for t,_ in l); x=(im.width-tot)/2
        assert tot<im.width*.95,(l,tot)
        for t,c in l: d2l.append((x,y,t,c)); x+=f.getlength(t)
        y+=lh
    for x,y,t,c in d2l: d.text((x,y+3*k),t,font=f,fill=(0,0,0,200),stroke_width=round(9*k),stroke_fill=(0,0,0,200))
    im=Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(5*k))); d=ImageDraw.Draw(im)
    for x,y,t,c in d2l: d.text((x,y),t,font=f,fill=(0,0,0),stroke_width=round(7*k),stroke_fill=(0,0,0))
    for x,y,t,c in d2l: d.text((x,y),t,font=f,fill=c)
    return im.convert('RGB')
def P(s): # *노랑*
    return [(t,Y if i%2 else Wt) for i,t in enumerate(s.split('*')) if t]
def make(src,out,title=None,cap=None,big=None,bigy=300,note=None):
    im=bloom(Image.open(src).convert('RGB'))
    if title: im=lines(im,[P(x) for x in title],108,top=235)
    if big: im=lines(im,[P(x) for x in big],124,top=bigy)
    if note: im=lines(im,[P(note)],48,top=1215)
    if cap: im=lines(im,[P(x) for x in cap],80,bottom=1560)
    im.save(out)
CUTS=[('1','street-1',['간판은 멀쩡한데','*장식 줄만 전멸?!*'],['전구 *딱 하나만* 빼 볼게.']),
('2','street1',['간판은 멀쩡한데','*장식 줄만 전멸?!*'],['줄 전체가 *싹 꺼졌어!*']),
('3','S0',None,['한 줄로 이은 전구야.','길이 *하나뿐*이지.']),
('4','S1',None,['하나를 빼면 *길이 끊겨서*','둘 다 꺼져!']),
('5','P1',None,['나란히 이으면 *길이 따로!*','하나 빼도 그대로 켜져.']),
('6','screen',None,['그런데 멀티탭에 잔뜩 꽂으면','전류가 *다 합쳐져!*']),
('7','end',None,['궁금하게 · 이해하게','자기 것으로'])]
BIG={'3':['길은 *딱 하나*'],'4':['이게 *직렬연결*'],'5':['이게 *병렬연결*'],'6':['*18.5 A!*']}
if __name__=='__main__':
    d=sys.argv[1]
    for n,s,t,c in CUTS: make(f'{d}/{s}.png',f'{d}/cut{n}.png',t,c,BIG.get(n),note='전자 움직임은 실제보다 크게 나타냄' if n in '345' else None)
    ims=[Image.open(f'{d}/cut{n}.png').resize((540,960),Image.LANCZOS) for n,*_ in CUTS]
    sh=Image.new('RGB',(540*4+50,960*2+30),(18,20,26))
    for i,m in enumerate(ims): sh.paste(m,(10+(i%4)*550,10+(i//4)*970))
    sh.save(f'{d}/sheet.png')
