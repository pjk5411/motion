import json,re,html
U={'force':('중1','힘의 작용'),'gas':('중1','기체의 성질'),'heat':('중1','열'),'life':('중1','생물의 구성과 다양성'),'solar':('중1','태양계'),'state':('중1','물질의 상태 변화'),
'electricity':('중2','전기와 자기'),'light':('중2','빛과 파동'),'property':('중2','물질의 특성'),'animal':('중2','동물과 에너지'),'plant':('중2','식물과 에너지'),'star':('중2','별과 우주'),'crust':('중2','지권의 변화'),'element':('중2','물질의 구성'),
'motion':('중3','운동과 에너지'),'reaction':('중3','화학 반응의 규칙성'),'weather':('중3','날씨와 기후 변화'),'ocean':('중3','수권과 해수의 순환'),'repro':('중3','생식과 유전'),'sense':('중3','자극과 반응')}
DONE=dict(force=6,gas=3,heat=3,life=2,solar=7,state=5,electricity=6,light=5,property=3,animal=6,plant=1,star=4,crust=6,element=4,motion=3,reaction=6,weather=8,ocean=7,repro=9,sense=8)
# 단원 안에서는 먼저 만들 순서
P='''force|7|굴러가는 공을 옆에서 툭 치면?!|굴러가는 공
force|3|달에 갔더니 몸무게가 6분의 1?!|저울에 올린 추
force|5|똑같이 밀었는데 얼음에선 쭈욱~?!|미끄러지는 하키 퍽
force|2|온 힘으로 당기는데 꼼짝도 안 해?!|줄다리기 줄의 매듭
force|4|두 배로 늘리면 힘도 두 배?!|용수철에 매달린 추
gas|5|뜨거운 물을 부었더니 인형이 쉬~?!|인형 속 공기 입자
gas|4|산에 오르니 과자 봉지가 빵빵?!|봉지 속 기체 입자
gas|7|찌그러진 탁구공이 뿅 펴졌어?!|탁구공 속 기체 입자
gas|8|불만 켰는데 집채만 한 풍선이 떠?!|열기구 속 공기 입자
gas|1|풍선은 누가 부풀리고 있을까?!|풍선 벽을 두드리는 입자
heat|7|여름엔 다리가 길어진다?!|다리 속 금속 입자
heat|6|같은 햇볕인데 모래만 뜨거워?!|모래 알갱이
heat|5|보온병 커피는 왜 안 식어?!|병 벽에서 길이 막힌 입자
heat|4|에어컨은 왜 위에 달려 있을까?!|차가워져 내려오는 공기
heat|2|달걀이 식으면 물은 왜 따뜻해져?!|찬물에 들어간 달걀
life|6|버섯은 식물이 아니라고?!|버섯
life|5|말과 당나귀는 같은 종일까?!|분류 갈림길을 구르는 공
life|4|무당벌레 무늬가 다 다르다고?!|무당벌레
life|3|세포 하나가 어떻게 몸이 돼?!|세포 하나
solar|8|달이 태양을 꿀꺽 삼켰어?!|달
solar|6|내 생일 별자리, 생일엔 안 보여?!|태양
solar|5|별이 도는 게 아니라고?!|지구
solar|3|태양에 검은 점이 있다고?!|태양
solar|4|태양이 날뛰면 지구에 오로라?!|태양에서 날아온 전기 띤 입자
solar|2|목성에는 밟을 땅이 없다?!|목성
state|2|방귀 냄새는 어떻게 여기까지?!|냄새 입자
state|7|얼 때 오히려 열이 나온다?!|얼음이 되는 물 입자
state|6|계속 끓이는데 온도가 안 올라?!|끓는 물의 입자
state|1|끓이지도 않았는데 물이 사라졌어?!|날아가는 물 입자
state|3|얼음 속 입자도 움직인다고?!|제자리에서 떠는 입자
electricity|2|안 문질렀는데 캔이 끌려와?!|캔 속의 전자
electricity|8|전선만 감았는데 자석이 됐어?!|나침반
electricity|10|선풍기는 왜 한쪽으로만 돌까?!|선풍기 날개의 중심
electricity|1|머리카락이 풍선에 달라붙었어?!|옮겨 가는 전자
electricity|3|전류와 전자는 반대로 간다?!|전선 속 전자
electricity|9|전기를 흘렸더니 코일이 휙?!|코일을 흐르는 전자
electricity|7|전기 요금, 범인은 누구?!|불 켜진 전구
light|7|파도는 오는데 공은 제자리?!|물 위에 뜬 공
light|6|빛은 섞을수록 하얘진다?!|빨간 조명
light|1|물속 젓가락이 꺾였어?!|빛줄기의 맨 앞
light|4|숟가락 속 내가 거꾸로?!|숟가락에 비친 물체
light|3|거울 속 나는 거울 뒤에 있다?!|거울 앞의 인형
light|10|큰 소리와 높은 소리는 다르다?!|떨리는 공기 입자
property|1|무겁다고 가라앉는 게 아니야?!|물에 넣은 구슬
property|5|바닷물은 왜 잘 안 얼까?!|물속의 소금 입자
property|4|물이 두 배면 더 뜨겁게 끓을까?!|끓는 물의 입자
property|7|검은 원유에서 휘발유가 쏙?!|증류탑을 오르는 입자
property|2|설탕이 더는 안 녹아?!|설탕 입자
animal|2|밥을 오래 씹으면 단맛이 나?!|녹말 사슬의 포도당
animal|8|폐는 혼자서 못 움직인다?!|드나드는 공기 입자
animal|9|피를 걸렀더니 오줌이 됐어?!|혈액 속 요소
animal|7|내 몸속에 포도송이가 있다?!|폐포로 들어온 산소
animal|4|심장에는 문이 네 개 있다?!|판막을 지나는 적혈구
animal|3|작은창자에 왜 털이 나 있을까?!|흡수되는 포도당
plant|3|식물도 숨을 쉰다고?!|식물이 쓰는 산소
plant|5|고구마는 잎이 보낸 택배?!|잎에서 내려온 양분
plant|4|밤에는 식물이 산소를 마신다?!|드나드는 이산화 탄소
star|5|은하수는 안에서 본 우리 은하?!|태양
star|7|은하들이 다 멀어지고 있어?!|풍선 위의 은하
star|1|눈만 번갈아 감아도 거리를 안다?!|가까운 별
star|2|밝은 별이 꼭 가까운 건 아니야?!|별
star|3|태양은 사실 평범한 별?!|태양
crust|9|지진은 왜 거기서만 자주 날까?!|판 경계의 진원
crust|8|먼 두 대륙이 퍼즐처럼 딱?!|두 대륙에서 나온 화석
crust|1|지구 속에 액체 층이 있다?!|지구 중심의 핵
crust|3|천천히 식으면 알갱이가 커져?!|마그마 속 결정
crust|4|바위에 줄무늬는 누가 그렸을까?!|모래 알갱이
element|6|물에 넣었더니 금속이 펑?!|나트륨 원자
element|8|색깔이 한쪽으로 기어간다?!|이동하는 이온
element|7|전자 하나 잃었더니 이름이 바뀌어?!|떠나는 전자
element|5|원소들도 자리가 정해져 있다?!|제자리를 찾는 원소
motion|4|벽을 온 힘으로 밀었는데 한 일이 0?!|밀려 가는 상자
motion|7|롤러코스터엔 엔진이 없다?!|롤러코스터 차
motion|2|1초마다 더 멀리 간다?!|비탈을 구르는 공
reaction|5|태웠더니 질량이 늘었어?!|철에 붙는 산소 원자
reaction|10|흔들었더니 손난로가 뜨끈?!|철과 만나는 산소 원자
reaction|7|산소를 더 줘도 안 늘어?!|구리에 붙는 산소 원자
reaction|1|녹는 것과 타는 것은 다르다?!|물 분자의 산소 원자
weather|7|차가운 컵의 물, 어디서 왔을까?!|공기 속 수증기
weather|3|온실 효과가 없으면 지구는 꽁꽁?!|온실 기체
weather|5|비행기는 왜 올 때가 더 빠를까?!|편서풍에 실린 공기
weather|10|바닷가 바람은 밤에 뒤집힌다?!|바닷가를 오가는 공기
weather|9|구름 방울 백만 개가 빗방울 하나?!|빗방울
weather|1|높이 올라가면 춥다가 다시 더워?!|하늘로 오르는 풍선
weather|12|더운 공기가 찬 공기를 타고 올라?!|따뜻한 공기
ocean|5|사해에선 누워서 책을 본다?!|물속의 소금 입자
ocean|1|물의 행성인데 쓸 물은 이만큼?!|쓸 수 있는 물 한 방울
ocean|3|햇빛 아래 바다도 속은 차갑다?!|깊이 내려가는 잠수정
ocean|8|바다에도 난로가 흐른다?!|따뜻한 해류의 물
repro|1|코끼리 세포는 쥐 세포보다 클까?!|나누어지는 세포
repro|8|사라졌던 흰 꽃이 다시 나왔어?!|숨어 있던 유전자
repro|12|부모에겐 없는데 나에게만?!|전해지는 유전자
repro|5|반으로 줄여야 하는 이유?!|염색체
repro|3|둘로 나눴는데 수는 그대로?!|염색체
sense|3|멈췄는데 왜 계속 어지러워?!|귓속에서 도는 액체
sense|5|같은 물인데 한 손만 차가워?!|물 입자
sense|4|코를 막으면 맛이 사라져?!|냄새 입자
sense|10|추우면 왜 몸이 덜덜 떨릴까?!|떨라고 전하는 신호
sense|2|어두우면 눈동자가 커진다?!|눈으로 들어오는 빛
sense|9|크라는 신호는 피를 타고 온다?!|성장 호르몬'''
L=[x.split('|') for x in P.split('\n')]; A={(b,int(re.findall(r'\d+',f)[-1])):t.split('차시')[-1].strip(' ·') for a,b,f,t,q,z in json.load(open('all180.json'))}
K=[(d,int(n)) for d,n,*_ in L]; assert len(L)==100==len(set(K)),len(L); assert all(k in A for k in K) and not any(DONE[d]==n for d,n in K) and len(set(x[2] for x in L))==100
by={d:[x for x in L if x[0]==d] for d in U}; r=[by[d][i] for i in range(7) for d in U if i<len(by[d])]; no={(x[0],x[1]):i+1 for i,x in enumerate(r)}
m=['# 다음에 만들 쇼츠 100편','','번호는 만드는 순서예요. 단원마다 한 편씩 돌아가며 만들어요. 제목은 만들 때 수업자료 내용을 다시 읽고 다듬어요.','']
h=['<!doctype html><html lang=ko><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>다음 쇼츠 100편</title><style>body{font:17px/1.55 system-ui,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;max-width:820px;margin:auto;padding:20px;color:#172033;background:#fff}h1{font-size:25px}h2{font-size:19px;margin:30px 0 4px;color:#0b6fa8}table{width:100%;border-collapse:collapse}td{padding:8px 6px;border-bottom:1px solid #e3e8ef;vertical-align:top}td:first-child{width:36px;color:#c2410c;font-weight:700}small{color:#5b6679}td:last-child{width:34%;color:#9a3412}</style><h1>다음 쇼츠 100편</h1><p>왼쪽 번호가 만드는 순서예요. 오른쪽은 팍티클이 변신할 모습이에요.</p>']
for d,(g,u) in U.items():
    m+=[f'## {g} {u}','','| 순서 | 차시 | 제목 | 팍티클 |','|---|---|---|---|']; h.append(f'<h2>{g} {u}</h2><table>')
    for x in sorted(by[d],key=lambda x:no[x[0],x[1]]):
        n=no[x[0],x[1]]; a=A[d,int(x[1])]; m.append(f'| {n} | {x[1]}차시 {a} | {x[2]} | {x[3]} |'); h.append(f'<tr><td>{n}<td><b>{html.escape(x[2])}</b><br><small>{x[1]}차시 {html.escape(a)}</small><td>{x[3]}')
    m.append(''); h.append('</table>')
open('/home/user/motion/shorts-render/PLAN100.md','w').write('\n'.join(m)); open('out/다음-쇼츠-100편.html','w').write('\n'.join(h))
print({u[1]:len(by[d]) for d,u in U.items()}); print([f"{i+1}.{x[2]}" for i,x in enumerate(r[:20])])
