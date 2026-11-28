# 박스야, 도망쳐! — 3주차_2 커밋 계획 (w3_2PRD)

> `week3_2` 브랜치에 실제로 올릴 커밋을 순서대로 정리한 문서입니다.
> 동작·수치의 원본은 [`w3_2PREPRD.md`](w3_2PREPRD.md) (11/22, 보스전: 환경미화원 패턴·체력)이고, 이 문서는 **무엇을 어떤 순서로 커밋할지**를 다룹니다. `§8.2`는 PREPRD의 8.2장을 뜻합니다.

- 작업 시점: 11/22 ~
- 목표: 한 화면 공원 무대에서 환경미화원이 쓸기·쓰레받기·내려찍기를 예고 → 공격 → 빈틈 순서로 쓰고, 박스는 피하다가 빈틈에 몸통박치기로 체력 8칸을 깎는다. 맞으면 테이프가 하나씩 떨어지고, 이기면 `+4시간` 뒤 다음 날 낮 맵, 지면 처음부터 (PREPRD §2)
- 그대로인 것: 낮 맵·방해 요소·테이프·경비원 추격·해·낮 끝, 박스 이동·점프·몸통박치기(`Slam`) 동작, 픽셀 그림체(`ART_STYLE = 'pixel'`)와 pixelfx 이펙트
- 범위 밖: 밤 맵·손전등 경비원, 날마다 빨라지는 보스(`BOSS_DAY_SPEEDUP` 자리만 1.0), 타이틀·결과 화면, 소리 (PREPRD §2)

## 1. 작업 규칙

