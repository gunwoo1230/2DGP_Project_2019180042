# 밤 방해물 (취객 · 고양이 · 택배 드론)

> 밤 맵에서 걸리면 바로 게임 오버가 되는 방해물 3종. 게임 규칙은 `planning/PRD/w4_2PREPRD.md` 6~9장.
> 지금 게임에는 단색 사각형으로 들어가 있고, 이 문서의 그림이 나오면 바꿔 끼운다.
> 생성 규칙·API는 [README.md](README.md), 게임에 넣는 법은 [integration.md](integration.md).

## 기준 그림 (`refs/`)
| 파일 | 캔버스 | 도트 | 게임 화면 크기 | 방향 |
|---|---|---|---|---|
| `drunk_ref.png` | 128×128 | 70×96칸, **1칸 = 1px**, 발 = 124행 | ×2 (140×192, 경비원과 같은 키) | 오른쪽 (east) |
| `cat_sleep_ref.png` | 64×64 | 35×22칸, 1칸 = 1px, 바닥 = 60행 | ×2 (70×44) | 오른쪽 (east) |
| `cat_stand_ref.png` | 64×64 | 40×27칸, 1칸 = 1px, 발 = 60행 | ×2 (80×54) | 오른쪽 (east) |
| `drone_ref.png` | 128×128 | 76×35칸, 1칸 = 1px, 가운데 | ×2 (152×70) | 오른쪽 (east) |
- 원본(GPT): `source/night/gpt_drunk.png`, `gpt_cat_sleep.png`, `gpt_cat_stand.png`, `gpt_drone.png`
- 크기 비교: `refs/_night_scale_preview.png` (게임 크기, 박스와 나란히, 밤 바탕)
- 모두 오른쪽을 봄. 왼쪽은 게임에서 좌우 뒤집음

## 공통
- 설정: side view (Sidescroller), **east**, 투명 배경, 색 수 취객 24 / 고양이 16 / 드론 16
- 128 캔버스(취객·드론)는 한 번에 4장, 64 캔버스(고양이)는 더 많이 가능 — **openapi.json에서 크기별 장수 제한을 먼저 확인**
- 모든 프롬프트 끝에 붙이는 문장 (캐릭터별 모습 문장 + 아래 금지 문장)
```text
Keep the same character, size, colors and outline in every frame. Stay in place (do not move across the canvas). No visual effects: no sparks, speed lines, stars, dust, zzz or exclamation marks. No text.
```
- 우선순위
  - **① 게임에 바로 쓰는 반복 동작**: 취객 walk·sway, 고양이 sleep, 드론 hover — 먼저
  - **② 패배 장면용**: 취객 stomp, 고양이 wake·pounce, 드론 grab·carry — ① 확인 뒤 (지금 패배는 글자로만 보여 주므로 급하지 않음)

## 1. 취객 (`drunk_ref.png`)
- 모습: 동글동글한 중년 회사원, 구겨진 흰 셔츠(소매 걷음), 머리에 두른 빨간 줄무늬 넥타이, 짙은 갈색 바지·벨트, 갈색 구두, 갈색 서류 가방, 빨간 볼·코, 반쯤 감긴 눈, 헤벌쭉 웃는 입
```text
Same tipsy middle-aged office worker as the reference: messy dark hair, red striped necktie tied around his head, red cheeks and nose, half-closed eyes, silly open-mouth grin, wrinkled white shirt with rolled-up sleeves, dark brown pants with a belt, brown shoes, brown briefcase in one hand. Side view facing right.
```

| 이름 | 장수 | 반복 | 우선 | 결과 파일 | 상태 |
|---|---|---|---|---|---|
| walk | 4 | ✅ | ① | `results/night/drunk_walk.png` | ✅ 게임에 들어감 (11/29, `resource/parts/night_*.png`) |
| sway | 4 | ✅ | ① | `results/night/drunk_sway.png` | ✅ 게임에 들어감 (11/29, `resource/parts/night_*.png`) |
| stomp | 4 | – | ② | `results/night/drunk_stomp.png` | ⬜ |

