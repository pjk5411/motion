{
const $=s=>document.querySelector(s),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t,ez=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
const names=typeof NAMES==='undefined'?[]:NAMES,tracks=typeof TRACKS==='undefined'?[]:TRACKS;

/* ---------- 장면 목록 ---------- */
const mk=(cls,html)=>{const e=document.createElement('section');e.className='sc '+cls;e.innerHTML=html||'';document.body.append(e);return e};
const kin=h=>{let n=0;for(const t of [...h.childNodes]){if(t.nodeType!==3)continue;const f=document.createDocumentFragment();
  t.textContent.split(' ').forEach((w,k)=>{if(k)f.append(' ');const s=document.createElement('span');s.className='w';for(const c of w){const i=document.createElement('i');i.textContent=c;i.style.setProperty('--n',n++);s.append(i)}f.append(s)});t.replaceWith(f)}};
const S=[{el:$('#s0'),shape:'skull',dur:1e9}];
if(names.length){const e=mk('');e.id='roll';for(const n of names){const d=document.createElement('div');d.textContent=n;const m=document.createElement('em');m.textContent='이상 무';d.append(m);e.append(d)}
  const p=document.createElement('p');p.className='hits';p.textContent=`총원 ${names.length}명, 현재원 ${names.length}명`;p.style.opacity=0;e.append(p);
  S.push({el:e,hits:[...e.querySelectorAll('div'),p],gap:.52,dur:names.length*.52+2.4,red:.55})}
const cut=Math.max(1,SHOTS.findIndex(s=>s.now));
SHOTS.forEach((s,i)=>{
  if(i===0)S.push({el:mk('big','<h2 class="k">그때</h2>'),cards:'ring',set:SHOTS.slice(0,cut),dur:5});
  if(s.now)S.push({el:mk('big','<h2 class="k">지금</h2>'),cards:'field',set:SHOTS.slice(cut),dur:5});
  const e=mk('shot','<div><h2 class="k"></h2><p class="f"></p></div>');e.querySelector('h2').innerHTML='';s.a.split(', ').forEach((t,k,a)=>{if(k)e.querySelector('h2').append(document.createElement('br'));e.querySelector('h2').append(t+(k<a.length-1?',':''))});e.querySelector('p').textContent=s.b;
  const o={el:e,pic:s,dur:5};S.push(o);
  if(s.src){const b=document.createElement('button'),im=new Image();im.loading='lazy';im.src=s.src;im.alt='';b.setAttribute('aria-label',s.a);b.append(im);b.onclick=()=>show(S.indexOf(o));$('#wall').append(b)}
});
{const e=mk('shot wall','<div><h2 class="k">이 얼굴들,<br>오래오래 보자</h2></div>');S.push({el:e,cards:'wall',set:SHOTS,dur:6,red:.5})}
S.push({el:$('#order'),hits:[...document.querySelectorAll('#order li')],gap:.62,dur:8,flood:1});
S.push({el:$('#end'),shape:'2027',dur:1e9,red:.4});
document.querySelectorAll('.k').forEach(kin);
for(const n of names){const s=document.createElement('span');s.textContent=n;$('#who').append(s)}
S.forEach(()=>$('#bar').append(document.createElement('i')));
const NY=Date.parse('2027-01-01T00:00:00+09:00');
const tick=()=>{const m=Math.ceil((NY-Date.now())/6e4);$('#cnt').textContent=m>0?`새해까지 ${m>59?Math.floor(m/60)+'시간 ':''}${m%60}분`:'2027년 새해가 밝았다'};tick();setInterval(tick,1e4);

/* ---------- 음악: 박자에 화면이 반응 ---------- */
const au=$('#au');let tk=0,want=true;
const setTrack=n=>{if(!tracks.length)return;tk=n%tracks.length;au.src=tracks[tk].src;$('#tr').textContent='다음 곡';$('#cr').textContent='음악: '+tracks[tk].name+' (CC0)'};
const play=()=>{if(want&&tracks.length){const p=au.play();p&&p.catch(()=>{})}};
const level=()=>{if(au.paused||!tracks.length)return .25+.2*Math.sin(T*2.2);const e=tracks[tk].env,x=au.currentTime*20,i=Math.floor(x);return mix(+e[i%e.length]||0,+e[(i+1)%e.length]||0,x-i)/9};
const beat=()=>au.paused||!tracks.length?0:Math.floor((au.currentTime-tracks[tk].off)*tracks[tk].bpm/60);
if(tracks.length)setTrack(0);else{$('#mu').remove();$('#tr').remove()}

/* ---------- 입자로 만드는 모양 ---------- */
const N=innerWidth<700?22000:30000,ST=7;
const el3=(x,y,z,a,b,c)=>{const k=Math.hypot(x/a,y/b,z/c),q=Math.hypot(x/a/a,y/b/b,z/c/c);return q?k*(k-1)/q:-a};
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25},smax=(a,b,k)=>-smin(-a,-b,k);
const eye=(x,y,z)=>el3(Math.abs(x)-.31,y+.02+Math.abs(x)*.12,z-.74,.215,.2,.42);
const nose=(x,y,z)=>{const X=Math.abs(x);return Math.max(X*.86+(y+.2)*.5-.075,-(y+.47)-X*.35,.45-z)};
const teeth=(x,y)=>y<-.6&&y>-1.0&&Math.abs(x)<.36;
const sdf=(x,y,z)=>{const X=Math.abs(x);
  let d=el3(x,y-.36,z+.1,.74,.72,.9);
  d=smin(d,el3(x,y+.12,z-.32,.5,.42,.46),.2);
  d=smin(d,el3(X-.47,y+.2,z-.42,.2,.11,.26),.1);
  d=smin(d,el3(x,y+.72,z-.44,.37+Math.max(-.08,Math.min(.03,(y+.8)*.12)),.52,.42),.12);
  d=smin(d,el3(X-.4,y+.66,z-.12,.1,.4,.2),.14);
  d=smax(d,-eye(x,y,z),.05);d=smax(d,-nose(x,y,z),.02);
  d=smax(d,-el3(X-.6,y+.56,z-.6,.22,.2,.34),.1);
  return d};