[전체 PRD 6장의 공통 작업 규칙](00_전체PRD.md#모든-주차-공통-작업-규칙)을 따릅니다. 이 주차에만 다른 점은 아래와 같습니다.

- 브랜치는 `pixel-art`(`601bf50`)에서 만든 `week3_2`, 커밋 메시지 접두어는 `[week3_2]`입니다.
- 커밋마다 프로그램이 오류 없이 도는지 봅니다. 각 `확인` 항목은 `play_mode.init()` 뒤 키 입력·상태를 넣고 렌더러를 캡처하는 스크립트로 확인합니다 (pixelfx SKILL.md "Verify in the game"). 스크립트와 스크린샷은 저장소 밖(scratchpad)에 둡니다.
- 그림은 `tools/pixelart/make_*.py`(1칸 = 화면 3px, `make_city`의 `Canvas`·`INK`·`OUT`·`write_png` 재사용), 효과는 `python tools/pixelfx/fx.py`로만 만듭니다. 만든 PNG·JSON도 같은 커밋에 넣습니다.
- **보스 `idle` 그림은 먼저 1장만 그려 사용자에게 보여 주고 확인받은 뒤** 나머지 동작을 그립니다 (PREPRD §10.1). 확인 전까지 나머지 동작은 `idle` 그림으로 대신합니다 (Q12).
- 푸시는 마지막에 요청이 있을 때 합니다.

### 시작 전 상태

| 항목 | 상태 | 할 일 |
|---|---|---|
| `pixel-art` | `601bf50 [week3_1] 뒤 배경을 낮춰 하늘을 넓게`, 깨끗함, 푸시 안 함 | `week3_2`를 여기서 만듦 |
| `w3_2PREPRD.md`, `planning/preview/boss_ref.png` (512 × 512) | 커밋 안 됨 | C00에 포함 |
| 보스 무대 | `BOSS_ARENA = ['start'] × 3` (1800 폭, 카메라가 따라감) + 허수아비 | C01에서 한 화면 공원으로 |
| `B` 키 | 구간만 바꿈 (레벨 그대로) | C01에서 추격 → `to_boss()` (공원 무대 로드), 보스 → 낮 맵 처음부터 |

## 2. PREPRD와 다르게 잡은 부분, 결정한 것

### 결정한 것 (PREPRD에 정해지지 않았던 항목)

| # | 질문 | 결정 |
|---|---|---|
| Q1 | 한 화면 무대는 어떻게 만드나? | 새 타일 `park` (벽·창문 없음, 도로 발판만, 그림은 `road` 대신 `park_ground`). `BOSS_ARENA = ['park', 'park', 'park']`는 그대로 3칸이지만 `Level.load`가 보스 무대면 `right = BOSS_STAGE_RIGHT`(1580)로 자름 → `camera.init(1580)`이면 `max_x = 0`, 박스 `clamp_x`도 1537까지 (PREPRD §5의 1540과 3px 차이, 박스 반폭 43 기준) |
| Q2 | 공원 무대에서 박스 시작 위치 | `BOSS_BOX_X = 300`. `Box.reset(x)`로 시작 x를 받음 |
| Q3 | 픽셀 그림만 있는 새 그림(보스·공원·체력바)을 크레용 그림체에서 부르면? | `sprite_data.art(path)`를 "크레용 그림이 없으면 픽셀 그림"으로 넓힘. 그래서 `ART_STYLE = 'crayon'`에서도 보스전은 픽셀 그림으로 돎 |
| Q4 | 저녁빛 판(`PARK_TINT`)은 어디까지 덮나? | 하늘·구름·산·공원 배경 겹 위, **바닥·보스·박스 아래** (`Scenery.draw` 끝). 4 × 4 주황 PNG(`park_tint.png`)를 그림 칸 크기로 늘리고 `opacify(0.12)` |
| Q5 | 보스 상태 기계 | 박스처럼 클래스 상태를 쓰지 않고 `Boss.state` 문자열 + `step`('tele' / 'active' / 'recover') + `step_time`. 패턴 3개가 같은 3단계라 표 하나(`PATTERN_TIMES`)로 시간을 읽음. 상태: `intro`, `idle`, `walk`, `sweep`, `dustpan`, `slam`, `angry`, `down`, `wait`(박스가 졌을 때 멈춤) |
| Q6 | 공격 판정 객체 | 쓸기 범위·찍은 자리는 공격 단계 동안만 `AttackZone`(사각형, 맞힌 뒤 튕김 속도)을 `LAYER_ITEM`에 넣었다 지움. 쓰레받기(`Dustpan`)·충격파(`Shockwave`)는 그 자체가 판정. 모두 `'box:attack'` 그룹이고, 박스 쪽 처리는 `Box.handle_collision`에서 `box.boss_hit(other.from_x, other.knock_vx)` 한 곳 |
| Q7 | 몸통박치기 충돌 | `'box:boss'` 그룹. `Slam` 돌진 중이면 `boss.take_hit()`(무적이 아니면 체력 -1, 진 뒤면 무시) 후 항상 `Slam.start_return` (무적 중에도 튕겨 나옴, PREPRD §6.3) |
| Q8 | 끌어당김을 박스에 주는 방법 | 보스(`LAYER_ITEM`)가 박스(`LAYER_BOX`)보다 먼저 `update`되므로, 공격 단계 동안 매 프레임 `box.pull_vx`를 정하고 박스 `update`가 `x += pull_vx × dt` 뒤 `clamp_x`, 그리고 0으로 지움. 땅·공중 모두, `Hit`·`Recover`·`Caught` 중에는 안 끌림 |
| Q9 | 박스 피격 상태 | 지금 `Hit`을 다시 씀. `boss_hit`은 `box.knock = (vx, vy)`를 정하고 `reset(Hit)`. `Hit.enter`가 `knock`이 있으면 그 속도로 튕김(없으면 지금처럼 `HIT_KNOCK_*`), 도로에 닿으면 `Recover`인데 기절 시간은 떨어진 높이 대신 `BOSS_HIT_STUN`. 무적 `BOSS_HIT_INVINCIBLE_BOX`는 **맞은 순간부터** (그동안 깜빡임), `Recover.exit`의 피격 무적은 더 길면 덮지 않음 |
| Q10 | 테이프 떨어짐 연출 (`tape-lose`) | 코드 연출 `TapeLoseFx`(hud.py, `LAYER_UI` 위): 사라진 생명 칸 자리에서 위로 튀었다가 돌며 떨어지고 흐려짐 (0.6초) + 그 자리에 pixelfx `hit-flash` 한 번 (C16) |
| Q11 | 패배 | `hud.lives`가 0이 되는 피격이면 `Hit` 대신 `catch()`(Caught 그림)와 `day.phase = 'caught'` → 지금 잡힘 흐름(`CAUGHT_TIME` 뒤 `restart()`)을 그대로 씀. 보스는 `wait`(숨 고르기 그림, 공격 없음), 공격 판정·충격파·쓰레받기 모두 지움 |
| Q12 | 그림이 아직 없는 동작 | C15 전에는 보스 모든 동작을 `idle` 1장으로 그리고, 단계마다 그림을 살짝 기울이거나(예고) 앞으로 내밀어(공격) 구분. `boss.json`에 동작이 없으면 `idle`로 대신 (`sprite_data.BOX_TEMP_POSE`와 같은 방식) |
| Q13 | 날짜·점수 표시 | `day.total_minutes`(지난 날들 합)와 `day.day_count`. `minutes() = total_minutes + best_tile × 10`. 헤더 `N일`은 `day_count`, `N시간 N분`은 `minutes()`의 `// 60 % 24`, `% 60` (PREPRD §15.6 "헤더 날짜가 1일로") |
| Q14 | 다음 날로 갈 때 이어지는 것 | `restart('day', keep=True)`: 생명(테이프)·`total_minutes`·`day_count` 유지, 새 시드, `best_tile = 0`. `R`·`T`·`M`·잡힘·패배는 지금처럼 모두 처음부터 |
| Q15 | 보스 쪽 보기 | `face`(-1 왼쪽 / 1 오른쪽). `idle`·`walk`에서는 박스 쪽, 패턴의 예고 시작 때 정하고 그 패턴이 끝날 때까지 고정. 그림은 왼쪽을 봄 → `face = 1`이면 좌우 뒤집음 |
| Q16 | 2페이즈 | 체력이 `BOSS_PHASE2_HP` 이하가 되면 `phase2_ready`. 지금 패턴(또는 `idle`·`walk`)이 끝나 `idle`로 갈 때 `angry`로 대신 들어가고 끝나면 `phase = 2`. 2페이즈 수치는 `(1페이즈, 2페이즈)` 짝에서 `[phase - 1]` |
| Q17 | 체력이 0이 되는 순간 | 어느 단계든 바로 `down`. 공격 판정·충격파·쓰레받기·끌어당김을 지우고 박스는 그때부터 무적(`box.zone = 'boss_win'`이면 `boss_hit` 무시) |
| Q18 | `+4시간` 글자 | 픽셀 글자 그림 `ui_plus4h.png`(make_hud.py, "가득 참!"과 같은 7 × 7 격자 글꼴에 `+`, `4`, `시`, `간` 추가). 화면 가운데에 `WIN_TEXT_TIME` 동안, 끝 0.2초 흐려짐 |
| Q19 | 디버그 키 `P` 표시 | 화면 왼쪽 위(플레이 칸 안)에 지금 고정된 패턴 이름을 `Gaegu` 글꼴로 (자동이면 안 그림) |
| Q20 | `U` 허수아비 | 보스 구간에서만 소환/제거. 박스 `Slam`은 허수아비·보스 둘 다 맞힐 수 있음 (같은 돌진에 먼저 닿은 쪽 하나) |
| Q21 | 화면 흔들림 | `camera.shake(time, px)`: 남은 시간 동안 `to_screen`에 ±px 좌우 흔들림 (`math.sin`). 공원 무대는 카메라 고정이라 배경 겹은 흔들지 않음 |

### PREPRD 기본값으로 진행하고 결과 보고 때 다시 확인할 것 (§16)

| # | 기본값 |
|---|---|
| 1 | 보스 그림 크기(키 216)와 생김새 — `idle` 1장을 먼저 보여 주고 확인 (C03) |
| 2 | 쓰레받기 끌어당김 220 / 260 (박스 걷기 310) |
| 3 | 숨 고르기 0.8초, 빈틈 1.0초 — 몸통박치기 2번이 들어가는지 측정 |
| 4 | 박스가 보스 몸을 지나갈 수 있음 (등 뒤로 돌아가기) |
| 5 | 승리 후 밤 없이 바로 다음 날 낮 |

### 구현하며 정한 것 (PRD와 다른 점)

| # | 내용 |
|---|---|
| I1 | **보스 그림은 완전한 옆모습** (11/22 사용자 요청: 3/4 모습은 오른팔 위치가 어색하고, 왼쪽·오른쪽만 보게). 크기(키 약 220)는 그대로 확인받음 |
| I2 | 커밋을 계획(C04 ~ C14)보다 크게 묶음: 보스 상태·패턴·박스 피격·체력바·승패가 서로 부르는 코드라 `boss.py`를 한 번에 쓰고 확인함. 실제 커밋은 4장 위 표 |
| I3 | 테이프 떨어짐 효과는 새로 굽지 않고 `window-hit`(blunt-hit)을 생명 칸 자리에 2배로 재생 + 코드 연출 `TapeLoseFx` |
| I4 | `boss-angry`(status/rage)는 줄이지 않고 배율 3: 효과의 화남 표시가 보스 머리 높이(발에서 약 165px)에 옴. 반복이라 화남이 끝나면 지움 |
| I5 | pixelfx 연기·먼지 그늘은 어두운 배경 기준이라 팔레트를 바꿔도 낮 장면에서 검게 보임 → `fx.py bake --tint 색 --tint-k K` 후처리를 추가해 `slam-impact`·`sweep-dust`를 밝은 흙색 쪽으로 섞음 (SKILL.md에 적음) |
| I6 | 쓰레받기 판정은 공격 단계에만 켜짐 (예고에 놓을 때는 닿아도 안 맞음). 마지막 테이프를 잃는 피격은 튕기지 않고 그 자리에서 `Caught` |
| I7 | 보스 구간에서 잡히거나 이겨도 공원 배경·해 숨김이 유지되도록 `day.at_boss`를 둠 (`day.phase`가 `caught`·`boss_win`으로 바뀌므로) |
| I8 | 새 수치: `BOSS_HEAD_H = 228`, `BOSS_INTRO_TIME`, `BOSS_WALK_TIME/STOP`, `BOSS_FLASH_STEP = 0.08`, `BOSS_DOWN_STEPS = (0.3, 0.8)`, `SWEEP_FX_DX = 150`, `TAPE_LOSE_*`, `WIN_FADE_TIME`, `BOSS_HP_CELL_X0/GAP`, `PARK_TINT` |

### 플레이하며 확인할 위험

| 항목 | 내용 | 확인 커밋 |
|---|---|---|
| ~~쓸기를 점프로 넘기~~ → **쓸기를 뒤로 물러나 피하기 (11/27 기획 변경)** | 새 그림에서 빗자루가 앞에서 머리 높이까지 올라가므로 판정 높이를 보스 키 전체(`SWEEP_H` 70 → **192**)로 바꿈 → 점프로는 못 넘음. 공격 장(2~6장) 동안 보스 앞쪽 몸 끝부터 `SWEEP_RANGE` 360. 예고(0.6 / 0.45초) 안에 판정 밖으로 걸어 나가야 함 (박스 310px/s, 판정 끝 = 보스 가운데에서 45 + 360 + 박스 반폭 43 = 448px) | ⚠️ 11/28 측정 (예고 시작 때 보스와의 거리 d, 60fps): 1페이즈·바로 반응이면 d ≥ 275 뒤로 물러나 피함, d ≤ 175 등 뒤로 지나가 피함, **200 ~ 250은 못 피함**. 반응 0.2초면 d 350 ~ 375만 피함. 2페이즈는 바로 반응해도 325 ~ 375만 → R1<br>✅ 11/28 예고 1.0 / 0.8초로 늘린 뒤: 1페이즈는 반응 0.2초여도 모든 거리에서 피함 (d ≥ 225 뒤로, ≤ 225 등 뒤로), 2페이즈는 바로 반응하면 모두, 반응 0.2초면 200 ~ 250에서 못 피함 |
| (예전) 쓸기를 점프로 넘기 | 판정 높이 70, 박스 점프 110 | ✅ 공격 시작 0.14 ~ 0.24초 전에 뛰어야 넘음 — 11/27 변경으로 더는 쓰지 않음 |
| 충격파 넘기 | 높이 40, 속도 500, 박스 폭 86 + 파 60 = 146px을 지나는 시간 약 0.29초. 발이 40 위에 있는 시간(약 0.5초)보다 짧아 넘을 수 있어야 함 | ✅ 여유 약 0.2초 (찍은 자리에서 390px 떨어지면 찍은 뒤 0.40 ~ 0.60초에 뜀, 190px이면 -0.02 ~ 0.18초). 보스 바로 앞(찍는 자리 ±60)은 서 있으면 맞음 |
| 쓰레받기 버티기 | 박스 310 - 끌림 220 = 90px/s로 멀어짐. 점프 중 공중 조작으로 버티는지, 2페이즈(260)에서 몇 px/s인지 | ✅ 반대로 걸으면 92px/s(2페이즈 52px/s)로 멀어지고 안 맞음. 가만히 220 / 260, 점프만 하면 220 / 238px/s로 끌려가 담김 |
| 빈틈에 몸통박치기 2번 | 빈틈 1.0초 안에 돌진 0.22 + 돌아옴 0.25 + 쿨타임 0.5 → 두 번째가 0.97초. 거의 안 들어갈 수 있음 → 측정 후 §16.3과 함께 물어봄 | ✅ 빈틈 시작부터 Shift 연타: 1페이즈 쓸기·내려찍기 1번, 쓰레받기(빈틈 1.2초) 2번 / 2페이즈 모두 1번. 보스 무적 0.4초도 겹침 → R2 |
| 프레임 독립 | 20 / 60 / 240fps에서 충격파·쓸기 판정이 박스를 건너뛰지 않는지 (20fps면 충격파가 한 프레임 25px) | ✅ 세 fps 모두 같은 패턴에 맞음 (맞는 시각 차이 0.05초 안). 튕긴 거리는 20fps 78px / 60fps 69px / 240fps 66px (쓰레받기 156 / 139 / 132) — 착지 판정이 한 프레임 늦는 만큼 |

## 3. 파일 구조

```
project/
├─ config.py      # 수정: BOSS_*, SWEEP_*, DUSTPAN_*, PULL_SPEED, SLAM_BOSS_*, WAVE_*, *_KNOCK_*, WIN_*, PARK_*, BOSS_HP_* (PREPRD §14)
├─ boss.py        # 새로: Boss, AttackZone, Dustpan, Shockwave, BossHpBar, WinText
├─ box.py         # 수정: reset(x), boss_hit(), knock, pull_vx, 'box:boss'·'box:attack' 처리, 패배
├─ hud.py         # 수정: lose_life(), TapeLoseFx, 헤더 날짜 = day_count
├─ day.py         # 수정: total_minutes, day_count, next_day(), reset(keep)
├─ camera.py      # 수정: shake()
├─ play_mode.py   # 수정: to_boss()가 보스 생성, 승리·패배 흐름, restart(keep), K·P·U 키, B 키
├─ map_data.py    # 수정: BOSS_ARENA = park 3칸
├─ tiles.py       # 수정: park 타일 (도로 대신 공원 바닥)
├─ level.py       # 수정: 보스 무대 오른쪽 끝 = BOSS_STAGE_RIGHT
├─ scenery.py     # 수정: 보스 구간 배경 = 먼 산 + 공원 먼 숲 + 공원 가까운 겹 + 저녁빛 판
└─ sprite_data.py # 수정: art()가 크레용 그림이 없으면 픽셀 그림
tools/pixelart/
├─ make_boss.py   # 새로: boss.png (동작별 줄) + boss.json, dustpan.png
├─ make_park.py   # 새로: park_ground.png, bg_park_far.png, bg_park_near.png, park_tint.png
└─ make_hud.py    # 수정: boss_hp_frame.png, boss_hp_cell.png, ui_plus4h.png
tools/pixelfx/custom/   # 새로 만든 효과 (있으면)
resource/pixel/parts/   # boss.png·boss.json, dustpan.png, boss_hp_*.png, bg_park_*.png, park_ground.png, park_tint.png
resource/pixel/ui_plus4h.png
resource/fx/            # sweep-dust, slam-impact, shockwave, pull-dust, boss-hit, boss-angry, boss-down, tape-lose
.claude/skills/pixelfx/SKILL.md   # 게임에 들어간 효과 표에 새 줄
```

`Boss`가 들고 있는 것

| 이름 | 내용 |
|---|---|
| `x`, `face` | 발 가운데 월드 x, 보는 방향 |
| `hp`, `phase`, `phase2_ready` | 체력, 1·2페이즈, 2페이즈로 넘어갈 차례 |
| `state`, `step`, `step_time`, `time` | 상태, 패턴 단계, 단계 안 시간, 상태 전체 시간 |
| `invincible`, `stagger` | 맞은 뒤 무적, 휘청 남은 시간 |
| `history` | 최근 고른 패턴 2개 (3번 연속 막기) |
| `zone`, `pan`, `waves`, `slam_count` | 지금 공격 판정, 쓰레받기, 충격파들, 이번 내려찍기 횟수 |

## 4. 커밋 목록

### 실제로 올린 커밋 (I2)

| 커밋 | 내용 | 계획 |
|---|---|---|
| `d53b8fe` w3_2PRD 문서와 보스 참고 그림 추가 | PREPRD·PRD·boss_ref.png | C00 |
| `f40fb72` 한 화면 공원 무대와 B 키 보스 구간 | park 타일, 오른쪽 끝 1580, 박스 x 300, `B` | C01 |
| `e430566` 공원 바닥과 배경 픽셀 그림 | make_park.py, 저녁빛 판, `art()` 넓힘 | C02 |
| `9b9bbee` 환경미화원 idle 그림 (옆모습) | make_boss.py idle (사용자 확인, I1) | C03 |
| `b5e7ffb` 보스 체력바와 +4시간 픽셀 그림 | make_hud.py | C07·C14 그림 |
| `a1d02bb` 환경미화원 보스전: 패턴·피격·체력바·승패 | boss.py, box·hud·day·camera·play_mode | C04 ~ C14 |
| `6c46027` 환경미화원 동작 그림 | 8동작 22장, 쓰레받기 | C15 |
| `b6ea254` 보스전 효과 굽기와 연결 | 효과 7종, `--tint` | C16 |
| (이 커밋) 3주차_2 측정·결과 기록과 전체 PRD 갱신 | 문서 | C17 |

### 처음 계획 (참고)

전체 18개. `[뼈대]`는 빈 정의와 호출 연결, `[채움]`은 실제 구현입니다.

### M0. 시작 전

#### C00 `[week3_2] w3_2PRD 문서와 보스 참고 그림 추가`
- 내용: `planning/PRD/w3_2PREPRD.md`, `planning/PRD/w3_2PRD.md`, `planning/preview/boss_ref.png`
- 확인: `week3_2` 브랜치에서 `python project/main.py` 실행 → `pixel-art`와 동작이 같음

### M1. 공원 무대 (MAP-7)

#### C01 `[week3_2] 한 화면 공원 무대와 B 키 보스 구간` [채움] — §5
- config: `BOSS_STAGE_RIGHT = 1580`, `BOSS_BOX_X = 300`
- `tiles.py`: `park` 타일 (도로 발판만, 그림 = `road` 자리에 `park_ground`, 없으면 `road`). `BOSS_ARENA = ['park'] × 3`, `Level.load`가 보스 무대면 `right = BOSS_STAGE_RIGHT` (Q1). `Box.reset(x)` (Q2)
- `B`: 추격 중이면 `to_boss()`, 보스 구간이면 `restart('day')`
- 확인: `B` → 카메라가 움직이지 않고 박스가 x 300에서 시작, 오른쪽 끝 1537에서 멈춤. 낮 끝 → 보스 구간도 같음. `B`를 다시 누르면 낮 맵 처음부터. 데모 맵(`D`) 낮 끝도 같은 무대

#### C02 `[week3_2] 공원 바닥과 배경 픽셀 그림` [채움] — §5, §10.2
- `tools/pixelart/make_park.py` → `park_ground.png`(600 × 100, 흙길 + 잔디 가장자리), `bg_park_far.png`(1600 × 480, 둥근 나무숲), `bg_park_near.png`(1600 × 420, 양옆에 나무·벤치·가로등·울타리, 가운데 비움), `park_tint.png`
- `art()` 넓힘 (Q3). `scenery.py`: 보스 구간 = 먼 산 + `bg_park_far` + `bg_park_near` + 저녁빛 판 (Q4). config `PARK_TINT = (0.12)`
- 확인: 공원 무대 스크린샷 — 가운데가 비어 싸울 자리가 보이고, 바닥이 흙길, 하늘·구름·산은 그대로. 추격 구간 배경은 그대로

### M2. 보스 생김새 확인

#### C03 `[week3_2] 환경미화원 idle 그림` [채움] — §10.1
- `tools/pixelart/make_boss.py`: 그림 칸 110 × 90칸(화면 330 × 270), 참고 그림 색(흰머리, 올리브 벙거지, 주황 조끼 + 회색 반사띠, 남회색 셔츠, 진회색 바지, 흰 목장갑, 갈색 작업화, 싸리 빗자루 왼손, 초록 쓰레받기 오른손), 3단계 명암 + `INK` 외곽선, 왼쪽을 봄. `idle` 2장 → `boss.png` + `boss.json`
- 확인: 공원 무대에 세운 스크린샷과 참고 그림을 나란히 사용자에게 보여 주고 확인받음 (§16.1)

### M3. 보스 기본 (BOSS-1, BOSS-3, BOSS-4)

#### C04 `[week3_2] 보스 뼈대 추가` [뼈대] — §6
- `boss.py`: `Boss(box)` (`update`·`draw`·`handle_collision` `pass`, `get_bb`는 정의만), `AttackZone`, `Dustpan`, `Shockwave`, `BossHpBar` 빈 정의
- `play_mode`: `to_boss()`가 허수아비 대신 `Boss`를 `LAYER_ITEM`에 (`spawn_boss()`). `U` 키 = 허수아비 소환/제거 (Q20)
- 확인: 동작 변화 없음 (보스 구간에 아무것도 안 보임), `U`로 허수아비가 나오고 몸통박치기가 맞음

#### C05 `[week3_2] 보스 등장·숨 고르기·걷기` [채움] — §6.1, §6.2
- config: `BOSS_START_X`, `BOSS_ARENA_MIN_X`, `BOSS_ARENA_MAX_X`, `BOSS_BB_W`, `BOSS_BB_H`, `BOSS_WALK_SPEED`, `BOSS_IDLE_TIME`, `BOSS_INTRO_TIME = 1.5`, `BOSS_WALK_TIME = 1.5`, `BOSS_WALK_STOP = 300`
- `intro`(오른쪽 밖 → `BOSS_START_X`) → `idle` → `walk`(박스 쪽, 거리 300 이하 또는 1.5초) → `idle` 반복 (패턴은 C09 ~ C12). 그림 그리기 (Q12, Q15), `get_bb`, `'box:boss'` 그룹 연결
- 확인: 보스가 오른쪽 밖에서 1.5초 동안 걸어 들어오고, 박스 쪽을 보며 숨 고르기 → 걷기. 무대 140 ~ 1460 밖으로 안 나감. 박스는 몸을 그냥 지나감. F1에 몸 충돌 박스

#### C06 `[week3_2] 몸통박치기로 보스 체력 깎기` [채움] — §6.3
- config: `BOSS_HP`, `BOSS_PHASE2_HP`, `BOSS_HIT_INVINCIBLE`, `BOSS_STAGGER_TIME`, `BOSS_STAGGER_PUSH`, `BOSS_HIT_SHAKE = (0.1, 2)`
- `Boss.take_hit()`, `Box.handle_collision('box:boss')` (Q7), 무적 중 하얗게 깜빡임(그림을 흰색으로 덮어 그림), 빈틈·`idle`이면 휘청 + 30px 밀림, `camera.shake` (Q21). `K` 키 = 체력 -1
- 확인: 돌진이 닿으면 체력 -1 + 튕겨 돌아옴, 0.4초 안에 다시 박으면 튕기기만 함. 숨 고르기 중 맞으면 휘청·밀림, 걷는 중에는 걸음이 안 끊김. `K`로도 줄어듦

#### C07 `[week3_2] 보스 체력바` [채움] — §10.3
- `make_hud.py`: `boss_hp_frame.png`(약 420 × 42, 왼쪽에 보스 얼굴), `boss_hp_cell.png`. config `BOSS_HP_X, BOSS_HP_Y = 1340, 770`, `BOSS_HP_CELL_GAP`, `BOSS_HP_FLASH = 0.15`, `BOSS_HP_BLINK = 0.5`
- `BossHpBar(boss)` (`LAYER_UI`): `intro` 동안 0 → 8칸 차오름, 줄어들 때 마지막 칸 흰색 0.15초, 2페이즈에 틀 천천히 깜빡임
- 확인: 스크린샷 — 플레이 칸 오른쪽 위, 해 자리와 안 겹침(보스 구간은 해 없음). 등장할 때 차오르고 맞을 때 한 칸씩 줄어듦

### M4. 박스 피격 (BOX-15)

#### C08 `[week3_2] 보스 공격에 맞음: 테이프 -1, 튕김, 무적` [채움] — §11
- config: `BOSS_KNOCK_VX, PAN_KNOCK_VX, BOSS_KNOCK_VY`, `BOSS_HIT_STUN`, `BOSS_HIT_INVINCIBLE_BOX`, `TAPE_LOSE_TIME = 0.6`
- `Box.boss_hit(from_x, knock_vx)` (Q9), `'box:attack'` 그룹 연결, `hud.lose_life()`·`TapeLoseFx` (Q10), `AttackZone` 채움. 생명 0이면 패배는 C13 (이 커밋에서는 0에서 멈춤)
- 확인 (스크립트에서 `AttackZone`을 직접 놓아): 테이프 한 칸이 튀어 떨어지고, 보스 반대쪽으로 260px/s 튕김 → 착지 0.3초 → 맞은 순간부터 1초 깜빡임, 그동안 안 맞음. 추격 구간에서는 불리지 않음

### M5. 패턴 (BOSS-2, BOSS-5, BOSS-6, BOSS-7)

#### C09 `[week3_2] 쓸기` [채움] — §8.1
- config: `SWEEP_TIMES`, `SWEEP_RANGE`, `SWEEP_H`, `ALERT_GAP` 재사용
- 예고(느낌표, `alert.png`) → 공격(`AttackZone` 앞쪽 360 × 70, **11/27부터 360 × 192 = 보스 키 전체**) → 빈틈. 이 커밋에서는 `idle` 뒤 항상 쓸기(거리 멀면 `walk` 뒤 쓸기)
- 확인: 서 있으면 맞고 점프로 넘으면 안 맞음 (타이밍 여유 측정, 2장 위험). 등 뒤에서는 안 맞음. F1에 판정
  - 11/27 기획 변경: 점프로 못 넘고 **뒤로 물러나서** 피함 (2장 위험 표, R1)

#### C10 `[week3_2] 내려찍기와 충격파` [채움] — §8.3
- config: `SLAM_BOSS_TIMES`, `SLAM_BOSS_OFFSET`, `SLAM_BOSS_HIT_R`, `WAVE_W, WAVE_H, WAVE_SPEED`, `SLAM_BOSS_REPEAT_GAP`, `SLAM_BOSS_SHAKE = (0.2, 4)`, `SLAM_HIT_TIME = 0.1`
- 찍는 순간 찍은 자리 ±60 판정 0.1초 + `Shockwave` 2개(양옆, 무대 끝에서 사라짐) + 화면 흔들림. 2페이즈 두 번째 찍기 자리만 (C12에서 켬)
- 확인: 충격파를 점프로 넘으면 안 맞음 (여유 측정), 서 있으면 맞음. 보스 바로 앞에 붙어 있으면 찍는 순간 맞음

#### C11 `[week3_2] 쓰레받기와 끌어당김` [채움] — §8.2
- config: `DUSTPAN_TIMES`, `DUSTPAN_OFFSET`, `DUSTPAN_W, DUSTPAN_H`, `PULL_SPEED`
- 예고에 `Dustpan`을 보스 앞 120에 놓음 → 공격 동안 `box.pull_vx` (Q8) → 박스가 닿으면 담김(`PAN_KNOCK_VX` 520) + 공격 끝 → 빈틈 → 쓰레받기 사라짐. 쓰레받기 그림은 C15까지 임시(초록 사각형 PNG를 `make_boss.py`에서)
- 확인: 가만히·점프만 하면 끌려가 맞고, 반대쪽으로 걸으면 버팀 (멀어지는 속도 기록). 담기면 크게 튕김

#### C12 `[week3_2] 패턴 고르기와 2페이즈` [채움] — §7, §6.2 `Angry`
- config: `BOSS_NEAR`, `PATTERN_WEIGHTS = {'near': ..., 'far': ...}`, `BOSS_ANGRY_TIME = 1.0`
- 거리 + 무작위, 같은 패턴 3번 연속 없음, 멀 때 쓸기는 `walk` 뒤. `phase2_ready` → `angry`(무적) → 2페이즈 수치·두 번째 찍기. `P` 키 패턴 고정 순환 + 왼쪽 위 표시 (Q19)
- 확인: 거리별 패턴 비율을 1000번 굴려 기록, 3번 연속 0. 체력 4에서 패턴이 끝난 뒤 화남 1초 → 빨라짐. 빈틈에 몸통박치기가 몇 번 들어가는지 측정 (2장 위험)

### M6. 승패 (DAY-4 일부)

#### C13 `[week3_2] 패배: 테이프 0이면 처음부터` [채움] — §12 패배
- 마지막 테이프를 잃는 피격 → `Caught` + `day.phase = 'caught'`, 보스 `wait`, 판정·충격파·쓰레받기 지움 (Q11)
- 확인: 생명 1에서 맞으면 멈춘 뒤 `CAUGHT_TIME` 뒤 낮 맵 처음부터 (생명 1, 점수 0, 0일)

#### C14 `[week3_2] 승리: 쓰러짐, +4시간, 다음 날` [채움] — §12 승리
- config: `BOSS_DOWN_TIME`, `WIN_TEXT_TIME`, `WIN_BONUS_MINUTES`, `BOSS_DAY_SPEEDUP = 1.0`, `WIN_FADE_TIME = 0.2`
- `day.total_minutes`, `day.day_count`, `next_day()`, `minutes()` (Q13). 보스 `down`(휘청 → 주저앉음 → 누움), 박스 무적 (Q17), `WinText`(`ui_plus4h.png`, make_hud.py, Q18), `restart('day', keep=True)` (Q14)
- 확인: 체력 0 → 쓰러짐 → 1초 뒤 `+4시간` 1.5초 → 다음 날 낮 맵. 헤더가 `1일 N시간`, 테이프 그대로. 다음 날 잡히면 0일부터

### M7. 그림과 효과

#### C15 `[week3_2] 환경미화원 동작 그림과 쓰레받기` [채움] — §10.1
- `make_boss.py`: `walk` 4, `sweep` 4, `dustpan` 4, `slam` 3, `hit` 1, `angry` 2, `down` 3, `dustpan.png`(20 × 14칸). `boss.json`에 동작별 시작 칸·장수·fps와 공격 판정이 시작되는 칸
- 코드: 임시 기울임(Q12)을 지우고 단계별 그림으로
- 확인: 보스 동작마다 스크린샷 1장 (§15.9)

#### C16 `[week3_2] 보스전 효과 굽기와 연결` [채움] — §9
- `fx.py list`로 후보를 찾아 미리 보기를 보고 고르거나 `fx.py new`로 만듦 → `--shrink 2`·밝은 팔레트로 구움: `sweep-dust`, `slam-impact`, `shockwave`(반복), `pull-dust`(반복), `boss-hit`, `boss-angry`(반복), `boss-down`, `tape-lose`
- 연결: 쓸기 공격, 찍는 순간, 충격파 몸통(그림 = 효과), 끌어당김 동안 박스 둘레, 몸통박치기 명중, 2페이즈 머리 위, 쓰러짐, 테이프 떨어짐. `SKILL.md` 표에 새 줄
- 확인: 효과마다 게임 안 스크린샷 (밝은 낮 장면에서 안 묻히는지)

### M8. 마무리

#### C17 `[week3_2] 3주차_2 측정·결과 기록과 전체 PRD 갱신`
- 남은 임시 코드·`print` 삭제
- 프레임 독립 (20 / 60 / 240fps): 쓸기·충격파·쓰레받기 판정, 끌어당김 거리, 박스 튕김
- 측정: 패턴별 피하는 타이밍 여유, 빈틈에 들어가는 몸통박치기 수, 쓰레받기 버티기 속도, 보스전 평균 길이(스크립트 자동 플레이는 하지 않고 계산)
- 이 문서 5장 결과, `00_전체PRD.md` 상태·기능 목록(BOSS-1 ~ 7, BOX-15, UI-5, DAY-4, MAP-7)·그림 목록·7장 기록
- 확인: 5장 완료 기준 전체 통과, 문서 내용이 실제 결과와 같음

## 5. 완료 기준

PREPRD §15의 기준을 어느 커밋에서 처음 확인할 수 있는지 정리한 표입니다. 최종 확인은 C17에서 전부 다시 합니다.

| 완료 기준 | 커밋 | 결과 |
|---|---|---|
| `B`로 보스 구간에 가면 공원 무대(한 화면, 카메라 고정)에 보스가 걸어 들어오고 체력바가 8칸으로 찬다 | C01, C05, C07 | ✅ |
| 보스가 거리에 따라 세 패턴을 쓰고, 패턴마다 느낌표 예고 → 공격 → 빈틈이 보인다. 같은 패턴이 3번 연속 나오지 않는다 | C09 ~ C12 | ✅ 1000번씩: 가까움 쓸기 44% / 내려찍기 37% / 쓰레받기 19%, 멂 16 / 40 / 44%, 3번 연속 0 |
| 쓸기는 점프로, 충격파는 점프로, 쓰레받기는 반대쪽으로 걸어서 피할 수 있다 (가만히 있으면 맞는다) | C09 ~ C11 | ✅ (2장 위험 표) — 11/27 쓸기는 **뒤로 물러나서** 피하는 것으로 바뀜, 지금 수치로는 거리에 따라 못 피함 ⚠️ R1 |
| 몸통박치기 1번에 체력 1칸, 빈틈에 맞으면 휘청 + 밀림. 4칸 이하에서 `Angry` 후 빨라지고 내려찍기가 두 번 | C06, C12 | ✅ |
| 맞으면 테이프가 한 칸 떨어져 나가고 튕긴 뒤 1초 무적. 0이 되면 패배 → 처음부터 | C08, C13 | ✅ |
| 체력 0 → 쓰러짐 → `+4시간` → 다음 날 낮 맵, 테이프·누적 점수 유지 (헤더 날짜가 1일로) | C14 | ✅ (B로 바로 간 경우 1일 4시간 0분) |
| 보스·쓰레받기·체력바·공원이 픽셀 아트 스크립트로 만들어져 있고, 효과가 `resource/fx/`에 구워져 있다 (JSON에 굽기 옵션) | C02, C03, C07, C15, C16 | ✅ |
| `F1`에 공격 판정이 모두 보이고, `K`·`P`·`U` 디버그 키가 동작한다 | C04 ~ C12 | ✅ |
| 게임 안 스크린샷으로 확인: 보스 각 동작 1장씩, 체력바, 공원 무대 | C15, C16 | ✅ |

- 결과는 키 입력·상태를 스크립트로 넣어 실제 창에서 확인한 것이고, 직접 플레이 확인은 남아 있습니다.
- 추격 구간 회귀: 점프·착지·웅덩이·비둘기·창문 효과 확인 스크립트가 그대로 통과.

### 결과 보고 때 같이 물어볼 것 (구현하며 알게 된 것)

| # | 내용 |
|---|---|
| R1 | ✅ 11/28 쓸기 예고 0.6 / 0.45 → **1.0 / 0.8초**, 내려찍기 예고 0.7 / 0.55 → **0.9 / 0.75초**로 늘림 (예고 중 몸 떨림 + 테두리 빛). 아래는 늘리기 전 내용. 쓸기를 뒤로 물러나 피하려면 예고 0.6초가 짧음: 판정 끝까지 448px, 박스 310px/s → 보스와 200 ~ 250px 거리에서는 바로 반응해도 뒤로도(0.6초 넘게) 등 뒤로도 못 피함, 2페이즈(0.45초)는 더 좁음. 거리 300(걷기 뒤 쓸기가 멈추는 거리)에서도 반응 0.2초면 맞음. 고치는 방법: ① `SWEEP_RANGE` 360 → 약 160 (새 그림의 빗자루 끝 + 먼지 정도, 반응 0.2초로 모든 거리에서 피함) ② 예고 0.6 / 0.45 → 약 0.95 / 0.8초 ③ 둘을 조금씩. (예전 내용: 점프 여유 약 0.1초 → 점프로 넘지 않게 되어 해당 없음) |
| R2 | 빈틈에 몸통박치기가 대부분 1번만 들어감 (돌진 + 돌아옴 + 쿨타임 0.97초, 보스 무적 0.4초). 8칸을 깎으려면 최소 8번의 빈틈이 필요 → 보스전이 길어짐. `SLAM_COOLDOWN`을 보스 구간에서 줄이거나 빈틈을 늘릴지 |

## 6. 끝난 뒤 정리할 것

- PREPRD §16 확인 1 ~ 5와 2장 위험 측정 결과를 사용자에게 보여 주고 결정받기
- `week3_2`를 `pixel-art`·`main`에 병합할지, 푸시할지 사용자 확인
- 다음 연결: 밤 맵·손전등 경비원 (승리 뒤 `+4시간` 다음에 밤), 날마다 보스 빨라짐 (`BOSS_DAY_SPEEDUP`), 결과 화면

## 7. 결과 보고 뒤 바꾼 것

| 날짜 | 내용 | 결과 |
|---|---|---|
