# 박스야, 도망쳐! — w4_5 PREPRD (사운드: BGM 5곡 · 효과음 33개 · 거리 볼륨)

> 이 문서는 Claude Code에 넘겨 구현을 진행하기 위한 **요구사항 문서**입니다.
> Claude Code는 이 문서를 보고 커밋 계획 **`w4_5PRD.md`**를 먼저 만들고 진행합니다.
> 전체 진행은 `00_전체PRD.md`를 따릅니다. 공통 작업 규칙은 전체 PRD 6장을 따릅니다.
> 브랜치는 `week4_4` 다음 **`week4_5`**, 커밋 접두어 `[week4_5]`.

## 1. 배경
- 지금 게임에는 소리가 하나도 없다
- 소리는 모두 준비됨 (11/30): `resource/sound/bgm/` 5곡, `resource/sound/sfx/` 33개, 출처는 `planning/sound/CREDITS.md`
- 분위기는 **장난감 악기 느낌** (토이 피아노·피치카토·실로폰)

## 2. 목표
**장면마다 BGM이 흐르고 장면이 바뀌면 부드럽게 넘어간다. 점프·줍기·맞음·방해물·보스·밤 방해물·결과 화면·타이틀에서 효과음이 난다. 드론·취객·쓰레받기 소리는 박스와 가까울수록 크게 들린다. M 키로 소리를 끄고 켠다.**

| 구분 | ID | 내용 |
|---|---|---|
| 새로 | SND-1 | 사운드 모듈 `sound.py` (불러오기·BGM·효과음·루프·음소거) |
| 새로 | SND-2 | 장면별 BGM과 페이드 |
| 새로 | SND-3 | 효과음 연결 (박스·낮·보스·밤·화면) |
| 새로 | SND-4 | 거리 볼륨 (반복 소리 3개 + 취객 딸꾹) |
| 새로 | SND-5 | 음소거 키, 볼륨 수치 |
- 범위 밖: 설정 화면(볼륨 막대), 소리 켜고 끄기 저장, 왼쪽·오른쪽 소리 나누기(스테레오 위치)

## 3. 파일 (`resource/sound/`)
### BGM (`bgm/`, OGG, 모두 -16 LUFS로 맞춤, **끝 ↔ 처음이 이어지게 다듬어 둠** → 그대로 무한 반복)
| 파일 | 장면 | 길이 |
|---|---|---|
| `bgm_title.ogg` | 타이틀 | 56초 |
| `bgm_day.ogg` | 낮 | 61초 |
| `bgm_boss.ogg` | 보스 (공원) | 30초 |
| `bgm_night.ogg` | 밤 | 124초 |
| `bgm_result.ogg` | 결과 화면 (징글 뒤, 작게) | 30초 |

### 효과음 (`sfx/`, WAV 모노 16bit 44.1kHz, 모두 최고 -3 dB로 맞춤 → 크기 차이는 `config.SFX_GAIN`으로)
| 파일 | 언제 (5장) | 길이 |
|---|---|---|
| `box_jump` | 점프 | 0.19 |
| `box_drop` | 아래 점프 (`box_jump`와 같은 소리) | 0.19 |
| `box_land` | 착지 | 1.04 |
| `box_pickup` | 테이프 줍기 | 0.29 |
| `box_full` | 생명 칸이 가득 차 있어 못 주움 | 0.10 |
| `box_hit` | 맞음 | 0.41 |
| `box_dizzy` | 기절 | 1.00 |
| `box_slam` | 몸통박치기 | 0.53 |
| `box_tape_lose` | 보스에게 맞아 테이프 떨어짐 | 2.25 |
| `guard_catch` | 경비원에게 잡힘 | 0.21 |
| `pigeon_alert` | 비둘기 "!" | 1.34 |
| `window_rattle` | 창문 덜컹 (예고) | 7.70 (예고가 끝나면 멈춤) |
| `window_open` | 창문 열림 | 0.57 |
| `puddle_splash` | 물웅덩이 | 0.84 |
| `boss_sweep` | 보스 쓸기 | 0.90 |
| `boss_dustpan` | 쓰레받기 끌어당김 **(루프, 거리)** | 4.00 |
| `boss_slam` | 보스 내려찍기 | 0.39 |
| `boss_wave` | 충격파 | 0.90 |
| `boss_hurt` | 보스가 맞음 | 0.38 |
| `boss_angry` | 2페이즈 시작 | 0.26 |
| `boss_down` | 보스 쓰러짐 | 2.22 |
| `plus_time` | +4시간 | 0.59 |
| `drunk_hiccup` | 취객 딸꾹 **(가끔, 거리)** | 0.19 |
| `drunk_hum` | 취객 흥얼거림 **(루프, 거리)** | 4.15 |
| `cat_wake` | 고양이 깸 | 1.17 |
| `cat_sleep` | 고양이 다시 잠 | 1.28 |
| `drone_buzz` | 드론 **(루프, 거리)** | 4.00 |
| `night_end` | 아침이 밝았다 | 4.00 |
| `page_turn` | 장 넘김 | 0.70 |
| `result_jingle` | 결과 화면 마무리 징글 | 0.53 |
| `stamp` | 도장 쾅 | 1.10 |
| `ui_hover` | 크레파스에 마우스 올림 | 0.12 |
| `ui_click` | 크레파스 누름 | 0.01 |
- `pigeon_dash`(비둘기 돌진)는 **없음** (소리 없이 감)

