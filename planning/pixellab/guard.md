# 경비원 (추격자)

- 기준 그림: `refs/guard_ref.png` (128×128, 1칸 = 1px, 키 96칸 → 게임에서 ×2 = 192px)
- 원본: `source/guard_gpt.png` (기본 서기, 거의 정면), 콘셉트 `source/guard_concept_run.png` (달리는 느낌 참고)
- 모습: 남색 야구모자(앞에 둥근 엠블럼, 글자 없음), 회색 짧은 머리, 굵은 눈썹, 찡그린 화난 얼굴, 회색 긴팔 근무복(가슴 주머니), 검은 허리띠 + 허리 왼쪽 손전등, 검은 바지·구두
- 모자는 화면 밖 경비원 표시 아이콘(`resource/parts/guard_hat.png`)과 같은 모습이어야 함 → 결과가 나오면 모자를 잘라 아이콘도 새로 만듦
- 설정: side view, **east**, 색 20, 투명 배경
- **먼저 할 일: 오른쪽(east) 옆모습 만들기** — 기준 그림이 거의 정면. `/rotate` 등으로 east를 만들고, 어색하면 사용자에게 GPT 옆모습을 요청

## 공통 문장
```text
Same security guard as the reference: navy baseball cap with a round emblem (no text), short gray hair, thick eyebrows, angry frowning face, gray long-sleeve uniform shirt with a chest pocket, black belt with a flashlight on the hip, black pants and black shoes. Side view facing right. Stays in place without moving sideways. No visual effects: no sweat drops, dust, speed lines or stars.
```

## 동작 (4장씩)
| 게임 이름 | 쓰는 곳 | 반복 | 상태 |
|---|---|---|---|
| run | 박스를 쫓아 달림 | 반복 | ⬜ |
| tired | 낮이 끝나 지쳐 주저앉음 | 한 번 (마지막 장 유지) | ⬜ |
| run_light | 밤: 손전등을 앞으로 들고 달림 | 반복 | ⬜ 밤 맵 때 |

### run
```text
run cycle in 4 frames, looping: frame 1, the angry security guard leans forward with his right leg stretched far forward and left leg pushing off behind, both arms reaching forward to grab; frame 2, both feet off the ground mid-stride, body leaning forward; frame 3, left leg stretched far forward and right leg pushing off behind, arms still reaching forward; frame 4, both feet off the ground mid-stride again. The cap stays on, the flashlight stays on his belt.
```
### tired
```text
exhausted in 4 frames: frame 1, the security guard slows down, shoulders drooping; frame 2, bends over with both hands on his knees, panting; frame 3, still bent over, breathing hard, cap slightly crooked; frame 4, sits down on the ground with legs stretched out, head down, exhausted.
```
### run_light (밤)
```text
run cycle in 4 frames, looping, holding a flashlight pointed straight forward in one hand: frame 1, right leg stretched far forward, left leg pushing off behind; frame 2, both feet off the ground mid-stride; frame 3, left leg stretched far forward, right leg pushing off behind; frame 4, both feet off the ground again. The flashlight beam is NOT drawn.
```
