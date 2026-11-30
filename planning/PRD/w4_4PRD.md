# 박스야, 도망쳐! — 4주차_4 커밋 계획 (w4_4PRD)

> `week4_4` 브랜치에 올릴 커밋을 순서대로 정리한 문서입니다.
> 동작·수치의 원본은 [`w4_4PREPRD.md`](w4_4PREPRD.md) (11/30, 타이틀 화면: 책상 위 그림일기 · 크레파스 버튼 · 흔들리는 그림자)이고, 이 문서는 **무엇을 어떤 순서로 커밋할지**를 다룹니다. `§5`는 PREPRD의 5장을 뜻합니다.

- 작업 시점: 11/30 ~
- 목표: 실행하면 타이틀 화면이 나온다. 크레파스에 마우스를 올리면 살짝 들리고, 누르면 게임 시작·설명·종료가 된다. 결과 화면 뒤에는 타이틀로 돌아온다. 책상의 나뭇잎 그림자가 천천히 흔들린다 (§2)
- 그대로인 것: 낮·보스·밤 규칙과 판정, 결과 화면(장 넘김 → 결과 그림 → 사유 → 도장 → 화살표)의 동작·수치, `page_turn.py`
- 범위 밖: 시작 일기 소개(UI-7), 소리, 타이틀의 최고 기록 표시 (§2, 답 B)

## 1. 작업 규칙

