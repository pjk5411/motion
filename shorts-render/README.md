# 쇼츠 뽑기 (Blender 5.3)
폴더마다 한 편. `film.py`가 그림을, `join.py`가 소리와 합쳐 mp4를 만든다.

    blender -b --factory-startup --python film.py -- 0 863 1 1080 32 <그림폴더>
    blender -b --factory-startup --python join.py -- <그림폴더> <sound1.mp3 전체 경로> <완성.mp4 전체 경로> 864 24

- 끊기면 같은 명령을 다시 실행하면 이어서 뽑는다. 두 개로 나누려면 `0 431`, `432 863`.
- mp4는 GitHub에 올리지 않는다.