### walk
```text
Drunk office worker wobbly walk cycle in 4 frames, loops back to frame 1: frame 1, right foot forward, body leaning back, free arm reaching forward, briefcase swinging back; frame 2, feet passing, body tilting to the left, head lolling, silly grin; frame 3, left foot forward crossing slightly in front of the right, body leaning back, briefcase swinging forward; frame 4, feet passing, body tilting to the right, arm waving loosely for balance. Feet on the same ground line.
```
### sway (배회 끝에서 멈출 때)
```text
Drunk office worker standing still and swaying in 4 frames, loops back to frame 1: frame 1, standing with both feet on the ground, body upright, eyes half closed; frame 2, upper body sways to the left, briefcase dangling; frame 3, upper body back to upright, small hiccup with shoulders lifted; frame 4, upper body sways to the right, free arm drifting out for balance. Feet on the same ground line.
```
### stomp (패배: 밟기)
```text
Drunk office worker stomps on something small on the ground in front of him, in 4 frames: frame 1, stops walking and looks down in front of his feet, surprised; frame 2, lifts his front foot high, knee bent, body leaning back; frame 3, slams the foot down flat on the ground in front of him, body leaning forward; frame 4, foot stays pressed down, he wobbles and grins. Back foot stays on the same ground line.
```

## 2. 고양이 (`cat_sleep_ref.png`, `cat_stand_ref.png`)
- 모습: 통통한 주황 치즈 줄무늬 고양이, 흰 주둥이·가슴·발끝, 분홍 귀 안쪽
```text
Same chubby orange tabby cat as the reference: darker orange stripes, white muzzle, white chest and white paws, pink inner ears. Side view facing right.
```

| 이름 | 기준 그림 | 장수 | 반복 | 우선 | 결과 파일 | 상태 |
|---|---|---|---|---|---|---|
| sleep | `cat_sleep_ref.png` | 16 | ✅ | ① | `results/night/cat_sleep.png` | ✅ 게임에 들어감 (11/29, `resource/parts/night_*.png`) |
| wake | `cat_sleep_ref.png` | 16 | – | ② | `results/night/cat_wake.png` | ✅ 게임에 들어감 (11/29, `resource/parts/night_*.png`), 깨기 정방향 / 다시 잠들기 역방향 |
| pounce | `cat_stand_ref.png` | 6 (안 되면 4) | – | ② | `results/night/cat_pounce.png` | ⬜ |

### sleep
```text
Cat sleeping in a loaf pose, gentle breathing loop in 8 frames, loops back to frame 1: frames 1-2, body at rest; frames 3-4, body slowly rises as it breathes in, back slightly higher; frames 5-6, body slowly lowers as it breathes out; frame 7, one ear twitches; frame 8, ear back to normal, body at rest. Eyes stay closed in every frame. Flat bottom on the same line.
```
- 4장으로 뽑을 때: `frame 1 at rest; frame 2 breathes in, back slightly higher; frame 3 breathes out; frame 4 one ear twitches`
### wake
```text
Sleeping loaf cat suddenly wakes up in 4 frames: frame 1, asleep with eyes closed; frame 2, eyes snap wide open, ears pointing up; frame 3, head lifts and turns to the right, pupils narrow; frame 4, body rises from the loaf pose onto its front legs, staring to the right. Bottom on the same line.
```
### pounce
```text
Cat pounces forward to the right in 6 frames: frame 1, crouched low, staring right, tail up; frame 2, crouches lower, back legs bunched, rear wiggles; frame 3, springs up, body stretched forward, front paws reaching right, claws out; frame 4, in the air, fully stretched, mouth open; frame 5, front paws come down, body curving; frame 6, lands with front paws pressed down in front, rear raised. Stay inside the canvas (the game moves it).
```
- 공중 장면에서 캔버스 밖으로 잘리면: 기준 그림을 작게 넣은 64 캔버스를 따로 만들거나 128 캔버스로 (README 4장 규칙)
- "박스 안에 앉은 고양이"(패배 마지막)는 PixelLab으로 만들지 않음 → 게임에서 박스 그림 위에 겹치거나 나중에 GPT로

## 3. 택배 드론 (`drone_ref.png`)
- 모습: 납작한 노랑·주황 몸체, 위에 프로펠러 2개(옆모습), 앞쪽 빨간 불빛, 아래 가운데 둥근 렌즈, 양옆 회색 집게 팔 2개. 얼굴·글자 없음
```text
Same delivery drone as the reference: flat yellow-orange body, two propellers on top seen from the side, small red light at the front, round downward lens under the body, two gray grabber claws. No face. Side view facing right. No light beam.
```

