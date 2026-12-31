s=open('eps.py').read(); a=s.index('def f6(t):'); b=s.index("SC['force6']=dict"); old=s[a:b]


new=s[:a]+open('f6n.py').read()+s[b:]
k=open('kit.txt').read().replace("0 if EP in('heat3','solar7') else .55","0 if EP in('heat3','solar7','force6') else .55").replace("BL=1 if EP in('heat3','solar7') else .16","BL=1 if EP in('heat3','solar7','force6') else .16")
open('pkg/films.py','w').write(k.replace('# @@EPISODES@@',new))