const cache={};
function skull(){const o=new Float32Array(N*ST);let n=0,g=0;
  while(n<N&&g++<N*6){const u=Math.random()*2-1,a=Math.random()*6.283,r=Math.sqrt(1-u*u);let x=r*Math.cos(a)*2.2,y=u*2.2,z=r*Math.sin(a)*2.2;const fc=n%5<2;if(fc||z<0&&Math.random()<.6)z=Math.abs(z);
    let dx=(Math.random()-.5)*(fc?.9:1.3)-x,dy=(Math.random()-.5)*(fc?1:1.7)-(fc?.62:.15)-y,dz=(Math.random()-.5)*(fc?.3:.9)+(fc?.6:.1)-z;const l=Math.hypot(dx,dy,dz);dx/=l;dy/=l;dz/=l;
    let d=1,k=0;for(;k<60;k++){d=sdf(x,y,z);if(d<.004)break;x+=dx*d*.85;y+=dy*d*.85;z+=dz*d*.85;if(Math.hypot(x,y,z)>2.4){k=99;break}}
    if(k>=60)continue;const e=.012;let nx=sdf(x+e,y,z)-sdf(x-e,y,z),ny=sdf(x,y+e,z)-sdf(x,y-e,z),nz=sdf(x,y,z+e)-sdf(x,y,z-e);const m=Math.hypot(nx,ny,nz)||1;
    let sh=eye(x,y,z)<.03&&z<.66?1:-cl(1-sdf(x+nx/m*.16,y+ny/m*.16,z+nz/m*.16)/.16);
    if(sh<1&&nose(x,y,z)<.03)sh=-1.1;
    if(teeth(x,y)&&z>.45&&nz/m>.1){const g=Math.abs(((x/.115)%1+1.5)%1-.5),c=Math.abs(y+.8-x*x*.25);sh=g<.12||c<.024||c>.185?-1.15:.35*0}
    o.set([x,y+.18,z,nx/m,ny/m,nz/m,sh],n*ST);n++}
  for(;n<N;n++)o.copyWithin(n*ST,(n%500)*ST,(n%500)*ST+ST);return o}
function text(t){const c=document.createElement('canvas');c.width=900;c.height=360;const x=c.getContext('2d',{willReadFrequently:true});let f=300;x.textAlign='center';x.textBaseline='middle';
  do{x.font=`900 ${f}px 'Noto Sans KR','Apple SD Gothic Neo',sans-serif`;f-=8}while(x.measureText(t).width>860);x.fillText(t,450,190);
  const d=x.getImageData(0,0,900,360).data,p=[];for(let i=0;i<900*360;i+=2)if(d[i*4+3]>128)p.push(i);const o=new Float32Array(N*ST);
  for(let n=0;n<N;n++){const i=p[Math.random()*p.length|0]||0;o.set([((i%900)-450+Math.random())/330,-(((i/900)|0)-180+Math.random())/330,(Math.random()-.5)*.22,0,0,1,Math.random()<.13?1:0],n*ST)}return o}
const shape=s=>cache[s]||(cache[s]=s==='skull'?skull():text(s));

/* ---------- WebGL ---------- */
const cv=$('#gl'),gl=cv.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance'});
const VQ=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0,1);}`;
const FQ=`#version 300 es
precision highp float;out vec4 o;
uniform vec2 V;uniform float T,P,B,K,F,red,flood;uniform int M;
uniform sampler2D A,C;uniform vec4 Ra,Rb,Ua,Ub;uniform float Ha,Hb;uniform vec2 fe;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.;a*=.5;}return s;}
vec3 smoke(vec2 q){vec2 u=q/V.y*2.6;vec2 w=vec2(fb(u+T*.07),fb(u+vec2(4.,-T*.11)));float s=fb(u+w*1.9+vec2(0,T*.13));
 float g=smoothstep(.25,1.05,q.y/V.y);vec3 c=vec3(.028)+vec3(.13,.125,.125)*s*s*1.5;
 c+=vec3(1.,.1,.04)*pow(s,2.6)*g*(1.5+B*1.6)*red;return c;}
