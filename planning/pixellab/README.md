# PixelLab 캐릭터 애니메이션 작업 폴더

> Claude Code가 PixelLab API로 캐릭터 애니메이션을 직접 만들 때 보는 문서입니다.
> 지금까지 사람이 PixelLab 웹(Pixelorama)으로 시험하며 정한 규칙·기준 그림·결과를 모아 두었습니다.
> 캐릭터별 문서: [box.md](box.md) · [guard.md](guard.md) · [janitor.md](janitor.md) · [night.md](night.md) (밤 방해물) · 게임에 넣는 법: [integration.md](integration.md)

## 1. 흐름
1. **GPT**로 캐릭터 기준 그림 1장 (이미 끝남 → `source/`)
2. 기준 그림을 정확한 도트 격자로 맞춰 **128×128 이하**로 정리 (이미 끝남 → `refs/`)
3. **PixelLab**으로 동작마다 4장씩 애니메이션 생성 ← Claude Code가 API로 할 일
4. 결과를 게임 도트 크기(1칸 = 화면 2px)로 맞추고, 발 기준 정렬, 시트 + json으로 `resource/`에 넣음 ([integration.md](integration.md))

## 2. 폴더
| 폴더 | 내용 |
|---|---|
| `refs/` | **PixelLab에 넣는 기준 그림** (지금 쓰는 것) |
| `source/` | 기준 그림의 원본 (GPT 그림, 처음 콘셉트 그림, 예전 크레파스 그림) — 모습이 헷갈리면 여기를 봄 |
| `results/` | 지금까지 PixelLab으로 뽑은 결과 (사람이 웹에서 뽑음) |

## 3. 기준 그림 (`refs/`)
| 파일 | 캔버스 | 도트 | 게임 화면 크기 | 방향 |
|---|---|---|---|---|
| `box_side_ref.png` | 128×128 | 53×42칸, **1칸 = 2px** | 그대로 (박스 106×84) | 오른쪽 (east) |
| `box_front_ref.png` | 128×128 | 1칸 = 2px | 그대로 | 정면 (south), 줍기(get) 전용 |
| `guard_ref.png` | 128×128 | 43×96칸, **1칸 = 1px** | ×2 (키 192) | 거의 정면 → east로 만들어야 함 |
| `janitor_ref.png` | 128×128 | 59×96칸, **1칸 = 1px** | ×2 (키 192) | 왼쪽 (west) |
| `drunk_ref.png` | 128×128 | 70×96칸, 1칸 = 1px | ×2 (키 192) | 오른쪽 (east) |
| `cat_sleep_ref.png` / `cat_stand_ref.png` | 64×64 | 35×22칸 / 40×27칸, 1칸 = 1px | ×2 | 오른쪽 (east) |
| `drone_ref.png` | 128×128 | 76×35칸, 1칸 = 1px | ×2 (152×70) | 오른쪽 (east) |
- **게임 도트 크기 = 1칸 화면 2px** (11/23 결정, 예전 3px에서 바꿈)
- 경비원 키 = 환경미화원 키 (둘 다 화면 192px)
- 박스는 1칸 = 2px로 넣어서 결과가 곧 화면 크기, 사람 둘은 1칸 = 1px로 넣어서 결과를 2배로 키움 (같은 도트 크기가 됨)

## 4. 생성 규칙 (시험하며 알게 된 것)
1. **한 동작 = 4장.** Pro는 128 크기에서 4장만 나옴. 4장으로 부족한 동작은 두 번에 나눠 뽑고, 첫 결과의 마지막 장을 두 번째 생성의 기준 그림으로 넣음
2. **장마다 자세를 적는다** — `... in 4 frames: frame 1, ...; frame 2, ...; frame 3, ...; frame 4, ...` 형식. 짧은 한 줄보다 결과가 훨씬 좋았음
3. **공통 문장을 끝에 붙인다** — 캐릭터 모습·금지 사항 (캐릭터 문서에 있음)
4. **헷갈리는 단어를 피한다** — 박스의 "tape tail(꼬리)"은 박스 뒤에 긴 테이프를 만들었음 → "두 눈 사이 앞 모서리의 짧은 테이프 끝(tape flap), 눈 하나 길이"처럼 위치·길이를 정확히 씀
5. **이펙트는 그리지 않는다** — 불꽃·속도선·별·먼지·반짝임은 모두 pixelfx로 따로 그림 (`.claude/skills/pixelfx`). 프롬프트에 `No visual effects: no sparks, speed lines, stars or dust.` 를 넣음. 눈물은 표정으로 보고 허용
6. **제자리 동작** — 캔버스 안에서 옆으로 이동하지 않음 (실제 이동은 게임 코드). 떠 있는 장면이 아니면 바닥선은 같은 높이
7. 설정: view = side(Sidescroller), 방향 = 기준 그림이 보는 방향, 색 수 16(사람 20~24), 투명 배경
8. 처음·끝 자세는 좋은데 중간이 어색하면 interpolation(두 장 사이 채우기)
9. 같은 동작을 2번 뽑아 고르는 게 좋음 (지금 박스 hit·slam이 2개씩 있음)

## 5. PixelLab API 메모
- 기본 주소 `https://api.pixellab.ai/v2`, 헤더 `Authorization: Bearer <토큰>` (토큰은 저장소에 커밋하지 않음, 환경 변수로)
- 엔드포인트 목록: https://api.pixellab.ai/v2/llms.txt , 파라미터: https://api.pixellab.ai/v2/openapi.json — **쓰기 전에 openapi.json에서 파라미터 이름·크기 제한·장수를 확인**
  - 텍스트로 애니메이션: `/animate-with-text-v2` (Pro, 사람이 웹에서 쓴 것과 같은 계열), `/animate-with-text-v3`, `/animate-with-text`
  - 뼈대로 애니메이션: `/animate-with-skeleton-v3`, 사이 채우기: `/interpolation-v2`, 방향 만들기: `/rotate`, `/generate-8-rotations-v3`
  - 오래 걸리는 작업은 job id → `GET /background-jobs/{job_id}`로 확인
- **크레딧이 든다**: `GET /balance`로 잔액 확인, 한 번에 많이 돌리기 전에 사용자에게 물어봄
- 결과는 `results/<캐릭터>/<캐릭터>_<동작>.png` (가로 한 줄 시트, 칸 128) 로 저장하고, 같은 동작을 여러 번 뽑으면 `_1`, `_2`를 붙임. 쓴 프롬프트·seed는 캐릭터 문서의 표에 기록

## 6. 진행 상황 (11/27)
| 캐릭터 | 끝난 것 | 남은 것 |
|---|---|---|
| 박스 | idle, walk, jump, fall, land, recover, hit(2개), slam(2개), get(v1 그대로) — `results/box/` | caught, 게임 시트로 합치기 |
| 경비원 | 기준 그림 | east 방향 만들기, run, tired, (밤) run_light |
| 밤 방해물 (11/29) | 기준 그림 4장 (`refs/drunk_ref`, `cat_sleep_ref`, `cat_stand_ref`, `drone_ref`) | ① 취객 walk·sway, 고양이 sleep, 드론 hover → ② 패배 장면용 ([night.md](night.md)) |
| 환경미화원 | idle, walk, sweep, dustpan, slam, hit, down — `results/janitor/final/`, 게임 시트 `resource/parts/boss.png` (11/28) | angry |
