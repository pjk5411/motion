import numpy as np,json
from scipy.io import wavfile
from supertonic import TTS
t=TTS(auto_download=False); SR=t.sample_rate
def tr(w):
    w=np.asarray(w,np.float32).squeeze(); i=np.where(np.abs(w)>.012*np.abs(w).max())[0]; return w[max(0,i[0]-int(.02*SR)):i[-1]+int(.06*SR)]
sr,a=wavfile.read('../tts/full_M3.wav'); assert sr==SR; a=a.astype(np.float32)/32767; i0,i1=int(3.55*SR),int(6.90*SR); pk=np.abs(a[i0:i1]).max()
W=[(x,tr(t.synthesize(x,voice_style=t.get_voice_style('M3'),total_steps=12,speed=1.0,lang='ko')[0])) for x in('간판도 하나 뺐는데, 나머지는 멀쩡하네! 왜 그럴까?','간판도 하나 뺐는데 나머지는 멀쩡해! 왜 그럴까?','간판은 하나를 빼도 나머지가 멀쩡해! 왜지?')]
for x,w in W: print('새',x,round(len(w)/SR,2))
w=next(w for x,w in W if len(w)<(i1-i0)-.12*SR)
a[i0:i1]=0; a[i0:i0+len(w)]=w/np.abs(w).max()*pk; wavfile.write('e6/voice.wav',SR,(a*32767).astype(np.int16))
n=int(.02*SR); e=np.abs(w[:len(w)//n*n]).reshape(-1,n).max(1); q=[]; 
for k in range(len(e)):
    if e[k]<.03*e.max(): q.append(round(3.55+k*.02,2))
print('쉼',q)
