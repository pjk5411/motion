import json,subprocess,sys
ST={k:('4',0) for k in 'force6 gas3 heat3 life2 solar7 state5'.split()}
for k in sys.argv[1:] or ST:
    d=json.load(open(k+'/time.json')); s=[x[0] for x in d['S']]+[0,0]; e=[x[1] for x in d['S']]; E=d['end']
    C=dict(force6=[s[2]-.2,s[5]-.25,s[6]-.25,s[8]-.35],gas3=[s[2]-.2,s[4]-.35,s[7]-.3,s[8]-.35],heat3=[s[2]-.2,s[6]-.35,s[7]-.35],life2=[s[2]-.2,s[4]-.3,s[6]-.3,s[7]-.35],solar7=[s[2]-.2,s[3]-.25,s[4]-.25,s[6]-.3,s[7]-.35],state5=[s[2]-.35,s[4]-.35,s[5]-.35,s[6]-.2,s[7]-.4])[k]
    V=[[max(0,c-.12),'whoosh',.14] for c in C]
    V+=dict(force6=[[.42,'click',.25],[.62,'ding',.12],[.86,'pop',.5],[s[2]+.1,'ding',.10],[s[6]-.02,'ding',.12],[s[3]+.3,'pop',.25],[s[6]+2.3,'ding',.16]],gas3=[[.42,'click',.25],[.62,'ding',.12],[.85,'pop',.5],[s[2]+1.0,'pop',.45],[s[3]+.35,'pop',.45],[s[1]+.95,'click',.4],[s[7]+1.2,'ding',.15]],heat3=[[.42,'click',.25],[.62,'ding',.12],[.85,'pop',.45],[1.7,'buzz',.08],[s[6]+2.0,'pop',.4],[s[4],'click',.35],[s[5]+2.3,'ding',.15]],life2=[[.42,'click',.25],[.62,'pop',.35],[.95,'ding',.10],[1.55,'pop',.45],[s[3],'click',.4],[s[3]+.6,'click',.4],[s[3]+1.35,'click',.4],[s[4]+1.2,'pop',.35],[s[5]+.3,'pop',.4],[s[6]+1.9,'ding',.15]],solar7=[[.42,'click',.25],[.62,'whoosh',.25],[.82,'ding',.14]]+[[x,'pop',.4] for x in(1.18,1.45,1.72,1.99)]+[[s[6]+1.6,'ding',.15]],state5=[[.42,'click',.25],[.62,'ding',.12],[.86,'pop',.45],[1.06,'click',.4],[1.15,'whoosh',.35],[s[1]+1.4,'ding',.16],[s[3]+1.95,'pop',.4],[s[4]+2.0,'ding',.15],[s[5]+1.0,'click',.4],[s[5]+2.7,'pop',.4]])[k]
    V+=[[E+.14,'click',.30],[E+.76,'click',.22],[E+1.30,'click',.10],[E+2.25,'whoosh',.10],[E+2.80,'pop',.60],[E+3.26,'pop',.22]]+[[E+2.92+.06*i,'click',.22] for i in range(6)]
    json.dump(sorted(V),open(k+'/ev.json','w')); st,tr=ST[k]
    subprocess.run(['../short6/venv/bin/python','music4.py',st,str(E),k+'/ev.json',k+'/bg.wav',str(tr)],check=True)
    f="[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=7,asplit[v][k];[1:a]volume=-8dB[m];[m][k]sidechaincompress=threshold=.04:ratio=4:attack=15:release=350[d];[v][d]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[o]"
    subprocess.run(['ffmpeg','-v','error','-y','-i',k+'/voice.wav','-i',k+'/bg.wav','-filter_complex',f,'-map','[o]','-ar','48000','-t',str(E+5.2),'-b:a','192k','pkg/'+k+'/sound.mp3'],check=True); print(k,round(E+5.2,1),flush=True)
