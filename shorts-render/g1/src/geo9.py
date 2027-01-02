import json,numpy as np,math,sys
from PIL import Image,ImageDraw,ImageFilter
W,OUT=sys.argv[1:3]; g=json.load(open(W+'/geo0.json'))['g']; pr=lambda a:[[a[i]/10,a[i+1]/10] for i in range(0,len(a),2)]
Q=pr(g['q']); V=pr(g['v']); B=[pr(b) for b in g['b']]
def km(a,b):
    a,b=[np.radians(x) for x in(a,b)]; return 6371*math.acos(max(-1,min(1,math.sin(a[1])*math.sin(b[1])+math.cos(a[1])*math.cos(b[1])*math.cos(b[0]-a[0]))))
for n,p in(('일본',(139,36.5)),('우리나라',(127.8,36.3))): print(n,sum(km(p,q)<=300 for q in Q),sum(km(p,q)<=300 for q in V))
print(len(Q),len(V),len(B),sum(g['n']))
json.dump(dict(q=Q,v=V,b=B),open(OUT+'/geo.json','w'),separators=(',',':'))
t=json.load(open(W+'/atlas/package/land-50m.json')); s,o=t['transform']['scale'],t['transform']['translate']; A=[]
for a in t['arcs']:
    x=y=0; r=[]
    for d in a: x+=d[0]; y+=d[1]; r.append((x*s[0]+o[0],y*s[1]+o[1]))
    A.append(r)
def ring(r):
    P=[]
    for i in r: a=A[i] if i>=0 else A[~i][::-1]; P+=a[1:] if P else a
    return P
w,h=8192,4096; m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); xy=lambda P:[((x+180)/360*w,(90-y)/180*h) for x,y in P]
for ge in t['objects']['land']['geometries']:
    for poly in (ge['arcs'] if ge['type']=='MultiPolygon' else [ge['arcs']]):
        for k,r in enumerate(poly):
            P=ring(r); U=[P[0]]
            for x,y in P[1:]:
                while x-U[-1][0]>180: x-=360
                while x-U[-1][0]<-180: x+=360
                U.append((x,y))
            if abs(U[-1][0]-U[0][0])>180: U+=[(U[-1][0],-90),(U[0][0],-90)]
            for o_ in(-360,0,360): d.polygon(xy([(x+o_,y) for x,y in U]),fill=0 if k else 255)
d.rectangle([0,(90+84)/180*h,w,h],fill=255)
M=np.asarray(m.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255; sh=np.asarray(m.resize((2048,1024)).filter(ImageFilter.GaussianBlur(9)).resize((w,h)),np.float32)/255
rg=np.random.default_rng(3); N=np.zeros((h,w),np.float32)
for k,a in((16,1),(32,.6),(64,.4),(128,.28),(256,.2),(512,.14)):
    z=rg.random((k,k*2)).astype(np.float32); z[:,-1]=z[:,0]; N+=a*np.asarray(Image.fromarray(z).resize((w,h),Image.BICUBIC))
N=(N-N.min())/(N.max()-N.min()); lat=np.linspace(90,-90,h,dtype=np.float32)[:,None]+(N-.5)*16; lon=np.linspace(-180,180,w,dtype=np.float32)[None]+(N-.5)*16
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1); bx=lambda a0,a1,o0,o1,s:ss(a0-s,a0+s,lat)*(1-ss(a1-s,a1+s,lat))*ss(o0-s,o0+s,lon)*(1-ss(o1-s,o1+s,lon))
dry=np.clip(np.maximum.reduce([bx(15,33,-17,60,5),.8*bx(37,47,55,110,6),.9*bx(-31,-20,118,143,5),.6*bx(-30,-18,13,25,4),.6*bx(26,40,-119,-101,4)]),0,1)[...,None]; al=np.abs(lat)[...,None]
C=np.array([46,112,52.])+(np.array([92,136,66.])-np.array([46,112,52.]))*ss(18,40,al); C=C+(np.array([70,104,66.])-C)*ss(48,60,al); C=C+(np.array([214,178,120.])-C)*dry; C=C+(np.array([236,241,246.])-C)*np.maximum(ss(68,76,al),(ss(62,68,lat)*ss(-60,-50,lon)*(1-ss(-22,-12,lon)))[...,None]); C*=(.80+.4*N)[...,None]
O=np.array([10,46,98.])+(np.array([36,120,170.])-np.array([10,46,98.]))*np.clip(sh*1.6,0,1)[...,None]; O*=(.85+.3*N)[...,None]; I=O*(1-M[...,None])+C*M[...,None]
Image.fromarray(np.clip(I,0,255).astype(np.uint8)).save(OUT+'/earth.jpg',quality=86); Image.fromarray((I.clip(0,255)).astype(np.uint8)).resize((1200,600)).save(W+'/earth_s.png')
