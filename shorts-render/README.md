# 쇼츠 뽑기 (Blender 5.3)
폴더마다 한 편. `film.py`가 그림을, `join.py`가 소리와 합쳐 mp4를 만든다.

    blender -b --factory-startup --python film.py -- 0 867 1 1080 32 <그림폴더>
    blender -b --factory-startup --python join.py -- <그림폴더> <sound1.mp3 전체 경로> <완성.mp4 전체 경로> 868 24

- 끊기면 같은 명령을 다시 실행하면 이어서 뽑는다. 두 개로 나누려면 `0 433`, `434 867`.
- mp4는 GitHub에 올리지 않는다.

## g1 : 1학년 대표 6편
`films.py` 하나로 뽑는다. 확정한 규칙은 `RULES.md`, 만드는 재료는 `g1/src`.

    blender -b --factory-startup --python films.py -- <편> 0 <마지막> 1 1080 32 <그림폴더>
    blender -b --factory-startup --python join.py -- <그림폴더> <편/sound.mp3 전체 경로> <완성.mp4 전체 경로> <장수> 24

| 편 | 내용 | 장수 | 마지막 | 상태 |
|---|---|---|---|---|
| gas3 | 보일 법칙 | 799 | 798 | 재국님 확정, 고화질 |
| force6 | 부력 | 900 | 899 | 미리보기 먼저 |
| heat3 | 전도 | 834 | 833 | 미리보기 먼저 |
| life2 세포 | 754장 (0~753) | | | 먼저 540·8샘플 미리보기 |
| solar7 달의 위상 | 767장 (0~766) | | | 먼저 540·8샘플 미리보기 |
| state5 상태 변화 | 789장 (0~788) | | | 먼저 540·8샘플 미리보기 |

미리보기는 `... <편> 0 <마지막> 1 540 8 <그림폴더>`.

### 전기 6 새 시작과 엔딩 (elec6)
어제 뽑은 그림 0~867 가운데 가운데 부분은 그대로 쓰고, 앞뒤만 새로 뽑아 바꾼다. 완성은 944장.

    ... films.py -- elec6 0 160 1 1080 32 <새 폴더>      (시작 장면 161장)
    ... films.py -- elec6 820 943 1 1080 32 <새 폴더>    (엔딩 124장)
    어제 폴더의 f_0161.png ~ f_0819.png 를 새 폴더에 복사
    ... join.py -- <새 폴더> <g1/elec6/sound.mp3 전체 경로> <새 이름.mp4> 944 24

## 새 편 만들기 (force7 부터)
작업 폴더 W 는 저장소 밖에 둔다. 파이썬 3.13 가상 환경에 `bpy==5.3.0 pillow numpy scipy supertonic` 을 깐다.

    python g1/src/say.py  force7 W           (대본 scripts.py → 목소리와 자막 시각. 부를 때마다 조금씩 달라지므로 확정 뒤에는 다시 부르지 않는다)
    python g1/src/txt.py  force7 W           (자막·제목 그림, time.json)
    python g1/src/sfx.py  force7 W           (음악, 효과음, sound.mp3)
    python g1/src/put.py  force7 f7n.py      (장면 코드를 films.py 에 끼움. 첫 편집 때는 _cuts() 에 장면 바뀌는 때도 적는다)

| 편 | 내용 | 장수 | 마지막 | 상태 |
|---|---|---|---|---|
| force7 | 힘과 운동 (100편 중 1번) | 869 | 868 | 미리보기 확인 중. sound.mp3 는 원래 music2.py 를 받은 뒤 만든다 |