vec4 pic(sampler2D t,vec4 R,vec4 U,vec2 q,float has,float sp){
 if(has<.5)return vec4(smoke(q),0.);
 vec2 d=(q-R.xy);vec2 uv=U.xy+d/U.zw;
 vec2 bu=clamp((q/V-.5)*vec2(.62)+.5+(vec2(fb(q/V.y*2.+T*.1),fb(q/V.y*2.-T*.09))-.5)*.22,0.,1.);
 vec3 bg=(textureLod(t,bu,6.).rgb+textureLod(t,clamp(bu+.05,0.,1.),6.).rgb+textureLod(t,clamp(bu-vec2(.05,-.04),0.,1.),6.).rgb)/3.;
 bg=mix(vec3(dot(bg,vec3(.33))),bg,1.25)*.24+smoke(q)*.75;
 vec2 e=R.zw-abs(d);float m=1.;
 if(fe.x>.5)m*=smoothstep(0.,fe.x,q.x-(R.x-R.z));if(fe.y>.5)m*=smoothstep(0.,fe.y,e.y);
 m*=step(0.,e.y)*step(0.,e.x);vec2 k=step(0.,uv)*step(uv,vec2(1));m*=k.x*k.y;
 vec3 f=vec3(texture(t,uv+vec2(sp,0)).r,texture(t,uv).g,texture(t,uv-vec2(sp,0)).b);
 f=mix(f,f*f*(3.-2.*f),.35);return vec4(mix(bg,f,m),m);}
