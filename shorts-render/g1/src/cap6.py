import re,json
src=open('mk.py').read(); exec(src[:src.index('NOTE=')])
D=G+'pkg/elec6/'; ov(D+'text/c03.png',['간판도 하나 뺐는데','*나머지는 멀쩡해!*'],80,bottom=1560); ov(D+'text/c03b.png',['*왜 그럴까?*'],80,bottom=1560)
d=json.load(open(D+'time.json')); C=[c for c in d['CAP'] if c[0] not in('c03','c03b')]; C[3:3]=[['c03',3.5,5.9],['c03b',5.92,6.68]]; d['CAP']=C; json.dump(d,open(D+'time.json','w')); print(C[:6])