## 4. 사운드 모듈 (`sound.py`, SND-1)
- **시작할 때 한 번 모두 불러 둔다** (`sound.init()`, `open_canvas` 뒤). 파일이 없으면 경고만 출력하고 그 소리는 조용히 넘어감 (게임이 멈추지 않게)
- `Mix_AllocateChannels(16)`: 동시에 나는 효과음 수. 루프 소리는 채널을 계속 쓰므로 넉넉히
- 함수
  | 함수 | 동작 |
  |---|---|
  | `sound.bgm(name, fade=0.5)` | 지금 곡을 `fade`초 동안 줄이고 새 곡을 `fade`초 동안 키우며 무한 반복. 같은 곡이 이미 나오면 아무것도 안 함. `name=None`이면 끄기만 |
  | `sound.sfx(name, volume=1.0)` | 한 번 재생. **같은 소리는 `SFX_COOLDOWN` 0.05초 안에 다시 내지 않음** (같은 프레임에 여러 번 불려도 한 번) |
  | `sound.loop(key, name, volume)` | `key`(예: 드론 객체 id)마다 하나씩 반복 재생. 이미 나오고 있으면 볼륨만 바꿈 → 매 프레임 불러도 됨 |
  | `sound.stop_loop(key, fade=0.2)` | 그 루프 멈춤 |
  | `sound.stop_all_loops()` | 모든 루프 멈춤 (장면이 바뀔 때, 재시작할 때) |
  | `sound.update(dt)` | 매 프레임 (BGM 페이드 처리, 이번 프레임에 `loop`가 안 불린 루프는 자동으로 멈춤) |
  | `sound.toggle_mute()` | 음소거 켜고 끄기 |
- 최종 볼륨 = `volume × SFX_GAIN[name] × SFX_VOLUME` (BGM은 `BGM_GAIN[name] × BGM_VOLUME`), 0 ~ 1을 SDL 0 ~ 128로
- 구현: pico2d `load_music` / `load_wav`로 불러오되, 페이드·채널 볼륨·루프 멈춤은 `sdl2.sdlmixer` 직접 사용 (`page_turn.py`처럼)
  - BGM: `Mix_FadeOutMusic(ms)` → 다 줄면(`Mix_PlayingMusic() == 0`) `Mix_FadeInMusic(music, -1, ms)`. 기다리는 동안 다른 `bgm()`이 불리면 마지막 것만
  - 효과음 한 번: `Mix_PlayChannel(-1, chunk, 0)` → 받은 채널에 `Mix_Volume(채널, v)`
  - 루프: `Mix_PlayChannel(-1, chunk, -1)` → 채널을 기억해 두고 `Mix_Volume`으로 크기, `Mix_FadeOutChannel(채널, ms)`로 멈춤
  - pico2d `Music`·`Wav` 객체 안의 SDL 포인터 이름(예: `.music`, `.wav`)은 pico2d 코드를 보고 맞춤
- 루프 소리 3개(`boss_dustpan`, `drunk_hum`, `drone_buzz`)는 파일 자체가 이음매 없이 다듬어져 있어 그대로 반복하면 됨

## 5. 소리를 내는 곳 (SND-2, SND-3)
> 이벤트가 일어나는 코드를 찾아 한 줄씩 넣는다. 아래 이름은 설명용이며 실제 함수 이름은 코드에 맞춘다.

### BGM (SND-2)
| 언제 | 호출 |
|---|---|
| 타이틀 모드 들어감 | `bgm('bgm_title')` |
| 낮 시작 (1일째, 다음 날 아침, 재시작) | `bgm('bgm_day')` |
| 보스전 시작 | `bgm('bgm_boss')` |
| 밤 시작 | `bgm('bgm_night')` |
| 결과 화면 (패배) | 6장 순서 |
- 장면 전환 페이드 `BGM_FADE` 0.5초, 타이틀 → 게임은 `BGM_FADE_TITLE` 1.0초
- 장면이 바뀌거나 재시작하면 `stop_all_loops()`

