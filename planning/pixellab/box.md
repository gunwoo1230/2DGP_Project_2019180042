# 박스 (플레이어)

- 기준 그림: `refs/box_side_ref.png` (오른쪽을 봄), 줍기만 `refs/box_front_ref.png` (정면)
- 원본: `source/box_side_gpt.png`, `source/box_front_gpt.png`, 예전 크레파스 `source/box_crayon_side.png`, `source/box_crayon_get.png`
- 모습: 갈색 골판지 상자를 옆에서 비스듬히 봄(윗면·앞면·오른쪽 옆면). 윗면 오른쪽 앞 모서리에 눈 두 개(앞 큰 눈, 뒤 작은 눈), 두 눈 사이에서 앞 모서리로 늘어진 **짧은** 주황 테이프 끝. 팔다리·입 없음
- 설정: side view, east(get은 south), 색 16, 투명 배경, 4장

## 공통 문장 (옆모습 동작마다 끝에 붙임)
```text
Same box character as the reference: brown cardboard box seen from the side, facing right, with two googly eyes (a big front eye and a small back eye) on the top front-right corner. Between the two eyes, a short loose end of orange packing tape (the tape flap) hangs down over the front-right edge of the box, only as long as one eye. There is no tape at the back or left side of the box, never add a long tape. No arms, legs or mouth. Stays in place without moving sideways, ground line stays at the same height unless airborne. No visual effects: no sparks, speed lines, stars or dust.
```

## 동작 (4장씩)
| 게임 이름 | 쓰는 곳 | 반복 | 결과 파일 | 상태 |
|---|---|---|---|---|
| idle | 서 있기 | 반복 | `results/box/box_idle.png` | ✅ |
| walk | 땅에서 깡충 걷기 | 반복 | `box_walk.png` | ✅ |
| jump | 큰 점프 (올라갈 때 1→2→3, 내려올 때 4) | 한 번 | `box_jump.png` | ✅ |
| fall | 높은 곳에서 떨어지는 동안 | 반복 | `box_fall.png` | ✅ |
| land | 추락 착지 → recover로 | 한 번 | `box_land.png` | ✅ |
| recover | 기절(어지러움) 동안 | 반복 | `box_recover.png` | ✅ 4번째 장 오른쪽 아래 작은 반짝임 1개 → 지울 것 |
| hit | 방해 요소·보스에게 맞음 | 한 번 | `box_hit1.png`, `box_hit2.png` | ✅ 둘 중 고르기 |
| slam | 몸통박치기 (보스 구간 Shift) | 한 번 | `box_slam1.png`, `box_slam2.png` | ✅ 둘 중 고르기 |
| get | 테이프 줍기 (정면) | 한 번 | `box_get_v1.png` (5장, 예전 문장, 반짝임 그려짐) | ⬜ 아래 문장으로 다시 |
| caught | 경비원에게 잡힘 / 테이프 0 패배 | 한 번 | – | ⬜ |

### 1. idle
```text
idle breathing loop in 4 frames: frame 1, the box stands still, eyes open looking right; frame 2, breathes in, stretches up slightly, the short tape flap between the eyes lifts a little forward; frame 3, breathes out, squashes down slightly, eyes half closed in a blink; frame 4, back to the normal pose, eyes open.
```
### 2. walk
```text
small hopping walk loop in 4 frames, the short tape flap between the eyes moves with gravity: frame 1, crouches, squashed flat and tilted slightly forward; frame 2, springs up, stretched a little taller and lifted slightly off the ground, the tape flap flicks slightly forward; frame 3, in the air at the top of a small hop, the tape flap lifts forward; frame 4, lands on the ground slightly squashed, the tape flap settles back down.
```
### 3. jump
```text
big jump in 4 frames: frame 1, crouches deeply to take off, eyes squeezed shut with effort, the short tape flap between the eyes hangs down; frame 2, launches upward stretched tall, eyes wide open, the short tape flap between the eyes is pushed down against the front of the box by the rush of air; frame 3, at the top of the jump, normal shape, tilted slightly forward, the short tape flap between the eyes floats up a little; frame 4, starting to come down, tilted slightly back, the short tape flap between the eyes flips upward. The tape flap stays short and stays between the two eyes at the front-right corner in every frame, nothing trails behind the box.
```
### 4. fall
```text
falling from a height, loop in 4 frames: frame 1, tilted forward, eyes round with surprise, the short tape flap between the eyes flips straight up; frame 2, tilted further forward, pupils looking down, the tape flap flapping upward; frame 3, tilted a little less, the tape flap flapping the other way; frame 4, like frame 2, flailing in panic.
```
### 5. land
```text
crash landing in 4 frames: frame 1, hits the ground and is squashed very flat, eyes turn into X shapes; frame 2, bounces up returning toward its normal shape; frame 3, staggers, tilted slightly to one side; frame 4, stands upright but the eyes are dizzy spirals.
```
### 6. recover
```text
dizzy loop in 4 frames, the eyes are spirals in every frame: frame 1, tilted slightly left; frame 2, upright; frame 3, tilted slightly right; frame 4, upright, the short tape flap between the eyes drooping.
```
### 7. hit
```text
hit reaction in 4 frames: frame 1, struck from the front, eyes squeezed shut, tilting backward; frame 2, bent further back and squashed flat, the short tape flap between the eyes whips forward; frame 3, rebounds and tilts slightly the other way, eyes shaped like > <; frame 4, almost back to the normal pose, a single tear drop.
```
### 8. slam
```text
body slam attack in 4 frames: frame 1, wind-up, leaning far back, eyes narrowed in a glare; frame 2, dashes forward stretched long and tilted low, the short tape flap between the eyes pressed flat against the box by the wind; frame 3, impact, the front face squashed flat; frame 4, bounces back to its normal shape, proud eyes.
```
### 9. get (정면 기준 그림, south, 공통 문장 대신 끝의 설명 사용)
```text
happy pickup in 4 frames, front view, stays in place: frame 1, faces the viewer with happy eyes looking up; frame 2, crouches slightly; frame 3, small hop straight up, eyes shining; frame 4, lands, satisfied eyes. Same box as the reference seen from the front: two googly eyes on the top corners and a short loose end of orange tape hanging down the middle of the front, only as long as one eye. No arms, legs or mouth. No visual effects: no sparkles, stars or dust.
```
### 10. caught
```text
caught in 4 frames: frame 1, jumps up in shock, eyes very wide; frame 2, tilts as if looking back, tears welling up; frame 3, collapses down squashed flat, the short tape flap between the eyes drooping; frame 4, stays flat, eyes closed, crying face.
```
