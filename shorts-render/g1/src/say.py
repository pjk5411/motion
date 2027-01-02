# 대본 -> 목소리(voice.wav)와 자막 시각. 사용 : python say.py <편> <작업 폴더>
import sys,os,json,re,numpy as np
from scipy.io import wavfile
from supertonic import TTS
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scripts import EP
k,W=sys.argv[1:3]; t=TTS(auto_download=True); SR=t.sample_rate; st=t.get_voice_style('M3'); os.makedirs(W+'/'+k,exist_ok=True)
def tr(w):
    w=np.asarray(w,np.float32).squeeze(); i=np.where(np.abs(w)>.012*np.abs(w).max())[0]; return w[max(0,i[0]-int(.02*SR)):i[-1]+int(.06*SR)]
S=[];C=[];out=[];T=0; E=EP[k]['S']
for n,(txt,gap,caps) in enumerate(E):
    for _try in range(8):
     w=tr(t.synthesize(txt,voice_style=st,total_steps=12,speed=1.05,lang='ko')[0])
     w=w/np.abs(w).max()*.9; L=len(w)/SR; 
     h=int(.02*SR); e=np.abs(w[:len(w)//h*h]).reshape(-1,h).max(1); q=e<.045; quiet=[]; i=0      # 조용한 자리 = 말이 끊기는 곳
     while i<len(q):
         if q[i]:
             j=i
             while j<len(q) and q[j]: j+=1
             if (j-i)*.02>=.08 and i>0 and j<len(q): quiet.append(((i+j)/2*.02,(j-i)*.02))
             i=j
         else: i+=1
     pos=len(re.findall('[.?!]',txt))-1
     if len(quiet)>=pos: break
    cl=lambda c:re.sub(r'[\s/*,]','',c); J=''.join(cl(c) for c in caps); pos=[i+1 for i,ch in enumerate(J[:-1]) if ch in '.?!']      # 문장이 끝나는 글자 자리
    lg=sorted(x for x,d in sorted(quiet,key=lambda z:-z[1])[:len(pos)]); assert len(lg)==len(pos),(txt,quiet); A=[(0,0.)]+list(zip(pos,lg))+[(len(J),L)]   # 긴 쉼 = 문장 끝
    cut=[0]; n_=0
    for c in caps[:-1]:
        n_+=len(cl(c)); z=next(i for i in range(len(A)-1) if A[i][0]<n_<=A[i+1][0]); (p,x),(q_,y)=A[z],A[z+1]; v=x+(y-x)*(n_-p)/(q_-p)
        if n_!=q_:
            near=[(abs(g_-v),g_) for g_,d in quiet if abs(g_-v)<.30 and x<g_<y]; v=min(near)[1] if near else v
        cut.append(float(v))
    cut.append(L)
    for i,c in enumerate(caps): C.append([c,round(T+cut[i],2),round(T+cut[i+1]+(.15 if i==len(caps)-1 else 0),2)])
    S.append([round(T,2),round(T+L,2)]); print(n,txt,S[-1],'쉼',[(round(T+a,2),round(b,2)) for a,b in quiet]); g=gap if n<len(E)-1 else 0; out+=[w,np.zeros(int(gap*SR),np.float32)]; T+=L+gap
a=np.concatenate(out); wavfile.write(W+'/'+k+'/voice.wav',SR,(a*32767).astype(np.int16)); end=len(a)/SR
json.dump(dict(S=S,C=C,end=end),open(W+'/'+k+'/time.json','w'),ensure_ascii=False); print(end); [print(c) for c in C]