### 박스
| 언제 | 소리 |
|---|---|
| 점프 시작 | `box_jump` |
| 아래 점프 (↓ + Space) | `box_drop` |
| 착지 (공중 → 땅, **떨어진 높이가 `LAND_SOUND_MIN` 40px 이상일 때만**, 작은 턱마다 나지 않게) | `box_land` |
| 테이프 줍기 성공 | `box_pickup` |
| 생명 칸이 가득 차서 못 주움 (그런 경우가 코드에 있으면) | `box_full` |
| 맞음 (테이프가 깎임) | `box_hit` |
| 기절 시작 (두 층 떨어짐) | `box_dizzy` |
| 몸통박치기 | `box_slam` |
| 보스에게 맞아 테이프가 떨어짐 | `box_tape_lose` (이때는 `box_hit` 대신) |

### 낮 방해물
| 언제 | 소리 |
|---|---|
| 경비원에게 잡힘 | `guard_catch` (그다음 결과 화면) |
| 비둘기 "!" 표시 | `pigeon_alert` |
| 창문 덜컹 예고 시작 | `window_rattle`을 **루프로** (`loop(창문, ...)`), 예고가 끝나면 멈춤 (파일이 7.7초라 예고보다 길 수 있음) |
| 창문 열림 | `window_open` |
| 물웅덩이에 들어감 | `puddle_splash` |
- 화면 밖(카메라에서 `SFX_OFFSCREEN` 200px 넘게 벗어남)에서 일어난 방해물 소리는 내지 않음

### 보스 (환경미화원)
| 언제 | 소리 |
|---|---|
| 쓸기 | `boss_sweep` |
| 쓰레받기 끌어당김 중 | `boss_dustpan` 루프 (거리, 7장), 끝나면 멈춤 |
| 내려찍기 | `boss_slam` |
| 충격파 생김 | `boss_wave` |
| 보스가 맞음 | `boss_hurt` |
| 2페이즈 시작 | `boss_angry` |
| 쓰러짐 | `boss_down` (BGM은 0.5초 동안 줄여 끔) |
| +4시간 표시 | `plus_time` |

### 밤 방해물
| 언제 | 소리 |
|---|---|
| 취객이 있는 동안 | `drunk_hum` 루프 (거리) + 가끔 `drunk_hiccup` (7장) |
| 고양이 깨는 그림 재생 시작 (정방향) | `cat_wake` |
| 고양이가 다시 잠 (역재생이 끝남) | `cat_sleep` |
| 드론이 있는 동안 | `drone_buzz` 루프 (거리) |
| 밤 방해물에 잡힘 (컷씬 시작) | `box_hit` |
| 밤이 끝남 (아침) | `night_end`, BGM은 0.5초 동안 줄여 끔 → 다음 날 낮에서 `bgm_day` |

### 화면
| 언제 | 소리 |
|---|---|
| 장 넘김 시작 (패배, 밤 끝) | `page_turn` |
| 크레파스에 마우스가 들어옴 (들어온 순간만) | `ui_hover` |
| 크레파스 누름 (게임 시작·설명·그만하기, Enter 포함) | `ui_click` |
| 설명 닫기 | `ui_click` |
- `그만하기`는 `ui_click`이 들리도록 0.15초 뒤 종료

## 6. 결과 화면 순서 (패배)
1. 잡힌 순간: 상대 소리 (`guard_catch` 또는 `box_hit`), 모든 루프 멈춤, BGM 0.3초 동안 줄여 끔
2. 장이 넘어가기 시작: `page_turn`
3. 장이 다 넘어감: `result_jingle`
4. 징글이 끝나면 (0.5초 뒤): `bgm('bgm_result', fade=1.0)`, 볼륨 `BGM_GAIN['bgm_result']` 0.6 (작게)
5. 도장이 찍히는 순간: `stamp`
6. 아무 키 → 타이틀: `bgm('bgm_title')`

## 7. 거리 볼륨 (SND-4)
- 박스와 소리를 내는 것의 **가로 거리** `d = |obj.x - box.x|` (월드 좌표)
- `v = 1` (d ≤ `NEAR` 200), `0` (d ≥ `FAR` 900), 그 사이는 부드럽게 (`(1 - t)²`, `t = (d - NEAR) / (FAR - NEAR)`)
- 층이 다르면(박스 층 ≠ 그것의 층) `× SOUND_FLOOR_MUL` 0.7 (드론은 지붕, 취객은 1층이라 멀리 있는 느낌)
- `v`가 0이면 루프는 멈춤, 다시 0보다 커지면 다시 시작 (채널 아끼기)
- `drunk_hiccup`: 취객마다 `DRUNK_HICCUP_EVERY` (3, 7)초 중 무작위 간격으로, `v > 0.05`일 때만 `sfx('drunk_hiccup', v)`
- `boss_dustpan`은 보스와의 거리 (보스전 화면이 좁으면 거의 늘 크게 들려도 괜찮음)