void main(){vec2 q=vec2(gl_FragCoord.x,V.y-gl_FragCoord.y);vec2 c=V*.5;
 q=c+(q-c)*(1.-B*.012);
 float sp=B*B*.0035+F*.02;vec3 col;
 if(P>=1.)col=pic(C,Rb,Ub,q,Hb,sp).rgb;
 else if(P<=0.)col=pic(A,Ra,Ua,q,Ha,sp).rgb;
 else if(M==0){ // 불타서 사라지기
  float z=fb(q/V.y*4.5+3.)*.62+(1.-q.y/V.y)*.55;float t=P*1.45-.12;float e=z-t;
  vec2 w=vec2(n(q/V.y*22.+T*3.),n(q/V.y*22.-T*3.))-.5;
  vec3 a=pic(A,Ra,Ua,q+w*V.y*.05*smoothstep(.16,0.,e),Ha,sp).rgb,b=pic(C,Rb,Ub,q,Hb,sp).rgb;
  a*=mix(.05,1.,smoothstep(.0,.13,e));col=mix(b,a,step(0.,e));
  float g=exp(-abs(e)*46.);col+=vec3(1.,.28,.05)*g*2.3+vec3(1.,.85,.5)*exp(-abs(e)*150.)*2.;}
 else if(M==1){ // 신호 끊기는 조각
  float s=sin(P*3.1416);float r=floor(q.y/V.y*mix(9.,34.,h(vec2(floor(T*18.),2.))));float j=(h(vec2(r,floor(T*22.)))-.5)*s;
  vec2 u=q+vec2(j*V.x*.75,0);float x=step(h(vec2(r,floor(T*14.)+9.)),P*1.2-.1);
  float k=.05*s;col=mix(pic(A,Ra,Ua,u,Ha,k).rgb,pic(C,Rb,Ub,u,Hb,k).rgb,x);
  col+=vec3(1.,.12,.06)*step(.93,h(vec2(r,floor(T*22.)+4.)))*s;}
 else if(M==2){ // 빨려 들어가기
  float s=sin(P*3.1416);vec3 a=vec3(0);vec2 d=q-c;float an=s*.35*(P<.5?1.:-1.)*length(d)/V.y;d=mat2(cos(an),-sin(an),sin(an),cos(an))*d;
  float jt=h(gl_FragCoord.xy+T);for(int i=0;i<9;i++){float z=1.-(float(i)+jt)/9.*.55*s;vec2 u=c+d*z*(P<.5?1.-P*.7:1.+(1.-P)*.7);
   a+=P<.5?pic(A,Ra,Ua,u,Ha,sp).rgb:pic(C,Rb,Ub,u,Hb,sp).rgb;}col=a/9.*(1.+s*1.1);}
 else{ // 사선 베기
  vec2 u=q/V.y;float l=u.y+u.x*.55;float g=(P*2.-.45);float sd=l-mix(.0,1.35,.5);float o1=P*P*1.7;
  vec2 a=q+vec2(1.,-.55)*V.y*o1*(sd<0.?1.:-1.);float cut=(sd<0.?1.:-1.);
  bool vis=abs(sd)>o1*.72;col=vis?pic(A,Ra,Ua,a,Ha,sp).rgb:pic(C,Rb,Ub,c+(q-c)*(1.+.25*(1.-P)),Hb,sp).rgb;
  col+=vec3(1.,.9,.85)*exp(-abs(abs(sd)-o1*.72)*70.)*(1.-P)*1.6;}
 col=mix(col,vec3(.86,.085,.05)*(.72+.5*fb(q/V.y*3.+T*.12))*(1.+B*.18),flood);
 vec2 v=gl_FragCoord.xy/V-.5;col*=1.-dot(v,v)*.75;
 col+=F*vec3(1.,.93,.88);col+=(h(gl_FragCoord.xy*.7+fract(T)*61.)-.5)*.055;
 o=vec4(col,1);}`;
const VP=`#version 300 es
precision highp float;in vec3 a,an,b,bn;in vec2 ac;in vec3 r;
uniform float T,m,B,X,vis,pr,sz;uniform vec2 V,rot,off;out vec4 c;
vec3 tn(vec3 p,vec2 r){float s=sin(r.x),k=cos(r.x);p.xz=mat2(k,-s,s,k)*p.xz;s=sin(r.y);k=cos(r.y);p.yz=mat2(k,-s,s,k)*p.yz;return p;}
void main(){float t=clamp(m*1.6-r.x*.6,0.,1.);t=t*t*(3.-2.*t);float w=sin(t*3.1416);
 vec3 p=mix(a,b,t),nn=normalize(mix(an,bn,t)+1e-4);float g=mix(ac.x,ac.y,t);
 vec3 d=normalize(r-.5+1e-4);
 p+=w*(d*.9+vec3(sin(p.y*4.+T*2.+r.y*6.),cos(p.x*4.+T*2.),sin(T+r.z*6.))*.35);
 p+=nn*B*.05*r.y+vec3(sin(T*1.3+r.x*40.),cos(T*1.1+r.y*40.),0)*.006;
 p+=d*X*(1.2+r.z*5.)+vec3(0,-X*X*.9,0);
 p=tn(p,rot);nn=tn(nn,rot);float z=4.2-p.z;vec2 q=p.xy*3.1*sz/z;
 gl_Position=vec4(q.x*V.y/V.x+off.x,q.y+off.y,0,1);
 float li=max(dot(nn,normalize(vec3(-.45,.7,.6))),0.),rim=pow(1.-max(nn.z,0.),2.5),f=smoothstep(-.05,.25,nn.z);
 vec3 bo=vec3(1.,.95,.87)*(.05+li*li*1.25)+vec3(1.,.12,.05)*rim*.75;
 vec3 re=vec3(1.,.13,.05)*(.75+B*1.5);
 bo*=1.-max(-g,0.)*.85;bo*=1.25;g=max(g,0.);vec3 k=mix(bo,re,g);k=mix(k,mix(vec3(1.,.3,.08),vec3(1.,.8,.5),r.y),max(w*.8,min(X*2.,1.)));
 float tw=.7+.3*sin(T*6.+r.z*50.);c=vec4(k*mix(f,1.,max(w,min(X*3.,1.)))*tw,vis*(1.-smoothstep(.55,1.15,X)));
 gl_PointSize=pr*(1.1+r.y*1.5+g*.7+w*1.3+X*2.)*V.y/pr/780.*3.6/z*1.25;}`;
const FP=`#version 300 es
precision mediump float;in vec4 c;out vec4 o;void main(){float d=length(gl_PointCoord-.5);float a=smoothstep(.5,.12,d);o=vec4(c.rgb*a*c.a,1);}`;
const VE=`#version 300 es
precision highp float;in vec3 r;uniform float T,B,pr;uniform vec2 V;out vec4 c;
void main(){float l=fract(r.x*7.+T*(.05+r.y*.13));float x=r.z*2.4-1.2+sin(T*.8+r.x*30.+l*5.)*.12;
 gl_Position=vec4(x,l*2.5-1.2,0,1);gl_PointSize=pr*(1.+r.y*r.y*4.5)*(1.+B*.5);
 c=vec4(mix(vec3(1.,.16,.04),vec3(1.,.65,.3),r.y),sin(l*3.14)*(.35+.65*fract(r.z*9.))*(.6+.4*sin(T*9.+r.x*70.)));}`;
const VC=`#version 300 es
precision highp float;in vec2 g;uniform vec3 pos,rot,G;uniform vec2 V,sz;uniform float bend;out vec2 u;out float sh;
mat2 R(float a){float s=sin(a),c=cos(a);return mat2(c,s,-s,c);}
void main(){u=g*vec2(1,-1)+.5;vec3 p=vec3(g*sz,0),n=vec3(0,0,1);float a=p.x*bend;if(abs(bend)>.01){p.z=(cos(a)-1.)/bend;p.x=sin(a)/bend;n=vec3(sin(a),0,cos(a));}
 p.xy=R(rot.z)*p.xy;p.yz=R(rot.x)*p.yz;n.yz=R(rot.x)*n.yz;p.zx=R(rot.y)*p.zx;n.zx=R(rot.y)*n.zx;p+=pos;
 p.zx=R(G.y)*p.zx;n.zx=R(G.y)*n.zx;p.xy=R(G.z)*p.xy;n.xy=R(G.z)*n.xy;p.yz=R(G.x)*p.yz;n.yz=R(G.x)*n.yz;
 float z=4.2-p.z;sh=.35+.65*abs(n.z)+.35*pow(max(dot(normalize(n),normalize(vec3(-.5,.6,.65))),0.),14.);gl_Position=vec4(p.x*3.1*V.y/V.x,p.y*3.1,0,z);}`;
const FC=`#version 300 es
precision highp float;in vec2 u;in float sh;out vec4 o;uniform sampler2D A;uniform vec2 sz,cv;uniform float al,dk;
void main(){vec2 d=abs(u-.5)*sz-sz*.5+.035;float r=length(max(d,0.))+min(max(d.x,d.y),0.)-.035;float w=fwidth(r)+1e-5;float a=smoothstep(w,-w,r);
 vec3 c=texture(A,(u-.5)*cv+.5).rgb*sh*dk;c+=vec3(1.,.9,.8)*smoothstep(.012,.0,-r)*.22*dk;o=vec4(c*a*al,a*al);}`;
let Cd,vc,thumb=new Map();
let Q,Pt,Em,buf={},tex=new Map(),blank,U={};
const prog=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}
  gl.linkProgram(p);const u={};for(let i=0,n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<n;i++){const k=gl.getActiveUniform(p,i).name;u[k]=gl.getUniformLocation(p,k)}return{p,u}};
const att=(p,n,b,s,st,of)=>{const l=gl.getAttribLocation(p,n);if(l<0)return;gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,gl.FLOAT,false,st*4,of*4)};
let vq,vp,ve,ok=false;
function init(){Q=prog(VQ,FQ);Pt=prog(VP,FP);Em=prog(VE,FP);
  const q=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,q);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);vq=gl.createVertexArray();gl.bindVertexArray(vq);att(Q.p,'p',q,2,2,0);
  const r=new Float32Array(N*3).map(Math.random);buf.r=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf.r);gl.bufferData(gl.ARRAY_BUFFER,r,gl.STATIC_DRAW);
  buf.a=gl.createBuffer();buf.b=gl.createBuffer();vp=gl.createVertexArray();gl.bindVertexArray(vp);
  buf.c=gl.createBuffer();
  att(Pt.p,'a',buf.a,3,ST,0);att(Pt.p,'an',buf.a,3,ST,3);att(Pt.p,'b',buf.b,3,ST,0);att(Pt.p,'bn',buf.b,3,ST,3);att(Pt.p,'ac',buf.c,2,2,0);att(Pt.p,'r',buf.r,3,3,0);
  ve=gl.createVertexArray();gl.bindVertexArray(ve);att(Em.p,'r',buf.r,3,3,0);
  Cd=prog(VC,FC);const gd=[];for(let i=0;i<=16;i++)gd.push(i/16-.5,-.5,i/16-.5,.5);const cb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,cb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(gd),gl.STATIC_DRAW);vc=gl.createVertexArray();gl.bindVertexArray(vc);att(Cd.p,'g',cb,2,2,0);thumb.clear();
  blank=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,blank);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
  tex.clear();ok=true}
const up=(b,d)=>{gl.bindVertexArray(null);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d,gl.DYNAMIC_DRAW)};
let sA='dust',sB='dust',mT=1;cache.dust=new Float32Array(N*ST).map((_,i)=>i%ST<3?(Math.random()-.5)*7:i%ST===5?1:0);
function morph(s){if(!ok||s===sB)return;sA=sB;sB=s;const a=shape(sA),b=shape(sB),c=new Float32Array(N*2);for(let i=0;i<N;i++){c[i*2]=a[i*ST+6];c[i*2+1]=b[i*ST+6]}up(buf.a,a);up(buf.b,b);up(buf.c,c);mT=0}
const upload=im=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t};
function load(s){if(!s||!s.src||tex.has(s.src))return;const o={t:null};tex.set(s.src,o);const im=new Image();im.onload=()=>{if(ok&&tex.get(s.src)===o)try{o.t=upload(im)}catch(e){}};im.src=s.src}
function trim(){const keep=new Set();for(let k=-2;k<5;k++)if(S[cur+k]&&S[cur+k].pic)keep.add(S[cur+k].pic.src);if(S[prev]&&S[prev].pic)keep.add(S[prev].pic.src);
  for(const[k,o]of tex)if(!keep.has(k)){if(o.t)gl.deleteTexture(o.t);tex.delete(k)}}
function thumbs(){SHOTS.forEach(s=>{if(!s.src||thumb.has(s.src))return;thumb.set(s.src,null);const im=new Image();im.onload=()=>{const k=420/Math.max(im.width,im.height),c=document.createElement('canvas');c.width=im.width*k;c.height=im.height*k;const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(im,0,0,c.width,c.height);if(ok)thumb.set(s.src,upload(c))};im.src=s.src})}
/* 사진 카드가 3D 공간을 떠다닌다: 고리, 돌진, 기울어진 벽 */
const G2=(p,g)=>{let[x,y,z]=p,s=Math.sin(g[1]),c=Math.cos(g[1]);[z,x]=[c*z-s*x,s*z+c*x];s=Math.sin(g[2]);c=Math.cos(g[2]);[x,y]=[c*x-s*y,s*x+c*y];s=Math.sin(g[0]);c=Math.cos(g[0]);return c*z+s*y};
const oe=t=>1-Math.pow(1-cl(t),4),wrap=(x,n)=>((x%n)+n)%n;
function cards(sc,t,out,B){const L=[],n=sc.set.length,wd=wide(),asp=W/H,q=wd?1.25:Math.min(1,asp*2.1);let G=[0,0,0];
  if(sc.cards==='ring'){G=[.42+pv[1]*.15,pv[0]*.25,-.14];const R=1.42*q*(1+out*1.6),h=.6*q;
    sc.set.forEach((s,i)=>{const e=oe((t-.1-i*.07)/1.1),a=i/n*6.283+t*.5+(1-e)*3.4,rr=R*(1+(1-e)*2.2);L.push({s,p:[Math.sin(a)*rr,(1-e)*(i%2?2:-2)+Math.sin(T+i)*.03,Math.cos(a)*rr],r:[0,a,0],sz:[h*Math.min(1.34,s.w/s.h),h],bend:.7/q,al:e*(1-out),dk:1})})}
  else if(sc.cards==='field'){G=[pv[1]*.1,pv[0]*.18,Math.sin(t*.5)*.12];const D=13;
    for(let i=0;i<n*2;i++){const s=sc.set[i%n],z=wrap(i*D/(n*2)+t*(2.6+t*.35)+out*5,D)-9.6,a=i*2.4;const f=cl((z+9.6)/3)*cl((3.5-z)/.7);const h=.78*q;
      L.push({s,p:[Math.cos(a)*(wd?1.75:.72),Math.sin(a)*(wd?.85:1.05),z],r:[Math.sin(a)*.3,-Math.cos(a)*.45,Math.sin(i*5.1)*.12],sz:[h*Math.min(1.4,s.w/s.h),h],bend:0,al:f*cl(t*2)*(1-out),dk:cl(.35+(z+9)/9)})}}
  else{G=[-.62+pv[1]*.08,pv[0]*.12,.42];const C=wd?7:5,Ro=8,cw=wd?.98:.8,ch=cw*.75,gp=.06;
    for(let c=0;c<C;c++)for(let k=0;k<Ro;k++){const s=sc.set[(c*7+k*3)%n],e=oe((t-(c+k)*.05)/1.2),hh=(ch+gp)*Ro;const y=wrap(k*(ch+gp)+(c%2?1:-1)*(t*.32+.4),hh)-hh/2;
      L.push({s,p:[(c-(C-1)/2)*(cw+gp),y,(1-e)*3.4+out*2.6-.35],r:[(1-e)*1.2,0,0],sz:[cw,ch],bend:0,al:e*(1-out),dk:.92+B*.25,cover:1})}}
  for(const o of L)o.z=G2(o.p,G);return[L.sort((a,b)=>a.z-b.z),G]}
function drawCards(L,G,f){gl.useProgram(Cd.p);gl.bindVertexArray(vc);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);const u=Cd.u;gl.uniform2f(u.V,cv.width,cv.height);gl.uniform3f(u.G,...G);gl.activeTexture(gl.TEXTURE0);gl.uniform1i(u.A,0);
  for(const o of L){const t=thumb.get(o.s.src);if(!t||o.al<.01||!f(o)||o.z>3.9)continue;const ia=o.s.w/o.s.h,ca=o.sz[0]/o.sz[1];gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform3f(u.pos,...o.p);gl.uniform3f(u.rot,...o.r);gl.uniform2f(u.sz,...o.sz);gl.uniform2f(u.cv,ia>ca?ca/ia:1,ia>ca?1:ia/ca);gl.uniform1f(u.bend,o.bend);gl.uniform1f(u.al,o.al);gl.uniform1f(u.dk,o.dk);gl.drawArrays(gl.TRIANGLE_STRIP,0,34)}
  gl.blendFunc(gl.ONE,gl.ONE)}

/* ---------- 사진 자리와 카메라 움직임 ---------- */
let W,H,dpr=Math.min(devicePixelRatio||1,1.75),full=0,ptr=[0,0],pv=[0,0];
const size=()=>{W=innerWidth;H=innerHeight;cv.width=W*dpr;cv.height=H*dpr};size();addEventListener('resize',size);
const wide=()=>W>=900&&W>H;
function cam(s,t){const ar=s.w/s.h,z=s.z||.72,wd=wide(),aw=wd?W*.68:W,ah=wd?H:H*.63,cx=wd?W-aw/2:W/2,cy=wd?H/2:H*.055+ah/2;
  let rh=Math.min(ah,aw/(ar*z)),h=Math.max(rh,aw/ar);const e=cl(t/6.5),k=e*e*(3-2*e);h*=1+.05*k;
  const fh=Math.min(H*.86,W/ar),f=ez(full);h=mix(h,fh,f);rh=mix(rh,fh,f);const rw=mix(aw,Math.min(W,fh*ar),f),w=h*ar,hx=Math.min(rw/2/w,.5),hy=Math.min(rh/2/h,.5);
  const x=cl(mix(s.p?s.p[0]:.5,s.p?s.p[1]:.5,k)+pv[0]*.012,hx,1-hx),y=cl((s.y||.45)+pv[1]*.01,hy,1-hy);
  return[[mix(cx,W/2,f)*dpr,mix(cy,H*.48,f)*dpr,rw/2*dpr,rh/2*dpr],[x,y,w*dpr,h*dpr]]}

/* ---------- 진행 ---------- */
let cur=-1,prev=-1,T=0,st=0,pst=0,P=1,mode=0,held=false,paused=false,F=0,X=0,xv=0,lastB=0,lv=0,rot=[0,0],flood=0,red=1,vis=1,nh=0,started=false;
function show(i){i=cl(i,0,S.length-1);if(i===cur)return;prev=cur;pst=st;cur=i;st=0;P=prev<0?1:0;nh=0;mode=S[i].flood||S[i].shape||S[i].cards?2:[0,1,3,2][i%4];if(calm)P=1;
  S.forEach((s,k)=>s.el.classList.toggle('on',k===i));for(const h of S[i].hits||[]){h.classList.remove('hit');if(h.classList.contains('hits'))h.style.opacity=0}
  [...$('#bar').children].forEach((b,k)=>b.style.setProperty('--p',k<i?1:0));
  for(let k=0;k<4;k++)load(S[i+k]&&S[i+k].pic);load(prev>=0&&S[prev].pic);if(ok)trim();
  if(S[i].shape){X=xv=0;morph(S[i].shape)}
  $('#bar').classList.toggle('off',i===0);$('nav').classList.toggle('off',i===0);$('nav').classList.toggle('last',i===S.length-1);
  if(!ok&&S[i].pic){$('#fb').src=S[i].pic.src;$('#fb').style.display='block'}else $('#fb').style.display='none';
  if(i===S.length-1)$('#end').scrollTop=0;$('#tap').style.pointerEvents=i===S.length-1||i===0?'none':''}
const setP=p=>{paused=p;$('#pp').textContent=p?'계속':'멈춤'};
$('#pp').onclick=()=>setP(!paused);
if($('#mu'))$('#mu').onclick=()=>{want=!want;want?play():au.pause();$('#mu').textContent=want?'소리 끄기':'소리 켜기'};
if($('#tr'))$('#tr').onclick=()=>{want=true;$('#mu').textContent='소리 끄기';setTrack(tk+1);play()};
$('#go').onclick=()=>{started=true;play();F=.9;xv=1.5;setTimeout(()=>show(1),420)};
$('#re').onclick=()=>{setP(false);au.currentTime=0;show(1)};
const FX=['백골!','2027','skull'];let fx=0;
$('#boom').onclick=()=>{F=.8;xv=1.4;$('#end').scrollTo({top:0,behavior:'smooth'});setTimeout(()=>{X=xv=0;sB='dust';morph(FX[fx++%3])},900)};
let dn=null,ht;const tap=$('#tap');
tap.addEventListener('pointerdown',e=>{dn={x:e.clientX,y:e.clientY,t:performance.now()};ht=setTimeout(()=>{held=true},260)});
const upk=e=>{clearTimeout(ht);if(!dn)return;const dx=e.clientX-dn.x,dy=e.clientY-dn.y,h=held;held=false;const d=dn;dn=null;if(e.type==='pointercancel')return;
  if(Math.hypot(dx,dy)>45)show(cur+((Math.abs(dx)>Math.abs(dy)?dx:dy)<0?1:-1)||1);else if(!h)show(Math.max(1,cur+(d.x<W*.3?-1:1)))};
addEventListener('pointerup',upk);addEventListener('pointercancel',upk);addEventListener('contextmenu',e=>dn&&e.preventDefault());
addEventListener('pointermove',e=>{ptr=[e.clientX/W*2-1,e.clientY/H*2-1]});
let wl=0;addEventListener('wheel',e=>{if(!started||cur===S.length-1&&($('#end').scrollTop>0||e.deltaY>0)||performance.now()<wl||Math.abs(e.deltaY)<12)return;wl=performance.now()+700;show(Math.max(1,cur+Math.sign(e.deltaY)))},{passive:true});
addEventListener('keydown',e=>{if(!started)return;const d={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[e.key];if(d&&(cur<S.length-1||e.key==='ArrowLeft'))show(Math.max(1,cur+d));if(e.key===' '&&e.target===document.body){e.preventDefault();setP(!paused)}});
document.addEventListener('visibilitychange',()=>{document.hidden?au.pause():started&&play()});

/* ---------- 그리기 ---------- */
let last=0,slow=0;
function draw(now){requestAnimationFrame(draw);const raw=(now-last)/1000||0,dt=Math.min(.05,raw);last=now;T+=dt;
  if(raw>.03&&raw<.3){if(++slow>70&&dpr>.8){dpr*=.75;size();slow=0}}else slow=Math.max(0,slow-.5);
  const s=S[cur],stop=held||paused;if(!stop)st+=dt;pst+=dt;
  const l=level();lv=l>lv?mix(lv,l,.6):mix(lv,l,.13);const B=calm?0:cl(lv),b=beat();
  F*=Math.pow(.004,dt);xv*=Math.pow(.25,dt);X+=xv*dt;if(P<1)P=Math.min(1,P+dt/(mode===0?1.15:mode===3?.7:.75));
  if(mT<1)mT=Math.min(1,mT+dt/(cur===0?2.4:1.1));
  if(s.hits&&nh<s.hits.length&&st>.55+nh*s.gap){const h=s.hits[nh++];if(h.classList.contains('hits'))h.style.opacity=1;else{h.classList.add('hit');F=calm?0:Math.max(F,.13)}}
  if(st>=s.dur&&(b!==lastB||st>s.dur+1.2)&&cur<S.length-1){show(cur+1)}lastB=b;
  if(s.dur<1e8&&$('#bar').children[cur])$('#bar').children[cur].style.setProperty('--p',cl(st/s.dur));
  full=mix(full,stop&&s.pic?1:0,1-Math.pow(.0008,dt));pv=[mix(pv[0],ptr[0],.05),mix(pv[1],ptr[1],.05)];
  flood=mix(flood,s.flood?1:0,1-Math.pow(.004,dt));red=mix(red,s.red||(s.pic?.35:1),.05);vis=mix(vis,s.shape?1:0,s.shape?.12:.16);
  if(!ok)return;
  const set=(p,k,f,...v)=>p.u[k]!==undefined&&gl['uniform'+f](p.u[k],...v);
  gl.viewport(0,0,cv.width,cv.height);gl.disable(gl.BLEND);gl.useProgram(Q.p);gl.bindVertexArray(vq);
  const slot=(sc,t,u,r,c,h,tt)=>{const o=sc&&sc.pic&&tex.get(sc.pic.src);gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,o&&o.t||blank);set(Q,t,'1i',u);set(Q,h,'1f',o&&o.t?1:0);
    if(o&&o.t){const[R,I]=cam(sc.pic,tt);set(Q,r,'4f',...R);set(Q,c,'4f',...I)}else{set(Q,r,'4f',0,0,1,1);set(Q,c,'4f',0,0,1,1)}};
  slot(S[prev],'A',0,'Ra','Ua','Ha',pst);slot(s,'C',1,'Rb','Ub','Hb',st);
  const wd=wide(),fk=(1-full)*dpr;set(Q,'fe','2f',wd?W*.24*fk:0,wd?0:H*.08*fk);
  set(Q,'V','2f',cv.width,cv.height);set(Q,'T','1f',T);set(Q,'P','1f',P);set(Q,'B','1f',B);set(Q,'F','1f',F);set(Q,'red','1f',red);set(Q,'flood','1f',flood);set(Q,'M','1i',mode);gl.drawArrays(gl.TRIANGLES,0,3);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  gl.useProgram(Em.p);gl.bindVertexArray(ve);set(Em,'T','1f',T);set(Em,'B','1f',B);set(Em,'pr','1f',dpr);set(Em,'V','2f',cv.width,cv.height);gl.drawArrays(gl.POINTS,0,calm?0:s.pic?70:170);
  let cs=null;if(s.cards)cs=cards(s,st,0,B);else if(P<1&&prev>=0&&S[prev].cards)cs=cards(S[prev],pst,oe(P*1.3),B);
  if(cs)drawCards(cs[0],cs[1],o=>o.z<=0);
  if(vis>.02){gl.useProgram(Pt.p);gl.bindVertexArray(vp);const sk=sB==='skull',en=cur===S.length-1,sc=en?$('#end').scrollTop/H*2:0;
    const ry=(sk?Math.sin(T*.55)*.5:Math.sin(T*.7)*.16)+pv[0]*.45,rx=(sk?.05:0)+pv[1]*.22;rot=[mix(rot[0],ry,.08),mix(rot[1],rx,.08)];
    const asp=W/H,z=sk?(cur===0?(wd?.92:Math.min(.86,asp*1.2)):Math.min(.5,asp*.8)):Math.min(.95,asp*(sB==='2027'||sB==='백골!'?.98:1.05));
    set(Pt,'rot','2f',...rot);set(Pt,'off','2f',cur===0&&wd?.38:0,cur===0?(wd?0:.36):en?.52+sc:.05);set(Pt,'sz','1f',z*(1+B*.045));set(Pt,'m','1f',mT);set(Pt,'X','1f',X);set(Pt,'vis','1f',vis*(sk?.62:.8)*(en?cl(1-sc):1));
    set(Pt,'T','1f',T);set(Pt,'B','1f',B);set(Pt,'pr','1f',dpr);set(Pt,'V','2f',cv.width,cv.height);gl.drawArrays(gl.POINTS,0,N)}
  if(cs)drawCards(cs[0],cs[1],o=>o.z>0);
}
try{if(gl)init()}catch(e){ok=false;console.error(e.message)}
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();ok=false});cv.addEventListener('webglcontextrestored',()=>{init();sB='dust';morph(S[cur].shape||'2027');for(let k=0;k<4;k++)load(S[cur+k]&&S[cur+k].pic);thumbs()});
Promise.race([document.fonts.load("900 40px 'Noto Sans KR'",'백골그때지금2027!'),new Promise(r=>setTimeout(r,2500))]).catch(()=>{}).then(()=>{show(0);if(ok)thumbs();requestAnimationFrame(draw)});
window.__show=show;
}