| 이름 | 장수 | 반복 | 우선 | 결과 파일 | 상태 |
|---|---|---|---|---|---|
| hover | 4 | ✅ | ① | `results/night/drone_hover.png` | ✅ 게임에 들어감 (11/29, `resource/parts/night_*.png`) |
| grab | 4 | – | ② | `results/night/drone_grab.png` | ⬜ |
| carry | 4 | ✅ | ② | `results/night/drone_carry.png` | ⬜ |

### hover
```text
Delivery drone hovering in place in 4 frames, loops back to frame 1: frame 1, propellers as long horizontal blades, body level, red light on; frame 2, propellers short (rotated), body 1 pixel higher, red light off; frame 3, propellers long again, body level, red light on; frame 4, propellers short, body 1 pixel lower, red light off. Claws stay open.
```
### grab (패배: 집기)
```text
Delivery drone lowers its claws and grabs something below it in 4 frames: frame 1, hovering with claws open; frame 2, claw arms extend straight down; frame 3, claws swing inward and close below the body; frame 4, claws closed tight, arms pulled back up halfway, body tilts slightly up. Propellers keep spinning.
```
### carry (패배: 들고 올라감)
```text
Delivery drone flying upward with claws closed in 4 frames, loops back to frame 1: frame 1, claws closed and pulled up, body tilted slightly back, propellers long; frame 2, propellers short, red light off; frame 3, propellers long, red light on; frame 4, propellers short, red light off. Stay in place (the game moves it).
```
- 들려 가는 박스는 게임에서 박스 그림을 집게 아래에 붙여 그림

## 결과 정리 (integration.md 규칙)
- 원본 결과: `results/night/raw/<이름>_<번호>.png` (API가 준 그대로, 같은 동작 여러 번이면 `_1`, `_2`)
- 고른 결과: `results/night/<이름>.png` — 가로 한 줄 시트, 칸 = 기준 그림 캔버스 (취객·드론 128, 고양이 64), **1칸 = 1px 그대로** (게임용 ×2는 게임에 넣을 때)
- 정리: 알파 128 기준 0/255, 흩어진 1~2px 점 제거, 칸마다 발(바닥) y·몸 가운데 x를 기준 그림과 맞춤 (드론은 몸 가운데)
- 미리 보기: `results/night/_preview.png` — 동작별 한 줄, ×2, 밤 바탕(짙은 남색)
- 쓴 프롬프트·seed·장수·gens를 이 문서 표의 상태 칸과 아래 기록에 남김

## 기록
| 날짜 | 동작 | 엔드포인트 | 장수 | seed | 비고 |
|---|---|---|---|---|---|
| 11/29 | drunk walk _1 / _2 | MCP `animate_image` (v3 계열) | 4 | 101 / 102 | 머리 위 표시(냄새 줄·반짝임) 생김 → 정리에서 지움. 칸마다 오른쪽으로 1~5px 밀림 → x 맞춤 |
| 11/29 | drunk sway _1 / _2 | MCP `animate_image` (v3 계열) | 4 | 201 / 202 | 제자리 흔들기보다 걷는 자세에 가까움 (기준 그림이 걷는 자세). 머리 위 표시 지움 |
| 11/29 | cat sleep _1 / _2 | MCP `animate_image` (v3 계열) | 8 | 301 / 302 | _1 숨쉬기 좋음, 4번째 장 입 벌림, 귀 옆 반짝임 2개 지움. _2 몸이 앉는 자세로 바뀜 |
| 11/29 | drone hover _1 / _2 | MCP `animate_image` (v3 계열) | 4 | 401 / 402 | 둘 다 프로펠러 회전 괜찮음, 위아래 흔들림은 그대로 둠 |

- 11/29 메모: API 토큰이 없어 PixelLab MCP의 `animate_image`(v3 계열, `/animate-with-text-v3`와 같은 방식)로 뽑음. Pro(v2)와 달리 view·direction·색 수 설정이 없음 → 방향은 기준 그림·프롬프트로만, 색 수는 제한 안 함. 생성 1번 = 1 generation (① 8번 = 8)
- raw 시트의 0번 칸 = 넣은 기준 그림 그대로 (API가 함께 돌려줌), 고른 시트에는 1번 칸부터 넣음
- 정리 도구: `tools/night_clean.py` (알파 0/255, 몸과 떨어진 덩어리·윤곽 없는 흰 점 지움, 바닥 y·가운데 x 맞춤, 미리 보기)
- 11/29 게임 연결: `tools/pixelart/make_night_px.py` -> `resource/parts/night_drunk·night_cat·night_drone` (.png/.json, NEAREST 2배), 코드 `project/night.py`
