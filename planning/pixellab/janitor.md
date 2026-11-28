# 환경미화원 (공원 보스)

- 기준 그림: `refs/janitor_ref.png` (128×128, 1칸 = 1px, 키 96칸 → 게임에서 ×2 = 192px, 머리 위 여백 28칸)
- 원본: `source/janitor_gpt.png` (기본 서기), 처음 콘셉트 `source/janitor_concept.png` (= `planning/preview/boss_ref.png`)
- 모습: 올리브색 벙거지 모자, 흰 머리, 주름진 얼굴 + 굵은 눈썹, 주황 조끼 + 가로 회색 반사띠, 남회색 긴팔 셔츠, 진회색 바지, 갈색 작업화, 흰 목장갑, 싸리 빗자루(앞 손), 초록 쓰레받기(뒤 손). 조끼에 글자 없음
- 설정: side view, **west**, 색 24, 투명 배경
- 보스 패턴·타이밍은 `planning/PRD/w3_2PREPRD.md` 6~8장. 게임 보스 그림 `resource/parts/boss.png`는 11/28부터 `results/janitor/final/`로 만든 PixelLab 그림 (`tools/pixelart/make_boss_px.py`)
- 공격 중 쓰레받기가 손에서 사라지는 건 허용 (내려놓은 것으로 봄)
- 내려찍기에서 빗자루가 캔버스 위로 잘리면: 캔버스를 키우거나(Pro 크기 제한 확인) 캐릭터를 작게 넣은 기준 그림을 따로 만들고 결과를 맞춰 키움

## 공통 문장
```text
Same old janitor as the reference: olive bucket hat, white hair, wrinkled face with thick eyebrows, orange safety vest with one gray reflective stripe (no text), navy gray long-sleeve shirt, dark gray pants, brown work boots, white cotton gloves, a long straw broom and a green dustpan. Side view facing left. Feet stay planted unless walking. No visual effects: no dust, speed lines, sparks or stars.
```

## 동작 (4장씩)
| 게임 이름 (boss.json) | 패턴 | 결과 파일 | 상태 |
|---|---|---|---|
| idle | 숨 고르기 | `results/janitor/final/janitor_idle.png` (2장) | ✅ |
| walk | 박스 쪽으로 걷기 | `final/janitor_walk.png` (4장) | ✅ |
| sweep | 쓸기: 예고 1 / 공격 2~6 / 빈틈 7~8 | `final/janitor_sweep1.png` + `janitor_sweep2.png` (4+4장) | ✅ |
| dustpan | 쓰레받기: 예고 1~2 / 공격 3~4 / 빈틈 5~6 | `final/janitor_dustpan1.png` + `janitor_dustpan2.png` (4+2장) | ✅ |
| slam | 내려찍기: 예고 1 / 공격 2~5 / 빈틈 6~7 | `final/janitor_slam1.png` + `janitor_slam2.png` (5+2장) | ✅ |
| hit | 몸통박치기에 맞음 | `final/janitor_hit.png` (4장) | ✅ |
| angry | 2페이즈 진입 | – | ⬜ (지금은 idle 빠르게 + 떨림 + boss-angry 효과로 대신) |
| down | 쓰러짐 | `final/janitor_down.png` (3장) | ✅ |

### walk
```text
walk cycle in 4 frames, looping, walking slowly forward to the left: frame 1, left leg forward, right leg back, broom held upright in the front hand, dustpan swinging in the back hand; frame 2, legs passing each other, body slightly raised; frame 3, right leg forward, left leg back; frame 4, legs passing each other again.
```
### sweep (참고: sweep2가 이 문장의 앞 버전으로 나옴)
```text
sweep attack in 4 frames: frame 1, grips the broom with both hands and swings it far back behind him with the broom head at waist height (wind-up); frame 2, swings the broom forward low; frame 3, sweeps the broom forward in a wide low arc along the ground in front of him, body leaning forward; frame 4, stops with the broom head resting on the ground in front, catching his breath. Feet stay planted.
```
### dustpan
```text
dustpan attack in 4 frames: frame 1, the old janitor bends down and sets the green dustpan on the ground in front of him, opening facing him; frame 2, holding the broom with both hands he pulls the broom toward the dustpan along the ground; frame 3, sweeps hard into the dustpan again; frame 4, straightens up and lifts the dustpan back up in one hand, broom in the other. Feet stay planted.
```
### slam
```text
overhead slam attack in 4 frames: frame 1, the old janitor lifts the broom high above his head with both hands, leaning back; frame 2, swings the broom straight down in front of him; frame 3, the broom head smashes into the ground in front of him, knees bent; frame 4, the broom stays stuck on the ground and he tugs it back up, tired. Feet stay planted.
```
### hit
```text
hit reaction in 4 frames: frame 1, the old janitor is struck and flinches backward, eyes squeezed shut, hat lifts off his head slightly; frame 2, staggers one step back, arms flailing, broom tilting; frame 3, regains balance, hat lands back on his head; frame 4, stands up straight again holding the broom, annoyed face.
```
### angry
```text
angry rage in 4 frames: frame 1, the old janitor plants the broom on the ground and clenches his fists, face turning red; frame 2, stomps one foot hard on the ground; frame 3, stomps the other foot, face fully red, eyebrows angled down; frame 4, glares forward gripping the broom with both hands, ready to fight.
```
### down
```text
defeat in 4 frames: frame 1, the old janitor staggers, dizzy, broom slipping from his hands; frame 2, drops to sit on the ground, broom falling beside him; frame 3, falls backward lying on his back, hat tilted over his face; frame 4, lies flat on his back on the ground, broom on the ground next to him, exhausted.
```