## 8. 음소거·볼륨 (SND-5, `config.py`)
| 이름 | 값 | 설명 |
|---|---|---|
| `BGM_VOLUME` | 0.6 | BGM 전체 |
| `SFX_VOLUME` | 1.0 | 효과음 전체 |
| `BGM_GAIN` | `{'bgm_result': 0.6}` | 곡마다 보정 (없으면 1.0) |
| `SFX_GAIN` | 아래 | 효과음마다 보정 (없으면 `SFX_GAIN_DEFAULT` 0.8) |
| `SFX_COOLDOWN` | 0.05 | 같은 소리 다시 내기까지 |
| `BGM_FADE`, `BGM_FADE_TITLE` | 0.5, 1.0 | 페이드 (초) |
| `LAND_SOUND_MIN` | 40 | 착지 소리가 나는 최소 낙하 (px) |
| `SFX_OFFSCREEN` | 200 | 화면 밖 소리 끄기 (px) |
| `SOUND_NEAR`, `SOUND_FAR`, `SOUND_FLOOR_MUL` | 200, 900, 0.7 | 거리 볼륨 |
| `DRUNK_HICCUP_EVERY` | (3, 7) | 딸꾹 간격 (초) |
| `MUTE_KEY` | `SDLK_m` | 음소거 |
- `SFX_GAIN` 처음 값 (모두 최고 크기가 같아서 작은 소리·자주 나는 소리를 줄임):
  `box_jump` 0.45, `box_drop` 0.45, `box_land` 0.5, `ui_hover` 0.5, `ui_click` 0.6, `box_pickup` 0.7, `box_full` 0.5, `drone_buzz` 0.5, `drunk_hum` 0.55, `boss_dustpan` 0.6, `window_rattle` 0.5, `cat_sleep` 0.6, `night_end` 0.8, `stamp` 0.9, `boss_down` 0.9, `result_jingle` 0.9
- **M**: 음소거 켜고 끄기 (모든 모드에서). 음소거 중에는 화면 오른쪽 위에 작은 표시 (예: 회색 글자 `소리 끔`)
- 디버그: F1 디버그 표시 중이면 왼쪽 아래에 지금 BGM 이름과 나오는 루프 목록·볼륨을 글자로 표시

## 9. 완료 조건
1. 실행 → 타이틀 곡. 크레파스에 마우스를 올리면 "사각", 누르면 "똑"
2. 게임 시작 → 1초 동안 타이틀 곡이 줄고 낮 곡. 보스 → 보스 곡, 밤 → 밤 곡, 아침 → 새소리 뒤 낮 곡. 곡 반복 이음매에서 끊김이 없음
3. 점프·아래 점프·착지·줍기·맞음·기절·몸통박치기 소리가 난다. 작은 턱에서는 착지 소리가 안 남
4. 비둘기·창문·물웅덩이·경비원 소리가 나고, 화면 밖 방해물은 조용함
5. 보스의 쓸기·쓰레받기(반복)·내려찍기·충격파·맞음·2페이즈·쓰러짐·+4시간 소리
6. 밤: 드론과 취객에게 다가가면 소리가 커지고 멀어지면 작아지다 사라짐. 고양이가 깨면 "냥", 다시 자면 가르랑
7. 패배: 잡힘 소리 → 장 넘김 → 징글 → 작은 결과 곡 → 도장 "쾅" → 아무 키 → 타이틀 곡
8. M으로 모든 소리가 꺼지고 켜짐. 소리 파일을 하나 지워도 게임이 멈추지 않음
9. 재시작·장면 전환 뒤 루프 소리가 남아 있지 않음

## 10. 확인이 필요한 부분 (기본값으로 진행 후 확인)
1. 효과음끼리, BGM과 효과음의 크기 균형 (`SFX_GAIN`, `BGM_VOLUME`)
2. `box_jump`와 `box_drop`이 같은 소리라 구분이 안 되는데 괜찮은지
3. `box_full`이 날 상황이 지금 코드에 있는지 (없으면 연결하지 않고 알려 줌)
4. 창문 덜컹 소리를 예고 길이에 맞춰 자르는 것이 자연스러운지
5. 거리 볼륨의 `NEAR` 200 · `FAR` 900이 화면 크기(1600)에 맞는지
