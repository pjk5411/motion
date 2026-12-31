import os,re
s=open('kit.txt').read(); a=s.index('def tagfile('); b=s.index('def marks('); g={'os':os,'ROOT':'pkg/','FONT':'pkg/font/WantedSans-ExtraBold.ttf'}; exec(s[a:b],g); T=g['tagfile']; W='#ffffff'; Y='#ffd60a'
L=[('막힌 입구',76,Y),('압력',62,W),('부피',62,W),('처음',62,W),('부피 절반',62,W),('압력 (기압)',52,W),('부피 (mL)',52,W)]+[('%d기압'%i,96,'#ff7a5c') for i in(1,2,3)]+[(v+' mL',96,'#5cc8ff') for v in('20','10','6.7')]+[(str(i),50,W) for i in(1,2,3,4)]+[(v,60,Y) for v in('20','10','6.7','5')]+[('충돌 %d번'%i,72,Y) for i in range(150)]
L+=[('제자리에서 흔들흔들',66,Y),('구리',84,'#ff9a5c'),('철',84,'#dfe6ee'),('유리',84,'#9fe6f5'),('실제보다 30배 빠르게',48,'#cfd9e8')]
L+=[(n,z,W) for n in('부력','중력','잠긴 부피') for z in(64,66,68,70)]
L+=[('같은 힘',76,W),('입안 상피세포',64,W),('잎의 세포',64,W),('핵',96,Y),('세포막',96,Y),('마이토콘드리아',96,Y),('단단한 벽',84,Y),('엽록체',104,Y),('?',230,Y)]
have=set(os.listdir('pkg/labels')); need={os.path.basename(T(*l)) for l in L}; print('필요',len(need),'미리보기에서 쓴 것 중 목록에 없는 것',len(have-need))
