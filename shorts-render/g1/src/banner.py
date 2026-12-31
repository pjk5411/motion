import sys; SM=sys.argv[1]; WW=int(sys.argv[2]); sys.path.insert(0,'pkg'); sys.argv=['x','--','light5','0','0','1',str(WW),SM,'/tmp']
from films import *
import films as F, numpy as np
R.resolution_x=WW; R.resolution_y=WW*9//16; S.view_settings.exposure=.1; R.image_settings.file_format='PNG'
bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.004,.007,.02,1); bg.inputs[1].default_value=1
zf=-1.12; rg=random.Random(4); tm=[mat('tl%d'%i,(.010+.004*i,.014+.004*i,.030+.006*i),.22+.06*i,.35) for i in range(3)]
box((120,120,.1),(0,30,zf-.36),mat('gl',(.02,.01,.005),.6),.0)
for i in range(-26,27):
    for j in range(-15,34):
        d=math.hypot(i*.95,(j-1)*.95); h=(rg.random()-.5)*.05 if d>2 else 0; box((.87,.87,.22),(i*.95,j*.95,zf-.11+h-.0),tm[rg.randrange(3)],.035)
for x,y,e in((-4.0,-.2,60),(5.9,.1,45),(-6.6,.3,35),(7.2,.1,25)):
    box((3.7,4.6,.02),(x,y,zf-.25),M((1,.26,.03),.5,0,9 if e>40 else 7),.0)
pvec((-3.95,0,-.37),.0158); s=.0158; x=12; r=19*s; p=(-3.95+(x-25)*s,0,-.37+(46.8+AU+3)*s+r); jball(p,r,.0,0)
PVB.append((p,r))
berry((5.75,.0,zf+.80),.74,1,(0,.0,.0))
jball((-6.55,.2,zf+.62),.62,.25,.15)
mo=T_('mo5','#6b6a68','#d6d2ca',2.2,.75,.95,0,.35); ob('mo',sph(.46,mo),(7.2,.1,zf+.46))
area((-4,-7,6),4,520,(1,.95,.88),(-2,0,-.5)); area((6,-6,5),4,420,(1,.95,.9),(5,0,-.5)); area((0,8,4),8,300,(.25,.45,1),(0,0,0)); area((-7,-3,3),2,120,(1,.6,.3),(-6.5,0,-.7))
cam((0,-20,1.9),(0,0,0),45); S.camera.data.lens=45
o='/tmp/claude-0/s/505959040779/scratchpad/g1/chk/bn_raw.png'; R.filepath=o; bpy.ops.render.render(write_still=True)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
a=np.array(Image.open(o).convert('RGB').resize((2560,1440),3)).astype(np.float32)/255; Y_=np.linspace(0,1,1440)[:,None,None]; hz=np.exp(-((Y_-.40)/.07)**2)*.10; a=a+hz*np.array([.16,.42,.95],np.float32); a=paint(a[::-1].copy())[::-1]
im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')); ft=lambda z:ImageFont.truetype(FONT,z)
def T(x,y,s,z,c):
    global im
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x,y),s,font=ft(z),fill=(2,5,14,230),anchor='ls'); im=Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(10))); ImageDraw.Draw(im).text((x,y),s,font=ft(z),fill=c,anchor='ls'); return ft(z).getlength(s)
X=905; w=T(X,690,'JAEVERSE',152,(248,250,252)); T(X+w+34,690,'과학',152,(56,189,248)); print('제목 오른쪽 끝',X+w+34+ft(152).getlength('과학'))
print('구호 끝',X+T(X+4,785,'궁금하게, 이해하게, 자기 것으로',70,(255,214,10))); print('셋째 끝',X+T(X+4,865,'영상마다 변신하는 팍티클을 찾아라!',54,(255,150,80)))
im.convert('RGB').save('chk/banner.png'); s=Image.new('RGB',(1600,1330),(255,255,255)); s.paste(im.convert('RGB').resize((1600,900),3),(0,0)); s.paste(im.convert('RGB').crop((0,509,2560,932)).resize((1600,264),3),(0,920)); s.paste(im.convert('RGB').crop((507,509,2053,932)).resize((420,115),3),(590,1200)); s.save('chk/bn.png')
