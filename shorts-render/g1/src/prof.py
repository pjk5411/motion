import re
from PIL import Image,ImageDraw,ImageFont
s=open('kit.txt').read(); P=re.search(r'P_PATH="([^"]+)"',s).group(1); K=3; N=800*K
def polys():
    for sub in P.split('Z'):
        if not sub.strip(): continue
        pts=[];cur=None
        for k,a in re.findall(r'([MLQ])([^MLQ]*)',sub):
            v=[float(q) for q in re.findall(r'-?\d+\.?\d*',a)]
            if k in'ML': cur=(v[0],v[1]); pts.append(cur)
            else:
                for z in range(0,len(v),4):
                    q,b=(v[z],v[z+1]),(v[z+2],v[z+3]); pts+=[tuple((1-u/12)**2*cur[w]+2*u/12*(1-u/12)*q[w]+(u/12)**2*b[w] for w in(0,1)) for u in range(1,13)]; cur=b
        yield pts
def make(ball,sc=4.3,ox=0,oy=0):
    im=Image.new('RGB',(N,N),(11,16,32)); d=ImageDraw.Draw(im); f=lambda x,y:((400+(x-25+ox)*sc)*K,(400+(y+31+oy)*sc)*K)
    d.ellipse([16*K,16*K,784*K,784*K],outline=(30,120,160),width=6*K)
    import numpy as np; w=np.zeros((N,N),np.int8)
    for p in polys():
        t=Image.new('L',(N,N),0); ImageDraw.Draw(t).polygon([f(*q) for q in p],fill=1); ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])); w+=np.asarray(t).astype(np.int8)*(1 if ar>0 else -1)
    m=Image.fromarray(((w!=0)*255).astype('uint8'))
    im.paste((248,250,252),(0,0),m); d.rectangle([*f(-10.2,-79.8),*f(37,-73.8)],fill=(56,189,248)); d.polygon([f(60.6,-76.8),f(35.6,-86.4),f(35.6,-67.2)],fill=(56,189,248))
    if ball:
        r=18; a=Image.open('chk/icon_clear.png'); a=a.crop(a.getbbox()); al=a.getchannel('A'); from PIL import ImageEnhance as En; a=En.Color(En.Brightness(a.convert('RGB')).enhance(1.22)).enhance(1.35); a.putalpha(al); q=int(2*r*sc*K); a=a.resize((q,q),3); x,y=f(8-r,-79.8-2*r); im.paste(a,(int(x),int(y)),a)
    return im.resize((800,800),3)
A=make(0); B=make(1,4.3,0,17); C=Image.open('chk/icon_clear.png'); A.save('chk/prof_a.png'); B.save('chk/prof_b.png')
s=Image.new('RGB',(1640,1010),(255,255,255)); F=ImageFont.truetype(__import__('glob').glob('../short6/pkg/font/*.ttf')[0],44); D=ImageDraw.Draw(s)
for i,(I,n) in enumerate(((A,'지금 프로필'),(B,'팍티클을 올린 프로필'))):
    for q,x,y in((600,60,90),(130,680,120),(72,709,300)): m=Image.new('L',(q*3,q*3)); ImageDraw.Draw(m).ellipse((0,0,q*3,q*3),fill=255); s.paste(I.resize((q,q),3),(x+i*810,y),m.resize((q,q),3))
    D.text((360+i*810,770),n,font=F,fill=(20,24,36),anchor='mm')
D.text((820,900),'오른쪽 작은 그림은 댓글에서 보이는 크기예요',font=F.font_variant(size=32),fill=(90,96,110),anchor='mm'); s.save('chk/prof.png')
