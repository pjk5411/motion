s=open('eps.py').read(); a=s.index('def f6(t):'); b=s.index("SC['force6']=dict"); old=s[a:b]


new=s[:a]+open('f6n.py').read()+s[b:]
a=new.index('def g3(t):'); b=new.index("SC['gas3']=dict"); new=new[:a]+open('g3n.py').read()+new[b:]
a=new.index('def heatcol(u):'); b=new.index("SC['heat3']=dict"); new=new[:a]+open('h3n.py').read()+new[b:]
a=new.index("def sunmat(kind,L"); b=new.index("SC['solar7']=dict"); new=new[:a]+open('so7n.py').read()+new[b:]
a=new.index('def s5_room('); b=new.index("SC['state5']=dict"); new=new[:a]+open('s5n.py').read()+new[b:]
a=new.index('def org(x,z,a,m,sy'); b=new.index("SC['life2']=dict"); new=new[:a]+open('l2n.py').read()+new[b:]
i=new.index('def _cuts():'); new=new[:i]+open('l5n.py').read()+open('p3n.py').read()+open('a6n.py').read()+open('pl1n.py').read()+open('s4n.py').read()+open('c6n.py').read()+open('m4n.py').read()+''.join(open(f).read() for f in('hun.py','v3n.py','r6n.py','w8n.py','o7n.py','g9n.py','n8n.py') if __import__('os').path.exists(f))+new[i:]; i=new.index('def _cuts():'); new=new[:i]+open('e6n.py').read()+new[i:].replace('def _cuts():',"def _cuts():\n    if EP=='elec6': return [6.7,15.2,22.1,26.55,31.4]",1)
k=open('kit.txt').read().replace("0 if EP in('heat3','solar7') else .55","0 if EP in('heat3','solar7','force6','gas3','elec6','state5') else .55").replace("BL=1 if EP in('heat3','solar7') else .16","BL=1 if EP in('heat3','solar7','force6','gas3','elec6','state5') else .16")
open('pkg/films.py','w').write(k.replace('# @@EPISODES@@',new))

# motion3 react6 cloud8 ocean7 gene9 reflex8 : v3n r6n w8n o7n g9n n8n
import ast,collections
_n=collections.Counter(x.name for x in ast.parse(open('pkg/films.py').read()).body if isinstance(x,ast.FunctionDef)); _d=[k for k,v in _n.items() if v>1]
if _d: raise SystemExit('함수 이름이 겹침: %s'%_d)
