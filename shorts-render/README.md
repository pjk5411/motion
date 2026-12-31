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
| life2, solar7, state5 | | | | 다시 만드는 중, 뽑지 않는다 |

미리보기는 `... <편> 0 <마지막> 1 540 8 <그림폴더>`.
