# 새 편의 장면 코드를 films.py 에 끼운다. 사용 : python put.py <편> <장면 파일>   (다시 실행하면 갈아 끼운다)
import sys,os,re,ast,collections
H=os.path.dirname(os.path.abspath(__file__))+'/'; k,f=sys.argv[1:3]; F=H+'../films.py'; s=open(F,encoding='utf-8').read(); b='# >>> %s\n'%k; e='# <<< %s\n'%k; new=b+open(H+f,encoding='utf-8').read().rstrip()+'\n'+e
if b in s: s=s[:s.index(b)]+new+s[s.index(e)+len(e):]
else:
    i=s.index('def _cuts():'); s=s[:i]+new+s[i:]
if "'%s')\ndef fit2"%k not in s: s=re.sub(r"(OPEN=EP in\([^)]*)\)",r"\1,'%s')"%k,s,1)
c=collections.Counter(x.name for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)); d=[n for n,v in c.items() if v>1]; assert not d,('함수 이름이 겹침',d)
open(F,'w',encoding='utf-8').write(s); print('넣음',k)
