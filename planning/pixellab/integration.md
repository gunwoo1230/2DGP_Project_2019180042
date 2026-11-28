# 결과를 게임에 넣는 법

## 도트 크기·배율
- 게임 도트 = **1칸 화면 2px**, 그리기 배율 1 (시트 그림이 이미 화면 크기)
- 박스 결과(기준 그림 1칸 = 2px): 그대로 사용
- 경비원·환경미화원 결과(1칸 = 1px): **가장 가까운 이웃(NEAREST)으로 정확히 2배** 확대
- 반투명 픽셀은 알파 128 기준으로 0/255로 정리, 흩어진 1~2px 점(이펙트 흔적)은 지움
- 색은 동작마다 다르게 흔들릴 수 있음 → 기준 그림 팔레트로 맞추면 좋음

## 정렬 (발 기준)
- 칸마다 **발(바닥) = 같은 y**, 몸 가운데 = 같은 x
- **공중 칸 처리**
  - 게임이 높이를 직접 움직이는 동작(박스 jump·fall, 몸통박치기 slam): 그림 속에서 떠 있으면 **바닥에 붙임** (안 그러면 두 배로 뜸)
  - 제자리에서 뛰는 동작(박스 walk의 깡충, land의 튀어 오름, get): 그림 속 높이를 **그대로 둠**
- 왼쪽을 보는 캐릭터(환경미화원)는 그림 그대로 두고 json에 기본 방향을 적음 → 반대 방향은 코드가 좌우 뒤집기

## 시트 + json (`resource/box.png` / `box.json`, 보스 `resource/parts/boss.png` / `boss.json`)
```json
{"cell":[128,128], "anchor":[64,8], "scale":1, "grid_px":2,
 "anim":{"idle":{"bottom":896,"frames":4}, "jump":{"bottom":768,"frames":4}, "...":{}}}
```
- `cell` 칸 크기(화면 px), `anchor` = 칸 왼쪽 아래에서 잰 발 가운데 (pico2d 기준), `anim.<이름>.bottom` = 그 줄의 아래 y, `frames` = 장수
- 박스: 칸 128×128, anchor (64, 8). `python tools/pixelart/make_box_px.py [--hit 1|2] [--slam 1|2]`가 `results/box/`에서 만듦
- 환경미화원: `python tools/pixelart/make_boss_px.py`가 `results/janitor/final/`에서 만듦 (×2, 칸 356×248, anchor = 몸 가운데·발, 장마다 단계 steps)
- 경비원: 같은 방식으로 ×2 후 키 192, 그리기 코드(`project/guard.py`)가 같은 형식을 읽게 맞춤
- 코드 쪽 연결: `project/sprite_data.py`(박스), `project/guard.py`, `project/boss.py`

## 확인
- 동작마다 게임 안 스크린샷: 바닥에 발이 맞는지, 좌우 뒤집기, 박스·경비원·환경미화원 키 비율(박스 84 : 사람 192)
- 이펙트(불꽃·먼지·별·반짝임)는 그림에 없어야 하고 pixelfx(`.claude/skills/pixelfx/SKILL.md`)로 따로 붙임