[전체 PRD 6장의 공통 작업 규칙](00_전체PRD.md#모든-주차-공통-작업-규칙)을 따릅니다. 이 주차에만 다른 점은 아래와 같습니다.

- 커밋 메시지 접두어는 `[week4_4]`입니다. 브랜치는 **이미 있는 `week4_4`에 이어서** 올립니다 (답 A).
- 커밋마다 프로그램을 돌려 확인합니다. `확인` 항목은 모드를 띄운 뒤 키·마우스 이벤트(`SDL_PushEvent`)를 넣고 렌더러를 캡처하는 스크립트(저장소 밖 scratchpad)로 봅니다.
- **그림 파일은 고치지 않습니다** (`resource/title/` 전부). 새로 만드는 그림은 설명 글자 `help_text.png` 하나 (§6, 도구로 생성).
- 텍스처 섞기 방식은 `page_turn.py`처럼 sdl2를 직접 씁니다 (`SDL_SetTextureBlendMode(image.texture, ...)`, 그린 뒤 `SDL_BLENDMODE_BLEND`로 되돌림).
- 좌표: `crayon_pos.json`은 위가 0인 화면 좌표. pico2d로 그릴 때만 `cy = 900 - (y0 + h/2)`로 바꾸고, 마우스(`event.x, event.y`, 위가 0)는 json 기준 그대로 판정합니다 (pico2d가 SDL 좌표를 그대로 넘기는 것을 확인함).
- 모든 수치는 `config.py`. 기획과 다르게 해야 하면 먼저 묻습니다. §10 "확인이 필요한 부분"은 기본값으로 진행한 뒤 확인받습니다.
- 남기는 그림(커밋에 넣음): `planning/preview/w4_4/` (평소, 빨강에 마우스 올림, 설명 보기, 멈춘 순간 비교).
- 전체 PRD(`00_전체PRD.md`)는 건드리지 않고, 바뀌어야 할 항목을 마지막에 목록으로 알립니다.
- 푸시는 마지막에 요청이 있을 때 합니다.

### 시작 전 상태

| 항목 | 상태 | 할 일 |
|---|---|---|
| `week4_3` 브랜치 | 따로 없음. `main`(`3b8aeba [week4_3] 결과 화면 스크린샷과 확인 결과`)이 week4_3의 끝 | – |
| `week4_4` 브랜치 | **이미 있음** (11/30 이 세션에서 `main`에서 만듦), 커밋 9개: 손글씨 점수 글자, 이펙트·UI 크레용, 보스 공격 이펙트, **임시 타이틀**, 달·빨랫줄, **최고 기록**, 고양이 범위, 앉은 장 엉덩이 | 이어서 올림 (답 A) |
| 임시 타이틀 `title_mode.py` | 1일째 낮 첫 장면 위 종이 카드 + 제목 + 최고 기록 + 안내 + 조작. `play_mode` 위에 `push_mode`로 올라오고 아무 키로 `pop_mode` (실행할 때 `play_mode.init()` 끝에서, 결과 화면 아무 키 → `restart('day')` 뒤) | C01에서 새 타이틀로 **통째로 바꿈** (§4: `main.py` → `title_mode`, 오가는 것은 `change_mode`) |
| 최고 기록 `record.py` | 지는 순간 저장, 결과 도장 위 `신기록!`, 임시 타이틀에 `최고 기록 N일 N시간 N분` | 저장·신기록은 그대로, 새 타이틀에는 표시하지 않음 (답 B) |
| `play_mode.init()` 다시 부르기 | 지금은 한 번만 불림. `boss`·`boss_ui`·`result_screen`·`ending` 등 모듈 변수는 `restart()`가 치움 | C01에서 `change_mode`로 다시 들어와도 깨끗하게 (init에서 함께 초기화) |
| `resource/title/`, `planning/title_src/`, `w4_4PREPRD.md` | 커밋 안 됨 | C01에 포함 (그림은 그대로) |
| Gaegu 글꼴 | `← → ↓ ·` 글자가 없음 (빈칸) | C03 설명 글자에서 이 넷은 손글씨 굵기의 선으로 직접 그림 |

### 구현 전에 정한 것 (11/30 답)

| # | 질문 | 답 |
|---|---|---|
| A | **브랜치**: 요청은 "`week4_3`에서 `week4_4`를 만든다"인데, `week4_4`가 이미 있고 커밋 9개(그림 정리·최고 기록 등)가 쌓여 있습니다. 어떻게 할까요? | ✅ **지금 `week4_4` 위에 이어서** (C01 ~ C05가 10번째 커밋부터) |
| B | **최고 기록 표시**: PREPRD는 범위 밖(§2)인데 이미 만들어 임시 타이틀에 보여 주고 있습니다. 새 타이틀에서는? | ✅ **새 타이틀에는 표시하지 않음** (PREPRD대로). 저장과 결과 화면 `신기록!`은 그대로 |

## 2. 커밋 계획

| # | 커밋 | 내용 | 확인 |
|---|---|---|---|
| C01 | `[week4_4] 타이틀 모드 뼈대: 실행·결과 화면 뒤 타이틀, 배경·제목` | • `main.py`: `game_framework.run(title_mode)` <br>• `title_mode.py`를 새로 씀 (임시 타이틀 코드·`TITLE_CARD` 등 임시 수치 지움): `title_bg.png`(정지 배경) → `box_patch`는 아직 → `title_text.png`(가운데 (620, 520)) <br>• 키보드: `Enter` → `change_mode(play_mode)` (1일째 낮), `ESC` → 종료 <br>• `play_mode`: `init()` 끝의 `show_title()` 지움, 결과 화면 아무 키 → `change_mode(title_mode)` (§4). `init()`이 다시 불려도 모듈 변수(`boss`, `boss_ui`, `result_screen`, `ending`, `result_debug`)를 처음 값으로 <br>• `w4_4PREPRD.md`, `resource/title/`, `planning/title_src/`, 이 문서 함께 커밋 | 실행 → 타이틀 (책상·일기장·제목), Enter → 1일째 낮, 결과 화면 아무 키 → 타이틀 → Enter → 다시 1일째 낮 (두 번째 판도 낮 맵·경비원·생명 칸 정상, 보스·밤까지 한 바퀴), ESC 종료 |
| C02 | `[week4_4] 크레파스 버튼: 올리면 들림, 누르면 시작·종료` | • 크레파스 3자루: 가만히 = `*_rest` 조각(§3) <br>• 점-다각형 판정 함수 `point_in_poly` (`*_poly`, 위가 0인 좌표 그대로) <br>• 마우스 올림: 그 크레파스만 `*_shadow` + `*_label`, `TITLE_HOVER_TIME` 0.1초 동안 들림 0 → 1: 크레파스 위로 `TITLE_LIFT` 6px(`TITLE_SLIDE` 0), 그림자 아래로 `TITLE_SHADOW_SHIFT` (2, 6)px·알파 × `TITLE_SHADOW_HOVER_ALPHA` 0.8 <br>• 나감: 0.1초 동안 내려온 뒤 `*_rest`로. 마지막 `TITLE_REST_FADE` 0.05초 동안 `*_rest`가 나타나고 들린 그림이 사라지는 엇갈림 (§5, 튀지 않게) <br>• 누름: `TITLE_PRESS_TIME` 0.08초 동안 `TITLE_PRESS_DOWN` 2px 눌렸다가 동작 — 빨강 `change_mode(play_mode)`, 초록 `quit()`, 주황은 C03 <br>• F1: 판정 다각형 3개를 선으로 | 세 자루 모두 올림·나감이 부드럽고, 내려와 `*_rest`로 바뀌는 순간 튀지 않음 (프레임 캡처로 바뀌기 전후 비교). 크레파스 끝·뒤쪽 경계에서 판정이 모양과 맞음 (F1). 빨강·초록 누름 동작 |
| C03 | `[week4_4] 주황 크레파스: 설명 보기` | • `tools/handwriting/make_help_text.py`: Gaegu로 §6 네 줄을 그려 8.75° 기울인 `resource/title/help_text.png` (가운데 (620, 520), 색 (68, 48, 34), `title_text.png`와 같은 방식). 글꼴에 없는 `← → ↓ ·`은 같은 굵기의 선으로 직접 그림 <br>• 주황 누름 → 설명 보기: 제목 ↔ 설명 `TITLE_HELP_FADE` 0.2초 엇갈려 흐림 <br>• 설명 보기 중: 아무 곳 클릭 / `ESC` / 주황 다시 → 제목. 빨강·초록은 그대로 동작 (`ESC`는 이때만 닫기) | 네 줄이 그림 칸 안에 들어가고 기울기가 일기장과 맞음, 여닫기 세 가지 모두, 설명 중 빨강 → 1일째 낮 |
| C04 | `[week4_4] 책상 위 나뭇잎 그림자가 바람에 살랑임` | • `title_bg_flat` → `shadow_mul` 2번(`SDL_BLENDMODE_MOD`) → `shadow_add` 2번(`SDL_BLENDMODE_ADD`), 1번 = 오프셋 A, 2번 = 오프셋 B (§7, `TITLE_SWAY_A`·`TITLE_SWAY_B`) → `box_patch`((1300, 0)) → 제목 → 크레파스 <br>• 바람: `TITLE_GUST_EVERY` 6 ~ 10초마다 `TITLE_GUST_TIME` 1.5초 동안 진폭 × `TITLE_GUST_MUL` 2 (켜지고 꺼질 때 부드럽게) <br>• 세 파일 중 하나라도 없으면 `title_bg.png` 그대로 (정지) <br>• 가장자리 (§7.4): 기본은 **그대로 그림** — 밀린 쪽 가장자리 몇 px은 그 층이 한 장만 겹쳐 그림자가 절반 세기가 됨. 캡처로 보이면 그림자 층만 가장자리 늘림(`TITLE_SWAY_PAD`)으로 바꾸고 알림 | 평소 살랑임·바람(동영상 대신 0.1초 간격 캡처 몇 장), 오프셋 0인 순간 = `title_bg.png`와 평균 차이 약 3/255 이내, 빛 무늬 파일 하나를 잠시 옮겨 정지 배경 확인 |
| C05 | `[week4_4] 타이틀 스크린샷과 확인 결과` | • `planning/preview/w4_4/`: 평소, 빨강에 마우스 올림, 설명 보기, 멈춘 순간 비교(`title_bg.png` + 크레파스 `*_rest` 원래 모습 · 지금 · 차이 그림) <br>• 이 문서에 커밋별 확인 결과·§9 완료 조건 표·전체 PRD에서 바뀌어야 할 항목 | |

## 3. 수치 (`config.py`, §8)

| 이름 | 값 | 설명 |
|---|---|---|
| `TITLE_HOVER_TIME` | 0.1 | 들림·내려감 (초) |
| `TITLE_LIFT`, `TITLE_SLIDE` | 6, 0 | 들릴 때 위·왼쪽 (px) |
| `TITLE_SHADOW_SHIFT`, `TITLE_SHADOW_HOVER_ALPHA` | (2, 6), 0.8 | 들릴 때 그림자 (오른쪽·아래 px, 알파 배율) |
| `TITLE_REST_FADE` | 0.05 | 내려와 `*_rest`로 바꿀 때 엇갈려 흐리는 시간 (§5 "마지막 0.05초") |
| `TITLE_PRESS_TIME`, `TITLE_PRESS_DOWN` | 0.08, 2 | 누름 |
| `TITLE_HELP_FADE` | 0.2 | 제목 ↔ 설명 |
| `TITLE_SWAY_A`, `TITLE_SWAY_B` | ((3, 0.9, 0), (2, 1.3, 0.5)), ((4, 0.6, 2.0), (2, 1.1, 1.2)) | (진폭 px, 각속도, 위상) × (x, y) |
| `TITLE_GUST_EVERY`, `TITLE_GUST_TIME`, `TITLE_GUST_MUL` | (6, 10), 1.5, 2.0 | 바람 |
| `TITLE_TEXT_POS` | (620, 520) | 제목·설명 그림 가운데 (위가 0, `crayon_pos.json`의 `title_text`와 같음) |
| `TITLE_BOX_PATCH_POS` | (1300, 0) | `box_patch.png` 왼쪽 위 (위가 0) |
| `TITLE_HELP_COLOR`, `TITLE_HELP_ANGLE` | (68, 48, 34), 8.75 | 설명 글자 (도구에서 씀) |

## 4. 확인 결과

| 커밋 | 확인한 것 | 결과 |
|---|---|---|
| C01 | 실행 → 타이틀, Enter, 결과 → 타이틀, 두 번째 판 | 타이틀(정지 배경 `title_bg.png` + 제목). 들어온 뒤 0.3초 안 Enter는 무시, 그 뒤 Enter → 1일째 낮 (생명 1). `lose('guard')` → 결과 화면 → 아무 키 → 타이틀 → Enter → 두 번째 판: `boss`·`result_screen` 비어 있고 낮 추격·경비원 정상, `L`로 밤(빨랫줄·고양이 등), 보스 무대까지 오류 없음. ESC 종료. 모드를 바꾼 프레임은 `frame_time` 0 (게임 첫 프레임에 그림 읽는 시간이 들어가지 않게, `game_framework.mode_changed`) |
